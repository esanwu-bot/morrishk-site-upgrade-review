# WP05-03/04 evidence.read 首版接口契约草案（Level A）

> 工单：`WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING` v1
> 状态：`DRAFT_NOT_APPROVED` —— 本文件是设计候选，不代表 Owner 已批准 API 契约，不授权实现、部署或接入。
> 上游基线：`96ec641547880910ec3989c3f797d666291e0067`
> 范围：Level A（证据元数据 + 可选受控内容引用）；**Level B（证据正文读取）不在本工单范围**。
> 既有约束：不修改冻结的 `product.read` v3/v4 契约；`product.read` 不得返回 evidence 或自动授予 evidence 访问。

## 0. 与既有决策的冲突提示

`[DOC]` `D-C_OWNER_IDENTITY_DECISION.md §3D` 明确记录：首期**不包含** B8 summary API、原始 evidence API、`/evidence` 访问能力（`OWNER_DECIDED`）；受控 summary 字段白名单 `OPEN`，Phase 2 NOT_FROZEN（`reviewer/p0_2_dc_decision_20261125/D-C_OWNER_IDENTITY_DECISION.md:181-196`）。`P0_2_OWNER_FINAL_DECISION_GUIDE.md:148-185` 进一步将 `raw_text` 排除、`screenshot_reference` 排除（Phase 2），并规定首期无 B8 summary / 无 raw evidence / 无 `/evidence`。

因此：**本草案不能直接作为 WP-06 实施依据**。Owner 必须先明确 WP-05 设计是否构成对 D-5 首期范围的变更，或仅作为 Phase 2 的前置设计储备。本文件不声称已改变 D-5。

## 1. 设计原则

1. `evidence.read` 与 `product.read` 是两个独立只读 scope；持有 `product.read` 不自动获得 `evidence.read`，也不得通过 `product.read` 返回 evidence 或证据正文。
2. 所有 evidence 查询独立要求 `evidence.read`；未认证、scope 不足、记录不存在/不可见、关联歧义、版本冲突均 fail closed。
3. 只读；本阶段**不引入**批量查询、任意过滤、全文搜索、分页/排序参数、证据写入能力。
4. Level A 只返回证据元数据；`content_reference` 仅在存在安全、稳定、受控逻辑引用时返回；当前模型下该字段为 `NOT_AVAILABLE`，首版返回 `null`。
5. 不返回证据正文（`raw_text`、`bbox`、页图像、截图、原始 PDF 片段），不生成公开对象存储 URL，不暴露内部文件系统路径、对象 key、存储凭据、Token、内部异常或调试信息。
6. 关联关系不明确、多条冲突记录、版本冲突、状态不可确认时 fail closed；**不得任意选择第一条记录**。
7. 缺失字段按 `WP05_EVIDENCE_DATA_MAPPING.md` 记 `NOT_AVAILABLE`；API 序列化为 `null`，不得伪造、不得从不可靠字段推导。
8. 本草案不复用 `pending_product_records.evidence_ref` 作为权威存储；该字段无生产读写、无结构定义、仅合成夹具占位。

## 2. 实现就绪状态

`[CODE]` 基于当前固定提交，实现状态为 **`NOT_READY_FOR_IMPLEMENTATION`**，原因如下（详见 `WP05_OPEN_ISSUES_AND_NEXT_STAGE.md`）：

- 没有可查询的 evidence 表/索引/仓储；`domain.Evidence` 未被生产代码实例化或持久化；
- 没有全局稳定 `evidence_id` 生成机制（当前模型仅约定 one run 唯一，边界证据使用另一套 `evidence_index`/`source_instance_id`）；
- 没有证据生命周期/状态（失效、替换、待审核）权威字段；
- 没有证据/文档/调用的租户绑定；现有 `VerifiedCaller` 只有 `client_id` 与 `scopes`，JWT 验证器不解析租户声明，数据库无 tenant 列；
- 没有安全受控的 `content_reference`；
- 没有经批准的 evidence.read 错误契约、D-15 operation 常量及 `evidence_id` 审计参数白名单决策。

本文件定义的目标契约是后续授权与实现的输入，不表示现有系统已经满足。

## 3. 查询入口

本阶段只设计两个单资源入口；路径为候选命名，最终由 Owner 在 WP-06 前确认。

### 3.1 入口 A：按 `document_id` 查询关联 evidence

