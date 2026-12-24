# D-15 / product.read 审计兼容性映射

- **工单：** `WO-WP-06-01-SUPPLEMENTARY-DESIGN-01`
- **工作范围：** `WP-A`（D-15 / `product.read` 审计兼容性映射）
- **日期：** 2026-12-24
- **固定技术方案：** `WP-06-01 Independent Audit Storage Technical Plan v1.3`，commit `d5347d331ade79a0b28475ba07edf1b57a43b35a`
- **固定 Owner 审批准备包：** commit `8d93be2a0ed907399b3a66e894ca31436ea25f5c`
- **固定应用基线：** commit `96ec641547880910ec3989c3f797d666291e0067`
- **本文状态：** `SUPPLEMENTARY_DESIGN / OWNER_REVIEW_READY`
- **WP-06-01 技术方案：** `NOT_APPROVED`
- **WP-06-01 实施授权：** `NOT_GRANTED`

> 本文只做只读代码核对与设计映射，不修改应用源码、数据库、API 契约或原始 v1.3 提交，不执行测试、部署、资源开通或真实数据访问。本文中的“建议映射”均为待 Owner / 独立 Reviewer 审阅的补充设计，不构成已批准设计或已实现事实。

## 1. 结论摘要

1. **现状已由应用基线代码证实：** `product.read` 当前采用“单次请求、单个终结事件”的本地 JSONL 审计模型，字段固定为 `operation`、`correlation_id`、`outcome`、`reason`、`status_code`、`timestamp`、可选 `caller_client_id`、可选 `client_ip`、`request_parameter_names`（仅允许名称，不允许值）。成功读取要求先成功写审计再返回产品数据；非成功响应路径保留原契约响应，写入失败只记录脱敏运维日志。
2. **不能直接满足 v1.3：** 现有模型没有 `pre` / 终结事件配对、没有 ACC 全局 `seq` 与提交链、没有幂等键与去重、没有闭合唯一仲裁、没有恢复/冲突/控制中止记录、没有独立 WORM 存储或 `read_verify` 能力。直接把现有 JSONL 文件搬入对象存储，不足以满足 v1.3 §6、§7、§8。
3. **v1.3 也没有定义 D-15 业务事件字段的完整落地规范：** v1.3 定义了 `pre`、终结、恢复、冲突、ACC 事务日志和闭合记录的结构性要求，但未给出 `product.read` 事件的具体字段名、认证失败/授权失败是否必须有 `pre`、`correlation_id` 是否作为事件关联字段、以及 `product.read` 是否属于需要 `pre` 的“敏感操作”等决策。上述事项必须补设计并由 Owner 决定，不能由执行方自行扩大 API 能力或改写 D-15 语义。
4. **参数白名单保持不变：** 当前允许名称集合仅为 `{"document_id"}`；`evidence_id` 不在白名单内，本次不新增、不扩大 API 参数，也不将 `document_id` 的值写入审计。
5. **当前实现与目标架构之间需要适配层：** 建议保留现有 D-15 字段作为事件载荷的稳定子集，由新的应用侧审计适配器调用 ACC 的 `append_pre` / `append_terminal` 等接口；但适配器、错误语义、API 契约影响、失败降级方式和 `product.read` 是否按敏感操作处理，均属待 Owner 决策事项。

## 2. 证据基础与核验边界

### 2.1 已读取的固定基线材料

| 材料 | 固定位置 | 本文用途 |
|---|---|---|
| v1.3 技术方案 | commit `d5347d331ade79a0b28475ba07edf1b57a43b35a`，`reviewer_packets/20261223_WP-06-01_INDEPENDENT_AUDIT_STORAGE_TECHNICAL_PLAN/WP-06-01_INDEPENDENT_AUDIT_STORAGE_TECHNICAL_PLAN_20261223.md` | 目标架构、事件流、闭合、失败语义 |
| 应用审计模型 | 应用基线 `96ec641…`，`src/icpdf/api/audit.py` | 当前 D-15 字段、白名单、JSONL 写入 |
| 应用请求处理 | 应用基线 `96ec641…`，`src/icpdf/api/handlers.py` | 成功、拒绝、认证、授权、内部异常与审计写入失败路径 |
| 应用本地入口 | 应用基线 `96ec641…`，`src/icpdf/api/server.py` | 审计 Sink 的注入方式 |
| 身份解析 | 应用基线 `96ec641…`，`src/icpdf/api/auth.py`、`jwt_verifier.py` | `caller_client_id` 来源与无效令牌原因 |
| 现有审计测试 | 应用基线 `96ec641…`，`tests/integration/test_product_read_audit.py` | 现有行为的测试夹具与断言证据（未在本工单重跑） |

### 2.2 核验边界

