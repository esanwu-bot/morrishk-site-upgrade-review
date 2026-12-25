# OAuth2 本地配置说明（不含 Secret）

本文档对应 Realm `dsbit-business-api` 的本地开发配置，仅用于 `WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01` 合成测试。所有值均由 `scripts/configure-keycloak.py` 通过 Keycloak Admin API 配置，并由 `scripts/acceptance-test.py` 实测核对。

## 1. 端点

| 项目 | 值 |
|---|---|
| 本地 Issuer | `http://127.0.0.1:8081/realms/dsbit-business-api` |
| Discovery | `http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration` |
| Token Endpoint | `http://127.0.0.1:8081/realms/dsbit-business-api/protocol/openid-connect/token` |
| JWKS | `http://127.0.0.1:8081/realms/dsbit-business-api/protocol/openid-connect/certs` |
| Admin Console | `http://127.0.0.1:8081/admin/` |
| Admin API Realm | `master`（管理员身份） |

## 2. Realm 设置

| 设置 | 值 | 说明 |
|---|---|---|
| Realm 名称 | `dsbit-business-api` | 与 Q10a 一致 |
| Enabled | `true` | |
| SSL Required | `none` | 仅因仅回环 HTTP 本地开发；不代表生产策略 |
| Access Token Lifespan | `270` 秒 | 与 Q10d `TTL=270s` 一致；RS 侧 `skew=30s`、缓存与未知 `kid` 冷却由调用方实现 |
| Access Token Lifespan (Implicit) | `270` 秒 | 未启用隐式流 |
| Registration Allowed | `false` | 不开放自助注册 |
| Brute Force Protected | `true` | |
| 管理员与业务身份 | 分离 | `master` Realm 管理员仅管理控制台/Admin API；业务 Token 由本地合成 Client Service Account 签发 |

## 3. Client Scopes

| Scope | 类型 | 说明 |
|---|---|---|
| `product.read` | Optional Client Scope | 独立权限范围，不隐含 `evidence.read` |
| `evidence.read` | Optional Client Scope | 独立权限范围，不隐含 `product.read` |

合成 Client 的 Optional Client Scope 精确限定为以上两个，未保留 realm 继承的常规默认 Client Scope；Default Client Scope 仅保留 Keycloak 内置且启用 service account 所必需的 `service_account`（仅写入 `client_id`、`clientAddress`、`clientHost` 声明，不授予业务权限）。请求时须显式传入 `scope`。

## 4. 合成测试 Client

| 字段 | 值 |
|---|---|
| Client ID | `dsbit-local-synthetic-client` |
| 类型 | Confidential（`publicClient=false`） |
| 认证方式 | `client-secret`（`client_authenticator_type`） |
| 流 | 仅 Service Account / Client Credentials（`service_accounts_enabled=true`，`standard_flow_enabled=false`，`direct_access_grants_enabled=false`，`implicit_flow_enabled=false`） |
| Full Scope Allowed | `false` |
| Access Token Lifespan 属性 | `access.token.lifespan=270` |
| Audience Mapper | `dsbit-audience`：`oidc-hardcoded-claim-mapper`，仅访问令牌写入 `aud=dsbit-business-api` |
| Secret | **不记录于本仓库**；初始值位于仓库外受保护文件 `F:\DsBit-Keycloak\secrets\local-secrets.env`，验收轮换后的新 Secret 回写同一文件 |

## 5. Token 实测结果（合成 Client Credentials）

请求示例（`<client_secret>` 从受保护文件读取，禁止写入命令历史或日志）：

```bash
curl -s -X POST http://127.0.0.1:8081/realms/dsbit-business-api/protocol/openid-connect/token \
  -d grant_type=client_credentials \
  -d client_id=dsbit-local-synthetic-client \
  -d client_secret=<client_secret> \
  -d scope="product.read"
```

实测响应与 JWT：

| 项目 | 实测值 |
|---|---|
| HTTP | `200` |
| `token_type` | `Bearer` |
| `expires_in` | `270` |
| 刷新令牌 | 不返回（Client Credentials 无 refresh token） |
| Header | `{"alg":"RS256","typ":"JWT","kid":"<当前签名密钥 kid>"}` |
| `iss` | `http://127.0.0.1:8081/realms/dsbit-business-api` |
| `aud` | `dsbit-business-api`（字符串，非数组） |
| `azp` | `dsbit-local-synthetic-client` |
| `sub` | 合成 Client 的 Service Account 用户 UUID |
| `typ` | `Bearer` |
| `exp - iat` | `270` 秒 |
| `scope`（请求 `product.read`） | `product.read` |
| `scope`（请求 `evidence.read`） | `evidence.read` |
| `scope`（请求两者） | `evidence.read product.read`（Keycloak 按名称排序，集合与请求一致） |

## 6. Scope 独立性与凭证生命周期

- 仅请求 `product.read` 时 Token `scope` 仅含 `product.read`，不含 `evidence.read`；仅请求 `evidence.read` 时反之。
- Rotate Client Secret 后：旧 Secret 获取 Token 返回 `401 invalid_client`，新 Secret 返回 `200`；旧 Secret 失效，新 Secret 回写受保护文件。
- 禁用 Client 后 Client Credentials 返回 `401`；重新启用后新 Secret 返回 `200`。
- 本部署不实现 Token 撤销名单，符合 K1 Option A：已签发 Token 最长在 300 秒窗口内自然过期；禁用只阻止新 Token 签发。

## 7. 与既有决策的偏差

- Q10c 已决 dev Issuer 为 `https://auth-dev.dsbit.0668xgwl.com`；本工单要求本地部署且仅 `127.0.0.1`，故采用本地专用 Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`。该偏差不修改既定 prod/staging/dev Issuer，待 Owner 确认/登记。
- Q10d RS256、TTL 270s、JWKS 发布、缓存/冷却、fail-closed 由 Ds Bit API 资源服务器侧实现；本工单只验证 Keycloak 作为 AS 的签发与 JWKS 发布能力，不修改 Ds Bit API。