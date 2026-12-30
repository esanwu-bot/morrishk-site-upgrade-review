# 07 — 错误语义、缓存与一致性模型

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `07-error-cache-consistency-model.md` |
| 日期 | 2026-12-30 |
| 性质 | 错误/缓存/一致性设计草案（`DESIGN_PROPOSAL`）；**不修改 v4 冻结错误合同，不实现缓存/中间件** |
| 适用边界 | 新 v1 候选端点（`03` API-01～06）；v4 `GET /product/read/{document_id}` 错误合同保持现状独立 |

## 0. 基线与事实

- Ds Bit `a97fda181a38a502976a3ec544e56c78bbaff1d2`；Handoff-01 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；Morrishk rev1 `0146cee49adb88cf6cff203b5e8629358ea079a5`。
- 现行 v4 错误合同（`VERIFIED_FACT`）：`src/icpdf/api/models.py`、`handlers.py` @ `a97fda1`：
  - 400 `INVALID_REQUEST`、401 `MISSING_CREDENTIALS`/`INVALID_TOKEN`、403 `FORBIDDEN`（403(a) scope 不足含 `WWW-Authenticate`；403(b) D-28 资源不存在/不可见无 challenge）；结构 `{"error":{"code","message","correlation_id"}}`。
  - `ErrorDetail.code` 是封闭四值 Literal；500 当前为 EMPTY body 且文档明确**未定义为合同**；不存在 404/409/429/503/504 合同错误（`handlers.py` 注释第 50–61 行）。
- 新 v1 端点尚未实现（`NOT_IMPLEMENTED`）；以下错误码/缓存语义均是设计建议，须未来合同冻结与实现测试，不改动 v4 封闭错误集。

## 1. 新 v1 错误模型（`DESIGN_PROPOSAL`；与 v4 并行不混用）

### 1.1 统一结构

```json
{
  "error": {
    "code": "RESOURCE_NOT_VISIBLE",
    "message": "Requested resource is not available",
    "correlation_id": "uuid4"
  }
}
```

- `error.code` 为稳定业务码（封闭枚举，随 v1 合同冻结；新增需版本流程）；`message` 为固定/通用安全英文文案（不返回数据库错误、堆栈、内部路径、SQL、token、Secret、上游正文）；`correlation_id` 为服务端生成 UUID4，用于审计关联，不作为鉴权依据。
- 401/403 的 `WWW-Authenticate` 与 v4 同型语义：401 缺凭证/无效凭证；403(a) scope 不足带 `insufficient_scope`；403(b) 资源不存在/不可见无 challenge（推荐 D-28，D-14 仍待 Owner 决定）。
- 错误响应不输出内部 `product_id`、文件路径、数据库名、schema 名、运行目录、原始 Parser stderr。
- **HTTP 状态码与业务码分层**：同 HTTP 状态可对应多个业务码；调用方应以 `code` 做稳定分支，以 HTTP 状态做通用处理；禁止只按 message 字符串匹配。

### 1.2 错误码总表