- 应用基线只读 worktree 位于 `C:\Users\Administrator\AppData\Local\Temp\wp05-inspect-96ec641`，HEAD 为 `96ec641547880910ec3989c3f797d666291e0067`；未修改该目录。
- 本工单未连接数据库、未调用真实服务、未执行集成测试、压力测试或生产验证；测试文件仅作为“代码所声明行为的辅助证据”，不表述为本工单运行通过。
- 本文的“现状”仅指固定应用基线 `96ec641…` 的代码可见行为，不代表生产环境实际配置、部署形态或运行态数据。
- 应用基线之外的业务数据、真实审计记录、凭据和证据内容未被访问。

## 3. 现状：固定应用基线已证实的行为

### 3.1 当前 D-15 事件模型

`src/icpdf/api/audit.py` 定义：

| 当前字段 | 类型 | 是否必填/输出 | 现有语义 | 代码位置 |
|---|---|---|---|---|
| `operation` | `str` | 必填 | 固定为 `product.read`（`OPERATION_PRODUCT_READ`） | `audit.py:26`、`audit.py:68-80` |
| `correlation_id` | `str` | 必填 | 每次请求在路由入口生成的 UUID4；响应错误体和审计均可携带；不是幂等键 | `handlers.py:562`、`audit.py:34` |
| `outcome` | `str` | 必填 | `success` / `rejected` / `server_error` | `handlers.py:584-771` |
| `reason` | `str` | 必填 | 有界原因字符串；无效令牌原因由 `_audit_reason` 截断至最多 200 字符 | `handlers.py:375-380` |
| `status_code` | `int` | 必填 | 对外 HTTP 状态码 | `audit.py:38` |
| `timestamp` | `str` | 必填 | `datetime.now(timezone.utc).isoformat()`，以 `Z` 结尾 | `audit.py:84` |
| `caller_client_id` | `str \| None` | 可选；为 `None` 时从 JSON 输出中删除 | 仅来自 `TokenVerifier.verify` 返回的 `VerifiedCaller.client_id` | `auth.py:94-105`、`audit.py:56-57` |
| `client_ip` | `str \| None` | 可选；为 `None` 时删除 | 取 `request.client.host`，不读取转发头 | `handlers.py:404`、`audit.py:58-59` |
| `request_parameter_names` | `tuple[str, ...]` | 默认空元组 | 仅名称；排序去重；当前只允许 `document_id` | `audit.py:27-29`、`audit.py:44-51` |

D-15 最小字段边界（代码事实）：

- `ALLOWED_REQUEST_PARAMETER_NAMES = frozenset({"document_id"})`（`audit.py:29`）。
- `AuditEvent.__post_init__` 对不在白名单中的名称抛出 `ValueError`，并排序去重（`audit.py:44-51`）。
- `AuditEvent` 与 `make_event` 不接受参数值；`document_id` 值、Bearer token、secret、请求头、查询串、完整 URL、响应体均不进入审计（`audit.py:1-13`、`handlers.py:37-48`）。
- `JsonLineAuditSink.record` 使用 `json.dumps(..., ensure_ascii=False, separators=(",", ":"), sort_keys=True)`，追加写入 UTF-8 JSONL 一行；进程内 `threading.Lock` 串行化，写入后 `flush` 并 `os.fsync`（`audit.py:109-120`）。
- 父目录不存在时，`JsonLineAuditSink` 构造即抛出 `ValueError`，属于启动配置错误（`audit.py:99-103`）。
- `create_app` 的 `audit_sink` 默认值为 `None`；本地入口 `server.py` 显式注入 `JsonLineAuditSink(config.audit_log_path)`（`app.py:31`、`app.py:40`、`server.py:28-36`）。因此“默认不审计”仅是测试构造默认值，不能表述为本地入口不审计；但也不能据此声称生产部署已具备审计。
- `server.py` 仅绑定 `127.0.0.1`，是隔离本地验证入口，不是生产部署机制（`server.py:1-11`、`server.py:45-51`）。

### 3.2 当前请求路径与审计发射点

`handlers.py:560-772` 的 `/product/read/{document_id}` 路由按以下顺序处理：

1. 生成 UUID4 `correlation_id`（`handlers.py:562`）。
2. 获取 token verifier 并分类请求形态（`handlers.py:579-580`）。
3. 请求形态、认证、授权、资源读取、输出边界校验、审计写入、返回响应。

审计辅助函数职责（均为代码事实）：

- `_write_audit`：无 sink 时返回成功但**不产生事件**；有 sink 时调用 `sink.record(make_event(...))`；任何异常被捕获并返回 `False`，不向上抛出（`handlers.py:383-419`）。
- `_emit_audit`：用于非成功路径；写入失败时仅调用 `_log_audit_failure`，调用方仍返回原响应（`handlers.py:441-470`）。
- `_emit_required_audit`：用于成功路径；写入失败时记录脱敏错误并返回 `False`，调用方必须返回空体 500，不返回产品数据（`handlers.py:473-504`、`handlers.py:670-681`）。
- `_log_audit_failure`：固定字段运维错误日志，含 `correlation_id`、尝试的 outcome/reason/status，不含 token、文档 ID、响应数据或底层异常文本（`handlers.py:422-438`）。

