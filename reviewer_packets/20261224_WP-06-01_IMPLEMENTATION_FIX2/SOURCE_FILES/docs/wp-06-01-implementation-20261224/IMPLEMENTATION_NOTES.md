# WP-06-01 独立审计存储第一版实施说明

工单：`WO-WP-06-01-IMPLEMENTATION-01`
工作包：WP-06-01 Independent Audit Storage
应用基线：`96ec641547880910ec3989c3f797d666291e0067`
补充设计基线：`d3cc7aaed8936a425e6b57256f0ddeb44c121aa0`
性质：第一版功能实施与非生产集成验证（本地参考实现）

> 本说明只描述本次已实现的内容和已执行验证的边界，不把本地参考实现表述为生产就绪或云 WORM 等价能力。生产/预生产部署、真实数据迁移、真实凭据和外部资源采购不在本工单授权范围内。

## 1. 实现范围与文件

新增 `icpdf.api.audit_store` 本地参考实现，并将 `product.read` 接入 pre/终态审计存储路径。

| 文件 | 作用 |
| --- | --- |
| `src/icpdf/api/migrations/002_audit_store_schema.sql` | SQLite 持久事务日志、ACC 状态、事件/闭合索引、单飞行 open intent、pending manifest、事务日志表结构 |
| `src/icpdf/api/audit_store/models.py` | D-15 字段约束、异常类型、`RetentionPolicy`、`AppendResult`、`VerifyReport` |
| `src/icpdf/api/audit_store/object_store.py` | `AuditObjectStore` 协议与 `LocalImmutableObjectStore` 本地 write-once 对象目录 |
| `src/icpdf/api/audit_store/schema.py` | 读取 SQLite 迁移 SQL |
| `src/icpdf/api/audit_store/acc.py` | ACC 单领导者/fencing、T0/T1/T1-M 提交协议、幂等、闭合仲裁、恢复、完整性校验 |
| `src/icpdf/api/audit_store/__init__.py` | 公开导出 |
| `src/icpdf/api/app.py` | `create_app(..., audit_store=...)`；与 `audit_sink` 互斥 |
| `src/icpdf/api/handlers.py` | `product.read` pre/终态接入与 fail-closed 控制 |
| `src/icpdf/api/config.py` | 可选 ACC 路径、对象目录、保留天数配置 |
| `src/icpdf/api/server.py` | 配置存在时注入 `AuditCommitCoordinator`，否则保留旧 JSONL sink |
| `.env.example` | 新增可选环境变量示例 |
| `tests/unit/test_audit_store_acc.py` | ACC、序列、幂等、闭合、fencing、恢复、并发与完整性单元测试 |
| `tests/unit/test_audit_store_config.py` | 新配置项与本地入口装配测试 |
| `tests/integration/test_product_read_audit_store.py` | `product.read` 正常/拒绝/内部异常/审计失败/恢复/并发集成测试 |

旧 `JsonLineAuditSink` 保留：未配置 ACC store 的既有调用方和基线测试行为不变；配置了 ACC store 时 `product.read` 走 pre/终态路径，且 `create_app` 拒绝同时注入两个后端。

## 2. 本地参考架构

### 2.1 存储与信任边界

- **SQLite 数据库**：保存 ACC 状态、事件索引、闭合索引、单飞行 open intent、pending manifest 和事务日志。提交使用 `BEGIN IMMEDIATE` 与 `synchronous=FULL`。
- **本地对象目录**：保存不可变事件对象、冲突对象、控制中止对象和 commit manifest。`LocalImmutableObjectStore` 使用 `O_CREAT|O_EXCL`、写入后 `fsync`、只读权限 `0444` 实现“同键不覆盖”；同键同字节重试幂等，不同字节抛 `ObjectConflictError`。
- **边界**：这是单机参考实现，不是云对象存储 WORM/ComplianceMode；主机 root/管理员仍可篡改或删除本地文件。跨主机单领导者、网络分区与真实断电恢复未验证。

### 2.2 事件与序列

- 全局序列 `seq` 从 1 连续递增；`commit_seq` 与 manifest 数量一致。
- `events.event_type`：`PRE`、`TERMINAL`、`RECOVERY_CLOSURE`、`RECOVERY_EVIDENCE`（枚举预留，第一版不生成）、`CONFLICT`、`CONTROL_ABORT`。
- `events.status`：`COMMITTED` 或 `COMMITTED_ABORTED`（仅 `CONTROL_ABORT`）。
- 闭合唯一性由 `closures.original_pre_seq` 主键保证：一个 `PRE` 最多一个有效终态/恢复闭合事件；后续不同提案写入 `CONFLICT` 并以 `ClosureConflictError.conflict_seq` 指向冲突记录位置。
- 每个事件 JSON 载荷包含 D-15 字段以及 `seq`、`event_id`、`object_key`、`created_at`、`timestamp`、`retention_days`、`retention_until`；`PRE` 额外包含 `lease_expires_at`。