| 场景 | HTTP | `error.code`（建议） | 可重试 | 调用方处理建议 | 备注/证据 |
|---|---|---|---|---|---|
| 参数格式错误（缺参/重复单值/非法枚举/超长/坏 cursor） | 400 | `INVALID_REQUEST` | 否（修正请求后重试） | 修正并记录 correlation_id；不重试相同请求 | 与 v4 400 同码但属 v1 独立错误模型（`DESIGN_PROPOSAL`） |
| 未携带认证凭证 | 401 | `MISSING_CREDENTIALS` | 否（先获取 token） | 获取 token 后重试一次 | 沿用 v4 语义/挑战头（`VERIFIED_FACT`） |
| token 无效/过期/签名/claims/aud/iss 错 | 401 | `INVALID_TOKEN` | 条件性（仅过期可刷新 token 后重试；签名/aud/iss 不重试） | 检查 token 获取与配置；不得绕过验证 | 沿用 v4 401；JWKS 失败按 401/503 安全失败（04） |
| 无 Scope / Scope 不足 | 403 | `FORBIDDEN`（scope 不足） | 否（先申请授权） | 不得循环重试；按业务申请 Scope | 403(a) + `WWW-Authenticate: insufficient_scope`（推荐沿用 v4） |
| 资源不存在（目标 ID 无记录） | 403（推荐 D-28）或 404（D-14 选项） | `FORBIDDEN`（推荐 403(b)）或 `RESOURCE_NOT_FOUND`（若 Owner 选 404） | 否 | 不重试；不根据状态推断存在性；检查引用与授权 | **D-14 待 Owner 决定**；推荐 D-28 统一隐藏存在性 |
| 资源不属于当前产品/跨产品越权（对象存在但不应可见） | 403（推荐 D-28）或 404（D-14 选项） | `FORBIDDEN`（推荐）或 `RESOURCE_NOT_VISIBLE` | 否 | 不重试；记录 correlation_id 并告警；切勿枚举/重放 | 对象级校验失败；不得泄露“该文档存在但属于其他产品”；D-14 |
| 产品/文档存在但 Parser Run 主动失败 | 200（读取 Run 摘要） | 非 HTTP 错误；`run_status=FAILED`、`failed_stage`、安全 `error_code` | 否（重新解析需管理员新建 Run） | 展示失败状态/安全失败阶段；不自动重试解析；保留历史 | 读取失败 Run 的摘要应可 200 展示；不是 500（`DESIGN_PROPOSAL`） |
| Parser Run 尚未就绪（未来结果读取接口请求未完成 Run） | 409 | `PARSER_RUN_NOT_READY` | 是（按状态轮询，≥2 秒，终态停止） | 仅当范围/策略允许时轮询；不得把 QUEUED/RUNNING 当空结果 | 属于未来写/结果读取合同设计；本工单无结果读取端点；仅定义语义 |
| Artifact 未生成（请求未生成产物内容/操作；`DERIVED_PDF NOT_PRODUCED`） | 409 | `ARTIFACT_NOT_PRODUCED` | 否（业务状态，不是临时故障） | 展示“未生成”合法状态；不重试、不创建空文件 | 元数据列表仍 200 返回该项（`artifact_status=NOT_PRODUCED`）；内容未来端点返回此码 |
| Artifact 文件缺失（`verify=true` 或内容读取失败） | 500（或按 07 内容合同统一 `ARTIFACT_INTEGRITY_ERROR`） | `ARTIFACT_FILE_MISSING`（内部细分）/对外可统一 `ARTIFACT_INTEGRITY_ERROR` | 否（需运维处理） | 不重试、不降级其他文件/版本；上报 correlation_id 与告警 | 元数据 `verify=true` 可在 200 item 的 `integrity.state=FILE_MISSING` 展示；内容请求必须失败不返内容；告警不返路径 |
| Artifact SHA-256 不匹配 | 500（同上） | `ARTIFACT_HASH_MISMATCH`（内部细分）/对外统一 `ARTIFACT_INTEGRITY_ERROR` | 否 | 不重试、不缓存、不返回内容；安全告警 | 与“文件不存在”区分在内部审计/`integrity.state`；外部不泄露存储位置 |
| QC 失败（`FAIL`）或 `PASS_WITH_WARNINGS` | 200（读取 Run/Version 摘要） | 非 HTTP 错误；`qc_summary.status=FAIL` / `PASS_WITH_WARNINGS`，warnings 保留 | 否 | 展示质量状态；不自动发布；不重试为 PASS | QC 结果是业务事实，不应映射成 500；`PASS_WITH_WARNINGS` 不得改写为 PASS |
| 数据版本/revision 冲突（乐观锁；未来写操作或 If-Match） | 409 | `VERSION_CONFLICT` / `REVISION_CONFLICT` | 条件性（重新读取最新版本后再提交） | GET 幂等，不幂等写不得盲重试；重新拉取后按业务决定 | 首期只读端点无写冲突；供未来审核/发布/状态变更合同使用；现有 Admin `expected_revision` 已有冲突语义（`VERIFIED_FACT`） |
| 数据源/依赖不可用（桥接/只读投影/DB/内部服务故障） | 503 | `DEPENDENCY_UNAVAILABLE` | 是（有界退避，GET 幂等） | 退避重试（如 500ms/1s/2s + jitter，最多有限次数）；熔断；展示“暂时不可用”，不显示“无数据” | 不得降级为空列表/假数据/直连 Admin DB；响应可带 `Retry-After`（若实现） |
| 上游超时（网关/内部查询超过截止时间） | 504（若为服务端上游）；DS 自身 DB 查询超时建议 503 | `UPSTREAM_TIMEOUT`（或 `DEPENDENCY_UNAVAILABLE`） | 是（GET 有界重试） | 与 503 相同退避；超时阈值/预算需 Owner 定；不无限重试 | 若 Ds Bit 自身超时则返回 503 不暴露内部组件名；网关返回 504；`DESIGN_PROPOSAL` |
| 请求过多/配额（未来启用） | 429 | `RATE_LIMITED` | 是（按 `Retry-After`） | 遵守 `Retry-After`；指数退避；避免同步重试风暴 | 当前未实现；首期不承诺；引入时另立合同/测试 |
| 请求方法/路由不存在、API 版本不支持 | 404（路由层） | `ROUTE_NOT_FOUND` / `UNSUPPORTED_API_VERSION` | 否 | 检查路径/版本；不重试 | 与资源存在性策略区分：D-14 隐藏资源时资源端点不返回 404；路由不存在是另一类 |
| 未预期服务端错误 | 500 | `INTERNAL_ERROR`（外部通用） | 否（除非明确 503） | 记录 correlation_id，上报；不重试写操作；GET 可有限重试一次并观察 | v1 错误结构统一；不得返回空 body 500（v4 保持现状不改）；不得泄露堆栈/内部路径 |

