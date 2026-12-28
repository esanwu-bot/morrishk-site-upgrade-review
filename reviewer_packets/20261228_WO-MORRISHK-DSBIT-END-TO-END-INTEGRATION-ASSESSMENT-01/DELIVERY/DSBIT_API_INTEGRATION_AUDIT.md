# DSBIT_API_INTEGRATION_AUDIT — Ds Bit Business API / Admin 接口与权限盘点

## 0. 评估基线与授权声明

- 工单：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`；评估日期：2026-12-28（UTC+8）。
- 工单原文仍为 `PROPOSED_NOT_APPROVED`；本报告为 Owner 会话指示下的**只读盘点**，不改写工单状态，不构成 OAuth/ACL/Scope/契约变更或实施授权。
- 未修改代码/数据库/权限，未注册客户端、未签发 Token、未调用写 API、未推送远程。

| 引用代号 | 仓库 / 目录 | 分支 | Commit |
|---|---|---|---|
| `DSB-T3` | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/wo-admin-parser-run-review-01` | `a97fda181a38a502976a3ec544e56c78bbaff1d2`（R1 基线 `89259b...`；原始基线 `e93cf7a8...`） |
| `REVIEW-HEAD` | `E:\workspace\独立站\morrishk-site-upgrade-review` | `review/20261127-f04-b5-v0-6` | `c3b6935e9cdc6008326e132580a7df536711217d` |
| `MR-REV1` | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | `feat/wo-web-product-query-local-01-rev1` | `0146cee49adb88cf6cff203b5e8629358ea079a5` |
| `PARSER` | `E:\workspace\icpdf-extractor-stage-b1` | `feat/wo-stage-b1-single-pdf-e2e-20261227` | `55852f126d50971c67c42f0c2613ae585217adfd` |

> **关键区分**：本仓库中同时存在三件不同的事——
> 1. **候选设计**（`12_...` / `25_...` / `26_...` 等）：`CANDIDATE_NOT_FROZEN`，未冻结、未获批实现，不是已实现 API。
> 2. **本地 `product.read` 实现**（`DSB-T3: src/icpdf/api/*`）：已有 RS256 JWT 校验、单个 `GET /product/read/{document_id}` 端点和隔离合成 PostgreSQL 仓储；不是生产部署，也不是完整 Business API。
> 3. **Ds Bit Admin 内部适配器**（`DSB-T3: admin/src/dsbit_admin/app.py` 的 `/api/business-api/*`）：仅供 Admin 本地协调/预览，不是对外 Business API，不代表上游已联通。
>
> 本报告不把三者混写；任何“已实现”仅指源码事实，不代表已冻结契约、已生产部署或已授权对外调用。

## 1. 结论先行（直接回答验收问题）

1. **Morrishk 当前不能通过“已批准/已冻结 Business API”读取真实产品主档。** 原因是双重的：
   - Ds Bit 侧没有已冻结的外部 Business API 契约，也没有可对外使用的生产 API 部署；候选 v1 明确为 `CANDIDATE_NOT_FROZEN`；Session B 的 75 个 Scope×Endpoint 组合中，`CONFIRMED_AUTHORIZATION=0/75`、正式可执行授权 `0/75`。
   - Morrishk 侧没有 OAuth Client Credentials 客户端、Token 缓存、真实 HTTP Client 或真实 Provider；`service/dsbit/DisabledDsBitProductProvider.php` 是唯一实现，调用即失败；选择 `dsbit` 或打开真实读取开关即 fail-closed。
