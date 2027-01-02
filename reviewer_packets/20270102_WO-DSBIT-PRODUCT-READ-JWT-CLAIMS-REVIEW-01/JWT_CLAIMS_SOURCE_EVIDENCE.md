# Ds Bit product.read v4 JWT Claims 源码与合同证据

- 工单：`WO-DSBIT-PRODUCT-READ-JWT-CLAIMS-REVIEW-01` REV1
- 检查方式：静态只读；未运行测试、未修改文件
- Ds Bit 基线 HEAD：`96ec641547880910ec3989c3f797d666291e0067`
- 合同仓库：`E:\workspace\独立站\morrishk-site-upgrade-review`
- 合同 Commit：`7d237049b9772f134e90417574fc825e89ecbc0b`
- 合同路径：`reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md`
- 合同 SHA-256：`ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`

## 1. 合同条款证据

以下行号均指上述固定 Commit 中的合同文件：

| 主题 | 行号 | 合同内容摘要 |
| --- | --- | --- |
| Token 无效分类 | 36 | Bearer 语法有效但 Token 值无效（含 audience/issuer 不符）归入 401 `INVALID_TOKEN` |
| Scope 拒绝 403(a) | 58-63 | 已认证但 Token 没有 `product.read` scope，归入 403(a)，与资源层 403(b) 区分 |
| Scope 挑战头 | 78, 89 | 403(a) 挑战头包含 `error="insufficient_scope"` 与 `scope="product.read"` |
| Realm / Audience 固定值 | 81 | `realm` 固定 `dsbit-business-api`；`audience` 由 Q10b 定为同一字符串，但属于不同设计参数 |
| 可信调用方 | 138 | 只有认证成功后得到的 `client_id` 才能作为可信调用方身份 |
| AC-2 | 148 | 签名、过期、撤销、audience/issuer 不符等一律 401 `INVALID_TOKEN` |
| AC-3 | 149 | 缺少 `product.read` scope 返回 403，挑战头带 `insufficient_scope` 与 `scope="product.read"` |
| AC-5(i) | 152 | L1/L2 失败时 repository 不得被调用 |
| AC-6 | 154 | 400/401/403 不得回显 Token、client_secret、client_id 或具体失败原因 |
| 合同外决策 | 174 | TTL/Token 形态/issuer/Token 校验方式（Q2–Q4、Q10c、Q10d）不在 v4 合同裁定范围；audience 已定为 `dsbit-business-api`，但不代表 scope 已授予 |

说明：合同 v4 未规定 `scope` Claim 的具体 JSON 类型或分隔符，只规定必须具有 `product.read` scope；具体实现以源码为准。

## 2. Ds Bit 源码证据

### 2.1 Issuer

| 位置 | 证据 |
| --- | --- |
| `src/icpdf/api/config.py:12,40-46` | 从 `ICPDF_PRODUCT_READ_ISSUER` 读取并校验；缺失或非法导致启动配置错误 |
| `src/icpdf/api/jwt_verifier.py:73-88` | `_validate_issuer`：非空、无首尾空白、不得以 `/` 结尾、不得含 credentials/query/fragment；允许 HTTPS 或 loopback HTTP |
| `src/icpdf/api/jwt_verifier.py:105-109` | `derive_jwks_url(issuer)` 固定追加 `/protocol/openid-connect/certs` |
| `src/icpdf/api/jwt_verifier.py:377-379` | `iss` 必须为字符串且 `issuer == self._issuer`，否则 `issuer_mismatch`；无规范化 |
| `src/icpdf/api/server.py:28-36` | 使用 `JwtTokenVerifier(issuer=config.issuer, fetcher=HttpJwksFetcher())` |

### 2.2 Audience / `azp` / 身份

| 位置 | 证据 |
| --- | --- |
| `src/icpdf/api/jwt_verifier.py:34` | `AUDIENCE = "dsbit-business-api"` |
| `src/icpdf/api/jwt_verifier.py:381-390` | `aud` 接受精确字符串或字符串列表包含 `AUDIENCE`；缺失/错误/非字符串拒绝；列表元素必须全为字符串；额外 Audience 允许 |
| `src/icpdf/api/jwt_verifier.py:413-415` | 要求 `azp` 为非空且非纯空白字符串，否则 `missing_azp`；不要求 `azp` 等于特定 Client |
| `src/icpdf/api/jwt_verifier.py:363` | `verify_sub: False`，不校验 `sub` |
| `src/icpdf/api/auth.py:94-104` | `VerifiedCaller(client_id, scopes)`；`client_id` 来自 verifier，未包含角色字段 |

