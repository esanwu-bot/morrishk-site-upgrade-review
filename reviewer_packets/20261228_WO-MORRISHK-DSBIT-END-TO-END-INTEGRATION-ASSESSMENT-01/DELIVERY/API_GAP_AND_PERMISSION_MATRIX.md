# API_GAP_AND_PERMISSION_MATRIX — API 差距、OAuth/Scope 与权限矩阵

## 0. 声明与基线

- 工单：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`；评估日期：2026-12-28（UTC+8）。工单原文 `PROPOSED_NOT_APPROVED`。
- 只读盘点；未修改 OAuth/ACL/角色/Scope，未注册客户端、未签发 Token、未调用写 API。所有设计项均标 `PROPOSED / 未冻结`，不当作已实现契约。
- 基线：Morrishk `MR-REV1` = `0146cee49adb88cf6cff203b5e8629358ea079a5`；Ds Bit `DSB-T3` = `a97fda181a38a502976a3ec544e56c78bbaff1d2`；审核设计 `REVIEW-HEAD` = `c3b6935e9cdc6008326e132580a7df536711217d`；Parser `PARSER` = `55852f126d50971c67c42f0c2613ae585217adfd`。

## 1. 结论先行

1. **API 差距不是“补几个函数”，而是三层同时缺失**：
   - **契约层**：候选 v1 `CANDIDATE_NOT_FROZEN`；Session B 75 个 Scope×Endpoint 组合 `CONFIRMED_AUTHORIZATION=0/75`、正式可执行授权 `0/75`；候选与本地 `product.read` 实现在 Token、端点、入参、响应、404/403、错误码等存在实质分歧。[REVIEW-HEAD: `12_.../API_CONTRACT_CANDIDATE_v1.md:1-19,190-203`；`27_.../SCOPE_AUTHORIZATION_READINESS.md:1-55`]
   - **实现层**：外部 `product.read` 仅 `GET /product/read/{document_id}`，只覆盖单文档 8 字段；无 search/list/pbk/evidence/version/status/category/formal API，无 Token 端点；无 `evidence.read`。[DSB-T3: `src/icpdf/api/handlers.py:560-561`；`models.py:57-95`；`repository.py:60-70`]
   - **权限与客户端层**：Ds Bit Admin 是本地模拟 OIDC + R1–R5 后后台会话；实际 `product.read` 只验证 RS256 JWT 的 `product.read` scope；Morrishk 无 OAuth Client/Client Credentials/Token 缓存/HTTP Client/真实 Provider。[DSB-T3: `admin/src/dsbit_admin/auth.py:1-10`；`src/icpdf/api/auth.py:37-46`；MR-REV1: `service/dsbit/DisabledDsBitProductProvider.php:10-14`；`config/api.php:94-98`]
2. **产品/Evidence 读取现状**：外部产品读取只有 `GET /product/read/{document_id}`；外部 Evidence 读取**没有实现**，候选设计里叫 `GET /products/{product_business_key}/evidence` + scope `product.evidence.read`。Admin 内部有 `/api/parser-runs/{id}/evidence/{evidence_id}` 与 `/api/products` 等，但只是后台内部接口，不能算作 Morrishk 可调用 API。
3. **权限核心原则（需保留）**：Ds Bit 现有 R1–R5 职责分离，R3 审核与 R4 发布禁止同账号合并；Parser Run 启动 R1/R2；审核 R3；发布 R4；`product.read` 是 OAuth scope 不是 Admin 角色；不能用 R1/R2 管理员会话代替对外 scope 访问。Morrishk 旧后台 `AdminController` 仅 `roles=['@']`，`ProductController` 关闭 CSRF，无细粒度角色能与 R1–R5 对应。

## 2. API 能力差距矩阵

状态说明：`IMPLEMENTED_LOCAL` 仅指本地源码/隔离数据可用；`CANDIDATE` 只存在于未冻结候选文档；`ABSENT` 无实现；`BLOCKED` 未授权/待 Owner 决策。

| 能力域 | 目标调用方/场景 | Ds Bit 当前实现（实际源码） | 候选 v1 设计（未冻结） | 差距/结论 | 证据 |
|---|---|---|---|---|---|
| 鉴权 Token | Morrishk 后台/前台 BFF 调用 Ds Bit API | 无 `/oauth/token`；`src/icpdf/api` 只校验外部 issuer 的 RS256 JWT；`admin` 只有本地模拟 OIDC；无 client secret/Keycloak 连接 | `POST /oauth/token`，OAuth2 Client Credentials（`client_secret_basic`），签发 opaque Token；缺 scope 403 不降级 | **缺失**：需 Owner 决定 Token 模型/实现主体/Realm/Client 注册/密钥/轮换；当前不可签发 Token | [DSB-T3: `src/icpdf/api/handlers.py:560`（唯一路由）；`auth.py:37-46`；`jwt_verifier.py:33-34`；`admin/src/dsbit_admin/auth.py:1-10`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-202`；`Ds Bit...md:431-454`] |
| 产品读取（单文档） | 取某个 Document 对应产品视图 | `GET /product/read/{document_id}`；RS256 JWT；scope `product.read`；响应 8 字段；隔离合成 DB | 候选设计改为 `GET /products/{product_business_key}` 等；不同契约 | **IMPLEMENTED_LOCAL 但非目标契约**；实际不能按 pbk/MPN 查询；未接 `dsbit_admin_local` 主档 | [DSB-T3: `src/icpdf/api/handlers.py:560-561`；`models.py:57-95`；`auth.py:37-46`；`repository.py:1-17`] |
| 产品搜索/列表/分页 | Morrishk 前台列表/搜索、后台检索 | **无**；`GET /products` 只存在于 Admin 后台内部（`/api/products`，非 Business API） | `GET /products/search`（`product.read`）；统一 envelope/分页/ETag | **ABSENT（外部）**；需冻结并实现；`dsbit_admin_local` 当前 products=0 | [DSB-T3: `admin/src/dsbit_admin/app.py:311-334`；`src/icpdf/api/handlers.py:560`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`] |
| 产品详情（按业务键） | 前台详情/SEO/后台产品映射 | **无**；仅按 `document_id` | `GET /products/{product_business_key}`（`product.read`） | **ABSENT**；且 `product_business_key` 当前为 None；需身份双确认/业务键规则 | [DSB-T3: `admin/src/dsbit_admin/models.py:312-330`；`src/icpdf/api/models.py:57-109`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`] |
| 产品发布状态 | 前台/后台判断已发布/暂停/撤回 | **无外部 API**；Admin 有 Product `lifecycle_stage`（L1–L8），但 `/api/products/{id}` 是内部接口 | `GET /products/{pbk}/status`（`product.publish.read`） | **ABSENT（外部）**；需明确是否只暴露已发布状态及撤回语义 | [DSB-T3: `enums.py:25-33`；`models.py:296-310`；`app.py:337-341`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`] |
| 产品版本/版本列表 | 版本历史/最新有效版本/审核后发布 | Admin 内部有 DocumentVersion 列表接口；外部 `product.read` 只返回一个 `document_version` 字段，可为 null | `GET /products/{pbk}/versions`（`product.version.read`） | **ABSENT（外部）**；无版本对比/选择/发布版本语义 | [DSB-T3: `service.py:966-1053`；`src/icpdf/api/models.py:57-95`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`] |
| Evidence 读取 | Morrishk 前台来源/证据追溯、后台审核展示 | **无外部 API**；Admin 内部 `GET /api/parser-runs/{id}/evidence/{evidence_id}`；`repository.py:66-70` 明确 `evidence.read` 不在范围 | `GET /products/{pbk}/evidence`（`product.evidence.read`）；注意名称不是裸 `evidence.read` | **ABSENT**；需冻结 Evidence 字段、分页、脱敏、来源/候选/正式关联；Admin 内部结果查看不能替代对外 API | [DSB-T3: `src/icpdf/api/handlers.py:560`；`repository.py:66-70`；`admin/src/dsbit_admin/app.py:503-532`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`] |
| 分类/ Taxonomy | 前台分类、筛选、参数/产品分类映射 | **无外部 API**；Ds Bit 主档/代码未见分类表/接口 | `GET /products/{pbk}/categories`、`/taxonomies*`、`/categories*`（`product.category.read` 等） | **ABSENT**；Morrishk 分类模型也需核实 | [DSB-T3: `admin/src/dsbit_admin/app.py:201-596` 路由清单无分类；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`；`Ds Bit...md:399-454`] |
| 正式参数/Evidence 审批结果读取 | Morrishk 只读正式参数/审核后的 Evidence | **ABSENT**：Formal Parameter 模型/表/API 不存在；`formal_parameter_count=0`；审核 `auto_published=false` | 候选文档提到“只暴露经审核/发布正式数据”，但未冻结正式参数端点/模型/状态 | **跨 3 个实施前置**：Schema + 审批发布流 + 契约；当前无可调用接口 | [DSB-T3: `admin/src/dsbit_admin/models.py:296-356`；`service.py:2930-3048`；`parser_run_plan.py:338-356`；REVIEW-HEAD: `Ds Bit...md:327-454`] |
| 错误契约/Correlation ID | 调用方统一处理错误、排障 | 实际 400/401/403 + 500 空体；错误体 `{error:{code,message,correlation_id}}`；仅 4 个错误码；`correlation_id` 每请求 UUID，在错误体/审计；handlers 未见 `X-Correlation-ID` 响应头 | 20 业务错误码 + 统一 envelope；候选 §7；未冻结 | **未对齐**：候选与实现需定稿；D-28 未找到→403 是硬约束，不能随意改 404；Admin 使用 `X-Request-Id` | [DSB-T3: `src/icpdf/api/models.py:112-146`；`handlers.py:20-33,247-300`；`admin/src/dsbit_admin/app.py:155-158`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:§7`] |
| 分页/排序/过滤/ETag/限流/幂等 | 大规模列表、缓存与重试 | **无**（唯一路由无分页） | 候选统一分页/ETag/限流/幂等 | **ABSENT**；需冻结并在实现中验证，不能写成已有 | [DSB-T3: `src/icpdf/api/handlers.py:560-748`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:§7`] |
| Parser Run/审核/文档 API | Morrishk 后台上传/解析/审核 | Admin 内部有；**无外部 API** | 候选 16 操作中无 Parser Run/上传/审核操作 | 不应把 Admin 内部接口当作对外能力；是否开放需单独决定 | [DSB-T3: `admin/src/dsbit_admin/app.py:390-532`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`] |

### 2.1 具体分歧（阻塞契约冻结）

| 分歧点 | 现状 | 候选/设计 | 需 Owner/架构决策 |
|---|---|---|---|
| Token 类型 | RS256 JWT（外部 issuer 校验；仓库无签发） | OAuth2 opaque Token（`POST /oauth/token`） | 采用哪种？是否在仓库内实现签发/仅依赖外部 Keycloak？JWKS/内省/缓存/撤销/轮换？ |
| 凭证/客户端 | 无 Client/secret；Admin 是模拟 OIDC | Client Credentials（`client_secret_basic`） | 谁负责注册/保管 secret？是否用 mTLS/DPoP？密钥轮换与撤销？ |
| 资源寻址 | `document_id` 路径 | `product_business_key`、`mpn`/`brand`、cursor | 是否保留 document 入口？如何由 Morrishk 获取 pbk？是否要迁移旧接口？ |
| 404 vs 403 | D-28：未找到也 403 existence-hiding | 候选错误表有 `404/40401 PRODUCT_NOT_FOUND` | 是否维持 D-28？若偏离，谁批准更改安全语义？ |
| Evidence scope 命名 | 无实现 | `product.evidence.read`；工单称 `evidence.read` | 定名与授权范围；是否仅正式 Evidence/含候选与审核记录？ |
| Scope 授权 | `CONFIRMED_AUTHORIZATION=0/75`、正式可执行 `0/75` | 5 个候选 scope；Morrishk 最小 4 scope 提案 | 逐项确认 scope×endpoint、Client 绑定、租户/产品范围限制 |
| OAuth/ACL 变更 | 本工单禁止 | 需要注册 Client/Realm/Scope | 独立授权工单 + Reviewer；不得由实施者自行修改 |

## 3. Ds Bit Admin 角色权限矩阵（已实现）

> 来源：`DSB-T3: admin/src/dsbit_admin/enums.py:8-13,36-41`；`permissions.py:11-103`。这是 Admin 本地会话角色，不是 OAuth scope。

| 权限/动作 | R1 系统管理员 | R2 产品管理员 | R3 产品审核员 | R4 发布管理员 | R5 只读 |
|---|---:|---:|---:|---:|---:|
| 登录/查看 Dashboard | 是 | 是 | 是 | 是 | 是 |
| `product.write`（创建/修改产品草稿） | 否（按当前矩阵） | 是 | 否 | 否 | 否 |
| `identity.confirm`（身份确认/裁决） | 否（按当前矩阵） | 否（提交/补品牌/标记冲突） | 是 | 否 | 否 |
| `doc.manage`（文档/版本登记/上传） | 否 | 是 | 否 | 否 | 否 |
| `parser.run.start`（启动单 PDF Parser Run） | 是 | 是 | 否 | 否 | 否 |
| `review.act`（提交 ArtifactReview） | 否 | 否 | 是 | 否 | 否 |
| `lifecycle.publish_act`（产品发布/撤回等生命周期动作） | 否 | 否 | 否 | 是 | 否 |
| `user.manage` / `config.manage` | 是 | 否 | 否 | 否 | 否 |
| R3+R4 同账号 | **禁止**（`R3_R4_SEPARATION_CONFLICT`） | — | — | — | — |

> 权限精确全量矩阵以 `permissions.py` 为准；上表只列与本集成相关的主要权限，不改变源码定义。`R1` 并非默认拥有所有业务权限；不得把系统管理员当作 R3/R4 绕过职责分离。

### 3.1 当前角色到目标职责的缺口

| 目标职责 | 现有 Ds Bit 角色/机制 | Morrishk 现状 | 缺口/风险 |
|---|---|---|---|
| 上传 PDF/登记版本 | R2 `doc.manage`；单文件 | 旧后台任意已登录管理员可编辑 Product（`roles=['@']`），无独立 R2 角色映射 | 需定义 Morrishk 后台角色与调用身份；不可复用旧登录直接操作 Ds Bit PG |
| 启动解析 | R1/R2 `parser.run.start` | 无入口/无权限模型 | 需决定是否开放给 Morrishk 后台；如开放必须走外部 API/受控网关，不能直连 |
| 查看候选/Evidence 审核 | R3 `review.act` + Admin 内部查看 | 旧后台无审核/Evidence 模块 | 需 Morrishk 审核 UI 与外部审核 API（未在候选 16 操作中）；或保留在 Ds Bit Admin 内审核 |
| 正式参数审批/发布 | **不存在**（只有 Product.lifecycle publish 属 R4，不读审核/Formal） | 旧后台仅商品表单保存 | 需新 Formal 审批角色/会签/发布状态机；R3 审核与 R4 发布不可合并 |
| 对外只读 API | `product.read` scope（非 R1–R5）；Admin R5 只读是后台角色 | 无 OAuth scope/Client | 需建立 Client→scope→audience 映射；R5 不能自动等价 `product.read` |

## 4. OAuth / Scope 授权矩阵

### 4.1 实际 `product.read` 校验矩阵（源码）

| 维度 | 实际值 | 行为 | 证据 |
|---|---|---|---|
| 算法/密钥 | RS256；JWKS 由 issuer 推导（仅 HTTPS，loopback 例外）；`kid` 匹配；拒绝 alg confusion | 校验失败 401 `INVALID_TOKEN` | [DSB-T3: `jwt_verifier.py:1-11,33-34,73-109,263-415`] |
| Issuer | 环境变量 `ICPDF_PRODUCT_READ_ISSUER` 精确匹配 | 缺失配置 fail-closed | [DSB-T3: `config.py:12-30`；`jwt_verifier.py`] |
| Audience | `dsbit-business-api` 精确匹配 | 不匹配 401 | [DSB-T3: `jwt_verifier.py:33-34`] |
| Scope | 路由要求 `product.read`；若 Token 含 `scope` 则必须包含；缺失/不含 403 | 403 `FORBIDDEN` | [DSB-T3: `auth.py:37-46`；`handlers.py:528-541,579-600,626-630`] |
| 调用主体 | Bearer JWT；无 mTLS/DPoP；`azp` 必填 | 用于客户端识别/审计 | [DSB-T3: `jwt_verifier.py:33-34,120-200`] |
| 数据范围 | 隔离合成 PostgreSQL `icpdf_wp02_test`；仅 `product_documents/product_identities` 合成记录 | 非 `dsbit_admin_local`；非生产 | [DSB-T3: `repository.py:1-17`；`postgres_repository.py:1-6,28-51`] |
| 写操作 | 无；`repository.py` 明确 write out of scope | 无写入风险 | [DSB-T3: `repository.py:66-70`] |

### 4.2 候选 scope × 能力矩阵（`CANDIDATE_NOT_FROZEN`；非授权）

| 候选 scope | 候选绑定端点（节选） | 设计用途 | 授权状态 |
|---|---|---|---|
| `product.read` | `/products/search`、`/products/{pbk}` 等 | 产品基础读取 | 候选；`CONFIRMED_AUTHORIZATION=0/75` |
| `product.publish.read` | `/products/{pbk}/status` | 发布状态 | 候选；未确认 |
| `product.version.read` | `/products/{pbk}/versions` | 版本列表 | 候选；未确认 |
| `product.evidence.read` | `/products/{pbk}/evidence` | Evidence 读取 | 候选；未确认；实际无实现 |
| `product.category.read` | `/products/{pbk}/categories`、taxonomy/categories 相关 | 分类读取 | 候选；未确认 |

- 候选设计提出 Morrishk 站点最小 scope 组：`product.read product.category.read product.evidence.read product.version.read`（不含 `product.publish.read`，需确认是否要状态）；这是**提案**，未由 Owner 批准，不能写入配置。[REVIEW-HEAD: `12_.../Ds Bit ↔ Morrishk Business API Integration Design v1.md:399-454`]
- 授权就绪状态：75 个 Scope×Endpoint 组合中，候选授权 `75/75`、已确认授权 `0/75`、正式可执行 `0/75`；R-OA-05 `PROPOSED`；SA-1 未发生。[REVIEW-HEAD: `27_.../SCOPE_AUTHORIZATION_READINESS.md:1-55`]
- 候选 v1 还包含大量 `BLOCKED_BY_DECISION`（B5/B6/B8/P0-5/P0-7/DIFF-* 等），不能进入“按已冻结契约实施”。[REVIEW-HEAD: `26_.../API_OPERATION_TEST_MATRIX.md:7-8,25,37-40,52-66,91-92`]

### 4.3 Morrishk 侧权限/调用矩阵（现状）

| 能力 | 现状 | 差距 |
|---|---|---|
| 调用 Ds Bit API | 无 HTTP Client/OAuth Token/Client ID | 需真实 Provider + Token 管理 + 失败关闭；配置不得提交明文 secret |
| 读取产品 | 仅 Mock Query/旧 Mock repository | 需真实 Provider 替换；不能用 Mock 证明真实链路 |
| 读取 Evidence/版本/状态 | 无模型/无 API | 需 BFF 代理与外部 API；不可直连 Ds Bit PG |
| 旧后台角色 | `AdminController` 仅校验已登录（`roles=['@']`）；`ProductController` 关闭 CSRF | 无 R2/R3/R4 对应；`enableCsrfValidation=false` 需单独安全整改决策；不在本工单修改 |
| 旧后台 PDF 上传 | 仅 `Pdf` 字段 + CKFinder（`form.php:95,127-128`） | 无版本/SHA/审核/权限；需设计替代而非复用 CKFinder 写 Ds Bit 文件系统 |

## 5. 需 Owner 决策的 API/权限事项（摘要）

1. **契约冻结与安全语义**：是否采用候选 v1 还是本地 `product.read` 路线；Token 用 JWT 还是 opaque；是否维持 D-28 的 403 existence-hiding；`evidence.read` 命名与范围；错误码/分页/版本/缓存契约。
2. **OAuth 与客户端**：真实 Keycloak Realm/Client 注册、Client Credentials 保管与轮换、audience 划分、scope×endpoint 逐项确认（当前 0/75 confirmed）；谁执行变更（本工单禁止）。
3. **产品/Evidence/版本对外范围**：只暴露已发布产品还是草稿/审核接口；Evidence 是否公开、脱敏级别；版本/撤回/暂停如何呈现；是否开放 Parser Run/审核接口给 Morrishk 后台。
4. **正式参数模型与审批流**：需新增 Schema/迁移/状态机/发布角色与 API 的独立工单；不能以现有 `ArtifactReviewRecord` 冒充正式审批。
5. **权限映射**：Morrishk 后台角色与 Ds Bit R2/R3/R4 的映射；是否所有写操作都留在 Ds Bit Admin，Morrishk 只读消费已发布 API；R3/R4 分离如何跨系统保持。
6. **安全整改**：旧后台 `ProductController` 关闭 CSRF、`AdminController` 仅 `roles=['@']` 是否需要单独工单修复；本工单禁止修改。

> 以上全部为 `PROPOSED / 待 Owner 决策`，不构成对 OAuth、ACL、角色或 Scope 的变更授权。详细风险与决策请见 `RISKS_AND_OWNER_DECISIONS.md`。