2. **当前实际存在的 Ds Bit `product.read` 实现只有一个操作**：`GET /product/read/{document_id}`，返回单文档级别的 8 字段产品视图；没有 `/products/search`、没有列表、没有分页、没有按 `product_business_key` 查询、没有 `/products/{pbk}/evidence`、没有版本/发布状态/分类 API，也没有 Token 端点。
3. **当前没有 `evidence.read` 实现。** 代码中的 `ProductReadRepository` 文档明确把 `evidence.read`、batch/list 和 write 操作排除在范围之外；候选设计中对应的是 `product.evidence.read` scope 下的 `GET /products/{product_business_key}/evidence`，仍为 `PROPOSED/CANDIDATE_NOT_FROZEN`。Admin 里的 Evidence 读取只是内部 Parser Run 查看接口，不是外部 Business API。
4. **OAuth / Realm / Audience / Scope 现状**：
   - 实际 `product.read` 服务：`REALM = "dsbit-business-api"`、JWT `AUDIENCE = "dsbit-business-api"`、必需 scope `product.read`；采用 RS256 JWT + JWKS，issuer 来自环境变量，绑定 `127.0.0.1`。**仓库内没有 Client Credentials Token 端点，也没有 Keycloak 连接/客户端密钥；** 它依赖外部 issuer 的 JWT。
   - Ds Bit Admin：认证是本地测试身份 + `local_simulated_oidc` 模拟授权码流程；代码注释明确“No Keycloak connection, client secret or disk key exists”。不能把 Admin 本地登录误认为真实 Keycloak OIDC 已联通。[DSB-T3: `admin/src/dsbit_admin/auth.py:1-10,80-130`；`app.py:92-123,209-255`]
   - 候选 v1 设计：提出 OAuth2 Client Credentials、统一 Token 端点、按 `audience` 区分资源、5 个 scope、Morrishk 最小 scope 集；均为设计提案，未冻结、未实现。[REVIEW-HEAD: `12_dsbit_business_api_integration_design/Ds Bit ↔ Morrishk Business API Integration Design v1.md:327-454`]
5. **“已实现产品读取接口”与“已实现 Evidence 读取接口”分开看**：
   - 外部产品读取：仅本地 `GET /product/read/{document_id}`（隔离合成数据库）；无外部 Evidence 读取。
   - Ds Bit Admin 内部：有 `/api/products` 产品主档 CRUD/生命周期、`/api/documents`、`/api/artifacts`、`/api/parser-runs`、`/api/parser-runs/{id}/results`、`/api/parser-runs/{id}/evidence/{evidence_id}`、`/api/parser-runs/{id}/reviews` 等；这些是后台内部管理接口，不是给 Morrishk 的 Business API。

## 2. 候选设计：契约状态与范围（未冻结，不代表已实现）

### 2.1 状态与约束

- 候选契约文件 `API_CONTRACT_CANDIDATE_v1.md` 状态明确为 **`CANDIDATE_NOT_FROZEN`（候选，未冻结，未获批实现）**；文档声明“不是冻结契约、不是生产实现、不是部署或凭证签发”，并说明机器可读稿 `x-contract-status` 必须保持 `CANDIDATE_NOT_FROZEN` 直到独立冻结记录签发。[REVIEW-HEAD: `12_dsbit_business_api_integration_design/API_CONTRACT_CANDIDATE_v1.md:1-19,37-45`]
- 候选范围：12 个 `V1_REQUIRED` 唯一路径 + `POST /oauth/token`，共 13 个必需操作；另有 3 个 `V1_OPTIONAL` 操作，合计 16 个操作；候选包含统一响应包、20 个业务错误码与 4 个错误判定维度、分页/版本/ETag/幂等/限流/弃用策略。[REVIEW-HEAD: `12_.../API_CONTRACT_CANDIDATE_v1.md:24-45,§7`]
- 候选操作表（14+ 行中核心项）：
  - `POST /oauth/token`（Client Credentials 签发 opaque Token）；
  - `GET /products/search`（需 `product.read`）；
  - `GET /products/{product_business_key}`（需 `product.read`）；
  - `GET /products/{product_business_key}/status`（需 `product.publish.read`）；
  - `GET /products/{product_business_key}/versions`（需 `product.version.read`）；
  - `GET /products/{product_business_key}/evidence`（需 `product.evidence.read`）；
  - `GET /products/{product_business_key}/categories`、`/taxonomies*`、`/categories*`（需 `product.category.read` 等）；
  - 3 个可选操作。[REVIEW-HEAD: `12_.../API_CONTRACT_CANDIDATE_v1.md:190-203`]