### 2.3 ACC 提交协议

1. **T0（`BEGIN IMMEDIATE`）**：校验 leader 租约/fencing token；按 idempotency key 检查已有事件与载荷哈希；检查唯一 open intent；闭合提案检查 `original_pre_seq` 是否已有有效闭合；预保留 `seq = high_water_mark + 1` 与 `commit_seq + 1`；写入 `open_intent` 并设置 `acc_state.open_intent_id`。
2. **对象写入**：事务外写入不可变事件对象并校验 SHA-256。对象写入失败时，尝试在保留的 `seq` 写入 `CONTROL_ABORT` 并完成 manifest；若中止也失败，保持 open intent，由 `recover_pending()` 处理。
3. **T1（`BEGIN IMMEDIATE`）**：重新校验 leader/fencing 与 open intent，并显式比较 `open_intent.fencing_token == acc_state.fencing_token`（不一致时抛 `NotLeaderError`，拒绝跨 fencing epoch 接续旧 intent，交由 `recover_pending()` 以 `CONTROL_ABORT` 关闭旧 intent）；写入 `events`、必要的 `closures`；在事务内生成 `pending_manifest`（含 `prev_commit_hash`、`commit_seq`、`high_water_mark`、记录摘要），推进 `high_water_mark`/`commit_seq`，将 open intent 置为 `COMMITTED_MANIFEST_PENDING`。
4. **T1-M**：将 manifest 写入 `commits/{commit_seq:020d}.json` 并回读校验 SHA-256，随后在事务中确认：`head_hash = manifest_sha256`、`pending_manifest.state = VERIFIED`、释放 open intent。成功响应只在 manifest 确认后返回。

幂等与载荷哈希规则：同一 idempotency key + 相同载荷哈希返回既有结果（`reused=True`），不新增 `seq`；相同 key + 不同载荷哈希抛 `IdempotencyConflictError`。`events.payload_hash` 是业务内容字典（剥离包装元数据键 `seq`、`event_id`、`object_key`、`created_at`、`timestamp`、`retention_days`、`retention_until`、`lease_expires_at`）的 canonical JSON SHA-256；`object_sha256` 是完整事件对象 JSON 字节的 SHA-256。`create_recovery_closure` 的业务内容字典不再重复放入 `event_id` 键（其值原本也会被 `_build_payload` 覆盖）；校验端对 `5ab983d` 已产生的含旧格式 `payload_hash` 的 `RECOVERY_CLOSURE` 记录保留只读兼容比对。

### 2.4 恢复语义

- `recover_pending()`：
  - `PENDING` manifest：从 SQLite 事务日志中的 manifest 正文重新物化并校验，然后确认；
  - `OPEN` intent：在保留的 `seq` 提交 `CONTROL_ABORT`，推进序列并释放单飞行槽位；
  - 若 manifest 对象已存在但内容哈希不一致：fail-closed 抛 `AuditIntegrityError`，不覆盖对象。