### 3.3 当前各结果路径的精确审计行为

| 请求场景 | 当前 HTTP 结果 | 当前审计事件（sink 已配置且写入成功） | 无 sink 或写入失败时的当前行为 | 代码位置 |
|---|---|---|---|---|
| 成功读取 | 200 + 产品 JSON | 1 条：`outcome=success`、`reason=read_succeeded`、`status_code=200`、`caller_client_id` 已设置、`client_ip`、`request_parameter_names=("document_id",)` | 无 sink：不写审计仍可 200；有 sink 但写入失败：空体 500，记录脱敏运维日志 | `handlers.py:670-681`；测试 `test_product_read_audit.py:63-84`、`177-213` |
| 请求形态错误（如空 Bearer） | 400 `INVALID_REQUEST` | 1 条：`outcome=rejected`、`reason=invalid_request`、`status_code=400`；无 `caller_client_id` | 保留 400 契约响应；写入失败仅记录脱敏运维日志 | `handlers.py:582-597`；测试 `138-155` |
| 无可用 Bearer 凭据 | 401 `MISSING_CREDENTIALS` | 1 条：`outcome=rejected`、`reason=missing_credentials`、`status_code=401`；无 `caller_client_id` | 保留 401 契约响应；写入失败仅记录脱敏运维日志 | `handlers.py:599-615`；测试 `138-155`、`256-272` |
| 无效令牌（`TokenInvalidError`） | 401 `INVALID_TOKEN` | 1 条：`outcome=rejected`、`reason` 为 `_audit_reason` 返回值（如 `invalid_token`、`token_expired`、`signature_verification_failed` 等有界字符串）、`status_code=401`；无 `caller_client_id` | 保留 401 契约响应；写入失败仅记录脱敏运维日志 | `handlers.py:621-637`、`375-380`；测试 `118-135` |
| 权限范围不足（L2） | 403 `FORBIDDEN` + `insufficient_scope` challenge | 1 条：`outcome=rejected`、`reason=insufficient_scope`、`status_code=403`、`caller_client_id` 已设置 | 保留 403 契约响应；写入失败仅记录脱敏运维日志 | `handlers.py:683-705`；测试 `158-174` |
| 资源不存在（L3） | 403 `FORBIDDEN`（无 challenge，D-28 existence-hiding） | 1 条：`outcome=rejected`、`reason=resource_not_found`、`status_code=403`、`caller_client_id` 已设置 | 保留 403 契约响应；写入失败仅记录脱敏运维日志 | `handlers.py:707-730`；测试 `158-174` |
| verifier 未配置 | 空体 500（非契约错误体） | 1 条：`outcome=server_error`、`reason=verifier_not_configured`、`status_code=500`；无 `caller_client_id` | 保留空体 500；写入失败仅记录脱敏运维日志 | `handlers.py:732-742` |
| 输出边界校验失败 | 空体 500 | 1 条：`outcome=server_error`、`reason=output_boundary_failure`、`status_code=500`；已认证时设置 `caller_client_id` | 保留空体 500；写入失败仅记录脱敏运维日志 | `handlers.py:744-754` |
| 其他内部异常（仓库异常、依赖装配失败、分类器异常、verifier 实现异常等） | 空体 500 | 1 条：`outcome=server_error`、`reason=internal_error`、`status_code=500`；已认证时设置 `caller_client_id` | 保留空体 500；写入失败仅记录脱敏运维日志 | `handlers.py:756-772`；测试 `275-299` |

补充事实：

- 认证失败、权限范围不足、请求形态错误、资源不存在路径均在调用仓库之前完成（L1/L2 先于 L3；`handlers.py:572-577`、`639-647`）；资源不存在路径会调用仓库查找，但返回 403 且不泄露存在性（`707-730`）。
- 认证失败事件不携带 `caller_client_id`，因为 `VerifiedCaller` 尚未产生（`handlers.py:584-637`、`auth.py:94-105`）。
- `TokenInvalidError` 的具体原因来自 `jwt_verifier.py:273-423` 的有界字符串；代码注释说明 `TokenInvalidError` 本身不序列化，只有 D-15 审计可在授权范围内记录原因（`auth.py:107-118`）。
- 当前“无 sink”时，`_write_audit` 直接返回 `True`；`create_app` 默认无 sink。这意味着测试构造或未注入 sink 的调用方可能没有审计事件；不能把“成功路径 fail-closed”表述为“所有构造路径都强制审计”，真实本地入口才注入 JSONL sink。

## 4. 目标设计：v1.3 定义的事件流与闭合模型

以下均为 **v1.3 目标设计**，不是当前实现：

