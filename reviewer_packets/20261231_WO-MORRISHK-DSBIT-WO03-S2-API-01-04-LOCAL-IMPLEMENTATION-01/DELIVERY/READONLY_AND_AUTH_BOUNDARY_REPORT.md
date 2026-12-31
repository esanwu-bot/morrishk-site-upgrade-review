# 只读与认证/授权边界报告

## 1. 源码基线与变更边界

| 项目 | 结果 |
|---|---|
| S1-A 已接受基线 | `35a8e8c6fe96869fb3b886d0abaa67945f903160`（`feat/wo-morrishk-dsbit-wo03-s1a`） |
| 本工单提交 | `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`（父 `35a8e8c...`） |
| 变更范围 | 仅新增 4 个文件；0 个既有文件修改/删除 |
| 既有内部服务层 | `admin/src/dsbit_admin/business_read/` 未被修改（S1-A 已接受 `service.py`/`models.py`/`errors.py`/`visibility.py` 等直接复用） |
| 既有 Admin 应用/认证 | 未修改 `app.py`、`auth.py`、`oidc.py` 或既有路由；本地 app 未挂载进生产 Admin 应用 |
| 既有 v4 API/Morrishk | 未修改 v4 `business_api.py`/前端/业务仓库，未 remote push/merge |

`git diff --name-status 35a8e8c...5d74446` 输出仅为：

```text
A admin/src/dsbit_admin/business_api_v1_local.py
A admin/src/dsbit_admin/business_api_v1_local_auth.py
A admin/tests/business_read/test_s2_local_api.py
A admin/tests/wo03_s2_helpers.py
```

## 2. 只读边界

- **无数据库连接**：新增模块只调用 S1-A `ProductCatalogReadService` 的只读查询方法；未导入或调用 `PostgresCatalogReader`/`psycopg` 连接、未读取 `DSBIT_V1_READ_DATABASE_URL`、未创建任何数据库连接池。
- **无写接口/写操作**：本地 app 只注册 4 个 GET 路由；测试断言路由方法集合 `<= {"GET", "HEAD"}`，服务无写方法；未执行 `INSERT/UPDATE/DELETE/DDL/GRANT/REVOKE`、迁移或回滚。
- **无数据变更证明**：`test_readonly_boundary_and_dto_field_reconciliation` 在调用 API-01～04 前后对内存 store 的 products/links/documents 完整 `model_dump(mode="json")` 快照进行相等断言，通过。
- **无外部 I/O**：未启动服务器、未访问网络、未连接真实 Ds Bit Business API、Morrishk 或 Keycloak；未部署、未开放端口。
- **配置边界**：未创建/修改真实 OAuth Client、Scope、Realm、Keycloak allowlist、`pg_hba.conf`、连接配置或数据库全局设置；本地测试仅使用内存 `BusinessReadSettings` 中的合成 allowlist 与合成 token 映射。
- **无真实凭据**：交付包不含真实凭据、Token、密码或敏感连接字符串；`LocalSyntheticTokenVerifier` 的输入为合成标签（如 `front-token`/`admin-token`），仅用于本地测试，不是可部署凭据。

## 3. 认证与授权边界（本地合成层）