- `recover_stale_pres()`：扫描租约已过期且未被闭合的 `PRE`，写入唯一 `RECOVERY_CLOSURE`，`terminal_status` 为 `INTERRUPTED`（也支持显式 `OUTCOME_UNKNOWN`），不会伪造 `SUCCESS`/`REJECTED`。
- `read_verify()`：核对序列连续性、`PRE` 闭合状态、manifest 对象/事务日志摘要/`prev_commit_hash` 链/`head_hash`、闭合引用一致性，并对每条事件做对象与数据库交叉校验（见下）；返回保留期元数据记录。
- 事件内容与元数据交叉校验（`get_event()`/`list_events()` 要求三组校验全部通过；`read_verify()` 分别写入 `object_integrity_errors`、`manifest_integrity_errors`、`closure_integrity_errors`）：
  1. 不可变对象存在且对象字节 SHA-256 等于 `events.object_sha256`；SQLite `events.event_json` UTF-8 字节与不可变对象字节完全一致；
  2. 从 `event_json` 剥离包装元数据键后重算的 `payload_hash` 与 `events.payload_hash` 一致（兼容 `5ab983d` 旧格式 `RECOVERY_CLOSURE` 哈希）；
  3. 不可变事件 JSON 可直接保护的列：`seq`、`event_id`、`event_type`、`object_key`、`created_at`、`retention_until`、`terminal_status`、`closure_type` 与 JSON 字段逐一相等；`original_pre_seq` 对 `TERMINAL`/`RECOVERY_CLOSURE` 与 JSON 一致、其它事件类型必须为 NULL（`CONFLICT` 的 `original_pre_seq` 仅在不可变 JSON 载荷中）；
  4. **Manifest 绑定（`_event_manifest_errors`）**：按 `events.commit_seq` 查 `pending_manifest`，要求 `state == 'VERIFIED'`、`manifest_sha256` 与正文摘要一致且与不可变 Manifest 对象字节一致、`manifest_body.commit_seq` 等于 `commit_seq`、`manifest.created_at` 与事件 `created_at` 一致；`records` 中恰有 1 条 `seq` 等于本事件序号，并逐项核对 `seq`、`event_type`、`event_id`、`status`、`object_key`、`object_sha256`；
  5. **闭合记录绑定（`_event_closure_errors`）**：闭合事件的 `closures` 行须与 `original_pre_seq`、`effective_event_seq`、`terminal_status`、`closure_type`、`content_hash`、`idempotency_key`（TERMINAL 另核 `terminal_event_id`）一致；非闭合事件不得被 `closures.effective_event_seq` 引用；
  6. `read_verify()` 另核对 Manifest 的 `commit_seq`/`high_water_mark` 字段、`state == 'VERIFIED'`、对象键命名、跨 Manifest `seq` 不重复且与 `events` 双向覆盖，以及 manifest 哈希链与 `head_hash`。
  - **`_record` 字段与可信来源对应**：`seq`/`event_id`/`event_type`/`object_key`（JSON+Manifest）、`object_sha256`（对象字节+Manifest）、`status`/`commit_seq`（Manifest）、`created_at`（JSON+Manifest）、`retention_until`/`terminal_status`/`closure_type`/`original_pre_seq`（JSON，闭合字段另加 `closures`）。
  - **`idempotency_key` 处理**：该值是 SQLite 唯一索引列，不在不可变事件 JSON 或 Manifest `records` 中（闭合事件虽在 `closures.idempotency_key` 中交叉核对，但其他事件无可信来源），因此 **`get_event()`/`list_events()` 返回的 `_record` 不再包含 `idempotency_key`**，不将未受保护的列冒充已验证元数据。写入接口返回的 `AppendResult.idempotency_key`（刚提交内容）不受影响。
  - 任一失败时：`read_verify()` 返回 `ok=False`，错误列表仅含固定标签与序号（不含载荷值）；`get_event()`/`list_events()` 抛 `AuditIntegrityError`，不返回任何未通过校验的内容或元数据。
  - 边界：该校验能发现 SQLite 单行或单列被单独篡改；若主机 root/管理员同时重写 SQLite 与不可变对象，仍超出本地参考实现防御边界（AP-05 残余风险）。

## 3. `product.read` 接入语义

有 ACC store 时，`read_product` 的处理顺序为：

`verifier wiring → 请求形状分类 → L1 认证 → L2 scope → PRE 审计 → 仓库读取 → 输出边界重校验 → 终态审计 → 200 响应`

| 场景 | 审计行为 | 审计失败时响应 |
| --- | --- | --- |
| L1/L2 之前拒绝：400 malformed、401 missing/invalid token、500 verifier 未配置 | 单条未配对 `TERMINAL`（`original_pre_seq=null`） | 保留原契约响应并记录脱敏错误日志 |
| L2 scope 不足（403a） | 未进入 PRE；单条未配对 `TERMINAL`，含已验证调用方 id | 保留 403 契约响应并记录脱敏错误日志 |
| L1/L2 通过 | 仓库读取前提交 `PRE`（`outcome=started, reason=request_started, status_code=0`） | PRE 失败：返回空体 500，不读取仓库、不返回产品数据 |
| 成功读取（200） | 配对 `TERMINAL`：`outcome=success, reason=read_succeeded, status_code=200`，闭合 `NORMAL_TERMINAL`/`SUCCESS` | 终态失败：返回空体 500，不返回产品数据；遗留 PRE 可在租约到期后由恢复闭合 |
| 资源不存在（403b） | 配对 `TERMINAL`：`outcome=rejected, reason=resource_not_found, status_code=403`，闭合 `NORMAL_TERMINAL`/`REJECTED` | 保留 403 契约响应并记录脱敏错误日志 |
| 输出边界失败/内部异常（500） | 配对 `TERMINAL`：`outcome=server_error, reason=output_boundary_failure/internal_error, status_code=500`，闭合 `NORMAL_TERMINAL`/`FAILED` | 返回空体 500；若终态写失败则保留可恢复 PRE |
| 其它未配对拒绝/内部错误路径 | 单条未配对 `TERMINAL` | 保留原响应（500 为空体）并记录脱敏错误日志 |

