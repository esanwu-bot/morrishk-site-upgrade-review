# P3 OAUTH CLIENT CREDENTIALS TEST

## 1. 调用方式

Morrishk BFF `ApiV1ProductController` 在每次 `GET /api/v1/product/read/{document_id}` 请求中：

1. 从 `MORRISHK_DSBIT_CLIENT_SECRET_FILE` 指定的已交付本地 Secret 文件读取 Secret（仅进程内存，不输出、不落盘、不记录）；
2. 使用 HTTP Basic（`Authorization: Basic ...`）向本地 Keycloak Token Endpoint 请求 Client Credentials Token；
3. 请求参数：`grant_type=client_credentials`、`scope=product.read`；
4. 使用 Access Token 作为 Bearer 调用 Ds Bit `GET /product/read/{document_id}`；
5. 不缓存、不持久化、不输出 Access Token；请求结束后释放内存变量。

## 2. 已确认的 Token 基线

沿用前序已验收的 Token 验证结果（`WO-KEYCLOAK-MORRISHK-AUDIENCE-MAPPER-FIX-01`，`OWNER_ACCEPTED_WITH_DISCLOSURE`）：

- `iss = http://127.0.0.1:8081/realms/dsbit-business-api-local`
- `aud = dsbit-business-api`
- `scope = "product.read"`
- `azp = morrishk-product-read-local`
- `typ = Bearer`，`exp` / `iat` / `sub` 存在且有效
- JWT `alg = RS256`，`kid` 与 JWKS RSA 2048 bit 公钥匹配，签名验证通过
- 未出现 `realm_access`、`resource_access`、`roles`

本工单未重复输出或落盘 Token；通过真实 Ds Bit API 成功返回产品数据，间接验证 BFF 取得的 Token 满足 Ds Bit 的 Issuer/Audience/Scope 校验。

## 3. 认证与安全边界

- BFF 强制 `MORRISHK_DSBIT_SCOPE=product.read`；其他 Scope（如 `product.read evidence.read`）在单元测试中被拒绝（HTTP 503 `BFF_SCOPE_NOT_ALLOWED`）。
- 上游 URL 必须是 loopback（`127.0.0.1` / `localhost` / `::1`）；非 loopback 配置在单元测试中被拒绝（HTTP 503 `BFF_NON_LOCAL_UPSTREAM`）。
- Secret 文件缺失时返回 HTTP 503 `BFF_CREDENTIAL_UNAVAILABLE`，不发起上游请求。
- Token Endpoint 连接失败时返回 HTTP 502 `BFF_TOKEN_ERROR`，不回退到旧站 MySQL 或伪造产品数据。
- 未执行 `client_secret_post` 负向测试；`client_secret_basic` 独占性仍为 `NOT_VERIFIED`。
- 未读取或修改 Keycloak Client、Scope、Mapper、Realm；未重新交付 Secret。