> 注：`ARTIFACT_FILE_MISSING`/`ARTIFACT_HASH_MISMATCH` 作为内部/审计细分码；对外响应若需要最小信息可统一 `ARTIFACT_INTEGRITY_ERROR`，但 `verify=true` 的元数据项需通过 `integrity.state` 明确区分 `FILE_MISSING`/`HASH_MISMATCH`（见 05）。具体外部码粒度由未来合同冻结决定，本设计建议保持机器可判定且不泄露路径。

### 1.3 重试通用规则

- 仅幂等 GET 自动重试；有界次数（建议最大 2 次）与指数退避+jitter；尊重 `Retry-After`；认证失败（401）不自动循环获取 token（由调用方按 token 生命周期管理，至多一次刷新）；403/404/409/400 不自动重试。
- 未来写端点（不在本工单）必须要求 `Idempotency-Key` 或显式 revision 前置条件；不得默认纳入首期。
- 重试不得改变授权/对象可见性；每次请求独立验证 token/Scope/对象权限；缓存不得绕过撤销。

## 2. 缓存语义（Mode R 实时读取与短缓存）

### 2.1 模式定义（`DESIGN_PROPOSAL`）

- **Mode R（Realtime / 直读受控投影）**：读取请求直接访问 Ds Bit 受控只读投影/权威查询（或受控视图），返回当前已提交状态；首期默认使用 Mode R，不引入跨服务长缓存。优点：一致性与撤回可见性最安全；成本：延迟/负载更高。
- **Mode S（Short-cache / 短缓存）**：允许在 Business API 服务端或 Morrishk BFF 进行短 TTL 缓存；仅限低敏感、非授权判定、可容忍短暂陈旧的数据；**任何缓存必须位于认证/Scope/对象级授权之后**，撤销/隐藏立即不可通过缓存访问（缓存键包含调用方/授权范围或缓存不跨调用方共享）。
- 首期建议：**默认 Mode R（`Cache-Control: private, no-store`）**；只有 Owner 批准且实施缓存/TTL/失效测试后才启用 Mode S；不得把 `Cache-Control: public` 用于任何产品/文档/审核/正式数据。D-06/D-14 允许 Owner 调整策略。

### 2.2 各类数据 TTL/缓存建议（若未来启用 Mode S）

