# WP-06-01 第一版实现 FIX2 修复复核交接说明

## 1. 固定对象与提交链关系

- **FIX2 固定提交**：`a250c59662bf7880cd1c1b2444f0967557576a7a`
- **FIX1 提交（直接父提交）**：`24a43cbd71946e6622e2267a61df5857f737a2f5`（按 Reviewer 要求保留为历史节点，未 amend、未覆盖）
- **原始交付提交**：`5ab983dfb9d153bb4a95b7c2914eaf0db3a015ce`（同样保持不变）
- **应用基线**：`96ec641547880910ec3989c3f797d666291e0067`
- 提交链：`96ec641` → `5ab983d` → `24a43cb`（FIX1）→ `a250c59`（FIX2）
- 应用分支：`feat/wp-06-01-independent-audit-storage-20261224`
- Codeup 远端：`https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor.git`（交付方推送后 `git ls-remote` 返回 `a250c59662bf7880cd1c1b2444f0967557576a7a`；Reviewer 无 Codeup 访问权限，此为交付方报告事实）
- 前两轮复核材料包均保持不变：
  - 首轮：`reviewer_packets/20261224_WP-06-01_IMPLEMENTATION/`（提交 `4940fa9e3fd8082d52067ac219e9fd91a048d411`）
  - FIX1：`reviewer_packets/20261224_WP-06-01_IMPLEMENTATION_FIX1/`（提交 `7c2153ffb725ac5bd84ceb6d4c56f9a0b7754382`）
- 本 FIX2 材料包目录：`reviewer_packets/20261224_WP-06-01_IMPLEMENTATION_FIX2/`

## 2. 包内文件说明

- `WP06_24a43cb_to_a250c59_fix2.patch`：**FIX1 → FIX2 单提交增量 patch**（`git format-patch --binary --full-index`），是本轮重点复核的最小差异（7 个修改文件，无新增/删除：代码 2 个 `acc.py`、`test_audit_store_acc.py`，文档 4 个 md，清单 `SHA256SUMS.txt` 1 个）。
- `WP06_5ab983d_to_a250c59.diff`：原始交付 `5ab983d` → FIX2 `a250c59` 的合并 diff。
- `WP06_BASELINE_to_a250c59.diff`：基线 `96ec641` → FIX2 `a250c59` 的合并 diff（相对基线仍为 19 个变更文件）。
- `SOURCE_FILES/`：FIX2 提交中 18 个受校验文件的**提交 blob 原始字节**。
- `SHA256SUMS.txt`：FIX2 提交内的原始 18 项清单（不含自身）。
- `WP06_IMPLEMENTATION_a250c59_SOURCE.zip`：含 `SOURCE_FILES/`、`SHA256SUMS.txt`、`COMMIT_METADATA.txt`。
- `COMMIT_METADATA.txt`：提交元数据与三段 diffstat。
- `PACKET_SHA256SUMS.txt`：本目录其余全部文件（不含自身）的 SHA-256。

说明：与上轮一致，未包含完整 `.git` 对象库 bundle；文件内容与差异可独立复核，Codeup 原始 Git 对象库及远端分支状态不能由 Reviewer 独立确认。

## 3. 对 FIX1 复核 `NEEDS_CHANGES` 四项建议的修复对照

修改文件：`src/icpdf/api/audit_store/acc.py`（未改动 schema、未改动 `product.read` 接入逻辑）。

### 3.1 Manifest `records` 与事件表逐条核对（`_event_manifest_errors`）

`get_event()`/`list_events()` 与 `read_verify()` 共用该方法：
1. 按 `events.commit_seq` 查询 `pending_manifest` 行，要求存在且 `state == 'VERIFIED'`；
2. 核对 `sha256(manifest_body)` 等于 `manifest_sha256` 列，且从对象存储读取的 **Manifest 对象字节与 `manifest_body` UTF-8 字节完全一致**（因此同时伪造 DB 正文与摘要列也会被不可变 Manifest 对象检出）；
3. 解析正文为 dict，核对 `manifest["commit_seq"] == events.commit_seq`，并核对 `manifest["created_at"] == events.created_at`；
4. 在 `manifest["records"]` 列表中筛选 `rec["seq"] == events.seq` 的记录，要求**恰好 1 条**，并逐项核对：
   - `rec["seq"] == events.seq`
   - `rec["event_type"] == events.event_type`
   - `rec["event_id"] == events.event_id`
   - `rec["status"] == events.status`（错误标签：`seq=...: status differs from manifest`）
   - `rec["object_key"] == events.object_key`
   - `rec["object_sha256"] == events.object_sha256`（另与对象实际 SHA-256 核对）

