# WP-06-01 第一版实现修复复核交接说明（FIX1）

## 1. 固定对象与关系

- 修复后固定提交：`24a43cbd71946e6622e2267a61df5857f737a2f5`
- 原始交付提交（Reviewer 首轮复核对象）：`5ab983dfb9d153bb4a95b7c2914eaf0db3a015ce`
  - `24a43cb...` 的**直接父提交（parent）恰为 `5ab983d...`**；原提交未被 amend、未覆盖。
- 应用基线：`96ec641547880910ec3989c3f797d666291e0067`
- 应用分支：`feat/wp-06-01-independent-audit-storage-20261224`
- Codeup 远端：`https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor.git`（推送后 `git ls-remote` 返回 `24a43cbd71946e6622e2267a61df5857f737a2f5`；Reviewer 无 Codeup 访问权限，此为交付方报告事实）
- 首轮复核材料包位置（保持不变）：`reviewer_packets/20261224_WP-06-01_IMPLEMENTATION/`（提交 `4940fa9e3fd8082d52067ac219e9fd91a048d411`）
- 本修复材料包位置：`reviewer_packets/20261224_WP-06-01_IMPLEMENTATION_FIX1/`

## 2. 包内文件说明

- `WP06_5ab983d_to_24a43cb_fix.patch`：单提交增量 patch（`5ab983d..24a43cb`，`git format-patch --binary --full-index`）。共修改 **7 个文件**，无新增或删除文件（代码 2 个：`acc.py`、`test_audit_store_acc.py`；文档 4 个 md；清单 `SHA256SUMS.txt` 1 个）。
- `WP06_BASELINE_to_24a43cb.diff`：从应用基线 `96ec641` 到修复提交 `24a43cb` 的合并二进制 diff（单补丁可直接 `git apply`），相对基线仍为 **19 个变更文件**（14 新增 + 5 修改）。
- `SOURCE_FILES/`：修复提交 `24a43cb` 中 `SHA256SUMS.txt` 所列 18 个文件的**提交 blob 原始字节**（非 Windows CRLF 工作树字节）。
- `SHA256SUMS.txt`：修复提交中的原始 18 项清单（不含清单自身）。
- `WP06_IMPLEMENTATION_24a43cb_SOURCE.zip`：包含 `SOURCE_FILES/`、`SHA256SUMS.txt`、`COMMIT_METADATA.txt`。
- `COMMIT_METADATA.txt`：提交元数据、`5ab983d..24a43cb` 与 `96ec641..24a43cb` diffstat。
- `PACKET_SHA256SUMS.txt`：本目录其余全部文件（不含 `PACKET_SHA256SUMS.txt` 自身）的 SHA-256。

说明：与首轮一致，本包未包含完整 `.git` 对象库 bundle；Reviewer 可独立复核文件内容、差异与哈希，但不能据此声称独立验证了 Codeup 原始 Git 对象库或远端分支状态。

## 3. 对首轮 `NEEDS_CHANGES` 两项意见的处置对照

### 3.1 阻断项：事件对象与数据库事件内容未交叉校验（已修复）

- 代码位置：`src/icpdf/api/audit_store/acc.py`
  - 新增 `_event_integrity_errors(event)` 方法（集中实现交叉校验）：
    1. 读取 `object_store.get(object_key)`，核对对象字节 SHA-256 等于 `events.object_sha256`；
    2. 比较 `events.event_json` 的 UTF-8 字节与不可变对象字节**完全一致**；
    3. 从解析后的事件 JSON 剥离包装元数据键（`seq`、`event_id`、`object_key`、`created_at`、`timestamp`、`retention_days`、`retention_until`、`lease_expires_at`）后，用 canonical JSON 重算业务内容 SHA-256，与 `events.payload_hash` 比对；同时对 `5ab983d` 旧格式 `RECOVERY_CLOSURE`（历史 content 含 `"event_id": None`）保留只读兼容哈希，避免对既有库误报；
    4. 核对 `event_json` 中 `seq`、`event_id`、`event_type`、`object_key` 与数据库列值一致。
  - `read_verify()`：原只检查对象 SHA-256 的循环改为对每条事件调用 `_event_integrity_errors()`，错误写入 `object_integrity_errors`（仅含 `seq` 与固定标签，不含载荷内容），`ok` 计算不变。
  - `get_event()`：先调用 `_event_integrity_errors()`，非空则抛 `AuditIntegrityError`（消息不含事件字段值），通过后才解析 `event_json` 返回；因此 `list_events()`（内部调用 `get_event()`）在篡改时也不会返回未验证内容。
  - `create_recovery_closure()`：`spec.content` 不再重复放入参数 `event_id`（原本也会被 `_build_payload` 用解析后的真实 `event_id` 覆盖）。