| 合同要求 | 本地实现 | 验证 |
|---|---|---|
| Authorization 缺失 → 401 `MISSING_CREDENTIALS` | `business_api_v1_local._authenticate_caller` 检查 Authorization header | `test_api01_*` |
| Token 无效/格式错误/合成 token 未知/过期 → 401 `INVALID_TOKEN` | header 模式校验 + `TokenVerifier.verify` + `InvalidTokenError` handler | `test_api01/02/04_*`、`test_auth_claim_mapping_*` |
| Token 缺少可验证 Client 身份 claim → 401 `INVALID_TOKEN`（F-03） | `caller_from_verified_claims` 强制 `azp` 非空字符串；缺失抛出 `InvalidTokenError` | `test_api01_*`（`missing-azp-token`）、`test_api04_*`、`test_auth_claim_mapping_*` |
| Admin BFF 身份仅依据签名验证后 Token Client 身份 + 服务端 allowlist | `VerifiedTokenClaims` 由注入的 verifier 产出；`caller_from_verified_claims` 仅读取 verified claims 的 `azp` 与 scope，Admin 用途由 `admin_bff_client_ids` 推导；忽略自报 `role`/`purpose`/`isolation`/`is_admin_client_verified` 等 claims | `test_auth_claim_mapping_*`、`test_api04_*`、`test_api01_*`（forged admin claims token 仍仅 BFF） |
| 前台/Admin 共享 Client 或无法证明独立 Admin 身份 → fail-closed | `BusinessReadSettings` 模型校验拒绝共享 allowlist；映射阶段再次拒绝；非 allowlist 的 Admin 名义 token 映射为 BFF，`include_history=true` 返回 403(b) | `test_auth_claim_mapping_*`、`test_api04_*`（`non-allowlisted-admin-token`） |
| Scope 精确匹配，不支持通配；v4 `product.read` 不用于 v1 | S1-A `_require_scope` 使用精确集合成员检查；API-01/02 要求 `product.catalog.read`，API-03/04 要求 `product.document.read` | `test_api01/02/03/04_*` 403(a) challenge 断言 |
| 403(a) Scope 不足带 `WWW-Authenticate: Bearer error="insufficient_scope", scope="<required_scope>"`；403(b) 对象不存在/不可见/非 Admin 历史无 challenge | `ForbiddenScopeError.challenge` 仅 403(a) 输出；`NotVisibleError.challenge=None`；app 错误处理按 challenge 头输出 | 全部 403(a)/403(b) 测试逐项断言 headers |
| 普通调用方不能通过 query/body/角色字符串扩大历史范围；`include_history=true` 仅 Admin BFF | HTTP 层严格只接受单个 `true`/`false`；`service.list_versions` 对 `include_history=true` 再次检查 `_is_admin_bff`；非 Admin 返回 403(b) | `test_api04_*`（前台、伪造 claims、非 allowlist、缺 `azp`、非法布尔值、重复参数） |
| 对象级不可见/跨产品不因知道 ID 或 Admin 身份放宽 | `service.list_versions` 要求文档存在且至少存在一条 active link 指向可见产品；历史解绑 link 不参与可见性；Admin 历史也走同一对象可见性检查 | `test_api03/04_*`、S1-A `test_visibility.py` 回归 |

## 4. 重要限制（必须随验收保留）

1. **`LocalSyntheticTokenVerifier` 不是生产认证实现**：S2 明确不连接 Keycloak，不实现 RS256/JWKS/issuer/audience/TTL 校验；它仅接受测试夹具预置的已验证 claims。生产认证实现必须由后续单独授权并在真实 Verifier 中保证 `VerifiedTokenClaims` 只来源于签名验证通过后的 Token。
2. **S1-A 内部信任边界假设延续**：已接受的 `business_read` 内部服务以 `CallerContext` 作为受信边界；`CallerContext` 可由内部调用方直接构造。本 S2 本地适配在构造前强制要求 `VerifiedTokenClaims` 与非空 `azp`，并仅按服务端 allowlist 推导 Admin 用途；但未改造已接受的 S1-A `CallerContext` 模型默认值（避免改动已验收内部服务）。生产接入时必须在可信认证适配器统一构造上下文，禁止从外部请求直接构造。
3. **未执行真实数据库/真实认证/真实 Business API 集成测试**：详见 `API_01_04_TEST_REPORT.md` 第 4 节；11 个 PostgreSQL 测试仅收集未执行。S1-C-B、S1-C-C、S1-C-D、S3–S5 保持 `NOT_GRANTED`。
4. **本地 app 不是生产服务部署**：`create_business_read_app` 仅可由本地测试/后续受控阶段显式注入，未在 `dsbit_admin.app.create_admin_app` 暴露路由，未监听网络端口；后续若接入生产需另行安全评审与部署授权。
