# WP-06-01 第一版实施完成报告

工单：`WO-WP-06-01-IMPLEMENTATION-01`
项目：Morrishk / Ds Bit Business API
工作包：WP-06-01 Independent Audit Storage
执行性质：第一版功能实施与非生产集成验证

## 1. 提交状态

- 交付状态：**实施交付已提交 Reviewer 独立复核 / Owner 验收**（不是 `OWNER_ACCEPTED`，不是生产已批准或已生效）。
- 应用基线：`96ec641547880910ec3989c3f797d666291e0067`
- 补充设计基线：`d3cc7aaed8936a425e6b57256f0ddeb44c121aa0`
- 实现分支：`feat/wp-06-01-independent-audit-storage-20261224`
- 原始交付固定提交：`5ab983dfb9d153bb4a95b7c2914eaf0db3a015ce`（Reviewer 复核结论为 `NEEDS_CHANGES`；该提交保持不变、未 amend 或覆盖）。
- FIX1 提交：`24a43cbd71946e6622e2267a61df5857f737a2f5`（保留为历史节点，未改动）。
- 本轮 FIX2 交付：在 FIX1 之上的新提交（直接父提交为 `24a43cb...`，commit id 由交付消息提供），针对 Reviewer FIX1 复核新发现的审计元数据/Manifest 一致性缺口做最小修复并更新文档与 SHA-256 清单。

### 1.1 Reviewer `NEEDS_CHANGES` 修复摘要

1. **事件对象与数据库交叉校验（阻断项，已修复）**：新增 `_event_integrity_errors()`，`read_verify()` 逐条比较 `events.event_json` 字节与不可变对象字节、核对 `object_sha256`、重算业务内容 `payload_hash` 并核对关键列。`get_event()`/`list_events()` 先交叉校验再返回，校验失败抛 `AuditIntegrityError`，不输出未验证事件内容。新增 3 项回归测试覆盖仅篡改 `event_json`、仅篡改 `payload_hash`、同时篡改并重算哈希、恢复闭合/控制中止记录正常校验。
2. **T1 fencing token 与 open intent 绑定（建议补强，已一并处理）**：T1 显式比较 `open_intent.fencing_token` 与当前 leader token，不一致抛 `NotLeaderError` 并回滚 T1；`recover_pending()` 仍以当前 leader token 将旧 intent 关闭为 `CONTROL_ABORT`。新增 1 项同 `leader_id` 显式配置下的跨 epoch 测试。
3. **FIX1 不变项声明**：未修改参数白名单、未新增 `evidence_id`、未实现 `/evidence` API，未触碰原提交 `5ab983d...`。

### 1.2 FIX1 复核 `NEEDS_CHANGES`（审计元数据/Manifest 一致性）修复摘要

1. **Manifest `records` 与事件表逐条绑定**：新增 `_event_manifest_errors()`，校验对应 `commit_seq` 的 Manifest 为 `VERIFIED`、正文摘要与不可变对象字节一致、`manifest.commit_seq` 匹配，并在 `records` 中按 `seq` 唯一匹配后核对 `event_type`、`event_id`、`status`、`object_key`、`object_sha256`（同时核对 `created_at`）。`read_verify()` 另检查 Manifest `commit_seq`/`high_water_mark`/`state`/对象键、跨 Manifest `seq` 不重复及与 `events` 双向覆盖。
2. **`commit_seq` 一致性**：`events.commit_seq` 必须与包含该 `seq` 的已验证 Manifest 序号一致，指向其它已存在 Manifest 或不存在的 `commit_seq` 均失败。
3. **其余 `_record` 元数据逐项核对可信来源**：`created_at`/`retention_until`/`terminal_status`/`closure_type` 与不可变 `event_json` 一致（`created_at` 还与 Manifest 一致），`original_pre_seq` 按事件类型与 JSON 及 `closures` 核对（新增 `_event_closure_errors`），`payload_hash` 重算且与 `closures.content_hash` 核对；无不可变来源的 `idempotency_key` 从 `_record` 中移除（`AppendResult` 不受影响）。
4. **新增回归测试**：单列篡改 `status`、单列篡改 `commit_seq`（指向其它 Manifest 及不存在的序号）、伪造 `pending_manifest` 正文与摘要（不可变对象不变）、5 组其它元数据列篡改参数化用例，全部断言 `read_verify().ok == False` 且 `get_event`/`list_events` 抛 `AuditIntegrityError`。

## 2. 实际修改范围

### 2.1 应用代码与配置

- 新增 `icpdf.api.audit_store` 本地参考实现（SQLite ACC 事务日志、write-once 本地对象目录、单领导者与 fencing、`open_intent` 单飞行、`PRE`/终态/恢复闭合/冲突/控制中止、manifest 哈希链、恢复与 `read_verify`）。
- 新增 SQLite 迁移脚本 `src/icpdf/api/migrations/002_audit_store_schema.sql`。
- 修改 `src/icpdf/api/app.py`、`handlers.py`、`config.py`、`server.py` 与 `.env.example`，将 `product.read` 接入可选 ACC 审计后端；未配置时保留原 JSONL sink。
- `product.read`：认证与 scope 通过后、仓库读取前提交 `PRE`；成功/业务拒绝/内部异常写配对终态；认证前和 scope 拒绝写未配对终态；PRE 或成功终态写失败 fail-closed 返回空体 500；拒绝路径终态写失败保留原响应并记录脱敏错误。
- 保留 D-15 字段要求：`operation`、`correlation_id`、`outcome`、`reason`、`status_code`、`timestamp`、`caller_client_id`、`client_ip`、`request_parameter_names`；参数白名单仍仅为 `{"document_id"}` 名称。
- 默认保留 180 天、可配置（1..36500）；每个事件记录 `retention_days` 与 `retention_until`；不自动删除、不实现法律保留，未将 180 天表述为法定合规期限。
- 未记录 Token、密钥、完整证据、截图、`document_id` 值、响应体或异常消息；未新增 `evidence_id`；未实现 `/evidence` API；未扩大请求参数允许列表。