- 候选设计中的 OAuth：OAuth 2.0 Client Credentials Grant（RFC 6749 §4.4）；同一 Token 端点/Scope 注册表，以 `audience` 区分资源；Scope 表包含 `product.read`、`product.evidence.read`、`product.version.read`、`product.publish.read`、`product.category.read` 等；Morrishk 站点同步建议最小授权 `product.read product.category.read product.evidence.read product.version.read`；缺 scope 返回 403 且不静默降级。[REVIEW-HEAD: `12_.../Ds Bit ↔ Morrishk Business API Integration Design v1.md:327-342,399-454`]
- **没有“已确认”的授权**：75 个 Scope×Endpoint 组合的授权统计为 `CANDIDATE_AUTHORIZATION=75/75`、`CONFIRMED_AUTHORIZATION=0/75`、正式可执行授权 `0/75`；R-OA-05 仍 `PROPOSED`；SA-1 未发生。[REVIEW-HEAD: `27_sessionb_phase3_freeze_signoff_readiness/SCOPE_AUTHORIZATION_READINESS.md:1-55`]
- 候选阶段二矩阵中存在大量 `BLOCKED_BY_DECISION`（如 DIFF-CONTRACT-03、DIFF-CONTRACT-01、DIFF-MOCK-05、B5、B6、B8、P0-5、P0-7、IQ-08 等），说明连候选语义也尚未闭合，不得据此写接口实现或冻结契约。[REVIEW-HEAD: `26_sessionb_phase2_isolated_api_plan/API_OPERATION_TEST_MATRIX.md:7-8,25,37-40,52-66,91-92`]

### 2.2 与当前实现的关键分歧（必须在 Owner 决策中解决）

| 维度 | 候选 v1 设计 | 当前本地 `product.read` 实现（v3/v4） | 证据 |
|---|---|---|---|
| Token 形态与签发 | OAuth2 Client Credentials；`POST /oauth/token` 签发 opaque Token；client_secret_basic | 无 Token 端点；只校验外部 issuer 的 RS256 JWT + JWKS；仓库内无签发、无密钥/客户端注册 | [REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-202`；`Ds Bit...md:431-454`]；[DSB-T3: `src/icpdf/api/handlers.py:560`；`auth.py:37-46`；`jwt_verifier.py:33-34,263-415`；`server.py:1-45`] |
| 端点范围 | 搜索/列表分页/详情/状态/版本/Evidence/分类/树/Token 等 16 操作 | 仅 `GET /product/read/{document_id}` 一个操作；无 search/list/pagination/evidence/version/status/taxonomy | [DSB-T3: `src/icpdf/api/handlers.py:560-561`；`repository.py:60-70`] |
| 产品入参 | `product_business_key`、`mpn`、`brand`、`cursor` 等 | `document_id` 路径参数；没有按 pbk/MPN/品牌查询 | [DSB-T3: `handlers.py:560-561`] |
| 响应体 | 统一响应包 + 业务数据 + 分页/版本/ETag | `ProductReadResponse` 仅 8 字段：`uid, pbk1, brand, mpn, identity_status, document_id, document_version, normalizer_version`；无参数、无 Evidence、无生命周期字段 | [DSB-T3: `src/icpdf/api/models.py:57-95`] |
| 未找到语义 | `404/40401 PRODUCT_NOT_FOUND` | 文档声明 D-28：`ProductNotFoundError` 返回固定 `403`（existence-hiding），不是 404 | [REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:252-264`]；[DSB-T3: `src/icpdf/api/handlers.py:20-33`；`repository.py:31-35`] |
| 错误码 | 20 个业务错误码 | 仅 4 个契约错误码：`INVALID_REQUEST`(400)、`MISSING_CREDENTIALS`(401)、`INVALID_TOKEN`(401)、`FORBIDDEN`(403)；500 为空体 | [DSB-T3: `src/icpdf/api/models.py:112-146`；`handlers.py:20-33,247-300`] |
| Evidence | `/products/{pbk}/evidence`，需 `product.evidence.read` | 明确排除 evidence.read；无路由/scope | [DSB-T3: `src/icpdf/api/repository.py:66-70`] |
| 受众/Realm | 设计提出按 audience 区分资源；候选未冻结 | 常量固定：`REALM="dsbit-business-api"`、`AUDIENCE="dsbit-business-api"`、路由 scope `product.read` | [DSB-T3: `src/icpdf/api/auth.py:37-46`；`jwt_verifier.py:33-34`] |

## 3. 当前本地 `product.read` 实现（源码事实）

### 3.1 路由、认证与配置

