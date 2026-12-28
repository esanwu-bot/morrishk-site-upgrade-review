# API_CONTRACT_OPTIONS — Endpoint、Request、Response、字段与版本策略方案

| 字段 | 内容 |
|---|---|
| 文档性质 | `PROPOSED` 契约决策材料；不是已冻结契约，不构成实现授权 |
| 现行冻结基线 | `product.read` v4 单接口契约（Owner 2026-12-12 11:11；`CONTRACT_FROZEN`） |
| 候选扩展基线 | Business API 候选 v1（`CANDIDATE_NOT_FROZEN`，未获批实现）；本文件仅引用其作为候选材料，不提升其状态 |

> 原则：本文件中的推荐项、备选项、候选字段、版本前缀和状态码，除标注 `VERIFIED` 的现行实现事实外，全部为 `PROPOSED`，必须由 Owner 在 `OWNER_DECISION_MATRIX.md` 中逐项裁定。

## 1. 现有能力与拟议能力的边界

### 1.1 当前已实现且已冻结的单一接口（`VERIFIED`）

| 项 | 内容 |
|---|---|
| Method / Path | `GET /product/read/{document_id}` |
| 请求体 | 无 |
| 路径参数 | `document_id: string` |
| 认证 | 仅 `Authorization: Bearer <JWT>`（详见 `AUTHENTICATION_SECURITY_OPTIONS.md`） |
| 授权 | 已验证 Token 的 `scope` 包含 `product.read` |
| 成功响应 | 200，8 字段 JSON 对象（见 `DATA_EXPOSURE_MATRIX.md`） |
| 主要失败响应 | 400 `INVALID_REQUEST`、401 `MISSING_CREDENTIALS`、401 `INVALID_TOKEN`、403 `FORBIDDEN`（scope 不足或 D-28 资源层拒绝）；内部异常空体 500（非契约定义） |
| 当前实现位置 | `E:\workspace\.scratch\dsbit-admin-03-dev\src\icpdf\api\handlers.py`（commit `a97fda18…`） |

### 1.2 当前明确未实现/未授权的接口（`NOT_IMPLEMENTED` / `NOT_AUTHORIZED`）

以下均不得在文档或交付表述中写成“现有能力”：

- Product Search（`GET /products/search` 或任何搜索接口）；
- Product List / Batch / Pagination；
- 以 `product_id`、`product_business_key`、`pbk1`、`mpn` 等为入口的产品读取接口；
- Document 元数据独立读取接口；
- Evidence 读取或摘要接口（`evidence.read` / `product.evidence.read` 均未开放）；
- Product Status / Versions / Categories / Taxonomy 等候选 v1 扩展；
- 任何 Write / Publish / Review / Admin 接口作为 Morrishk 集成接口；
- Token 端点（`POST /oauth/token`）实现；当前本仓库无 AS / 无 token 端点。

候选 v1 中列出的 16 个操作只是候选设计，状态为 `CANDIDATE_NOT_FROZEN`，且 Session B 75 组合确认授权为 `0/75`。

## 2. D-INT-01：资源寻址方式

### 2.1 候选项

| 选项 | 做法 | 对现行 v4 的影响 | 主要优点 | 主要风险/代价 |
|---|---|---|---|---|
| **A（推荐）** | 本期继续以 `document_id` 作为唯一读取入口：`GET /product/read/{document_id}` | 与现行冻结 v4 一致，不改契约 | 与当前实现、当前数据查询及 Morrishk 现有 `readByDocumentId` 端口语义一致；改动最小 | 调用方不能直接按产品/型号查一个产品的全部文档；产品↔文档一对多需上游或调用方持有 document_id |
| B | 以 `product_id` 作为产品读取入口 | 需要新 endpoint 与新契约；现行 v4 不变 | 更贴近“产品”实体 | `product_id` 若为内部 ID 或 `uid`，在身份未确认时不可得，且可能便于枚举；一对多与版本聚合语义未定义 |
| C | 以正式定义的业务主键（如候选 `product_business_key` / `pbk1`）作为入口 | 需要新契约；与 v4 无直接冲突 | 对调用方更稳定、可持久化 | 候选业务主键尚未冻结；`pbk1` 仅在 brand/mpn 均 `CONFIRMED` 时存在；pending 产品无法寻址；需先定义唯一性/规范化/冲突规则 |
| D | 将 Product 读取与 Document 读取拆分为两个独立资源接口 | 需新增 Document 元数据接口和 Product 接口；变更面最大 | 概念清晰，长期扩展性好 | 本期无证据表明需要独立 Document 元数据接口；扩大契约冻结与测试面；易引入产品身份映射与可见性策略；需 D-INT-02/04/07 联动 |