| 数据 | 建议缓存模式 | 建议最大 TTL | 失效/新鲜度条件 | 说明 |
|---|---|---|---|---|
| 产品详情/列表（API-01/02） | Mode S 可选（仅非授权元数据、按调用方隔离） | ≤30s | 产品 `updated_at`/`row_version` 变化即失效；身份/文档关联变化使 `data_version` 变化 | 不得缓存不可见/已撤回产品；不得跨调用方共享 |
| 产品关联文档列表（API-03） | Mode S 可选 | ≤30s | link 新增/解除、当前版本/解析摘要变化即失效 | Morrishk 展示“当前状态”时 TTL 尽量短；不可缓存已 unlink 文档 |
| 文档版本列表（API-04） | Mode S 可选（历史版本记录可按 `version_id` 短缓存；当前指针/状态不缓存） | ≤30s（历史版本元数据可稍长但需授权） | 当前版本/解析/QC 状态变化即失效；版本不可变记录可按版本+哈希校验 | 必须始终先检查调用方可见性/授权；撤回/隐藏不能因缓存继续返回 |
| Parser Run 状态（API-05） | Mode R（运行中不建议缓存）；终态可短缓存 | 活跃 Run 0–2s；终态 ≤60s | 状态/计数/updated_at 变化即失效；轮询由客户端控制 ≥2s | 运行状态更新可能滞后于真实进程；`updated_at` 是权威存储时间 |
| Artifact 元数据（API-06） | Mode R/短缓存可选；`verify=true` 不缓存 | 元数据 ≤30s；verify 不缓存 | 产物登记记录不可变；完整性/校验结果随验证时间更新；已撤回文档/授权变化必须立即可见地失效 | 授权失败/隐藏不缓存；`NOT_CHECKED` 不得被缓存为 `VERIFIED` |
| QC 摘要（API-05 内） | 随 Run 状态 | 同 API-05 | QC 状态固定于 Run/Version；FAIL/PASS_WITH_WARNINGS 原样 | 不得缓存为“已通过发布” |
| Candidate/Evidence/Review | 首期不开放 | — | — | 未来若开放需独立最小缓存策略，默认 no-store |
| Formal Parameter（已发布） | **禁止共享缓存/不缓存**（未来） | 0（no-store） | 撤回/替代必须立即可见；未来若 Owner 批准服务端缓存须有版本化与撤回主动失效测试 | 当前不存在；不得提前实现 |

### 2.3 缓存失效与防越权

- 缓存键必须包含调用方/授权主体维度（或按调用方独立缓存）；禁止以资源 ID 单独共享缓存导致跨产品/跨客户越权。
- 对“资源已解除关联/已撤回/已失效/审核/正式参数变化”等安全相关变更：推荐主动失效或 no-store；TTL 不能作为安全边界。
- 缓存不得缓存 4xx/5xx（尤其 401/403 结果可导致误放行/误拒绝），不得缓存空结果以掩盖短暂依赖故障；注意负缓存风险。
- 数据版本：响应中 `data_version` 应为不透明字符串（如 `pv:<row_version>`、`run:<status>:<updated_at>`），只用于判断是否新鲜；不暴露内部行号/系统路径；不可由客户端构造后绕过授权。

## 3. 一致性与延迟语义

| 事项 | 建议语义（`DESIGN_PROPOSAL`） | 说明/证据 |
|---|---|---|
| 文档及产物元数据一致性 | 以单次读取的受控投影快照为准：文档/版本/Run/Artifact 关联在同一事务/一致性快照中校验；不得返回“Run 属于其他版本”或跨文档拼接的混合结果 | 具体投影实现由 WO-03 设计；当前 v4 数据域无这些表 |
| Parser Run 状态更新延迟 | 客户端可见状态来自 Ds Bit 存储字段，可能有延迟；API 返回 `updated_at`/`data_version`；调用方按存储状态而非进程推测，建议 ≥2 秒轮询、终态停止；不要求长轮询/WebSocket | 当前 Run 状态 `QUEUED/RUNNING/COMPLETED/FAILED`；无实时推送 |
| 写后读（未来） | 本工单无写端点；未来 Admin 写操作后的外部读应通过显式版本/时间戳读取，必要时 `read-after-write` 一致性由服务端保证或返回 409 提示重试；不得假定缓存即时一致 | `DESIGN_PROPOSAL` |
| 历史版本不可变性 | `DocumentVersion`、Artifact 登记、Parser Run 完成后及审核记录不可变；纠错/重跑/复审产生新记录，保留旧记录；`current_*` 指针可前移但历史仍可追溯（可见性 D-13） | `VERIFIED_FACT`（审核 append-only/版本模型）+ `DESIGN_PROPOSAL` |
| 跨系统桥接一致性 | `dsbit_admin` → 受控投影（WO-03）可能异步/定时；Business API 必须返回其投影版本号或 503（若投影未就绪），不得提供基于未提交数据的不一致结果 | D-03；当前桥接不存在（`VERIFIED_FACT`） |
| 幂等/重试 | 首期 GET 全部幂等；客户端重试安全但避免无限循环；未来写端点需 Idempotency-Key/版本前置；GET 不应改变状态或触发写副作用（`verify=true` 只读校验，除审计/告警外不修改产物） | `DESIGN_PROPOSAL` |
| 错误率/超时边界 | 上游调用应有超时预算（具体值 Owner/实现定，当前无实现）；超时 504/503，且不缓存失败结果；`verify=true` 每页有界处理 | `NOT_IMPLEMENTED`；见 04/05 |

