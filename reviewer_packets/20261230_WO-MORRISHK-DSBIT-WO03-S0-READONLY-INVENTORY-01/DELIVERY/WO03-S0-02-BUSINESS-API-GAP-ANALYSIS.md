# WO03-S0-02 — Ds Bit Business API 现状与差距分析

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO03-S0-02-BUSINESS-API-GAP-ANALYSIS.md` |
| 执行工单 | `WO-MORRISHK-DSBIT-WO03-S0`（只读技术盘点） |
| 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（仅 S0；WO-03 整体仍 `PROPOSED_NOT_APPROVED`） |
| 判断基准 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`） |
| 检查日期 | 2026-12-30（Asia/Shanghai） |
| 检查环境 | Ds Bit 源码 `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`；只读源码/配置；未启动或修改任何服务，未调用写接口 |
| 结论性质 | 现状与 R03 差距清单；不构成合同修改或实施授权 |

## 1. 现有 Business API 路由与实现

源码入口：`src/icpdf/api/app.py` 的 `create_app()` 只注册 `handlers.router`。全路由扫描显示当前仅有 1 条业务路由：

| Method / Path | 处理器 | 必需 Scope | 说明 |
|---|---|---|---|
| `GET /product/read/{document_id}` | `handlers.read_product`（`handlers.py:560`） | `product.read`（精确匹配，常量 `PRODUCT_READ_SCOPE`） | 单文档读取；v4 冻结语义 |

- 没有 `/products`、`/products/{key}`、`/products/{key}/documents`、`/documents/{id}/versions` 任一路由；API-01～API-04 均为 `NOT_IMPLEMENTED`。
- `app.py` 无默认 repository/verifier；真实本地入口 `server.py` 注入 Q10d verifier、PostgreSQL `product_read` repository 和 JSONL 审计 sink，绑定 `127.0.0.1`。
- 响应模型 `models.ProductReadResponse` 为固定 8 字段：`uid`、`pbk1`、`brand`、`mpn`、`identity_status`、`document_id`、`document_version`、`normalizer_version`。`identity_status` 是 `brand_status`（`CONFIRMED`/`PENDING_BRAND`）与 `mpn_status`（`CONFIRMED`/`PENDING`）两独立维度；`uid`/`pbk1` 仅在双 CONFIRMED 时可非空。`document_version` 可空但必须存在。`lifecycle_status` 明确不返回。
- 数据访问：`ProductReadRepository.get_by_document_id()`；真实实现为 `postgres_repository.py`，读取隔离数据库 `icpdf_wp02_test` 的 `product_read.product_identities` 与 `product_read.product_documents`。**与 `dsbit_admin` 数据域无桥接**。
- v4 分页/筛选：无列表端点，因此没有分页、筛选、cursor 参数校验；仅路径参数 `document_id` 直接传入 repository。
- 请求形状分类由 `auth.py:classify_auth_request` 完成（400/401 判定顺序在认证与 scope 前）。

## 2. 认证、授权与错误处理现状

### 2.1 认证与 Scope

- 验证器：`icpdf.api.jwt_verifier.JwtTokenVerifier`，按 Q10d：RS256、RSA ≥2048、严格 `kid`、JWKS 60s 缓存/30s 刷新冷却/单飞/3s 总超时、禁重定向、未知 `kid` 受控刷新。
- Claims 校验（`jwt_verifier.py:376-425`）：精确 issuer；audience 必须为字符串 `dsbit-business-api` 或列表包含它；严格 `exp/iat/nbf`（0 skew）；Token 生命周期 ≤300s；`azp` 必填且作为 `VerifiedCaller.client_id`；`scope` 为空格分隔字符串，缺失则空集合。
- Scope 校验：`PRODUCT_READ_SCOPE="product.read"`，精确集合成员判断；缺 Scope 抛 `_ScopeInsufficientError` → 403(a)，附固定 `WWW-Authenticate: Bearer realm="dsbit-business-api", error="insufficient_scope", ..., scope="product.read"`。
- 对象不存在/不可见：repository 抛 `ProductNotFoundError` → 403(b) `FORBIDDEN`、无 challenge。
- 认证/Scope/对象判定顺序：请求形状 → L1 认证 → L2 Scope → repository 获取 → L3 资源；401/403(a) 不因资源是否存在而变化。
- **F-03 缺口**：现有 `VerifiedCaller` 只保存 `client_id=azp` 与 `scopes`，没有客户端用途注册表/服务端 allowlist，没有 `include_history`、`caller_purpose`、Admin BFF 独立 Client 判定逻辑。v4 只需 `product.read`，不能用于 v1 端点。
- **v4 与 v1 隔离**：当前 scope 集合只认 `product.read`；新增 `product.catalog.read`、`product.document.read` 尚未出现在任何代码/配置中，也不存在路由隔离机制（因为 v1 路由尚未存在）。实施时必须保持 v4 路径、字段、Scope、错误语义不变。