### 2.2 产品与 Document 的一对多、版本与稳定性分析

| 问题 | 事实 / 分析 | 标签 |
|---|---|---|
| 当前 `document_id` 与产品关系 | 当前查询通过 `product_documents.product_uid = product_identities.product_uid` 让一个产品身份可对应多个文档记录；另存在 `pending_product_records.source_document_id` 分支 | `VERIFIED`：`postgres_repository.py` `_READ_QUERY` |
| 当前单 `document_id` 命中约束 | 查询 `UNION ALL ... LIMIT 2`；0 行 → NotFound；>1 行 → `ProductReadAmbiguityError` → 500；实现**不做任意选行** | `VERIFIED`：`postgres_repository.py` |
| 一对多对调用方的含义 | 若一个产品有多个 Document（或同一文档多个版本），`product.read/{document_id}` 只返回该 `document_id` 对应的一条记录；调用方需分别持有各 `document_id` 才能读取；当前没有列出某产品全部文档的接口 | `VERIFIED`（由当前实现推断） |
| 一个产品多个 Document Version | 当前响应有 `document_version`（可 null），但入口键仍是 `document_id`；当前代码未定义“同一 `document_id` 多版本如何选默认版本”，重复行直接 500 | `VERIFIED`（当前实现）；多版本语义 `PROPOSED`/未决 |
| 标识稳定性 | `document_id` 是当前已批准的对外资源定位符（v4/v3 冻结字段与路径键）；`product_uid`（响应 `uid`）和 `pbk1` 仅身份完全确认时返回，不能作为无条件稳定入口；内部数据库主键不在契约中 | `VERIFIED`（现行契约/模型）；跨版本长期稳定性承诺 `PROPOSED` |
| 外部持久化 | 若调用方需在本地保存引用，应保存 `document_id`（以及可选 `document_version` 用于展示/校验）；不得把 `uid`/`pbk1` 当唯一寻址键使用，因为 pending 时为空 | `PROPOSED`（建议 Owner 确认） |
| 越权/枚举风险 | 若引入可顺序猜测的内部 `product_id` 或暴露内部主键，会增加枚举面；当前 D-28 用统一 403 防资源枚举。任何新寻址方式必须保留 L1→L2→L3 顺序与统一资源拒绝语义，禁止因标识是否存在的差异造成响应差异 | `PROPOSED`（设计不变量）；D-28 见 `OWNER_DECISION_D28_20261201.md` |

### 2.3 推荐

**推荐 A（本期继续 `document_id`）**：

1. 现行 `GET /product/read/{document_id}` 与 v4 冻结契约原样保留，不更名、不改路径、不把 `document_id` 替换成 `product_id`/`pbk1`；
2. 本期不新增 Product 级读取接口；一对多场景下调用方按已知 `document_id` 逐个读取；
3. 后续若需要产品级入口，另立契约变更/新工单，先解决业务主键唯一性、pending 状态可寻址性、版本选择与防枚举；
4. 本工单建议 Owner 明确：`document_id` 是当前阶段唯一对外读取键；`uid`/`pbk1` 仅作为身份响应字段，不作入口键；内部数据库主键永不对外。

**Owner 需要决定**：接受 A，或改选 B/C/D；若选 B/C/D，应同时明确新增 endpoint、范围是否仅提案不实施（本工单仍不授权实现）。

## 3. D-INT-02：正式 Endpoint 与版本策略

### 3.1 推荐 Endpoint 清单（本期决策包）