```
GET /evidence/read/by-document/{document_id}
Authorization: Bearer <access_token>
```

| 项 | 设计 |
|---|---|
| 用途 | 获取某个文档关联的证据元数据集合 |
| 路径参数 | `document_id`：非空字符串，opaque 文档标识；空值/格式非法 -> 400 |
| 查询参数 | 无；本阶段禁止任意过滤/分页/排序参数；出现未授权查询参数 -> 400 |
| 请求体 | 无；GET 请求体不作为输入 |
| 认证 | 必须 Bearer token（与现有 RS 认证框架一致） |
| 授权 scope | 必须具有 `evidence.read`；`product.read` 不满足 |
| 成功响应 | `200` + `EvidenceListResponse` |
| 资源不存在/不可见 | `403 FORBIDDEN`（D-28 存在性隐藏；无 challenge 头） |
| 关联歧义/冲突/版本/状态不可确认 | `409 CONFLICT`（草案错误契约；无数据） |
| 内部错误/审计成功路径失败 | `500` 空响应体（非契约错误结构） |

**查询语义**：

- 先完成认证、scope、租户/资源可见性校验，再访问数据；L1/L2 失败时不得调用仓储。
- 结果为零条且文档存在且对调用方可见：返回 `200`，`items: []`。不虚构“不存在”或错误。
- 结果多条：返回全部满足条件的 `items`，不得只返回第一条；排序必须确定性（建议按 `evidence_id` 升序，若未来 `evidence_id` 为用户不可见的不透明值，仍须固定排序规则并写入实现契约）。
- 若任一条关联存在多条冲突记录、证据与文档/产品关联不一致、版本冲突、状态不可读、引用失效：整次请求 fail closed（`409`，不返回部分结果）。
- 若结果数量/响应大小超过 Owner 批准上限：fail closed，不静默截断；是否增加分页属于后续独立决策（本阶段禁止分页）。
- `product_uid` 仅在唯一且可确认的关联下返回；若缺失则为 `null`；若同一证据/文档关联多个冲突产品，整次请求 `409`。
- 不得返回 `raw_text`、`bbox`、页图像、截图、`screenshot_reference`、源文件路径或对象存储 URL。
- 不自动返回 `document_version` 的猜测值；仅当权威关联唯一且可确认时返回，否则 `null`；若存在互相冲突的版本记录，整次请求 `409`。

### 3.2 入口 B：按 `evidence_id` 查询单条 evidence

```
GET /evidence/read/by-id/{evidence_id}
Authorization: Bearer <access_token>
```

| 项 | 设计 |
|---|---|
| 用途 | 获取指定证据的元数据 |
| 路径参数 | `evidence_id`：非空字符串，opaque 标识；空值/格式非法 -> 400 |
| 查询参数 | 无；未授权查询参数 -> 400 |
| 请求体 | 无 |
| 认证/授权 | 同入口 A：Bearer token + 独立 `evidence.read` |
| 成功响应 | `200` + `EvidenceMetadata`（单对象） |
| 不存在/不可见 | `403 FORBIDDEN`（无 challenge 头） |
| 冲突/歧义/状态不可读/版本冲突/引用失效 | `409 CONFLICT`（无数据） |
| 内部错误/审计成功路径失败 | `500` 空响应体 |

**查询语义**：

- 唯一解析单条记录；若同一 `evidence_id` 命中两条或以上记录（即使字段部分相同）视为冲突，`409`，不得去重后任选一条。
- 证据所在文档/租户关联必须可确认；无法确认授权范围时 fail closed（`403` 或 `409`，不返回元数据）。
- `document_id` 仅在关联明确时返回；`product_uid` 仅在唯一确认时返回；`document_version` 无法确认时为 `null`；缺失证据字段为 `null`。
- 若证据与多个 product 关联、版本不匹配、状态为失效/替换/待审核或不可确认：`409`，不返回数据。
- 不允许通过入口 B 返回证据正文或内容引用；`content_reference` 仅按第 4 节处理。

## 4. 响应模型（Level A）

### 4.1 `EvidenceMetadata`