| 目标机制 | v1.3 要求摘要 | 对 product.read 集成的含义 |
|---|---|---|
| 写入接口 | `append_pre`、`append_terminal` / `arbitrate_closure`、`create_recovery_closure`、`append_recovery_evidence`、`append_conflict`、`read_verify`（§7.1） | 应用不能只写本地 JSONL；需要经 Writer API/ACC 提交，并区分预记录与终结记录 |
| 全局序号与提交链 | ACC 单一 active leader + fencing token；持久化事务日志；全局 `seq` 单飞行分配；`commit_seq` 单调；`prev_commit_hash` 连接清单（§6.2） | 每次提交必须由 ACC 串行化；不能由应用本地生成 `seq` |
| 单事件流程 | T0 唯一 `OPEN` `INTENT` 预留 `seq`；对象持久化；T1 线性化提交；T1-M 顺序物化屏障；成功仅在清单物化回读后返回（§6.2.3、§6.2.7） | 不能先返回 response 再异步写审计；成功返回必须以终结事件和清单确认完成为前提 |
| 幂等与冲突 | 同一幂等键同载荷返回既有结果；不同载荷或闭合竞争拒绝并追加 `CONFLICT`；失败提案预留 `seq=N` 转 `CONTROL_ABORT`（§6.2.4、§7.2） | 需要为每次 product.read 定义稳定的幂等键；当前每次请求新生成 UUID4 不满足重试幂等要求 |
| 唯一闭合 | 每个 `original_pre_seq` 仅一条有效闭合；正常终结与恢复竞争同一原子仲裁；`OUTCOME_UNKNOWN` 不可覆盖（§7.2） | 需要为 `pre` 建立 `original_pre_seq` 关联；恢复与服务崩溃后的闭合策略需定义 |
| fail-closed | `pre` 写入失败/不确定时不得执行敏感操作；终结失败/不确定时停止后续敏感操作；ACC/存储不可用不得降级为本地无锁日志（§7.3） | 现行“非成功路径写审计失败仍返回原错误”的行为需要重新评估；成功路径的 fail-closed 与 v1.3 方向一致但范围和错误体不同 |
| 不可变与独立归档 | 合规模式对象锁/WORM、版本控制、禁止覆盖/删除/缩短保留；管理面日志独立导出（§4、§5） | 本地 `audit.jsonl` 不能替代独立审计存储；应用 VM root 可改写/删除本地文件的风险仍存在（RK-05） |

## 5. 字段映射（建议设计，待审阅）

> 下表中的“建议目标字段/载体”不是 v1.3 已批准的精确 schema；v1.3 只给出 `pre`、终结、闭合和 ACC 事务记录的字段族。实施前必须在补充设计/接口契约中固定字段名、类型、可选性和序列化规范，并提交独立复核。

### 5.1 现有 D-15 字段到目标审计记录

| 现有字段 | 现状（代码证实） | 建议目标载体 | 映射状态 | 说明与待决问题 |
|---|---|---|---|---|
| `operation` | 固定 `product.read`（`audit.py:26`、`make_event`） | 业务事件 `operation`；事件类型由 ACC 记录 | `DESIGN_PROPOSED` | 保留 `product.read` 值；不得扩展为 `evidence.read` 或其他 API |
| `correlation_id` | 每请求 UUID4，响应/审计共用（`handlers.py:562`） | 事件载荷中的 `correlation_id` 关联键；建议同一请求的 `pre` 与终结事件使用同一值 | `DESIGN_PROPOSED` | 不是幂等键；是否作为 v1.3 标准字段需接口契约确认。UUID 生成于认证之前，可用作请求关联，但不能证明外部重试同一性 |
| `outcome` | `success` / `rejected` / `server_error` | `terminal_status`（`SUCCESS` / `REJECTED` / `FAILED` / `INTERRUPTED` / `OUTCOME_UNKNOWN` 等，§7.2） | `PARTIAL_MAPPING` | 建议：`success`→`SUCCESS`；`rejected`→`REJECTED`；`server_error`→`FAILED`。但认证/请求形态拒绝是否应产生与 `pre` 配对的终结事件，需单独决定（见 §7.2） |
| `reason` | 有界字符串（如 `read_succeeded`、`invalid_token`、`resource_not_found`） | 终结记录 `reason` / 业务原因字段 | `DESIGN_PROPOSED` | v1.3 闭合记录有 `reason`；需定义允许值集合、最大长度、是否包含 HTTP 层原因 |
| `status_code` | HTTP 状态码 | 业务事件扩展字段或 payload 元数据 | `DESIGN_PROPOSED` | v1.3 未定义 HTTP 状态码字段；建议保留以兼容 D-15，但需明确其不是 ACC 结果字段 |
| `timestamp` | UTC ISO-8601 `Z` 字符串（`audit.py:84`） | 事件 `created_at`；`pre`/终结各记录时间 | `PARTIAL_MAPPING` | v1.3 闭合记录有 `created_at`；需区分事件产生时间、T0/T1 时间和提交时间，避免以本地时间替代 ACC 权威时间 |
| `caller_client_id` | 认证后 `VerifiedCaller.client_id`（`auth.py:94-105`） | 调用方主体标识字段（建议保留字段名或映射到 `principal_id`） | `DESIGN_PROPOSED` | 仅认证后可用；认证失败记录没有该值。不得从请求头或响应回显取得身份；身份字段不得泄露到响应 |
| `client_ip` | `request.client.host`（`handlers.py:404`） | 客户端/源地址字段 | `PARTIAL_MAPPING` | 当前不信任 `X-Forwarded-For` 等转发头；若未来经代理部署，必须定义可信代理和源地址获取规则（待 Owner/架构决定） |
| `request_parameter_names` | 仅名称，允许集合 `{"document_id"}`（`audit.py:27-29`、`handlers.py:150`） | 请求参数元数据；建议保留“仅名称”列表，或按合规要求扩展为有界摘要 | `DESIGN_PROPOSED` | **不得加入 `evidence_id`**；不得记录参数值、查询串、完整 URL、请求头、Token。若需“请求参数摘要”，应另行定义不可逆摘要边界，不能把完整参数或证据内容带入 |