| 接口 | 方法/路径 | 当前状态 | 本期建议 | 说明 |
|---|---|---|---|---|
| 产品读取 | `GET /product/read/{document_id}` | `CONTRACT_FROZEN`（v4）+ 本地实现 `VERIFIED` | **保持现状，不改路径/不升级为 `/v1`** | 现行 v4 冻结契约载体；变更路径等于契约破坏 |
| Document 元数据读取 | 无 | `NOT_IMPLEMENTED` | **本期不新增** | 无业务必需证据；`document_id`/`document_version` 已在 product.read 中有限提供；独立元数据接口会扩大暴露面 |
| Evidence 读取 | 无 | `NOT_IMPLEMENTED` | **本期不开放**（推荐 D-INT-04 选项 A） | 候选 `product.evidence.read` 仅为 `PROPOSED` 候选；须另行契约与授权 |
| 其他 Product API（Search/List/Versions/Categories 等） | 候选 v1 中列出 | `CANDIDATE_NOT_FROZEN` / `NOT_IMPLEMENTED` | **本期不纳入** | 候选 v1 的 15 个业务端点均未获批；75 组合 0/75 确认授权 |
| Token 端点 | 候选 v1 `POST /oauth/token` | `NOT_IMPLEMENTED`；Q3a 已选 Keycloak 但部署/Client/密钥均未授权 | **不在本工单实现范围** | Token 端点错误格式按 Q3b（RFC 6749 §5.2）另行实施；本工单只定义验证侧语义 |

### 3.2 版本管理策略对比

| 策略 | 说明 | 对现行 v4 的影响 | 推荐度 |
|---|---|---|---|
| **V-A（推荐）**：现行冻结路径不动；未来扩展强制使用显式主版本路径（例如后续候选 `/api/v1/...` 或双方确认的版本段），并单独完成契约冻结 | 现行 `/product/read/{document_id}` 是已冻结的例外，不强行迁移；新接口不得复用现行路径的隐式变更 | 无破坏；新接口独立治理 | 推荐 |
| V-B：立即把现行接口迁到 `/v1/product/read/{document_id}` | 需要修改已冻结契约、调用方与实现、破坏兼容 | 高影响；需 Owner 正式契约变更 | 不推荐（除非后续统一迁移决议） |
| V-C：URL 不变 + 仅靠响应 header/内容协商区分版本 | 需定义协商规则、默认版本与错误行为；调用方易误用；观测与缓存复杂 | 现行 v4 未定义该机制，属新增语义 | 不推荐作为首期 |
| V-D：不带版本、永远向后兼容地增删字段 | 一旦加字段即破坏 `extra="forbid"` 的严格形态与已冻结字段集合，难以审计 | 与冻结契约变更控制冲突 | 不推荐 |

### 3.3 推荐版本与兼容/废弃规则（`PROPOSED`）

1. **现行 `/product/read/{document_id}`**：保持 v4 冻结文本不变；不因本包任何建议自动改路径、改字段、改错误语义。
2. **未来新接口**：采用显式 URL 主版本（如 `v1`）并先完成：Owner 决策 → 独立 Reviewer 核验 → 契约冻结记录 → 独立实现授权；在冻结前不得发布对外文档或宣称已存在。
3. **兼容性**：已冻结契约内不得增删字段、改变必填/null 语义、改错误码/消息/挑战头、改授权要求；扩展字段须新版本或正式契约变更（需重新评审/冻结）。
4. **废弃策略**：任何废弃不得静默；须 Owner 决定并记录替代路径、迁移窗口、通知方式与停用日期；替代接口上线并稳定前不得停用旧接口；废弃窗口期间双跑并审计。
5. **版本标识传递**：首期不使用自定义 `X-API-Version` 或内容协商作为唯一版本依据；确需时另案决策。

**Owner 需要决定**：确认 V-A 与上述兼容/废弃原则；确认本期不新增 Document/Evidence/Search/List 等 endpoint。

## 4. D-INT-03：产品读取 Request / Response 契约建议

### 4.1 推荐基线

**保留 v4 冻结的 200 响应 8 字段与 400/401/403 错误结构，不新增字段、不删除字段、不改变 Null 语义。** 逐字段暴露矩阵见 `DATA_EXPOSURE_MATRIX.md`。本决策项需要 Owner 明确确认以下规则：