### 2.3 Scope

| 位置 | 证据 |
| --- | --- |
| `src/icpdf/api/auth.py:40` | `PRODUCT_READ_SCOPE = "product.read"` |
| `src/icpdf/api/auth.py:65-69` | 403(a) 挑战头固定包含 `scope="product.read"` |
| `src/icpdf/api/jwt_verifier.py:417-423` | 只读 `payload.get("scope")`；缺失/`None` -> 空集合；字符串按单个空格分割并忽略空片段；非字符串 -> `invalid_scope_claim` |
| `src/icpdf/api/handlers.py:528-540` | `_require_product_read_scope`：`PRODUCT_READ_SCOPE not in caller.scopes` 抛 `_ScopeInsufficientError` |
| `src/icpdf/api/handlers.py:560-581` | 路由 `GET /product/read/{document_id}`；处理顺序：verifier wiring -> 请求形态 -> L1 -> L2 -> repository -> L3 |
| `src/icpdf/api/handlers.py:617-643` | L1 认证后执行 L2 scope 检查，再获取 repository |
| `src/icpdf/api/handlers.py:683-705` | 403(a) 响应：`FORBIDDEN` + `insufficient_scope` 挑战头 |

结论：仅 `scope` Claim 可满足；无 `scp`、Role 或其他 Claim 回退；精确 token 匹配；额外 Scope 允许。

### 2.4 Roles / Service Account

| 位置 | 证据 |
| --- | --- |
| `src/icpdf/api/jwt_verifier.py:376-425` | 仅校验 `iss`、`aud`、时间 Claim、`azp`、`scope`；未读取 `realm_access`、`resource_access`、`roles`、`preferred_username` |
| `src/icpdf/api/auth.py:94-104` | `VerifiedCaller` 只有 `client_id` 和 `scopes` |
| `src/icpdf/api` 全目录检索 | 未发现 `realm_access`、`resource_access`、`roles`、`preferred_username` 的使用 |

结论：不需要 Realm Role、Client Role 或 Service Account Role。

### 2.5 Audience Mapper 相关

| 位置 | 证据 |
| --- | --- |
| `src/icpdf/api/jwt_verifier.py:381-390` | 只依赖 Access Token 的 `aud`；支持字符串或字符串数组；列表包含 `dsbit-business-api` 即可 |
| `src/icpdf/api/handlers.py:560-681` | 仅使用 Bearer Access Token 访问 `/product/read/{document_id}`；未使用 ID Token、UserInfo、Introspection |
| `src/icpdf/api/server.py:28-36` | 本地服务仅注入 `JwtTokenVerifier`、PostgreSQL repository、JSONL audit sink |

### 2.6 Client Credentials / 认证方式

| 位置 | 证据 |
| --- | --- |
| `src/icpdf/api/jwt_verifier.py:350-425` | 只解析并验证 JWT Claims；不读取 `grant_type`、`client_secret_basic` 或 Token 请求参数 |
| `src/icpdf/api/jwt_verifier.py:413-415` | 只要求 `azp` 非空；不校验 `azp` 等于固定 Client，也不校验 `client_id` Claim |

### 2.7 Fail-Closed / JWKS

| 位置 | 证据 |
| --- | --- |
| `src/icpdf/api/jwt_verifier.py:33-41` | `RS256`；`AUDIENCE=dsbit-business-api`；JWKS TTL 60s；冷却 30s；总 deadline 3s；connect/read 各 2s；leeway 0；最大 lifetime 300s |
| `src/icpdf/api/jwt_verifier.py:112-150` | `HttpJwksFetcher` 不跟随重定向、忽略环境代理、限制超时 |
| `src/icpdf/api/jwt_verifier.py:281-283` | 忽略 Token 自带 `jku`/`x5u`/`x5c`，仅使用配置 JWKS URL |
| `src/icpdf/api/jwt_verifier.py:285-348` | 缓存、冷却、单次 in-flight 刷新；JWKS 不可用 fail-closed |
| `src/icpdf/api/jwt_verifier.py:350-374` | 仅允许 RS256；禁用第三方库默认 aud/iss/exp 校验后自行严格校验 |
| `src/icpdf/api/jwt_verifier.py:392-411` | `exp`、`iat`、`nbf` 零 leeway 严格校验；`exp-iat <= 300` |
| `src/icpdf/api/jwt_verifier.py:422-455` | JWKS 解析拒绝弱密钥、非 RSA、非 sig、错误 alg、私钥字段、重复 kid、不可解析响应 |