### 5.2 目标侧新增字段（当前代码不存在）

| 目标字段族 | v1.3 依据 | 当前实现 | 状态 |
|---|---|---|---|
| `event_id`（事件唯一标识） | §6.2.3 请求携带 `event_id`/幂等键；§6.2.5 记录事件引用 | 无；当前只有每次请求的 `correlation_id` | `NOT_IMPLEMENTED` |
| `idempotency_key` | §6.2.3、§6.2.6、§7.2 | 无；UUID4 每次请求重新生成 | `NOT_IMPLEMENTED` / `OWNER_DECISION_REQUIRED`（来源与 API 影响） |
| 全局 `seq` | §6.2.3 T0 分配；§6.2.4 占号；§6.2.5 同一序号空间 | 无 | `NOT_IMPLEMENTED` |
| `intent_id`、`open_intent` 状态 | §6.2.3、§6.2.4、§6.2.6 | 无 | `NOT_IMPLEMENTED` |
| `commit_seq`、`prev_commit_hash`、`manifest_sha256`、`pending_manifest` | §6.2.3、§6.2.7、§6.3 | 无 | `NOT_IMPLEMENTED` |
| `original_pre_seq` | §7.2 唯一闭合键 | 无 | `NOT_IMPLEMENTED` |
| `terminal_status`、`closure_type`、`effective_closure_id`、`effective_event_seq` | §7.2 闭合记录字段 | 无；当前仅有 `outcome`/`reason` | `NOT_IMPLEMENTED` |
| `terminal_event_id` / `recovery_event_id`、`closure_actor`、`closure_source` | §7.2、§7.1 | 无 | `NOT_IMPLEMENTED` |
| `content_hash`、对象键/对象版本 ID、保留状态 | §4、§6.2.3、§6.2.7、§6.3 | 无；当前 JSONL 无内容哈希或对象版本 | `NOT_IMPLEMENTED` |
| `commit_seq` / `seq` 查询与 `read_verify` 输出 | §6.3、§6.4、§7.1 | 无 | `NOT_IMPLEMENTED` |
| `CONTROL_ABORT` / `CONFLICT` / `orphan_terminal` | §6.2.4、§7.2 | 无 | `NOT_IMPLEMENTED` |

## 6. 生命周期与失败语义映射

### 6.1 现状（代码证实）逐阶段

| 阶段 | 当前 product.read 行为 | 审计行为 | 与 v1.3 的差距 |
|---|---|---|---|
| 请求进入 | 生成 `correlation_id`；未认证 | 尚未写 `pre` | 无预记录；不能在崩溃后证明请求是否进入敏感操作 |
| 认证/请求形态拒绝 | 400/401；仓库未调用（L1/L2 前置） | 单条 `rejected` 事件；写入失败保留原响应 | 无 `pre`；非成功路径不是 fail-closed 审计 |
| 授权/资源拒绝 | 403；授权失败不调用仓库，资源不存在会调用仓库查找 | 单条 `rejected` 事件；写入失败保留原响应 | 同上；需定义未配对拒绝事件模型 |
| 成功读取 | 调用仓库并完成输出边界校验，然后先写审计、再返回 200 | 1 条 `success` 事件；写失败→空体 500 | 仅有终结事件；无 `pre`、无 ACC/对象持久化、无提交清单确认 |
| 内部异常 | 空体 500；认证后可能仍有 `caller_client_id` | 尝试单条 `server_error` 事件；写失败仍返回 500 | 无恢复闭合、无 `OUTCOME_UNKNOWN`/`INTERRUPTED` 机制；进程崩溃可无记录 |
| 进程中断 | 当前本地文件仅在执行 `record` 时写入；未执行到 `record` 则无事件 | 无恢复过程 | 无 T0/T1/T1-M、无 `CONTROL_ABORT`、无 leader 恢复 |
| 重复请求/重试 | 每次新请求生成新 `correlation_id`；每次产生新事件 | 无幂等键或去重 | 不能区分“合法重复读取”和“重试同一逻辑请求”；需 Owner 定义幂等键语义 |