`read_verify()` 额外在 Manifest 循环中核对：全部 Manifest `state == 'VERIFIED'`、`object_key == commits/{commit_seq:020d}.json`、`body.commit_seq` 与列一致、`body.high_water_mark` 等于 `records` 中最大 `seq`、跨 Manifest `seq` 不重复，以及 Manifest 中的每个 `seq` 在 `events` 表中均存在（与逐事件 `_event_manifest_errors` 形成双向覆盖检查）。

### 3.2 `commit_seq` 一致性

- `events.commit_seq` 被绑定到“包含该 `seq` 且通过字节/摘要核验的 Manifest”的 `commit_seq`：
  - 若改为指向**另一个已存在的 Manifest** 序号（例如 seq=1 改为 `term.commit_seq`=2），该 Manifest 的 `records` 中没有 `seq=1`，触发 `manifest record not unique for seq`；
  - 若改为**不存在的 Manifest** 序号（如 `999`），触发 `manifest row missing`。
- 两种情况下 `read_verify().ok` 均为 `False`（写入 `manifest_integrity_errors`），`get_event()`/`list_events()` 均抛 `AuditIntegrityError`。

### 3.3 `get_event()` 返回的 `_record` 各字段可信来源逐项核对

- **由不可变事件 JSON（`event_json` 与对象字节一致）直接绑定**：
  - `seq`、`event_id`、`event_type`、`object_key`（并与 Manifest 交叉核对）；
  - `object_sha256`（与对象实际 SHA-256 及 Manifest 一致）；
  - `created_at`（与 JSON `created_at` 一致，另与 Manifest `created_at` 一致）；
  - `retention_until`（与 JSON `retention_until` 一致）；
  - `terminal_status`（与 `parsed.get("terminal_status")` 一致）；
  - `closure_type`（与 `parsed.get("closure_type")` 一致）；
  - `original_pre_seq`：对 `TERMINAL`/`RECOVERY_CLOSURE` 与 `parsed.get("original_pre_seq")` 一致；对 `PRE`/`CONFLICT`/`CONTROL_ABORT` 要求数据库列必须为 `NULL`（`CONFLICT` 的 `original_pre_seq` 在不可变 JSON 载荷里，`_record` 列原本就为 NULL，保持一致）。
- **由 `closures` 表额外绑定（新增 `_event_closure_errors`）**：
  - 闭合事件（有 `original_pre_seq` 的 `TERMINAL` 和 `RECOVERY_CLOSURE`）必须存在 `effective_event_seq == seq` 的 `closures` 行，并核对 `original_pre_seq`、`terminal_status`、`closure_type`、`content_hash == payload_hash` 及 `idempotency_key`（`TERMINAL` 另核 `terminal_event_id == event_id`）；
  - 非闭合事件不得被任何 `closures.effective_event_seq` 引用。
- **`payload_hash`**：重算业务内容哈希（含 `5ab983d` 旧格式 `RECOVERY_CLOSURE` 兼容哈希），闭合记录另与 `closures.content_hash` 比对。
- **无通用不可变/Manifest 来源的 `idempotency_key`**：
  - 它是 SQLite 唯一索引列，不在事件 JSON 载荷或 Manifest `records` 中（仅闭合记录在 `closures` 中另有副本）。
  - 按 Reviewer“没有可信来源的字段不能直接作为已验证信息返回”的要求，**`get_event()`/`list_events()` 返回的 `_record` 字典已移除 `idempotency_key` 键**。
  - 兼容性说明：已检查测试与代码，`_record` 原有断言只用 `closure_type`/`terminal_status`/`original_pre_seq`；`append_*` 返回的 `AppendResult` 数据类仍含 `idempotency_key`（属于刚写入的调用结果），不受影响。内部闭合交叉核对仍验证 `events.idempotency_key == closures.idempotency_key`。