| 规则 | 建议 | 状态 |
|---|---|---|
| 200 字段集合 | 严格限于 `uid`、`pbk1`、`brand`、`mpn`、`identity_status`（`brand_status`、`mpn_status`）、`document_id`、`document_version`、`normalizer_version`，`extra="forbid"` | 与现行 v4 一致（`VERIFIED` 实现）；Owner 确认 `PROPOSED` |
| `identity_status` | 二独立枚举维度：`brand_status ∈ {CONFIRMED, PENDING_BRAND}`，`mpn_status ∈ {CONFIRMED, PENDING}`；不得合并成单枚举 | 现行 v4 `VERIFIED`；Owner 确认 `PROPOSED` |
| `uid` / `pbk1` | 仅当两个维度均 `CONFIRMED` 时才允许非 null；否则必须为 null；缺失/未知不推断、不填占位字符串 | 现行实现 `VERIFIED`；Owner 确认 `PROPOSED` |
| `document_version` | 字段始终存在；无可靠版本依据时必须返回 `null`，不得省略、不得填 `""` 冒充版本、不得推断 | 现行 v4 `VERIFIED`；Owner 确认 `PROPOSED` |
| `lifecycle_status` | 当前不返回、不加入；如未来引入须先有权威枚举与契约变更/冻结 | 现行 v4 明确排除 `VERIFIED` |
| 缺失与未知区分 | “字段缺失”不允许（模型/契约拒绝）；“未知/不可用”仅通过已批准的 null 语义（`uid`/`pbk1` 未确认、`document_version` 无可靠依据）表达；其余字段不得返回 null | `PROPOSED`（与现行实现一致） |
| Document/Evidence 内部标识 | 仅返回 `document_id` 作为已批准资源标识；不返回内部数据库主键、Evidence ID、Candidate ID、Artifact ID、Formal Parameter ID | 现行 v4 未含（`VERIFIED`）；建议固化为长期规则 |
| 内部路径/文件名/凭据 | 永不返回绝对存储路径、服务器路径、内部文件名、Secret、Token、签名密钥、SQL、异常堆栈、内部表名 | `PROPOSED` 固化；当前实现无这些字段 `VERIFIED` |
| 额外字段/未知字段 | 服务端响应不得插入未批准字段；模型 `extra="forbid"` 作为输出边界保护；调用方不得依赖未批准字段 | 现行实现 `VERIFIED`；契约原则 `PROPOSED` |
| `normalizer_version` | 作为来源/规范化版本的短字符串标识；可展示/持久化用于追溯；不得包含路径或内部实现细节 | `PROPOSED`（现行字段 `VERIFIED`） |

### 4.2 错误响应结构（与 D-INT-08 一致）

400/401/403 统一最小结构（`VERIFIED` 现行 v4）：

```json
{"error":{"code":"<code>","message":"<fixed message>","correlation_id":"<server-generated uuid>"}}
```

- 只允许 v4 定义的 4 个 code：`INVALID_REQUEST`、`MISSING_CREDENTIALS`、`INVALID_TOKEN`、`FORBIDDEN`；
- 不新增 `INTERNAL_ERROR` 等对外 code；内部错误保持空体 500（非契约定义）；
- 响应不得含内部 SQL、文件路径、Token 内容、密钥、异常堆栈或“资源是否存在”的额外说明。

### 4.3 其他 Request 约束（建议固化）

| 约束 | 建议 | 状态 |
|---|---|---|
| `document_id` 最大长度/字符集 | 现行 v4 未在本次核对中确认具体最大长度；不得凭空设值；实现前须核对冻结契约原文并做输入长度上限（防止日志/内存放大），上限值待 Owner/契约文本确认 | `UNKNOWN`（具体上限）；`PROPOSED`（必须有界） |
| 不支持的参数 | 不因未知 query 参数改变成功行为？当前未显式禁止未知 query 参数；如要收紧须契约变更；认证相关 `access_token` 在 query/form 出现按 400 处理（`VERIFIED`） | `VERIFIED`（认证 shape 规则）；其他参数策略 `UNKNOWN`/`PROPOSED` |
| 请求体 | `GET` 无业务请求体；仅解析表单以检测非法 token 传递 | `VERIFIED` |
| 缓存头 | 当前契约未定义 `Cache-Control`/`ETag`；是否增加须另行决策；建议敏感认证响应默认不共享缓存（`Cache-Control: private/no-store` 若后续决定加入需契约变更） | `PROPOSED`/未在现行冻结契约中 |

## 5. 本工单推荐结论摘要

| 决策项 | 推荐（所有推荐均待 Owner 批准） |
|---|---|
| D-INT-01 | A：继续以 `document_id` 为现行唯一读取入口；不新增产品级/业务主键入入口；内部主键永不对外 |
| D-INT-02 | 保持现行冻结路径不变；本期不新增 Document/Evidence 等接口；未来扩展使用显式主版本 + 独立冻结，严禁静默增删字段或 silent deprecation |
| D-INT-03 | 完整维持 v4 8 字段与 strict/null 语义；无 `lifecycle_status`、无 Evidence/内部标识/路径；明确“缺失非法、未知仅按已批准 null 语义” |