### 6.2 审计写入失败、部分写入与恢复

**现状（代码证实）：**

- `JsonLineAuditSink` 追加写一行后 `flush` + `fsync`（`audit.py:109-120`）；进程内线程锁避免同进程线程并发交错（`audit.py:103`、`116`）。
- 没有跨进程/跨主机文件锁、没有单独的事务日志、没有提交序号、没有内容哈希链、没有写入确认协议。若进程在写文件中途崩溃，可能出现不完整/未确认的尾部记录；本次未执行崩溃注入，不能声称已验证其行为。
- 成功路径：写入失败→空体 500，绝不返回产品数据（`handlers.py:670-681`；测试 `177-213`）。
- 非成功路径：写入失败→保留原 400/401/403/500 响应，仅记录脱敏运维错误日志（`handlers.py:441-470`；测试 `256-272`）。也就是说当前对**所有非成功响应**并非 fail-closed 审计。
- 无 sink 时 `_write_audit` 直接成功且不产生记录（`handlers.py:401-403`）；真实本地入口会注入 sink（`server.py:28-36`），但 `create_app` 默认无 sink（`app.py:31`、`app.py:40`）。

**v1.3 目标（设计，不是现状）：**

- `pre` 失败/不确定：不得执行敏感操作，返回 fail-closed（§7.3）。
- 终结事件失败/不确定：停止后续敏感操作并告警；通过幂等键重试获取既有提交或恢复闭合；无法确认时使用 `OUTCOME_UNKNOWN` 或 `INTERRUPTED`（§7.2、§7.3）。
- ACC/对象存储不可用：强制 fail-closed，不得降级为本地无锁日志（§7.3）。
- 提交中断：新 leader 恢复唯一 `OPEN` `INTENT`，完成或写 `COMMIT_ABORTED` 占号，完成 `pending_manifest` 物化与 `conflict_outbox` 后再开放新飞行（§6.2.4、§6.2.6、§6.2.7）。

**缺口：** 当前代码没有任何 ACC 客户端、重试去重、恢复闭合、提交链或独立对象存储逻辑；当前本地日志无法满足 v1.3 的恢复与不可变要求。

## 7. 关键设计问题与建议选项（全部待 Owner 决策）

### 7.1 product.read 是否属于需要 `pre` 的敏感操作

- **问题：** v1.3 §7.3 以“敏感操作”为 fail-closed 对象；当前 `product.read` 是只读产品数据查询，但会返回产品标识、品牌/MPN 等信息，且 D-15 已将其作为审计对象。“只读”是否等于“非敏感/可不需要 `pre`”，不能由执行方自行判断。
- **选项 A（更接近 v1.3 敏感操作模型）：** 认证通过后、调用仓库前写 `append_pre`；成功/失败/内部异常后写终结事件；`pre` 失败直接 fail-closed，不查询仓库；成功仅在终结事件及清单确认后返回。影响：`product.read` 可用性将与 ACC 绑定，需要定义新的错误响应形态（当前契约没有 503/依赖失败契约，且 500 是空体内部错误）。
- **选项 B（只读兼容模型）：** 将 `product.read` 定义为“只读但需审计”，保留单终结事件模型并由独立存储接收；不为只读请求引入 `pre`。影响：无法对进程中断中的读取给出 `INTERRUPTED`/`OUTCOME_UNKNOWN` 闭合；与 v1.3 对“敏感操作”的假设可能不一致，需 Owner 明确接受该边界。
- **建议：** 在 Owner 未明确“敏感操作”分类前，不把 `pre` 直接加入现有路由；先以选项 A/B 的决策记录固定范围，再编写适配器设计。若选择 A，需同时决定 HTTP 错误形状及 API 契约变更审批。

### 7.2 认证失败/授权失败/请求形态拒绝的事件模型

- **问题：** 当前 400/401/403 均产生单条 `rejected` 事件；但 v1.3 的终结事件语义以 `original_pre_seq` 和唯一闭合为中心。认证前没有已认证主体，且应为防止未认证请求滥用，不应先调用 ACC 写 `pre`（否则可能形成未认证 DoS 载体）。
- **建议设计（待批准）：**
  1. 认证/请求形态失败：写“未配对拒绝事件”（终态事件，不带 `original_pre_seq`，不参与 `pre` 配对），仍记录 `reason`/`status_code`/`client_ip`（以及可用时的 `request_parameter_names`），但不得记录 token、参数值或文档 ID。
  2. 认证通过后的授权失败/资源不存在：可沿用未配对拒绝事件，或在 `pre` 已写入时按终结事件闭合；两种方案的选择属于事件 schema 与 fail-closed 范围决策。
  3. 成功读取/已进入仓库调用的内部失败：若选择 `pre` 模型，必须按 `original_pre_seq` 写终结事件；恢复场景使用 `INTERRUPTED`/`OUTCOME_UNKNOWN` 并在 G4 披露。