### 2.2 测试

- 新增 54 项测试（27 项 ACC 单元测试、13 项配置单元测试、14 项 `product.read` 集成测试）。
- 全部使用合成数据、合成 Token 字面量、临时 SQLite/对象目录；未连接真实数据库或外部服务。
- WP-06-01 相关与既有 D-15/配置回归：85 passed（FIX2 重跑；FIX1 为 77 passed，原 `5ab983d` 为 73 passed）。
- 全量测试：1169 passed、21 skipped、2 xfailed、1 failed；唯一失败为基线 Windows 检出换行符导致的 `test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`（详见 `TEST_AND_INTEGRITY_REPORT.md`），本次未修改 `pipeline.py`。

### 2.3 交付文档与校验清单

- `IMPLEMENTATION_NOTES.md`
- `TEST_AND_INTEGRITY_REPORT.md`
- `IMPLEMENTATION_FILE_MANIFEST.md`
- `IMPLEMENTATION_COMPLETION_REPORT.md`
- `SHA256SUMS.txt`

## 3. 验证方法

1. 单元/集成测试命令与结果见 `TEST_AND_INTEGRITY_REPORT.md`；
2. 通过测试覆盖正常、失败、重复幂等、并发提交、闭合冲突、领导租约/fencing、对象写失败控制中止、T1 后 manifest 恢复、租约过期 PRE 恢复、对象缺失完整性检测、`product.read` fail-closed 与敏感信息排除；
3. `read_verify()` 校验序列连续性、闭合唯一性、事件对象 SHA-256、`event_json` 与不可变对象字节一致性、`payload_hash` 重算一致性、Manifest `records` 与 `commit_seq`/`status` 逐条绑定、闭合元数据一致性、manifest 链与 `head_hash`；`get_event()`/`list_events()` 同样先做交叉校验，失败抛 `AuditIntegrityError`，且 `_record` 不含无不可变来源的 `idempotency_key`；
4. `SHA256SUMS.txt` 覆盖本次全部代码、测试、配置示例及除自身外的交付文档。

## 4. 未完成事项与需要 Owner 裁定/后续批准的事项

| 事项 | 当前状态 | 说明 |
| --- | --- | --- |
| AP-04 留存政策 | `OPEN / EVIDENCE_MISSING` | 180 天为可配置默认值，不是确认的法定合规期限；到期自动删除、法律保留、删除例外未实现 |
| AP-05 残余风险 | `OPEN / PENDING_OWNER_DECISION` | 本地参考实现不能抵御主机 root/管理员篡改；云 WORM/Object Lock、多主机 ACC、网络分区、真实断电未验证；不代替 Owner 接受风险 |
| D-15 集成设计 5 项决策 | `PENDING_OWNER_DECISION` | 本次采用的第一版默认语义（认证授权后写 PRE、认证前拒绝写未配对终态、correlation_id 作为幂等键、成功路径 fail-closed/拒绝路径保留响应、client_ip 取 `request.client.host`）已写入 `IMPLEMENTATION_NOTES.md`，不视为 Owner 单独批准 |
| 云 WORM/Object Lock/供应商能力 | `NOT_VERIFIED` | 需要后续独立验证及资源/采购授权 |
| 多主机/多进程 ACC 领导选举与 fencing | `NOT_VERIFIED` | 第一版 SQLite 参考实现仅适用于单机非生产验证 |
| 真实进程/主机断电与文件系统恢复 | `NOT_VERIFIED` | 当前通过故障注入和事务日志恢复测试模拟，不等同真实断电验证 |
| 到期清理/法律保留实现 | `NOT_IMPLEMENTED` | 待 AP-04 政策裁定后单独立项 |
| 生产/预生产部署、真实数据迁移、真实凭据创建、外部资源采购 | `NOT_AUTHORIZED` | 本工单明确排除，未执行任何相关操作 |

## 5. 授权边界声明

- 本次交付为第一版功能实现与非生产集成验证；**不构成**生产部署授权、真实数据/正式审计记录迁移授权、真实密钥/Token/生产凭证创建授权、外部采购或云资源开通授权、`/evidence` API 或原始证据读取授权。
- 未修改 PostgreSQL 数据库结构，未执行生产 DDL、数据库连接、迁移或数据写入；仅新增本地 SQLite 参考存储 schema 与迁移脚本。
- 未改动主工作树既有未提交文件（包括 `tests/integration/test_product_read_request_validation.py`、`aq_product_read_review.patch`、`reviewer/...`）；所有实现变更位于独立 worktree 分支。
- WP-06-01 技术方案状态、资源审批、环境准备、实际生产实施及 G4 修复状态均不因本次交付自动改变；仍待 Owner 后续裁定。
- 本交付不将 WP-06-01、WP-06-02 或其他工作包标记为已批准、已实施或已生效。