### 2.2 错误 envelope 与 correlation_id

现状（`handlers.py:270-316, 591-772`）：

| 场景 | 现状 HTTP/body | R03 要求 | 差距 |
|---|---|---|---|
| 请求形状错误 | 400 `{"error":{"code":"INVALID_REQUEST","message":...,"correlation_id":uuid}}` + challenge | 400 `INVALID_REQUEST` + `correlation_id` | 基本符合；v1 需复刻统一 envelope |
| 缺凭证 | 401 `MISSING_CREDENTIALS` envelope + challenge | 401 `MISSING_CREDENTIALS` | 基本符合 |
| Token 无效 | 401 `INVALID_TOKEN` envelope + challenge | 401 `INVALID_TOKEN` | 基本符合 |
| Scope 不足 | 403 `FORBIDDEN` envelope + `insufficient_scope` challenge（403(a)） | 403(a) 同 | 基本符合；新 Scope 需按端点映射 |
| 资源不存在/不可见 | 403 `FORBIDDEN` envelope，无 challenge（403(b)） | 403(b) 同；内部审计需区分不存在的具体原因 | 对外符合；内部区分已有 `resource_not_found` 与 `insufficient_scope`，但 v1 还需对象级不可见原因细分 |
| 路由不存在 | FastAPI 默认 404（未自定义 envelope） | 404 `ROUTE_NOT_FOUND` + `correlation_id` | 缺失 |
| 服务内部错误 | **HTTP 500 空 body**（`Response(status_code=500)`），无 envelope/无 correlation_id | 500 `INTERNAL_ERROR`，非空 body 且含 `correlation_id`，不泄露内部信息 | 明确不符合 R03 D-14 |
| 依赖/投影/DB 不可用 | 各类异常落入 500 空 body；JWKS 不可用也是内部异常→500 空 body | 503 `DEPENDENCY_UNAVAILABLE` | 缺失 |
| 上游超时 | 无独立映射（JWKS 3s 超时被归为 JWKS 不可用） | 504 `UPSTREAM_TIMEOUT` | 缺失 |

- 现有 `ErrorDetail.code` 是封闭四值 Literal（`FORBIDDEN/MISSING_CREDENTIALS/INVALID_TOKEN/INVALID_REQUEST`），代码注释明确“不加入 INTERNAL_ERROR”。R03 需要扩展错误码集合到 `ROUTE_NOT_FOUND/INTERNAL_ERROR/DEPENDENCY_UNAVAILABLE/UPSTREAM_TIMEOUT`，但不能改变 v4 已冻结响应，因此应在新 v1 路由层独立建模或版本化处理器，避免修改 v4 的封闭模型语义。
- correlation_id 现状为每个请求 `uuid.uuid4()`；成功与失败均写审计（可配置 sink）；成功读取要求审计 sink 写入成功后才返回 200，否则 500 空 body。

### 2.3 版本隔离要求

- 代码结构没有“v1/v4 路由命名空间”或独立 FastAPI router；目前只有单 router。实施时需新增独立 v1 路由模块/独立合同模型/独立 scope 常量，并显式保持 v4 `GET /product/read/{document_id}` 路径、字段、错误体、Scope 不变。
- v4 数据域 `product_read` 与 Admin 域 `dsbit_admin` 完全分离；R03 明确不得把 v4 `uid/pbk1` 当 `product_business_key`，不得强行合并数据域。当前两者之间无桥接（`NOT_GRANTED` 未实施）。

## 3. API-01～API-04 差异矩阵