- **状态：** `OWNER_DECISION_REQUIRED`；在决策前不宣称现有 D-15 拒绝事件已满足 v1.3 闭合模型。

### 7.3 幂等键与 correlation_id

- 当前 `correlation_id` 是路由入口生成的新 UUID4，每次重试都会变化；不能用作幂等键。
- **可选方案：**
  - **方案 1（推荐给 API 影响最小但需契约决策）：** 客户端/调用方在受控请求头中提供 `Idempotency-Key`（或等价请求 ID），服务端校验格式、大小和重复载荷；同一调用方/同一 key 重试返回既有结果。该方案改变公开 API 契约，需 Owner 与接口契约审批，不在本工单实施。
  - **方案 2：** 服务端按已认证 `caller_client_id` + `operation` + `document_id` 的不可逆摘要 + 时间窗生成幂等键；优点是无需客户端改动，缺点是可能把不同合法读取误判为重复，且需定义时间窗和载荷变化规则，必须避免把 `document_id` 明文写入审计。
  - **方案 3：** 若 Owner 认定 product.read 是只读且不需要重试幂等，仅为每次请求生成唯一事件，不提供跨请求去重；在文档中明确该边界。此方案不能满足 `OUTCOME_UNKNOWN` 重试取回既有结果的目标，只适用于只读兼容模型。
- **状态：** `OWNER_DECISION_REQUIRED`；在决策前不得把 `correlation_id` 表述为幂等键，也不得在审计中记录 `document_id` 明文。

### 7.4 非成功路径的 fail-closed 语义

- **问题：** 当前 400/401/403 的审计写失败不阻断响应，仅记录运维日志；v1.3 §7.3 要求敏感操作 fail-closed，但对“未执行敏感操作的拒绝响应”是否也需要阻断，并未逐项定义。
- **建议：** 若拒绝事件属于安全审计范围，Owner 需决定是否在审计写失败时改为不返回原 401/403（但这会改变现有冻结契约响应和可用性）；若保持当前行为，应明确记录为“非成功路径审计可用性风险”，纳入 AP-05/后续风险决策，不能默认为已满足 fail-closed。
- **状态：** `OWNER_DECISION_REQUIRED`；本工单不改变现有契约行为。

### 7.5 客户端 IP、身份与代理信任

- 当前 `client_ip = request.client.host`（`handlers.py:404`），不读取 `X-Forwarded-For`/`Forwarded`；在直接连接下可用，但若未来经过反向代理或负载均衡，记录的是代理地址而非真实客户端地址。
- 建议在实施设计中明确部署拓扑、可信代理边界和客户端 IP 取值规则；不得直接把不可信请求头当作身份或 IP 写入审计。该项不改变当前代码，列为待决项。

## 8. 参数白名单与敏感信息边界

### 8.1 当前白名单（代码事实）

- 允许集合仅 `{"document_id"}`（`audit.py:29`）。
- `request_parameter_names` 是名称列表，输出前排序去重（`audit.py:44-51`、`55`）。
- `make_event` 不接受参数值；`AuditEvent` 不包含请求头、查询串或响应体字段（`audit.py:1-13`、`32-42`、`68-88`）。
- 测试验证：传入未授权名称 `authorization` 会抛出 `ValueError`（`test_product_read_audit.py:107-115`）；请求查询串、额外请求头、`document_id` 值均不进入事件序列化结果（`86-104`）。

### 8.2 未来审计字段的边界（建议）

1. **`evidence_id` 明确排除：** 当前白名单没有 `evidence_id`；本工单不加入该名称，不新增 `evidence.read` 端点或参数。未来如业务确需该字段，必须另行变更 API 契约、评审参数白名单和最小化原则，不能以本映射为由直接扩展。
2. **禁止记录项保持不变：** Bearer token、refresh token、client secret、私钥、完整请求头、查询串、完整 URL、请求参数值（含 `document_id`）、完整证据内容、响应正文、用户业务数据。
3. **未来可选字段需独立审查：** `request_parameter_digest`（若确需摘要）、`caller_client_id` 以外的调用方属性、代理源地址等，均须逐项通过最小化、目的限定、保存期限和访问控制评审；不得把“内部审计需要”当作无限制收集理由。
4. **拒绝路径不得扩大泄露面：** 400/401 事件不得记录 token 或认证失败详情中的敏感值；`TokenInvalidError` 原因字符串虽有界，仍应维持白名单/固定枚举，避免 verifier 实现返回任意字符串时把秘密带出。
5. **不新增 API：** 现有路由为 `GET /product/read/{document_id}`；本次不新增 `evidence.read`、批量、列表或写接口（`handlers.py:1-6`）。

## 9. 兼容性结论与实施前必须补充的设计

### 9.1 兼容性结论

