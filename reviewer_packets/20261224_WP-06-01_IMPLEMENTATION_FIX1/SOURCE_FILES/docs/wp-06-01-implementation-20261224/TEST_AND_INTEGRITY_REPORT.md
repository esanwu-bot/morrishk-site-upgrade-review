# WP-06-01 第一版实施测试与审计完整性验证报告

工单：`WO-WP-06-01-IMPLEMENTATION-01`
应用基线：`96ec641547880910ec3989c3f797d666291e0067`
执行环境：Windows 本地 PowerShell 7.6.4，Python 3.13.15
原始交付提交：`5ab983dfb9d153bb4a95b7c2914eaf0db3a015ce`（保留不改写）；本轮为 Reviewer `NEEDS_CHANGES` 后的修复提交（原提交之上的新提交）。
数据声明：本报告所有测试仅使用合成数据、合成 Token 字面量、临时目录和本地隔离 SQLite/对象目录；未连接真实数据库、生产/预生产环境、真实业务证据、截图、真实凭据或外部资源。

## 0. Reviewer 复核意见修复对照（本轮新增）

Reviewer 对 `5ab983d...` 的结论为 `NEEDS_CHANGES`，提出 1 项阻断项与 1 项边界补强，本轮均已处理：

| Reviewer 意见 | 修复内容 | 新增/更新测试 | 结果 |
| --- | --- | --- | --- |
| 必须修复：`get_event()` 直接读 `event_json`；`read_verify()` 只查对象存在与 `object_sha256`，未比对 `event_json` 与对象内容，也未重算 `payload_hash` | 新增 `_event_integrity_errors()` 统一交叉校验：对象字节 SHA-256、`event_json` UTF-8 字节与对象字节完全相等、剥离包装键后重算 `payload_hash` 与列值一致、关键元数据列与 JSON 一致。`read_verify()` 对每条事件调用；`get_event()`/`list_events()` 校验失败抛 `AuditIntegrityError`，不返回未验证内容；`create_recovery_closure` 内容去除冗余 `event_id` 键（含旧 `5ab983d` 记录只读哈希兼容） | `test_sqlite_event_json_tamper_fails_read_verify_and_get_event`、`test_sqlite_payload_hash_tamper_and_rehashed_json_detected`、`test_recovery_and_abort_records_pass_integrity_crosscheck` | PASS |
| 建议补强：T1 未显式比较 `open_intent.fencing_token` 与当前 leader token（允许显式相同 `leader_id` 时存在边界风险） | T1 事务在 `_ensure_leader` 与 open intent 状态检查后，显式校验 `int(intent["fencing_token"]) == int(token)`，不等则抛 `NotLeaderError` 并回滚 T1，提示走 `recover_pending()`（恢复路径仍用当前 leader token 写 `CONTROL_ABORT`） | `test_t1_rejects_open_intent_from_stale_fencing_token`（两个 coordinator 显式相同 `leader_id`，在对象写入阶段接管租约使 token 递增） | PASS |

## 1. 测试命令与结果

### 1.1 WP-06-01 及相关基线测试

```powershell
$wt = "C:\Users\Administrator\AppData\Local\Temp\wp-06-01-impl-20261224"
Push-Location $wt
$env:PYTHONPATH = "$wt;$wt\src"
python -m pytest -o addopts='' `
  tests/unit/test_audit_store_config.py `
  tests/unit/test_audit_store_acc.py `
  tests/integration/test_product_read_audit_store.py `
  tests/integration/test_product_read_audit.py `
  tests/unit/test_product_read_config.py -q