| 字段 | 类型 | 必返/可空 | 含义与约束 |
|---|---|---|---|
| `evidence_id` | string | 必返、非空 | 不透明证据唯一标识；必须稳定定位单条记录；不得由数组下标临时拼接 |
| `evidence_type` | string \| null | 可空 | 使用既有权威类型体系；当前无持久化证据记录，映射为 `NOT_AVAILABLE` -> `null`；不得用逻辑边界 `kind` 或分类来源擅自替代 |
| `source` | string \| null | 可空 | 证据来源；不得泄露内部凭据/路径/对象 key；当前无权威字段 -> `null` |
| `document_id` | string \| null | 可空 | 关联文档标识；入口 A 中应等于请求的 `document_id`；仅关联明确时返回 |
| `document_version` | string \| null | 可空 | 文档版本；无法确认时返回 `null`（字段必须存在，不得省略） |
| `product_uid` | string \| null | 可空 | 关联产品 UID；仅在唯一、可确认的正式关联下返回；缺失/待确认 -> `null`；冲突 -> `409` |
| `evidence_status` | string \| null | 可空 | 必须映射既有权威状态，不自行定义新枚举；当前无证据状态模型 -> `null`；不可读状态/不可确认状态默认 fail closed |
| `created_at` | string \| null | 可空 | 证据创建时间，RFC 3339 UTC；当前无证据级可信时间字段 -> `null`；不得用文件 mtime 或文档创建时间冒充 |
| `content_reference` | string \| null | 可空 | 受控逻辑引用；**首版必须为 `null`**，除非 Owner 另行批准安全引用方案；禁止内部路径、对象 key、公开 URL、存储凭据 |

**字段缺失处理**：所有 `NOT_AVAILABLE` 字段在 API 中序列化为 `null`（保留字段键，不省略）。不返回任何未列出的额外字段；响应模型应为 frozen/extra-forbid 并在 HTTP 输出边界重新验证（与现有 `product.read` 输出边界原则一致，需在 WP-06 单独实现，不复用或修改 `ProductReadResponse`）。

### 4.2 入口 A 响应 `EvidenceListResponse`

```json
{
  "document_id": "<requested document_id>",
  "items": [
    {
      "evidence_id": "<opaque>",
      "evidence_type": null,
      "source": null,
      "document_id": "<requested document_id>",
      "document_version": null,
      "product_uid": null,
      "evidence_status": null,
      "created_at": null,
      "content_reference": null
    }
  ]
}
```

- 零条证据时 `items` 为空数组 `[]`，不得省略 `items`。
- 不允许返回 `raw_text`、`bbox`、`page_number`、`screenshot_reference`、`source.pdf` 路径、`pages/page-XXXX.png` 路径、对象存储 key/URL。
- 不返回 `pending_reasons`、`evidence_ref`、内部错误、调试信息或 `caller_client_id`。

### 4.3 入口 B 响应

入口 B 直接返回 `EvidenceMetadata` 单对象，字段与上表相同。`document_id` 仅在关联明确时返回，否则 `null`（若授权仍可独立确认；否则 fail closed）。

### 4.4 错误响应草案

沿用现有 v4 最小错误结构（`{ "error": { "code", "message", "correlation_id" } }`），但新增 `409 CONFLICT` 作为 **evidence.read 草案候选**（需 Owner 批准，不改变 `product.read` 的封闭错误码集合）：

| HTTP | `error.code` | 触发场景 | 说明 |
|---|---|---|---|
| 400 | `INVALID_REQUEST` | 请求形状非法、空/非法路径参数、未授权查询参数、非 Bearer 传输 | 固定 message；与现有认证框架 400 形状一致 |
| 401 | `MISSING_CREDENTIALS` | 无 Bearer 凭据 | 固定 challenge |
| 401 | `INVALID_TOKEN` | Token 无效 | 固定 challenge；不区分内部原因 |
| 403 | `FORBIDDEN` | 缺少 `evidence.read` scope（带 `insufficient_scope` challenge，`scope="evidence.read"`）；或资源不存在/不可见（无 challenge，D-28 存在性隐藏） | 两种 403 保持与 product.read 一致的外部最小结构 |
| 409 | `CONFLICT` | 证据/文档关联歧义、同一 `evidence_id` 冲突、多产品关联、版本冲突、状态不可读/不可确认、内容引用失效、结果超出批准上限 | 固定通用 message，不泄露具体记录；仅返回错误对象，不返回证据数据 |
| 500 | 无 body | 后端异常、输出边界校验失败、成功路径审计写入失败、未配置 verifier/仓储 | 空响应体，不是契约错误结构；不得返回 traceback/异常文本 |