### 3.4 单列篡改与 Manifest 篡改测试

全部位于 `tests/unit/test_audit_store_acc.py`（`test_audit_store_acc.py` 测试项从 19 增至 27，共新增 8 个测试项）：
1. `test_sqlite_status_column_tamper_fails_verify_and_get_event`：仅将 PRE 的 `status` 改为 `'COMMITTED_ABORTED'`；断言 `report.ok is False`、`report.object_integrity_errors == ()`、`manifest_integrity_errors` 含 `seq=...: status differs from manifest`，`get_event` 抛 `AuditIntegrityError` 且消息含固定标签，`list_events` 抛 `AuditIntegrityError`。
2. `test_sqlite_commit_seq_column_tamper_fails_verify_and_get_event`：覆盖 `commit_seq` 改为已存在的另一 Manifest 序号与改为 `999` 两种情形；断言 `report.ok is False` 且读取接口抛 `AuditIntegrityError`。
3. `test_manifest_records_tamper_detected_against_object`：同时篡改 DB 中 `manifest_body` 的 `records[0].status` 并重算 `manifest_sha256` 列（不可变 Manifest 对象不变）；断言 `report.ok is False` 且 `get_event` 抛 `AuditIntegrityError`；同时断言正常 `_record` 不含 `idempotency_key`。
4. `test_other_record_metadata_columns_are_crosschecked`（参数化 5 项）：分别篡改 `created_at`、`retention_until`、`terminal_status`、`closure_type`、`original_pre_seq` 列，断言 `report.ok is False`、`get_event`/`list_events` 均抛 `AuditIntegrityError`。

## 4. 交付方报告的测试结果（非 Reviewer 独立运行）

在 `C:\Users\Administrator\AppData\Local\Temp\wp-06-01-impl-20261224` 下、`PYTHONPATH=<wt>;<wt>\src`：

1. 相关测试集（`test_audit_store_acc.py`、`test_audit_store_config.py`、`test_product_read_audit_store.py`、`test_product_read_audit.py`、`test_product_read_config.py`）：
   - **`85 passed, 1 warning in 21.23s`**（FIX1 为 `77 passed`）。
2. 全量测试 `pytest -o addopts='' -q --tb=short`：
   - **`1 failed, 1169 passed, 21 skipped, 2 xfailed, 9 warnings in 137.36s`**（FIX1 为 `1161 passed`）。
   - 唯一失败仍是 `tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`：`pipeline.py` 提交 blob SHA-256 仍为 `3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`（未修改），Windows 工作树 CRLF 字节 SHA-256 仍为 `86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5`。

## 5. 交付方已执行的完整性检查

- FIX2 父提交为 FIX1 `24a43cb...`；`24a43cb..a250c59` 仅修改 7 个既有文件，无新增或删除文件；相对基线仍为 19 个变更文件。
- 用 `git show a250c59:<rel>` 重算 18 个提交 blob SHA-256，与更新后的 `SHA256SUMS.txt` **18/18 匹配**。
- Patch 应用检查：`24a43cb → a250c59` 增量 patch 在 FIX1 干净导出树 `git apply --check` 通过、在 FIX2 工作树反向检查通过；基线 `96ec641` 与原始交付 `5ab983d` 合并 diff 均在对应干净导出树 `git apply --check` 通过。

## 6. 授权与治理边界（保持不变）

- 本轮仅为审计存储参考实现的代码/测试/文档最小修复；未触碰生产或预生产环境、真实数据、真实凭据、外部资源、数据库或部署操作。
- 治理状态不变：AP-04 `OPEN / EVIDENCE_MISSING`、AP-05 `OPEN / PENDING_OWNER_DECISION`、D-15 5 项设计决策 `PENDING_OWNER_DECISION`、WP-06-01 技术方案 `NOT_APPROVED`、资源审批 `NOT_GRANTED`、环境准备/部署/实际生产实施 `NOT_AUTHORIZED`；云 WORM、多主机 ACC、真实断电仍未验证。