| 项目 | 实现事实 | 证据 |
|---|---|---|
| 唯一业务路由 | `@router.get("/product/read/{document_id}") async def read_product(...)`；`handlers.py` 未见其他 `@router` 路由 | [DSB-T3: `src/icpdf/api/handlers.py:560-561`；路由列表仅此一条] |
| 认证方式 | RS256 JWT；校验 `alg=RS256`、issuer、audience、`exp/iat/nbf`、`azp` 等；JWKS URL 由 issuer 推导，仅 HTTPS（loopback 例外） | [DSB-T3: `src/icpdf/api/jwt_verifier.py:1-11,33-34,73-109,263-415`] |
| Issuer / Audience / Realm / Scope | issuer 来自环境变量 `ICPDF_PRODUCT_READ_ISSUER`；`AUDIENCE="dsbit-business-api"`；`REALM="dsbit-business-api"`；`PRODUCT_READ_SCOPE="product.read"`；`scope` 缺失/不含 `product.read` 则 403 | [DSB-T3: `src/icpdf/api/config.py:12-30`；`auth.py:37-46`；`jwt_verifier.py:33-34`；`handlers.py:528-541,626-630`] |
| 绑定与部署边界 | 强制 `host=127.0.0.1`；要求 issuer、database_url、audit_log 环境变量，缺失 fail-closed；`server.py` 明确“isolated local verification / not a production deployment” | [DSB-T3: `src/icpdf/api/config.py:12-30,52-76`；`server.py:1-45`] |
| 数据仓储 | `PostgresProductReadRepository` 只读隔离的、合成测试专用 PostgreSQL schema `product_read`（`product_documents/product_identities` 与 `pending_product_records` 表）；`repository.py` 声明不是生产存储、不连接生产或 Morrishk 数据 | [DSB-T3: `src/icpdf/api/postgres_repository.py:1-6,28-51,62-84,103-146`；`repository.py:1-17`] |
| 响应字段 | 8 字段；`uid/pbk1` 只有在 `brand_status=CONFIRMED` 且 `mpn_status=CONFIRMED` 时才允许非 null；`document_version` 永远存在，可为 null；无 `lifecycle_status` | [DSB-T3: `src/icpdf/api/models.py:57-95,102-109`] |
| 错误响应 | 400/401/403 共享 `{error:{code,message,correlation_id}}` 闭合结构；403(a) scope 不足、403(b) 资源不可见；500 不返回契约体（空体） | [DSB-T3: `src/icpdf/api/models.py:112-146`；`handlers.py:20-33,247-300,589-737`] |
| Correlation ID | 每次请求生成 `uuid4()` `correlation_id`；写入错误体与审计；`handlers.py` 未见 `X-Correlation-ID` 响应头设置 | [DSB-T3: `src/icpdf/api/handlers.py:562,586-748`；错误模型 `models.py:132-144`] |
| Token 端点 | 不存在；无 client credentials 签发/刷新实现 | [DSB-T3: `src/icpdf/api/handlers.py` 路由清单；`server.py:24-45`] |

### 3.2 范围边界与当前数据状态

- `repository.py` 明确：`ProductReadRepository` 只定义一个读操作；`evidence.read`、batch/list 与写操作“out of scope and must not be added here”。[DSB-T3: `src/icpdf/api/repository.py:60-70`]
- 当前真实本地 data：隔离 `icpdf_wp02_test` 合成 data；`ProductReadResponse` 的 `uid/pbk1=null` 约束保证未双确认身份不会伪造业务键；这不是 Ds Bit Admin 的 `dsbit_admin_local` 产品主档库，也不是正式产品数据。[DSB-T3: `repository.py:1-17`；`postgres_repository.py:1-6,62-84`；`models.py:102-109`]
- 截至上一工单验收，`dsbit_admin_local` 的 `products=0`、`product_identities=0`、`product_documents=0`、`publications=0`；`documents=2`、`parser_runs=2`、`audit_events≈693`；migration 为 `0002/0003`。这是 Admin 主档库状态，不是 `product.read` 的 `icpdf_wp02_test` 库状态。[CHAT-PREV: `wo_admin_pg_startup_verify_20261228/WORK_ORDER_EXECUTION_REPORT.md:26-36`；`POSTGRESQL_READONLY_CHECK.md`]

## 4. Ds Bit Admin 内部 API（非对外 Business API）

### 4.1 路由总览（按能力分组）

`DSB-T3` 的 `app.py` 注册了以下路由（均为 Admin 本地服务内部接口）：[DSB-T3: `admin/src/dsbit_admin/app.py:201-596`]