`409` 是草案新增项；若 Owner 决定保持与现有契约一致的极简错误码集合，可替代为 `403 FORBIDDEN` 或空体 500，但**不得**在冲突时返回任意一条数据。

## 5. 认证、scope 与处理顺序

建议按以下顺序（与 product.read 的 L1/L2 先于仓储一致）：

1. **verifier 配置检查**：未配置 verifier -> 空体 `500`（fail closed）。
2. **请求形状分类**：仅接受 GET + Authorization Bearer；拒绝 `access_token` query 等未授权传输；非法 -> `400 INVALID_REQUEST`。
3. **L1 认证**：调用 `TokenVerifier.verify`；仅 `TokenInvalidError` -> `401 INVALID_TOKEN`；其他异常 -> 空体 `500`。
4. **L2 scope 检查**：要求 `evidence.read` 在 `caller.scopes` 中。
   - 仅持有 `product.read`：`403 FORBIDDEN` + `WWW-Authenticate: Bearer realm="dsbit-business-api", error="insufficient_scope", error_description="The token lacks the required scope.", scope="evidence.read"`。
   - L1/L2 失败时不得获取或调用 evidence 仓储。
5. **租户/可见性绑定**（当前缺失，WP-06 前必须解决）：从可信 token/服务端映射确定调用方租户；请求 path 参数不能授予租户权限；无法建立绑定 -> fail closed（实现阻塞）。
6. **只读仓储查询**：只允许 SELECT/READ ONLY；任何写操作不应存在。
7. **输出边界再验证**：将仓储结果转为 plain data，按冻结的 evidence.read 响应模型重新验证；未知类型、额外字段、非法 nullability -> 空体 `500`。
8. **成功审计**：成功响应前必须成功持久化审计事件；审计写入失败 -> 空体 `500`，不返回数据。

**跨 scope / 跨产品 / 跨租户**：

- `product.read` 与 `evidence.read` 不互相推导；`product.read` 路由不查询 evidence 表，不返回 evidence 字段。
- 同一 `document_id` / `evidence_id` 在不同租户下不能互相访问；不得因相同 `pbk` 或相同文档内容哈希共享访问权（D-C §3C，`D-C_OWNER_IDENTITY_DECISION.md:163-177`）。
- 当前 `VerifiedCaller`/JWT 未包含 tenant 声明，数据库无 tenant 列；本草案不假定该能力存在，列为阻塞项。

## 6. 权限与审计设计（WP05-04）

### 6.1 权限矩阵

| 调用方状态 | 行为 | 是否返回数据 | 审计 |
|---|---|---|---|
| 未认证 / 缺失 Bearer | 401 `MISSING_CREDENTIALS` | 否 | 记录 rejected / missing_credentials |
| Token 无效 | 401 `INVALID_TOKEN` | 否 | 记录 rejected / invalid_token（内部有界原因） |
| 已认证但无 `evidence.read`（仅有 `product.read` 或空 scope） | 403 `FORBIDDEN` + `insufficient_scope` challenge | 否 | 记录 rejected / insufficient_scope |
| 有 `evidence.read` 且租户/资源可见，但记录不存在 | 403 `FORBIDDEN`（无 challenge） | 否 | 记录 rejected / resource_not_found |
| 有 `evidence.read`，记录存在但状态/关联/版本冲突或不可确认 | 409 `CONFLICT`（草案） | 否 | 记录 rejected / 对应内部 reason |
| 有 `evidence.read`，查询成功（含零条） | 200 | 是（仅 Level A 元数据） | 成功事件必须先持久化 |
| 内部异常/输出边界失败/审计成功路径失败 | 500 空体 | 否 | 尝试记录 server_error；审计失败写脱敏运维日志 |

### 6.2 D-15 最小审计复用

当前 D-15 实现：`src/icpdf/api/audit.py:26-51`、`handlers.py:383-504`。