- 新增回归测试（`tests/unit/test_audit_store_acc.py`）：
  - `test_sqlite_event_json_tamper_fails_read_verify_and_get_event`：仅篡改 SQLite `event_json`、保持不可变对象不变，`read_verify().ok` 为 `False`，`get_event` 与 `list_events` 抛 `AuditIntegrityError` 且异常消息不泄露篡改标记，未篡改记录正常读取。
  - `test_sqlite_payload_hash_tamper_and_rehashed_json_detected`：覆盖仅篡改 `payload_hash` 列，以及同时伪造 `event_json` 与自洽哈希的场景。
  - `test_recovery_and_abort_records_pass_integrity_crosscheck`：验证 `RECOVERY_CLOSURE` 与 `CONTROL_ABORT` 记录同样通过交叉校验。

### 3.2 建议补强：T1 阶段 fencing token 与 open intent 一致性（已一并处理）

- 代码位置：`acc.py` T1 事务块（`_commit_record` 内）：
  - 在 `_ensure_leader` 与 open intent 状态检查后，新增 `int(intent["fencing_token"]) != int(token)` 检查，不一致抛 `NotLeaderError`（消息提示改用 `recover_pending()`），T1 事务回滚、不推进序列。
  - `recover_pending()` / `_abort_open_intent()` 行为未改：合法新 leader 接管后可将旧 epoch 的 OPEN intent 以当前 leader token 关闭为 `CONTROL_ABORT`。
- 新增测试：`test_t1_rejects_open_intent_from_stale_fencing_token`
  - 两个 coordinator 显式配置**相同 `leader_id`** 和 `lease_seconds=10`；在事件对象写入 hook 中由第二个实例 `acquire_leadership(now=lease_expires_at + 1.0)` 接管租约使 token 从 1 增至 2。
  - 断言 `acc_a` T1 抛 `NotLeaderError`（match `fencing epoch`），`events` 表 0 行、`high_water_mark` 为 0；随后 `acc_b.recover_pending()` 写入 seq=1 的 `CONTROL_ABORT`，`read_verify().ok == True`、`dangling_pre == ()`，`get_event(1)` 校验通过。

## 4. 交付方报告的测试运行结果（供 Reviewer 复核，非 Reviewer 已独立运行）

在 `C:\Users\Administrator\AppData\Local\Temp\wp-06-01-impl-20261224` 下、`PYTHONPATH=<wt>;<wt>\src` 运行：

1. 相关测试集（`test_audit_store_acc.py` + `test_audit_store_config.py` + `test_product_read_audit_store.py` + `test_product_read_audit.py` + `test_product_read_config.py`）：
   - 结果：`77 passed, 1 warning in 16.22s`（首轮为 `73 passed`；新增 4 项 ACC 测试）。
   - `test_audit_store_acc.py` 单独复跑：`19 passed in 6.99s`。
2. 全量测试（`pytest -o addopts='' -q --tb=short`）：
   - 结果：`1 failed, 1161 passed, 21 skipped, 2 xfailed, 9 warnings in 149.60s`（首轮为 `1157 passed`）。
   - 唯一失败仍为 `tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`：
     - `src/icpdf/parser/pipeline.py` 在提交 `24a43cb` / 基线 `96ec641` blob 的 SHA-256 仍为 `3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`（未修改）；
     - Windows 工作树 CRLF 字节 SHA-256 仍为 `86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5`。

## 5. 交付方已执行的完整性检查（非 Reviewer 独立复算）

- `git diff --name-only 5ab983d..24a43cb` 为 7 个修改文件，无新增/删除；相对基线 `96ec641` 仍为 19 个变更文件。
- 已用 `git show 24a43cb:<rel>` 逐文件重算 SHA-256，与提交内 `SHA256SUMS.txt` **18/18 匹配**；本包 `SOURCE_FILES/` 直接取这些 blob 字节。
- `WP06_BASELINE_to_24a43cb.diff` 在基线 `96ec641` 干净导出树上 `git apply --check` 通过。
- `WP06_5ab983d_to_24a43cb_fix.patch` 在 `5ab983d` 导出树上 `git apply --check` 通过、在 `24a43cb` 工作树上 `git apply --check --reverse` 通过。

## 6. 仍需 Reviewer 独立判断与披露的边界

- 本交接说明中的测试结果与 `ls-remote` 结果是交付方报告，Reviewer 可选择在自身隔离环境复跑或按上一轮边界披露，不强制要求；
- Reviewer 无法直接读取 Codeup，故 Codeup 远端分支指向仍以 Reviewer 能看到的材料与本说明为限；
- 修复仅改变本地审计存储参考实现与文档/清单，未触碰生产/预生产环境、真实数据、真实凭据、数据库或外部资源；
- 治理状态不变：AP-04 `OPEN / EVIDENCE_MISSING`、AP-05 `OPEN / PENDING_OWNER_DECISION`、D-15 5 项设计决策 `PENDING_OWNER_DECISION`、WP-06-01 技术方案 `NOT_APPROVED`、资源审批 `NOT_GRANTED`、环境/部署/生产实施 `NOT_AUTHORIZED`；云 WORM、多主机 ACC、真实断电仍未验证。