| 能力域 | 路由 | 说明 |
|---|---|---|
| 健康/元信息/配置 | `GET /api/health`、`/api/meta`、`/api/config`、`/api/dashboard` | 本地状态与配置 |
| 本地认证/会话 | `GET /api/auth/local/test-users`、`POST /api/auth/local-login`、`GET /api/auth/oidc/login-url`、`POST /api/auth/local/simulate-oidc-code`、`POST /api/auth/oidc/callback`、`GET /api/auth/me`、`POST /api/auth/logout`、`GET /api/auth/sessions` | 本地测试身份 + 模拟 OIDC 授权码；非真实 Keycloak |
| 用户/角色 | `GET/POST /api/users`、`POST /api/users/{id}/active`、`POST /api/users/{id}/roles` | R1 用户管理；R3/R4 分离规则在权限层校验 |
| 产品主档 | `GET/POST /api/products`、`GET/PATCH /api/products/{id}`、`POST /api/products/{id}/actions/{action}`、`POST /api/products/{id}/links`、`POST /api/products/{id}/unlink` | 产品草稿/生命周期/文档关联；产品记录不含品牌/MPN/参数细节（见下） |
| 身份 | `GET /api/identities`、`POST /api/products/{id}/identity/submit`、`/api/identities/{id}/supplement-brand|confirm|reject|flag-conflict|adjudicate` | MPN/Brand 身份确认与冲突裁决 |
| 文档/版本 | `GET/POST /api/documents`、`GET /api/documents/trace`、`POST /api/documents/{id}/versions`、`POST /api/documents/{id}/versions/{vid}/state`、`POST .../source-pdf` | 文档元数据/版本状态/原始 PDF 上传（单文件）；无 `/evidence` |
| 产物/追溯 | `GET /api/documents/{id}/versions/{vid}/artifacts`、`/api/artifacts/trace`、`/api/artifacts/{id}`、`/verify`、`/content`、`POST /api/admin/stage-b1/import` | 六类产物登记/校验/内容读取/历史 Stage B-1 包导入 |
| Parser Run | `GET /api/parser-runs`、`POST /api/documents/{id}/versions/{vid}/parser-runs`（202）、`GET /api/parser-runs/{id}`、`/results`、`/evidence/{evidence_id}`、`GET/POST /api/parser-runs/{id}/reviews` | 单 PDF 启动/结果/Evidence 内部查看/人工审核记录；无批量 |
| 对账/审计 | `GET /api/reconciliation`、`POST /api/reconciliation/{task_id}/resolve`、`GET /api/audit` | 产品发布同步对账与审计 |
| Business API 内部适配 | `GET /api/business-api/product-read/{document_id}`、`GET /api/business-api/search-preview` | 本地适配器/本地投影预览；不是外部公共 API |

### 4.2 Admin 内部 Business API 适配器的事实边界

- `/api/business-api/product-read/{document_id}` 调用 `ProductReadAdapter`；默认 transport 是 `_UnconfiguredTransport()`，因此未注入测试 transport 时 fail-closed；路由注释明确“W8 adapter inspection (local coordination boundary, not an external public API)”且返回 note “仅为契约适配，不代表真实上游已联通”。[DSB-T3: `admin/src/dsbit_admin/app.py:138-145,563-573`；`business_api.py:128-172`]
- `/api/business-api/search-preview` 返回 `local_public_projection_items` 与 `upstream_query_mapping`；明确 `local_only_notice`：“本地投影预览；候选 v1 搜索契约未冻结，不代表真实 Business API 已联通”。[DSB-T3: `admin/src/dsbit_admin/app.py:574-588`]
- `LocalPublicProjection` 是进程内内存对象，仅作本地合成 Business API sink；发布动作写入它，测试注入失败用于对账，不是外部持久公开 API。[DSB-T3: `admin/src/dsbit_admin/business_api.py:346-404`]

### 4.3 Admin 认证、角色与请求追踪