说明：上述“认证授权后、仓库读取前写 PRE”“预认证拒绝写未配对终态”“scope 拒绝写未配对终态”等是第一版实现采用的默认语义，用于落实本工单的 pre/终态与 fail-closed 要求；它们不是对补充设计中 5 项 D-15 待决事项的另行批准，Owner 如作不同裁定，需要按变更流程调整实现与测试。

## 4. D-15 字段映射与排除规则

| D-15 既有字段（`audit.py`） | 新 store 字段 | 说明 |
| --- | --- | --- |
| `operation` | `operation` | 固定 `product.read` |
| `correlation_id` | `correlation_id` | 每次请求的 uuid4；同时作为幂等键组成：`product.read:{correlation_id}:pre` / `:terminal` |
| `outcome` | `outcome` | PRE 为 `started`；终态为 `success`/`rejected`/`server_error` |
| `reason` | `reason` | 与 D-15 现有原因值一致；PRE 为 `request_started` |
| `status_code` | `status_code` | PRE 为 0；终态为实际响应码 |
| `timestamp` | `timestamp`（另存 `created_at`） | UTC ISO-8601 Z |
| `caller_client_id`（可选） | `caller_client_id`（可选） | 仅认证后写入；未认证请求省略 |
| `client_ip`（可选） | `client_ip`（可选） | 使用 `request.client.host`；不信任转发头 |
| `request_parameter_names` | `request_parameter_names` | 仅允许 `document_id` 名称，始终为名称列表；不记录参数值 |

新增的 WP-06-01 字段：`seq`、`commit_seq`（记录元数据）、`event_id`、`event_type`、`object_key`、`object_sha256`、`terminal_status`、`closure_type`、`original_pre_seq`、`closure_actor`、`closure_source`、`retention_days`、`retention_until`、`lease_expires_at`（PRE）。

排除规则：
- 不记录 Bearer Token、请求头、密钥、查询串、`document_id` 值、响应体、产品字段（uid/pbk1/brand/mpn）或完整证据内容/截图。
- `ALLOWED_REQUEST_PARAMETER_NAMES = {"document_id"}` 保持不变；未新增 `evidence_id`；未实现 `/evidence` API。
- 审计载荷不包含异常消息或堆栈；失败路径只记录固定 reason 与脱敏日志字段。

## 5. 保留策略

- 默认 `retention_days=180`，可配置范围 1..36500；每个事件的 JSON 载荷与 `events.retention_until` 记录 `retention_days` 与 `retention_until`。
- 本参考实现**不自动删除**任何事件或对象；`read_verify()` 返回保留期元数据，`list_retention_due(now=...)` 只读列出已到达 `retention_until` 的记录供后续经批准的处置流程使用。
- 180 天只是 Owner 在本工单中确定的第一版默认值，**不是**已确认的法定合规期限；AP-04 仍为 `OPEN / EVIDENCE_MISSING`。到期清理、法律保留、删除例外与审批流程未实现，须 Owner 后续裁定后另行实施。

## 6. 配置

在现有 `ICPDF_PRODUCT_READ_*` 配置基础上新增（见 `.env.example`）：

| 环境变量 | 必填 | 说明 |
| --- | --- | --- |
| `ICPDF_PRODUCT_READ_AUDIT_ACC_DB` | 与对象目录成对 | SQLite ACC 数据库路径 |
| `ICPDF_PRODUCT_READ_AUDIT_OBJECT_DIR` | 与数据库路径成对 | 本地不可变对象目录 |
| `ICPDF_PRODUCT_READ_AUDIT_RETENTION_DAYS` | 否（默认 180） | 保留期元数据天数，1..36500 |

规则：
- 只设置上述两个路径之一：启动失败（`ServerConfigError`）。
- 两个路径都设置：使用 ACC store，`ICPDF_PRODUCT_READ_AUDIT_LOG` 可不设置或保留但不会被用作审计后端。
- 两者都未设置：必须配置 `ICPDF_PRODUCT_READ_AUDIT_LOG`，继续使用旧 JSONL sink。
- 现有 issuer、数据库 URL（仅本地 `icpdf_wp02_test`）、`127.0.0.1` 绑定校验保持不变。