Pop-Location
```

结果（修复后重跑）：`77 passed, 1 warning in 16.22s`（通过）。原交付 `5ab983d` 时为 `73 passed`。

其中新增测试：
- `tests/unit/test_audit_store_acc.py`：19 项（原 15 项 + 本轮新增 4 项）；
- `tests/unit/test_audit_store_config.py`：13 项；
- `tests/integration/test_product_read_audit_store.py`：14 项；
- 合计新增 46 项；既有 D-15 JSONL 审计与配置测试保持通过。

### 1.2 全量测试套件

```powershell
python -m pytest -o addopts='' -q --tb=short
```

结果（修复后重跑）：`1 failed, 1161 passed, 21 skipped, 2 xfailed, 9 warnings in 149.60s`（原交付 `5ab983d` 为 `1 failed, 1157 passed, 21 skipped, 2 xfailed`）。唯一失败项与哈希值未变。

唯一失败项：`tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`。

基线核对：
- 该失败与 WP-06-01 变更无关；本次变更文件不包含 `src/icpdf/parser/pipeline.py`。
- 固定基线 `96ec641547880910ec3989c3f797d666291e0067` 中该文件字节 SHA-256 为 `3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`，与测试期望一致。
- 当前 Windows 工作树中该文件字节 SHA-256 为 `86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5`（换行符差异），`git diff --name-only` 不显示该文件被修改。这是基线环境在 Windows 检出该文件时的既有差异，未在本次工单中修复或掩盖。

## 2. 测试覆盖矩阵

| 类别 | 用例/验证点 | 结果 |
| --- | --- | --- |
| 正常流程 | PRE 后 TERMINAL 的全局 `seq`/`commit_seq` 连续；D-15 字段保留；成功读取返回 200 | PASS |
| 正常流程 | `product.read` 成功先写 PRE、再在仓库读取后写配对 TERMINAL；对象/manifest/闭合校验 `read_verify().ok == True` | PASS |
| 业务拒绝 | 403(b) 资源不存在：PRE + 配对拒绝终态；D-28 响应体保持 | PASS |
| 认证失败 | 400 malformed、401 missing credentials、401 invalid token：单条未配对终态，不写 PRE，不泄露 Token/文档 ID | PASS |
| 授权失败 | scope 不足 403(a)：不写 PRE、不读仓库，单条未配对终态，保留调用方 id | PASS |
| 内部异常 | 仓库异常/输出边界失败：空体 500，配对终态 `server_error`；输出失败路径闭合为 FAILED | PASS |
| 未配对拒绝/错误路径 | verifier 未配置：空体 500 且只写未配对终态；不读取仓库 | PASS |
| 重复请求/幂等 | 同 idempotency key 同载荷返回原记录且不新增 `seq`；同 key 不同载荷抛 `IdempotencyConflictError` | PASS |
| 终态重试/闭合仲裁 | 同终态重试返回原闭合；不同终态提案写入 `CONFLICT` 并抛 `ClosureConflictError`；原闭合不变 | PASS |
| 并发 | 12 组 PRE+TERMINAL 多线程提交：24 条事件连续无缺口、12 个闭合；8 路 `product.read` 并发：16 条事件、8 个闭合、无 dangling | PASS |
| ACC 领导与 fencing | 两个 coordinator 竞争；旧 leader 租约过期后 token 递增；旧 leader 写入被 `NotLeaderError` 拒绝；显式相同 `leader_id` 下 open intent 的 fencing token 落后于当前 leader token 时 T1 拒绝并回滚，随后 `recover_pending()` 写 `CONTROL_ABORT` | PASS |
| PRE 租约恢复 | 到期未闭合 PRE 由 `recover_stale_pres` 写入 `RECOVERY_CLOSURE`/`INTERRUPTED`；未到期 PRE 保持 | PASS |
| 单飞行/进程中断 | 模拟 T0 后中断遗留 OPEN intent：新提交被 `RecoveryRequiredError` 阻塞；`recover_pending` 写入 `CONTROL_ABORT` 并释放 | PASS |
| 对象写入失败 | 模拟事件对象写失败：自动写 `CONTROL_ABORT` 并推进序列；不泄露异常消息 | PASS |
| T1 后 manifest 崩溃 | 模拟 T1 后、T1-M 前中断：`recover_pending` 从 SQLite 事务日志物化并确认 manifest；后续终态可闭合 | PASS |
| 新 leader 恢复 | 租约过期后新 leader 接管并 `recover_pending` 清理 OPEN intent；旧 leader 被 fencing 拒绝 | PASS |
| 审计失败 fail-closed | PRE 写失败：返回空体 500，仓库调用次数为 0，不写终态 | PASS |
| 审计失败 fail-closed | 成功路径终态写失败：返回空体 500，不返回产品数据；遗留 PRE 在租约到期后可恢复闭合 | PASS |
| 拒绝路径审计失败 | 终态写失败时保留 403 契约响应；记录脱敏错误日志；遗留 PRE 可恢复 | PASS |
| 保留策略 | 默认 180 天；可配置 30/90 天；`retention_until` 与策略一致；`list_retention_due` 只读列出到期记录且不删除；非法天数被拒绝；未将 180 天表述为法定合规期限 | PASS |
| 完整性验证 | `read_verify` 检查对象存在与 SHA-256、`event_json` 与对象字节一致、`payload_hash` 重算一致、关键列与 JSON 一致、manifest 对象/事务日志摘要/`prev_commit_hash` 链/`head_hash`、闭合引用、序列缺口、dangling PRE；删除对象或篡改 `event_json`/`payload_hash` 后报告失败 | PASS |
| 读取防泄露 | 仅篡改 SQLite `event_json`（保留不可变对象不变）：`get_event` 抛 `AuditIntegrityError` 且异常消息不含篡改标记，`list_events` 同步失败；未篡改记录仍可正常读取；同时篡改 `event_json` 并重算列哈希仍因对象字节不一致被检出 | PASS |
| 敏感信息排除 | 存储事件 JSON 中不存在 Token、Authorization、`document_id` 值、产品字段、异常消息、`evidence_id`、`/evidence` 内容 | PASS |
| 配置 | 新旧审计后端配置互斥/成对校验；本地 server 正确装配 store 或旧 JSONL sink；双后端注入被 `create_app` 拒绝 | PASS |

## 3. 审计完整性验证结果

`AuditCommitCoordinator.read_verify()` 返回的 `VerifyReport` 在实际测试中验证以下不变量：

- `high_water_mark` 与 `events` 连续覆盖一致，`sequence_gaps == []`；
- `commit_seq` 与 `pending_manifest` 数量一致，manifest 对象字节与事务日志 manifest 正文一致；
- manifest 的 `prev_commit_hash` 从 `GENESIS_HASH` 形成链，最终等于 ACC `head_hash`；
- 每个事件对象存在且对象字节 SHA-256 等于 `events.object_sha256`；
- 每条记录的 `events.event_json` UTF-8 字节与不可变对象字节完全一致；`payload_hash` 与剥离包装键后内容哈希重算结果一致；`seq`/`event_id`/`event_type`/`object_key` 列与 JSON 字段一致；
- `get_event()`/`list_events()` 仅在上述交叉校验通过后返回事件；失败抛 `AuditIntegrityError`；
- 每个 `closures.original_pre_seq` 唯一，且其 `effective_event_seq` 指向 `TERMINAL` 或 `RECOVERY_CLOSURE` 且 `original_pre_seq` 一致；
- 正常/拒绝/内部异常路径结束后无 dangling PRE；终态写失败后可观测 dangling PRE，并在恢复闭合后恢复 `ok == True`；
- 保留期元数据（`retention_days`、`retention_until_records`）可被报告且与实际存储事件一致。

测试观察到的失败闭环：
- 删除事件对象后 `read_verify().ok == False`，`object_integrity_errors` 包含对象缺失条目；
- 仅修改 SQLite `event_json` 而保持对象文件不变：`read_verify().ok == False`，`object_integrity_errors` 包含 `event_json differs from immutable object`，`get_event()` 抛 `AuditIntegrityError`；
- 仅修改 `payload_hash` 列：`read_verify().ok == False` 且 `get_event()` 抛 `AuditIntegrityError`；同时伪造 `event_json` 与重算哈希仍被对象字节比对检出；
- 模拟终态写失败后 `read_verify().dangling_pre == (1,)`，执行恢复闭合后 `ok == True`、`recovery_closure_count == 1`；
- 模拟对象写失败后以 `CONTROL_ABORT` 占位，序列无缺口，`verify.ok == True`。

## 4. 尚未验证/未纳入测试边界

- 云 WORM/Object Lock/ComplianceMode 真实供应商行为；
- 多主机/多进程网络化 ACC 领导选举、fencing 连续性、时钟偏差与网络分区；
- 真实进程崩溃、主机断电、磁盘损坏与 fsync 行为验证；
- 生产或预生产数据库、真实业务数据、真实凭据与部署环境；
- 自动到期删除、法律保留、删除例外流程；
- `/evidence` API、原始证据读取与截图处理。

以上未验证项均未在本文档中表述为已完成或已批准。