- 认证：`OIDC integration boundary` 文档说明本地开发用 per-process HMAC 签名和模拟授权码，无 Keycloak 连接、无 client secret、无磁盘密钥；`app.py` 的 `/api/auth/oidc/login-url` 返回 `mode: "local_simulated_oidc"`。[DSB-T3: `admin/src/dsbit_admin/auth.py:1-10,80-130`；`app.py:227-238`]
- 角色：`RoleId` 定义 R1 系统管理员、R2 产品管理员、R3 产品审核员、R4 发布管理员、R5 只读人员；`permissions.py` 给出权限→角色矩阵，并强制 R3/R4 不默认合并在同一账号。[DSB-T3: `admin/src/dsbit_admin/enums.py:8-13`；`permissions.py:11-103`]
- 请求关联：中间件生成 `REQ-...` 并设置响应头 `X-Request-Id`；错误体 `AdminError.to_envelope(request_id)` 带 `request_id`。[DSB-T3: `admin/src/dsbit_admin/app.py:155-158`；`errors.py:8-42`]
- 当前 Admin API 没有任何“对外 Business API”的 OAuth Scope 校验；R1–R5 是后台会话/角色权限，不是 OAuth Client Credentials scope。不要把 Admin R3 `review.act` 与候选 `product.evidence.read` scope 混为一谈。

## 5. Morrishk 侧当前 API 集成能力

| 项目 | 事实 | 证据 |
|---|---|---|
| 是否实现 Ds Bit Client | 否；`service/dsbit/` 只有 `DsBitProductProvider` 接口和 `DisabledDsBitProductProvider`；无 HTTP Client、无 OAuth Token 获取/缓存、无 Keycloak 配置 | [MR-REV1: `service/dsbit/DsBitProductProvider.php:10-17`；`service/dsbit/DisabledDsBitProductProvider.php:10-14`] |
| 旧读取服务装配 | `ProductServiceFactory` 在 `productDataProvider != "mock"` 或 `dsbitReadEnabledFlag=true` 时标记 `providerBlocked=true`，不构造 Mock 仓储替代；正常 mock 模式也只装配 `MockProductViewRepository` | [MR-REV1: `service/products/ProductServiceFactory.php:18-43`] |
| 新查询服务装配 | `config/api.php` 的 `productQueryProvider` 直接 `new MockProductQueryProvider(...)`；`productQueryService` 绑定它；无真实 Provider 注入路径 | [MR-REV1: `config/api.php:94-98`] |
| API 契约 | 旧 `docs/phase1/03-api-contract.yaml` 未改；新增本地 `/products/query`、`/products/detail/<key>` 的 `API_CONTRACT_LOCAL.md` 明确“非冻结契约、非 candidate-v1 OpenAPI 替代” | [MR-DOCS: `API_CONTRACT_LOCAL.md:3-4`] |
| Evidence 能力 | 无 `/evidence` 路由、无 evidence 读取函数、无 scope 配置 | [MR-DOCS: `IMPLEMENTATION_REPORT.md:14,18-22`；MR-REV1: `controllers/api/v1` 文件清单无 evidence 控制器] |
| OAuth/Scope 配置 | 无 Ds Bit OAuth client_id/client_secret/token endpoint 配置；`.env.example` 只有 `API_MODE/API_BASE_URL/API_TIMEOUT_MS` | [MR-REV1: `frontend/.env.example:9-15`] |

## 6. 已实现 / 缺失 API 能力清单

### 6.1 已实现（源码存在，非生产承诺）

| 能力 | 位置 | 数据/部署性质 |
|---|---|---|
| 单文档 `product.read` | `DSB-T3: src/icpdf/api/handlers.py:560` | 隔离合成 DB、loopback、RS256 JWT；无搜索/列表/Evidence/版本/Token |
| Admin 产品主档 CRUD + 生命周期 | `DSB-T3: admin/src/dsbit_admin/app.py:311-358`；`service.py:3169-3300` | 本地 `dsbit_admin_local` PG；当前 products=0 |
| Admin 身份确认/冲突裁决 | `app.py:359-388`；`permissions.py:38-60` | R2 提交/标记，R3 确认/裁决 |
| Admin 文档/版本/原始 PDF 上传 | `app.py:390-440`；`service.py:925-1020,1296-1345` | 单文档登记/单文件上传；上传需 `doc.manage` 且 SHA 必须匹配版本声明 |
| Admin 单 PDF Parser Run/结果/Evidence 内部读取/审核记录 | `app.py:485-532`；`service.py:1841-1935,2930-3048` | 单 PDF 子进程；R3 审核只追加记录，`auto_published=false` |
| Admin 产物登记/校验/追溯 | `app.py:448-483`；`artifact_storage.py` | 六类产物（SOURCE_PDF/DERIVED_PDF/PARSE_JSON/PARSE_PARQUET/QC_REPORT/RUN_MANIFEST） |
| Admin 本地投影预览 | `app.py:574-588` | 本地内存合成，不是外部 API |