- `AuditEvent` 字段：`operation`、`correlation_id`、`outcome`、`reason`、`status_code`、`timestamp`、`caller_client_id`（认证后）、`client_ip`、`request_parameter_names`（仅名称，排序去重）。`JsonLineAuditSink` 追加 JSONL、`flush` + `fsync`（`audit.py:91-120`）。
- 建议 evidence.read 复用相同字段与 JSONL sink，仅将 operation 设为 `evidence.read`。现 `make_event` 硬编码 `OPERATION_PRODUCT_READ`（`audit.py:26,78-79`），WP-06 需要为 evidence.read 增加独立 operation 支持；WP-05 不修改代码。
- **参数名白名单**：当前 `ALLOWED_REQUEST_PARAMETER_NAMES = {"document_id"}`（`audit.py:26-29`），`handlers.py:148-150` 固定 `("document_id",)`。
  - 入口 A 使用 `document_id`，可沿用既有白名单记录参数名称，**不记录其值**。
  - 入口 B 使用 `evidence_id`，**当前白名单不允许**。本工单不得自行扩展白名单；建议 WP-06 默认不记录 `evidence_id`（`request_parameter_names=()`），若 Owner 认为必要，须在 WP-06 单独授权后新增白名单项并做敏感性评审。
  - `[CODE]` 现有 `_write_audit`/`_emit_audit` 未接收路由级参数名参数，而是在 `handlers.py:383-419` 固定传入模块常量 `_AUDIT_REQUEST_PARAMETER_NAMES=("document_id",)`（`:148-150`）。若 WP-06 直接复用该 helper，入口 B 会被错误记为使用了 `document_id`；必须改为按路由传入允许的参数名（入口 B 默认为空元组），且不得扩大既有白名单。
- **禁止记录**：Bearer Token、Authorization 头、请求/响应正文、`raw_text`、`bbox`、页图像、`screenshot_reference`、`content_reference`、源文件路径、对象 key、存储凭据、完整 URL/查询串、`product_uid`/`pbk1`、`document_id`/`evidence_id` 的值、内部异常细节。
- **审计失败策略**：沿用现有边界——成功响应必须先落审计，失败则返回空体 500 且不返回数据；非成功响应路径若审计 sink 失败，保留契约错误响应并写固定字段脱敏运维日志（WP-04 既有披露，`docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md:49`）。
- 本工单不新增审计文件、不配置审计 sink、不修改 `audit.py`。

## 7. 必须分析的异常场景与 fail-closed 行为

以下行为均为 `[PROPOSAL]` 草案，需 Owner 确认；共同原则：不得任意选择第一条记录、不得返回部分数据、不得泄露内部路径/正文/敏感字段。

| # | 场景 | 建议行为 | 是否返回数据 | 是否审计 | 错误契约/状态 |
|---|---|---|---|---|---|
| 1 | `evidence_id` 不存在 | 入口 B：按 D-28 隐藏存在性，返回拒绝 | 否 | 是（rejected / resource_not_found） | `403 FORBIDDEN`，无 challenge |
| 2 | `document_id` 不存在 | 入口 A：同上 | 否 | 是（rejected / resource_not_found） | `403 FORBIDDEN`，无 challenge |
| 3 | `document_id` 存在但零条 evidence | 入口 A：成功返回空集合 | 返回空 `items: []`（无证据数据） | 是（success / read_succeeded） | `200` |
| 4 | `document_id` 对应多条 evidence | 入口 A：全部返回，确定性排序；若记录冲突按 #10/#6 处理，不截断 | 是（多条 Level A 元数据） | 是（success） | `200`；冲突时 `409` |
| 5 | evidence 与 product 的关联缺失 | 若文档/租户授权可独立确认：返回元数据且 `product_uid=null`；若授权依赖产品关联或关联不一致：fail closed | 条件性；至少不得猜测 product | 是（成功或 rejected/association_missing） | `200`（`product_uid=null`）或 `403/409`（不可授权/歧义） |
| 6 | evidence 关联多个 product | fail closed，不选择任一 product | 否 | 是（rejected / ambiguous_product_association） | `409 CONFLICT`（草案） |
| 7 | evidence 已失效、已替换或待审核 | 视为不可读；不返回该记录/整次请求失败；不伪装为有效证据 | 否 | 是（rejected / evidence_not_readable） | `409 CONFLICT`（草案） |
| 8 | evidence 与 `document_version` 不匹配 | 不返回；不得忽略冲突版本 | 否 | 是（rejected / version_mismatch） | `409 CONFLICT`（草案） |
| 9 | evidence 内容引用失效 | 若来源提供了 ref 但解析/校验失败：fail closed，不返回悬空引用；若 Level A 明确无受控引用则 `content_reference=null` 且不影响其余已确认元数据 | 否（ref 失效时）；无 ref 时仅元数据 | 是（成功或 rejected / invalid_content_reference） | `409 CONFLICT`（ref 失效）；无 ref 时 `200` |
| 10 | 同一 `evidence_id` 出现冲突记录 | fail closed；不得去重/任选第一条 | 否 | 是（rejected / conflicting_evidence_records） | `409 CONFLICT`（草案） |
| 11 | 调用方只有 `product.read`，没有 `evidence.read` | scope 不足；先于仓储调用拒绝 | 否 | 是（rejected / insufficient_scope） | `403 FORBIDDEN` + `insufficient_scope` challenge，`scope="evidence.read"` |
| 12 | 审计记录失败 | 成功路径：不返回数据，空体 500；非成功路径：保留原契约响应并记录脱敏运维日志 | 否（成功路径） | 审计尝试失败，写脱敏运维日志 | 成功路径 `500` 空体；非成功路径保持原 4xx/409 |
| 13 | 证据状态字段缺失/不可确认（当前模型默认） | 默认 fail closed，不假设为 active/readable；Owner 可另行决定是否允许 `evidence_status=null` 返回（本草案默认不允许未知状态数据） | 否 | 是（rejected / evidence_status_unavailable） | `409 CONFLICT`（草案；需 Owner 决策） |
| 14 | 未认证 / Token 无效 / 请求畸形 | 按认证框架返回 401/400；不调用仓储 | 否 | 是 | `401` / `400` |
| 15 | 后端异常 / 输出边界失败 / 依赖不可用 | 空响应体 500；不泄露异常/数据 | 否 | 是（server_error） | `500` 空体 |
| 16 | 关联到其他租户或跨租户访问 | 默认拒绝；按不可见处理或显式拒绝，不泄露资源存在性 | 否 | 是（rejected / cross_tenant_denied 或 resource_not_found） | `403 FORBIDDEN`（建议不区分） |