## 7. 本地部署与恢复操作说明（仅非生产）

### 7.1 本地启动（合成/隔离环境）

```powershell
# 仅示例：使用本地隔离测试库和合成数据，不连接生产/预生产
$env:ICPDF_PRODUCT_READ_ISSUER = "http://localhost:8080/realms/dsbit-business-api"
$env:ICPDF_PRODUCT_READ_DATABASE_URL = "postgresql://<local_test_role>@127.0.0.1:5432/icpdf_wp02_test"
$env:ICPDF_PRODUCT_READ_AUDIT_ACC_DB = ".\runs\wp06\acc.sqlite3"
$env:ICPDF_PRODUCT_READ_AUDIT_OBJECT_DIR = ".\runs\wp06\audit-objects"
$env:ICPDF_PRODUCT_READ_AUDIT_RETENTION_DAYS = "180"
$env:ICPDF_PRODUCT_READ_HOST = "127.0.0.1"
$env:ICPDF_PRODUCT_READ_PORT = "8000"
python -m icpdf.api.server
```

启动会创建 SQLite 数据库与对象目录（父目录需可写）。本地入口只绑定 `127.0.0.1`，`access_log=False`；不得暴露到非 loopback 地址。

### 7.2 手工校验与恢复

使用同一套库和对象目录构造 `AuditCommitCoordinator`，在维护窗口内执行：

```python
from icpdf.api.audit_store import (
    AuditCommitCoordinator,
    LocalImmutableObjectStore,
    RetentionPolicy,
)

store = AuditCommitCoordinator(
    r".\runs\wp06\acc.sqlite3",
    LocalImmutableObjectStore(r".\runs\wp06\audit-objects"),
    retention_policy=RetentionPolicy(180),
)

store.acquire_leadership()        # 接管/续租单领导者；非当前 leader 会抛 NotLeaderError
store.recover_pending()           # 处理 OPEN intent / PENDING manifest
store.recover_stale_pres()        # 闭合租约已过期的未闭合 PRE（INTERRUPTED）
report = store.read_verify()
print(report.as_dict())
assert report.ok
```

恢复规则：
1. 任何 `RecoveryRequiredError`、`NotLeaderError`：先确认当前 leader，再按上述顺序执行；不要绕过单飞行 intent 直接提交新事件。
2. `read_verify().ok == False`：
   - 缺对象/哈希不一致：停止写入，保留现场，按备份恢复；不得手工覆盖对象或重建 manifest 以掩盖差异。
   - 仅 `dangling_pre`：确认对应请求租约已过期后执行 `recover_stale_pres()`；新请求仍可继续前应先清理阻塞项。
3. `CONTROL_ABORT` 表示原保留 `seq` 的记录已中止，不会伪造业务终态；`CONFLICT` 表示闭合仲裁失败，原有效闭合保持不变。
4. SQLite 与对象目录必须成对备份/恢复：备份时停止服务或使用 SQLite 在线备份 API，确保数据库（含 WAL/SHM 状态）与对象目录来自同一时间点；恢复后先运行 `read_verify()`。

### 7.3 已验证与未验证边界

已由自动化测试验证（使用合成数据）：正常 pre/终态、重复幂等、闭合冲突、领导租约过期与 fencing、T1 拒绝旧 fencing epoch intent（同 `leader_id` 显式指定场景）、对象写失败 CONTROL_ABORT、T1 后 manifest 崩溃恢复、新 leader 恢复、租约过期 PRE 恢复、并发提交、对象缺失检测、SQLite `event_json`/`payload_hash` 单独篡改检测、SQLite `status`/`commit_seq` 单列篡改与伪造 Manifest `records` 篡改检测、其余 `_record` 元数据列（`created_at`/`retention_until`/`terminal_status`/`closure_type`/`original_pre_seq`）篡改检测（`get_event`/`list_events` 均拒绝输出）、`product.read` 各类响应和审计失败 fail-closed。

未验证 / 不在第一版范围：
- 云对象存储 WORM/Object Lock/ComplianceMode 行为与供应商约束；
- 多主机、多进程分布式 ACC 领导选举和网络分区；
- 真实进程/主机断电和文件系统损坏；
- 生产数据库、真实业务数据、真实凭据与部署环境；
- 到期自动删除、法律保留与删除例外流程；
- `/evidence` API、原始证据读取与证据内容审计。