## 4. 错误可观测性与脱敏

- 每个错误响应带 `correlation_id`；服务端审计/日志记录同 correlation_id、路由、outcome、reason、status、client_id、client_ip、固定参数名（不记参数值、body、token、路径），并 fail-closed 记录成功审计（延续 v4 语义，`handlers.py` 注释第 37–48 行；新端点建议一致）。
- 对外 message 固定通用英文，不返回内部异常、SQL、DSN、schema/表名、`storage_relpath`、`run_dir`、Parser stderr、文件系统路径或堆栈。
- `ARTIFACT_FILE_MISSING`/`ARTIFACT_HASH_MISMATCH`/`DEPENDENCY_UNAVAILABLE`/`UPSTREAM_TIMEOUT` 等应触发运维/安全告警；告警内容仅内部可见。
- 错误日志不得把 401/403 差异放大为可枚举信息：响应体/状态/挑战头按 04/07 规则统一。

## 5. 未决项与未验证披露

| 项目 | 状态/说明 |
|---|---|
| D-14 资源不存在 vs 越权存在性策略（延续 D-28 统一 403(b) 或采用 404 等） | `OWNER_DECISION_REQUIRED`；影响 400/403/404 全端点错误码与测试；本报告推荐沿用 D-28（403(b) 无 challenge），但需 Owner 明确 |
| 统一的 500/503/504/429 错误结构与业务码封闭集合 | `DESIGN_PROPOSAL`，未来合同冻结；当前 v4 没有这些合同，500 为空 body（`VERIFIED_FACT`） |
| 是否启用服务端/网关/Morrishk BFF 缓存及 TTL 数值 | `OWNER_DECISION_REQUIRED`（D-06/D-14 相关）；首期默认 no-store/Mode R |
| Artifact `verify=true` 的超时上限、限流与外部错误码粒度 | `DESIGN_PROPOSAL` / 未实现；需在 WO-04 实施前定 |
| 数据桥接投影的延迟/刷新 SLA | `NOT_VERIFIED` / 待 WO-03 设计；当前没有桥接 |
| 真实生产错误率、DB 超时、网关行为 | `NOT_VERIFIED`；本设计未连接真实运行态/生产环境 |
| 所有运行态配置（Keycloak/DB/存储/缓存） | `NOT_VERIFIED`；不假设已存在缓存或中间件 |

## 6. 参考证据索引

- `src/icpdf/api/models.py`、`handlers.py`（v4 错误/认证/500 空 body 注释、审计字段白名单）、`auth.py`、`jwt_verifier.py` @ `a97fda1`
- `admin/src/dsbit_admin/models.py`（`ArtifactReviewRecord.revision`、`DocumentArtifact`、`ParserRunRecord` 状态/失败阶段）、`service.py`（revision 冲突语义）@ `a97fda1`
- Handoff-01 `06-business-api-gap-matrix.md`、`07-owner-decisions.md` @ `2cda0c6`
- 样本 `ar-20261228T065201-18149555`：QC `PASS_WITH_WARNINGS`（2 warnings）、`DERIVED_PDF=NOT_PRODUCED`、`formal_parameter_count=0` @ `a97fda1` + Handoff-01 03 @ `2cda0c6`

> 本文件不实现任何错误码、缓存或中间件；所有 v1 错误码与缓存策略均为待 Owner 审议/合同冻结的设计建议。