**关于版本与状态的细化**：

- `document_version` 无法从权威来源确认时，字段返回 `null`（字段表要求）；但若存在多个互相冲突的版本记录，或调用方未来显式带有版本约束且不匹配，则 fail closed（`409`）。本阶段不引入版本过滤查询参数。
- `evidence_status` 当前无模型字段；`Parameter.verification_status`、逻辑边界 `projection_status` 都不得下推为证据状态。默认 fail closed 是保守建议；若 Owner 希望允许 `evidence_status=null` 元数据读取，必须在 WP-06 前明确并接受“不证明证据有效/可读”的风险披露。
- `content_reference` 为可选字段；当前无安全受控引用，首版一律 `null`。若未来启用，必须采用不透明逻辑令牌，服务端解析并重新鉴权；不得返回文件路径、对象 key、公开 URL 或凭据。

## 8. Level A 与 Level B 边界

| 项 | Level A（本草案） | Level B（本工单不交付） |
|---|---|---|
| 目标 | 元数据 + 可选受控内容引用 | 证据正文读取 |
| 返回内容 | 第 4 节字段；正文相关字段不返回；`content_reference` 当前为 null | 原始 PDF 区域、`raw_text`、bbox、页图像、截图或内容字节 |
| 授权 | 独立 `evidence.read`；租户/资源可见性；Level A 元数据字段白名单 | 需单独评估存储访问授权、文件隔离、内容完整性、大小限制、类型校验、审计与数据泄露风险，并取得相应授权 |
| 本工单状态 | 设计草案，未批准、未实现 | 排除；不得与 Level A 混同，不得默认开放 |

## 9. 验收对应

- A04 契约完整性：第 3 节定义入口 A/B 的请求、路径/查询约束、处理顺序与成功/异常行为；第 4 节定义响应字段、null 规则与错误草案；第 7 节覆盖 16 类异常场景。
- A05 权限隔离：第 1、5、6 节明确独立 `evidence.read`、`product.read` 不自动授予、L1/L2 先于仓储、独立 challenge scope，且不改变 `product.read` 契约。
- A06 歧义处理：多产品、多记录冲突、版本冲突、状态不可读、引用失效、结果超限均 fail closed（`409` 或不可见 `403`），明确不得选择第一条。
- A07 审计设计：第 6.2 节复用 D-15 字段/JSONL，记录 operation/outcome/reason/status/correlation/client id/ip 与白名单参数名；不扩展 `ALLOWED_REQUEST_PARAMETER_NAMES`；成功先审计后返回，失败空体 500；禁止记录 Token/正文/路径/凭据。
- 范围合规：本文件未授权或实施任何代码、数据库、部署、凭据或真实证据读取操作。