### 6.2 缺失（对 Morrishk 目标链路为阻断或待决策）

| 缺失能力 | 影响 | 当前状态/依据 |
|---|---|---|
| 已冻结的外部 Business API 契约 | Morrishk 无法按稳定契约实现 | 候选 `CANDIDATE_NOT_FROZEN`；Session B `CONFIRMED_AUTHORIZATION=0/75` |
| OAuth Client Credentials Token 端点 / 真实 Keycloak 客户端 | 无法获取/验证外部访问令牌 | 实际 `src/icpdf/api` 无 Token 路由；仓库无 Keycloak 连接；Admin 只是模拟 OIDC |
| 产品搜索/列表/分页 API | 前台产品目录/搜索无法读真实数据 | 实际 `product.read` 仅 `document_id` 单查 |
| 按 `product_business_key` 或 MPN+Brand 详情 API | 无法从 Morrishk 业务键/SEO 路由定位产品 | 候选有此设计，但未实现/未冻结 |
| Evidence 外部读取（`product.evidence.read` 或工作单所称 `evidence.read`） | 无法在前台展示来源与 Evidence | 实际无路由；`repository.py:66-70` 明确不在范围 |
| 版本/发布状态/分类/ taxonomy API | 无法做版本、发布门禁、分类同步 | 候选设计列出，未实现 |
| 统一错误码/分页/ETag/限流/幂等 | 两侧错误与缓存语义不一致 | 候选未冻结；实际仅有 4 错误码 |
| 正式产品参数/Evidence 审批后的发布投影 API | 候选/审核结果不能对外可见 | 正式参数模型不存在；`auto_published=false`；详见 `DSBIT_PDF_PIPELINE_AUDIT.md` |
| 生产部署/真实数据/密钥管理 | 不能宣称生产可用 | `src/icpdf/api` 明确 local-only；Admin 本地 `dsbit_admin_local` |

## 7. 对验收问题的直接回答（API 部分）

- **哪些产品读取和 Evidence 读取接口已经实现？**
  - 对外候选层面：`product.read` 仅有本地 `GET /product/read/{document_id}`；`evidence.read`（候选命名 `product.evidence.read`）未实现。
  - Ds Bit Admin 内部：`/api/products`、`/api/documents`、`/api/parser-runs`、`/api/parser-runs/{id}/results`、`/api/parser-runs/{id}/evidence/{evidence_id}`、`/api/artifacts/*` 已实现；仅后台会话/角色访问，不是 Morrishk 可调用的 Business API。
- **Morrishk 能否通过已批准 API 读取真实产品主档？** 不能；无已批准/冻结 API，且 Morrishk 无真实 OAuth Client/Provider；当前可运行的是独立 Mock 闭环。
- **是否有 OAuth Client Credentials / Realm / Audience / Scope 已实现？** 实际 `product.read` 仅实现了 RS 侧 JWT 校验（RS256、JWKS、固定 Audience/Realm `dsbit-business-api`、scope `product.read`）；未实现 Token 签发和真实 Keycloak 客户端；候选 Client Credentials/5 scope 设计未冻结。
- **是否需要修改 Scope/ACL/OAuth 才能推进？** 是，但本工单**不授权**修改；必须先由 Owner 做契约与授权决策，见 `RISKS_AND_OWNER_DECISIONS.md` 与 `IMPLEMENTATION_WORK_ORDER_PLAN.md`。

## 8. 未验证事项与披露

1. 本次未启动 `src/icpdf/api` 本地服务、未连接 `icpdf_wp02_test` 或 `dsbit_admin_local` 做新查询；API 实现事实来自固定提交源码和上一工单已验证报告。
2. 本次未检查本地 Keycloak 进程/Realm 实际状态；只确认 Ds Bit 仓库内没有真实 Keycloak 连接、客户端密钥或 Token 端点。单独的 Keycloak 部署工单状态不得外推为本 API 已联通。
3. 候选 v1/v1.1 文档中的 scope 名称以原文为准；本工作单使用 `evidence.read` 作为能力称谓，实际候选命名是 `product.evidence.read`，不存在可直接调用的 `evidence.read` 路由。
4. 本报告没有把候选设计中的分页、ETag、统一响应包、20 错误码或 5 scope 写成已实现或已冻结契约。