| 合同项 | R03 要求 | 当前实现 | 差距状态 |
|---|---|---|---|
| API-01 `GET /products` | 列表/筛选（`mpn`/`brand` 可选精确匹配）、cursor 分页、Scope `product.catalog.read`、10 字段产品投影、`page` 对象、无 total | 不存在 | `NOT_IMPLEMENTED`；需新路由、查询服务/投影、分页游标绑定、参数校验 |
| API-02 `GET /products/{product_business_key}` | 单个产品详情，路径严格 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`；同 API-01 item 字段；合法但不存在/不可见 403(b) | 不存在 | `NOT_IMPLEMENTED`；需格式校验、按 PBK 查询、统一 403(b) |
| API-03 `GET /products/{product_business_key}/documents` | 关联文档列表；`role` 过滤、cursor；`current_version` 仅当前有效版本；Scope `product.document.read`；不返回 F-01/F-02 字段 | 不存在 | `NOT_IMPLEMENTED`；需 join 关联/当前版本、PRIMARY 唯一性校验、当前无效时 503 |
| API-04 `GET /documents/{document_id}/versions` | 版本列表；默认仅当前有效版本（0/1 项）；`include_history=true` 仅独立 Admin BFF allowlist Client；排序 `is_current DESC, registered_at DESC, version_id DESC`；Scope `product.document.read`；不返回 `file_sha256`/解析/QC | 不存在 | `NOT_IMPLEMENTED`；需版本投影、映射 `ARCHIVED`→五值+`is_archived`、F-03 调用方判定 |
| Scope 映射 | API-01/02 `product.catalog.read`；API-03/04 `product.document.read`；v4 `product.read` 不可调用 v1，缺 v1 scope 返回 403(a)+challenge | 仅 `product.read`；无新 Scope | `NOT_IMPLEMENTED` |
| 统一错误 | 400/401/403(a)/403(b)/404/500/503/504 全部固定 envelope + `correlation_id`；403(a)/403(b) 内部可区分 | 400/401/403 基本有；404 默认 body；500 空 body；503/504 无映射 | `PARTIAL`，需 v1 独立错误层 |
| 分页/游标 | 无 total；limit 默认 20，1–50；cursor opaque 且绑定过滤/排序；非法参数 400 | 无 | `NOT_IMPLEMENTED` |
| 数据版本/缓存 | 响应带 `data_version`（产品）或 `updated_at`；默认 `Cache-Control: private, no-store`；投影未就绪 503 不降级 | 无列表路由；v4 无 `data_version` | `NOT_IMPLEMENTED` |
| F-03 历史视图 | Admin BFF 独立 Client + 服务端 allowlist；前台 `include_history=true` 403(b) 无 challenge；普通 Token 无 Client claim 401 | 无 Client 用途、无 allowlist、无历史参数 | `NOT_IMPLEMENTED` |
| F-01/F-02 字段排除 | API-01～04 不出现 `current_parser_run_id/parse_status/qc_status/file_sha256` 等 | v4 响应已有 `document_version`、`uid/pbk1` 等；尚无 v1 | 实施时需以独立 DTO 白名单强制排除 |
| 参数校验 | 未知/重复 query、非法 enum/boolean、坏 cursor、malformed key 均 400 `INVALID_REQUEST` | v4 无 query 参数层；`auth.classify_auth_request` 只处理认证请求形状 | `NOT_IMPLEMENTED` |
| 缓存头 | `Cache-Control: private, no-store` | 未见 `Cache-Control` 设置（v4 局部入口未显式返回） | 实施时补齐并测试 |
| 可观测审计 | 成功与关键错误 fail-closed；内部区分 403(a)/403(b) | v4 已有 JSONL 审计与 `caller_client_id`；错误原因覆盖有限，v1 需扩展 | 可复用部分基础，需扩展 |

## 4. 建议实施边界（非本次实施）

1. 新 v1 路由/模型/服务与 v4 物理隔离，禁止复用 `ProductReadResponse` 或扩展其封闭 `ErrorDetail`；保留 v4 全部行为不变。
2. 先实现统一错误中间件/响应构造器覆盖 400/401/403a/403b/404/500/503/504，所有响应含 `correlation_id`，500 必须非空且脱敏。
3. 以 R03 白名单 DTO 为唯一边界，不可直接序列化 Admin Pydantic/ORM 对象；字段排除（F-01/F-02/C-01）用测试断言锁定。
4. 分页 cursor 需带过滤/排序绑定与不透明签名/编码；不得返回 `total`；limit 1–50。
5. 本次 S0 未修改任何代码/配置/数据库，以上均为后续 S1/S2 获得独立授权后的实施建议。

## 5. 结论

现有 Ds Bit Business API 仅为冻结的 v4 单文档 `product.read` 端点，API-01～API-04 全部未实现；其认证、400/401/403(a)/403(b) 基础可借鉴，但 500 空 body、缺 404/503/504 统一 envelope、无分页/筛选/数据版本/历史 Client 判定，均与 R03 存在明确差距。v4 与新增 Business API v1 必须保持数据域、路由、DTO、错误模型与 Scope 的隔离。