## 3. 测试证据

以下均为现有测试源码（未运行）：

| 测试位置 | 覆盖内容 |
| --- | --- |
| `tests/unit/test_product_read_jwt_verifier.py:80-89` | 合法 RS256 Token 返回 `VerifiedCaller(client_id=SYNTHETIC_CLIENT_ID, scopes={"product.read"})` |
| `tests/unit/test_product_read_jwt_verifier.py:92-100` | `scope` 为 `None`、`""`、`"openid profile"` 时 L1 通过但无 `product.read` |
| `tests/unit/test_product_read_jwt_verifier.py:102-106` | 多空格分隔字符串解析为 Scope 集合 |
| `tests/unit/test_product_read_jwt_verifier.py:109-126` | `alg=none`、HS256、RS384、ES256、PS256、小写 rs256 均拒绝且不触发 JWKS |
| `tests/unit/test_product_read_jwt_verifier.py:129-139` | 缺失/空/非字符串 `kid` 拒绝且不触发 JWKS |
| `tests/unit/test_product_read_jwt_verifier.py:142-155` | 忽略 `jku`/`x5u`，使用配置 JWKS |
| `tests/unit/test_product_read_jwt_verifier.py:158-165` | 匹配 `kid` 但签名密钥错误仍拒绝 |
| `tests/unit/test_product_read_jwt_verifier.py:168-208` | 未知 `kid` 单次刷新、30s 冷却、缓存内未知 kid 返回 401 路径 |
| `tests/unit/test_product_read_jwt_verifier.py:211-245` | 60s 缓存命中与过期刷新 |
| `tests/unit/test_product_read_jwt_verifier.py:248-310` | JWKS 故障/冷却期过期缓存 fail-closed，不降级 401 |
| `tests/unit/test_product_read_jwt_verifier.py:313-346` | 并发未知 kid 共享单次刷新 |
| `tests/unit/test_product_read_jwt_verifier.py:349-364` | `iss` 错误、`aud` 错误字符串/列表、`azp` 空/None 拒绝 |
| `tests/unit/test_product_read_jwt_verifier.py:367-371` | `aud` 列表含 `dsbit-business-api` 时接受 |
| `tests/unit/test_product_read_jwt_verifier.py:374-405` | `exp`/`iat`/`nbf` 零 leeway 边界与最大 lifetime 300s |
| `tests/unit/test_product_read_jwt_verifier.py:408-419` | 缺失 `exp` 拒绝 |
| `tests/unit/test_product_read_jwt_verifier.py:422-455` | JWKS key policy、私钥字段、重复 kid、不可解析响应拒绝 |
| `tests/unit/test_product_read_jwt_verifier.py:458-473` | Issuer/JWKS URL 校验：拒绝尾随 `/`、空白、凭据、query、非 loopback HTTP |
| `tests/unit/test_product_read_jwt_verifier.py:476+` | HTTP fetcher 不跟随重定向（测试名称可见） |
| `tests/integration/test_product_read_auth_contract.py:209-250` | 各种无效 Token 原因统一映射为 401 `INVALID_TOKEN`，响应不含原因，repository 不调用 |
| `tests/integration/test_product_read_auth_contract.py:270-301` | 缺少 `product.read` scope 返回 403，挑战头含 `realm=dsbit-business-api`、`error=insufficient_scope`、`scope=product.read`，repository 不调用 |

## 4. 测试覆盖缺口（披露）

- 未发现针对 `invalid_scope_claim`（`scope` 为非字符串/数组）的独立单元测试；源码明确拒绝。
- 未发现缺失 `aud`、`aud` 列表含非字符串元素、纯空白 `azp` 的独立测试；源码明确拒绝。
- 未发现显式断言 Role Claim 被忽略的测试；源码未读取任何 Role Claim。
- 未发现 `azp` 为任意非目标 Client 时的拒绝测试；源码无 Client 白名单校验。
- 本次未运行测试，仅确认测试源码存在上述覆盖。