| 判断项 | 结论 | 依据 |
|---|---|---|
| 现有 D-15 事件能否直接作为 v1.3 `pre` 事件？ | **不能** | 现无 `original_pre_seq`/`event_id`/幂等键/ACC 字段；现有 `correlation_id` 是请求级 UUID，不足以表达提交意图 |
| 现有 D-15 事件能否直接作为 v1.3 终结事件？ | **不能直接满足完整模型，但字段子集可映射** | `outcome`/`reason`/`status_code`/`timestamp`/`caller_client_id`/`client_ip`/`request_parameter_names` 可保留为兼容字段；需补齐 `terminal_status`、闭合引用、`content_hash`、`seq` 等 |
| 现有 JSONL Sink 能否直接换成独立 WORM 存储？ | **不能** | 现无 ACC、对象版本、条件写、全局序号、幂等、恢复闭合、提交清单；直接替换会使失败语义和完整性要求失配 |
| 现有成功路径是否已具备部分 fail-closed 特性？ | **是，但仅限本地 sink 配置且仅成功路径** | `handlers.py:670-681`：写失败返回空体 500；非成功路径不阻断，且默认 `create_app` 可不配置 sink |
| 是否需要在应用侧增加适配层？ | **需要（建议）** | 将现有 D-15 字段映射到新事件载荷、调用 ACC API、处理重试/失败/回退；适配层本身及 API 契约需单独设计、复核和授权 |
| 是否可直接修改现有 `audit.py` 接入 ACC？ | **暂不建议直接实施** | 当前工单禁止修改应用源码；且 event schema、幂等键、失败错误体、拒绝事件模型尚未由 Owner 决定 |

### 9.2 建议的补充设计交付顺序（不含实施）

1. Owner 先对 §7 的 5 项设计问题作出决定：敏感操作分类、拒绝事件模型、幂等键来源、非成功路径 fail-closed、代理 IP 规则。
2. 编写接口契约附录：`product.read` 业务事件 schema、字段映射、空值规则、序列化格式、幂等键解析、错误码/HTTP 映射、审计写入失败响应。
3. 在 v1.3 后续修订版中补充“D-15 / product.read 适配章节”与验证项（含成功、认证失败、授权失败、资源不存在、内部异常、pre 失败、terminal 不确定、重复重试、敏感信息排除）。
4. 经独立 Reviewer 复核后，再由 Owner 决定是否批准技术方案、资源与实施授权；本工单不启动上述实施。

## 10. 状态分类矩阵（工单要求区分）

| 类别 | 内容 |
|---|---|
| **已由现有代码证实** | 当前字段、白名单、JSONL `flush`+`fsync`、成功路径写失败返回空体 500、非成功路径写失败保留原响应、各 400/401/403/500 路径的 outcome/reason、认证失败无 caller id、403 调用者审计、无 `evidence_id` 白名单、`create_app` 默认无 sink、本地入口注入 sink |
| **v1.3 已定义的目标设计** | ACC 单一 leader/fencing、全局 `seq`、T0/T1/T1-M、单飞行 `OPEN` `INTENT`、幂等去重、唯一闭合仲裁、`CONTROL_ABORT`/`CONFLICT`/`orphan_terminal`、对象锁/WORM、fail-closed 原则、`read_verify` 快照验证 |
| **尚未实现或未经运行验证** | ACC/对象存储/独立日志域、应用侧 ACC 适配、D-15 新 schema、`pre`/终结配对、幂等键、恢复闭合、崩溃/超时/leader 切换、WORM 运行时、权限分离、所有 `RT-01`～`RT-11` 及 `V-06-*` 验证 |
| **需要 Owner 决策** | §7.1 `product.read` 敏感操作分类；§7.2 未配对拒绝事件模型；§7.3 幂等键方案；§7.4 非成功路径 fail-closed；§7.5 代理 IP 信任规则；以及 API 契约变更审批 |

## 11. 参考位置

- `src/icpdf/api/audit.py:1-13, 26-29, 32-60, 68-88, 91-120`
- `src/icpdf/api/handlers.py:1-112, 148-150, 375-419, 422-504, 560-772`
- `src/icpdf/api/auth.py:94-118`
- `src/icpdf/api/jwt_verifier.py:273-423`
- `src/icpdf/api/app.py:31, 40`
- `src/icpdf/api/server.py:1-11, 28-36, 40-51`
- `tests/integration/test_product_read_audit.py:63-104, 107-115, 118-155, 158-174, 177-213, 256-272, 275-299`
- v1.3：`§4`、`§5`、`§6.2`、`§6.3`、`§6.4`、`§7.1`、`§7.2`、`§7.3`、`§8`

```text
WORK_ORDER: WO-WP-06-01-SUPPLEMENTARY-DESIGN-01
DOCUMENT: D15_AUDIT_COMPATIBILITY_MAPPING.md
STATUS: OWNER_REVIEW_READY
WP-06-01: NOT_APPROVED
WP-06-01_D-15_IMPLEMENTATION: NOT_IMPLEMENTED
RUNTIME_VALIDATION: NOT_PERFORMED
APPLICATION_CODE_MODIFIED: NO
DATABASE_MODIFIED: NO
RESOURCE_PROVISIONED: NO
IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
```