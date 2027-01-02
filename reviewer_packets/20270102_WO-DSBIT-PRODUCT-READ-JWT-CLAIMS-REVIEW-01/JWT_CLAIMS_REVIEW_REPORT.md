# Ds Bit product.read v4 JWT Claims 与最小权限要求只读核对报告

- 工单：`WO-DSBIT-PRODUCT-READ-JWT-CLAIMS-REVIEW-01` REV1
- 检查日期：`2027-01-02`
- 检查方式：仅本地源码、测试、冻结合同只读检查；未运行测试、未访问网络、未访问 Keycloak、未请求 Token、未读取 Secret、未修改文件
- 总体结论：**`PASS_WITH_DISCLOSURE`**

## 1. 结论摘要

| 核对项 | 结论 | 状态 |
| --- | --- | --- |
| 固定基线与合同 SHA-256 | Ds Bit HEAD 与固定基线一致；合同文件 SHA-256 与 `ac0750…9171` 一致 | `PASS` |
| Issuer (`iss`) | 要求与配置的 `ICPDF_PRODUCT_READ_ISSUER` **严格逐字符相等**；无尾斜杠、无大小写/URL 规范化；本地 loopback HTTP 允许 | `PASS` |
| Audience (`aud`) | 要求等于 `dsbit-business-api`，或为字符串数组且包含该值；允许多 Audience；缺失/错误拒绝 | `PASS` |
| Scope | 路由要求 Access Token 的 `scope` Claim（空格分隔字符串）精确包含 `product.read`；缺失/不匹配返回 403(a)；无 Role/其他 Claim 替代；`scope` 为非字符串返回 401 | `PASS` |
| Service Account / Roles | Ds Bit 不读取 `realm_access`、`resource_access`、`roles` 或其他角色 Claim；不需要 Realm Role、Client Role 或 Service Account Role | `PASS` |
| Client 身份 | 要求非空 `azp`，并将其作为 `VerifiedCaller.client_id`；**不校验 `azp` 是否等于特定 Client，也不校验 `client_id` Claim** | `PASS_WITH_DISCLOSURE` |
| Client Credentials / 认证方式 | API 不检查 `grant_type` 或 `client_secret_basic`；这些由 Keycloak Client 配置和签发流程保证 | `PASS_WITH_DISCLOSURE` |
| Audience Mapper | API 仅依赖 Access Token `aud`；建议 Client 级 `oidc-audience-mapper` 仅写 Access Token，目标 `dsbit-business-api` | `PASS` |
| Fail-Closed / JWKS | 仅 RS256、RSA>=2048、kid 必需、JWKS 由 issuer 推导、60s 缓存/30s 冷却/3s deadline、0 leeway；JWKS 不可用按 fail-closed 500，不降级为 401 | `PASS_WITH_DISCLOSURE` |
| `product.read` Client Scope | Keycloak 中当前不存在；现有 `product.catalog.read`、`product.document.read`、`product.artifact.read` 均不等于 `product.read` | `BLOCKED`（待 Phase 2 授权与创建决策） |

## 2. 固定基线核验

| 项目 | 实际值 | 状态 |
| --- | --- | --- |
| Ds Bit 仓库 HEAD | `96ec641547880910ec3989c3f797d666291e0067` | 与固定基线一致 |
| Ds Bit 工作区 | 预存修改 `tests/integration/test_product_read_request_validation.py`；未跟踪 `aq_product_read_review.patch`、`reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/` | 未改动，非本次产生 |
| 合同所属仓库 | `E:\workspace\独立站\morrishk-site-upgrade-review` | — |
| 合同 Commit | `7d237049b9772f134e90417574fc825e89ecbc0b` | 一致 |
| 合同相对路径 | `reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md` | — |
| 合同文件大小 | `17742` 字节 | — |
| 合同文件 SHA-256 | `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171` | `PASS` |

## 3. 逐项核对

### 3.1 Issuer (`iss`)

**冻结合同要求**

- 合同 §2.2（第 36 行）与 AC-2（第 148 行）：issuer 不符属于 Token 无效，返回 401 `INVALID_TOKEN`。
- 合同 §5（第 174 行）：issuer 的具体取值（Q10c）和 Token 校验方式（Q10d）属于合同之外的开放决策；合同本身不固定 Issuer 值。
- 此前 Owner 已接受本地 Realm/Issuer 偏差：本地实际 Issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api-local`；本报告不改动合同或 Realm。

**源码实际行为**

- `config.py:12,40-46`：从 `ICPDF_PRODUCT_READ_ISSUER` 读取并校验，缺失/非法即启动失败。
- `jwt_verifier.py:73-88`：`_validate_issuer` 要求非空、无首尾空白、**不得以 `/` 结尾**、不得含 credentials/query/fragment；允许 HTTPS，或 loopback HTTP（`localhost`、`127.0.0.1`、`::1`）。
- `jwt_verifier.py:105-109`：JWKS URL 固定由 `issuer + "/protocol/openid-connect/certs"` 推导。
- `jwt_verifier.py:377-379`：`iss` 必须是字符串且与 `self._issuer` **精确相等**，否则 `TokenInvalidError("issuer_mismatch")`；无大小写、尾斜杠或 URL 规范化。
- `server.py:28-36`：`JwtTokenVerifier(issuer=config.issuer, fetcher=HttpJwksFetcher())`。

**测试覆盖**

- `test_product_read_jwt_verifier.py:349-364`：`iss` 错误 -> `issuer_mismatch`。
- `test_product_read_jwt_verifier.py:458-473`：`derive_jwks_url` 拒绝空值、非 loopback HTTP、尾随 `/`、凭据、query 等非法 Issuer。

**结论**：`PASS`。本地 Issuer 配置必须精确为 `http://127.0.0.1:8081/realms/dsbit-business-api-local`，不得带尾随 `/`。

### 3.2 Audience (`aud`)

**冻结合同要求**

- 合同 §2.4（第 78、81 行）：`realm` 与 `audience` 均为 `dsbit-business-api`（Q10a/Q10b）；二者是同一字符串但属于不同设计参数。
- AC-2（第 148 行）：audience 不符属于 401 `INVALID_TOKEN`。
- 合同 §5（第 174 行）：audience 已定为 `dsbit-business-api`。

**源码实际行为**

- `jwt_verifier.py:34`：`AUDIENCE = "dsbit-business-api"`。
- `jwt_verifier.py:381-390`：
  - 接受 `aud` 为字符串且精确等于 `dsbit-business-api`；
  - 或 `aud` 为列表，所有元素均为字符串，且其中包含 `dsbit-business-api`；
  - 其他情况（缺失、错误、非字符串、列表元素非字符串）均 `audience_mismatch`；
  - **允许列表中出现额外 Audience**。
- `jwt_verifier.py:413-415`：要求非空字符串 `azp`，但不要求 `azp` 与 Audience 或某个固定 Client 相等；不使用 `client_id` Claim。
- `jwt_verifier.py:363`：禁用 `verify_sub`，不读取 `sub`。

**测试覆盖**

- `test_product_read_jwt_verifier.py:349-364`：错误 `aud` 字符串、错误 `aud` 列表均拒绝；`azp` 为空/`None` 拒绝。
- `test_product_read_jwt_verifier.py:367-371`：`aud=["other","dsbit-business-api"]` 被接受。
- 未发现缺失 `aud`、非字符串列表元素、纯空白 `azp` 的独立测试；代码路径明确拒绝，属于测试覆盖披露。

**结论**：`PASS`。API Audience 是 `dsbit-business-api`，与 Realm `dsbit-business-api-local` 不同，不能混用。

### 3.3 Scope

**冻结合同要求**

- 合同 §2.3（第 58-63 行）：已认证但 Token 没有 `product.read` scope 时，返回 403(a) `FORBIDDEN`；scope 不足与资源层拒绝区分。
- AC-3（第 149 行）：缺少 `product.read` scope 返回 403，挑战头带 `error="insufficient_scope"`、`scope="product.read"`。
- AC-5(i)（第 152 行）：L2 失败时 repository 不得被调用。
- 合同没有定义 `scope` Claim 的数据类型/分隔符细节，仅规定必须具有 `product.read` scope。

**源码实际行为**

- `auth.py:40`：`PRODUCT_READ_SCOPE = "product.read"`。
- `jwt_verifier.py:417-423`：
  - 只读取 `payload.get("scope")`；
  - 缺失/`None` -> 空集合（L1 可通过，但 L2 失败）；
  - 字符串 -> `split(" ")` 并忽略空片段，得到空格分隔 token 集合；
  - 非字符串（包括 JSON 数组、数字等）-> `TokenInvalidError("invalid_scope_claim")`；
  - 不读取 `scp` 或其他 Claim；不把 Role 映射为 Scope。
- `handlers.py:528-540`：`PRODUCT_READ_SCOPE not in caller.scopes` -> `_ScopeInsufficientError`。
- `handlers.py:617-643`：先 L1 认证，再 L2 scope，再取 repository；L2 失败不调用 repository。
- `handlers.py:683-705`：403(a) 固定响应体 + `insufficient_scope` 挑战头。
- `auth.py:65-69`：挑战头 `scope="product.read"` 为固定常量。

**测试覆盖**

- `test_product_read_jwt_verifier.py:80-89`：合法 Token 返回 `scopes={"product.read"}`。
- `test_product_read_jwt_verifier.py:92-100`：`scope` 缺失、空字符串、仅 `openid profile` 时 L1 认证成功但无 `product.read`。
- `test_product_read_jwt_verifier.py:102-106`：多个空格分隔及额外 Scope 被解析，`product.read` 可与其他 Scope 并存。
- `test_product_read_auth_contract.py:270-301`：缺少 scope -> 403，挑战头参数为 `realm=dsbit-business-api`、`error=insufficient_scope`、`scope=product.read`，repository 未调用。
- 未发现 `invalid_scope_claim`（非字符串 `scope`）的独立单元测试；代码明确拒绝，属于测试覆盖披露。

**明确结论**

1. `product.read` **必须出现在 Access Token 的 `scope` Claim** 中；它必须是空格分隔字符串中的一个完整 token，不能是前缀、子串、Role 或 `scp` 数组。
2. 仅在 Keycloak Client Scope 中定义同名对象但未使其进入 Access Token `scope` Claim，不足以通过 API 的 L2 校验。
3. API 不检查 Token 请求中的 `scope` 参数；它只检查最终 Access Token 的 `scope` Claim。
4. Keycloak 侧必须使 `product.read` 实际进入 Access Token `scope` Claim：推荐创建/使用名为 `product.read` 的 Client Scope（`include.in.token.scope=true`）并分配给目标 Client；若作为 Optional Scope，则 Client Credentials 请求需显式请求 `scope=product.read`；若作为 Default Scope，则通常无需显式请求。该 Keycloak 行为需在 Phase 2 配置后复核。
5. 额外 Scope 不会导致 API 拒绝；但最小权限仍应只授予 `product.read`。

**结论**：`PASS`（API 校验逻辑明确）；Keycloak 侧 `product.read` Scope 不存在，Phase 2 需 Owner 决策创建，当前 `BLOCKED`。

### 3.4 Service Account / Roles

**检查结果**

- 对 `src/icpdf/api` 的检索未发现 `realm_access`、`resource_access`、`roles`、`preferred_username` 的读取或判断。
- `jwt_verifier.py:376-425` 仅校验 `iss`、`aud`、`exp`、`iat`、`nbf`（可选）、`azp`、`scope`；未校验 Role。
- `auth.py:94-104`：`VerifiedCaller` 仅包含 `client_id` 和 `scopes`。
- `jwt_verifier.py:413-415`：仅要求 `azp` 非空；不读取 `sub`、`client_id` 或其他身份 Claim。
- 测试中也未发现 Role/`realm_access`/`resource_access` 断言。

**明确结论**

- **不需要 Realm Role**；
- **不需要 Client Role**；
- **不需要 Service Account Role**；
- 不应为了本接口添加 `realm-admin`、`admin` 等宽泛角色；
- Keycloak Client Credentials 需要 Client 开启 Service Accounts 以签发 Token，但不需要额外角色授权；
- 建议 `fullScopeAllowed=false`，减少 Token 中出现无关角色 Claim（API 不读取角色，但符合最小权限）。

**披露**：`azp` 只要求非空，未限制必须为 `morrishk-product-read-local`；因此 API 层面没有 Client 白名单。任何能获得有效 `iss`/`aud`/`scope` Token 的 Client 均可访问；最小权限依赖 Keycloak Realm/Client/Scope 治理。如 Owner 需要 `azp` 白名单，属于额外代码变更，需另行授权。

### 3.5 Audience Mapper 与 Keycloak 配置

- API 只检查 Access Token 的 `aud`；不读取 ID Token、UserInfo、Introspection。
- API 接受 `aud` 为 `dsbit-business-api` 字符串或包含该值的字符串数组；额外 Audience 不会导致拒绝，但最小权限建议只添加必要 Audience。
- Keycloak `oidc-audience-mapper` 建议配置在目标 Client 的 Client-level Mapper（而非修改共享 Client Scope），避免影响其他 Client：
  - `protocolMapper`: `oidc-audience-mapper`
  - `config["included.client.audience"] = "dsbit-business-api"`
  - `config["access.token.claim"] = "true"`
  - `config["id.token.claim"] = "false"`
  - `config["userinfo.token.claim"] = "false"`
  - `config["introspection.token.claim"] = "false"`
- 若放在共享 Client Scope 上，会影响所有使用该 Scope 的 Client；本工单建议放在目标 Client 层，除非 Owner 明确要求共享。
- 该建议仅基于 Ds Bit 源码；Keycloak 实际输出需 Phase 2 配置后只读/Token 验证，不在本工单执行。

### 3.6 Client Credentials 与认证方式

- Ds Bit 只校验 JWT，不读取 `grant_type`、`client_secret_basic` 或 Client 认证方式；这些属于 Keycloak 签发侧要求。
- API 要求 `azp` 非空，并将其作为 `VerifiedCaller.client_id`；不校验 `azp` 等于特定 Client，不校验 `client_id` Claim。
- 未发现对 `grant_type` 的额外假设或测试；属于 API 不覆盖的签发侧属性。
- 合同 §3-3（第 138 行）要求可信调用方身份来自认证后的 `client_id`；实现通过 `azp` 提供该身份，语义上一致，但不做 Client 白名单校验（见 3.4 披露）。

### 3.7 Fail-Closed 与异常处理

- 仅允许 `RS256`（`jwt_verifier.py:33,350-367`）；`none`、HS256、RS384、ES256、PS256、小写 `rs256` 等均拒绝。
- JWKS key policy：RSA >= 2048、`kty=RSA`、`use=sig`、`alg=RS256`、`kid` 精确匹配；忽略 Token 自带 `jku`/`x5u`/`x5c`；拒绝私钥字段、重复 `kid`、无法解析 JWKS。
- JWKS URL 由配置 Issuer 推导，只允许 HTTPS 或 loopback HTTP；HTTP fetcher 不跟随重定向，总 deadline 3s（connect/read 各 2s）。
- 缓存 TTL 60s、未知 kid 强制刷新冷却 30s、单次 in-flight 刷新；过期缓存遇到冷却按 `JwksUnavailableError` fail-closed。
- `exp` 必须 `now < exp`；`iat` 不得未来；`nbf` 不得未来；`exp - iat <= 300`；`CLOCK_SKEW_SECONDS = 0.0`。
- JWKS 不可用抛出 `JwksUnavailableError`，handler 不将其映射为 401，而是内部错误（空响应 500）；这是 Q10d 范围内的 fail-closed 选择，合同 v4 将 Q10d 置于合同之外。
- 测试覆盖：`test_product_read_jwt_verifier.py:109-165,168-346,374-455,476+`。

**结论**：`PASS_WITH_DISCLOSURE`；fail-closed 行为有源码与测试支持，JWKS 故障对外形态属于 Q10d 范围外决策，不作为权限问题。

## 4. 与冻结合同的差异/披露汇总

1. 合同 v4 §5 明确将 Issuer（Q10c）与 Token 校验方式（Q10d）置于合同之外；本地实际 Issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api-local`，属于 Owner 已接受的 B-5 偏差；不得擅自修改合同或 Realm。
2. 合同要求 `product.read` scope，但 Keycloak Realm 当前没有 `product.read` Client Scope；Phase 2 需 Owner 决定创建新 Scope，不得复用/改名 `product.catalog.read`、`product.document.read`、`product.artifact.read`。
3. API 不校验 `azp` 是否等于 `morrishk-product-read-local`；只要求非空 `azp`，并作为可信 `client_id` 返回/审计；没有 Client 白名单。若需限制特定 Client，需另行代码变更授权。
4. API 不检查 `grant_type` 或 `client_secret_basic`；这些依赖 Keycloak Client 配置与签发流程。
5. 测试未显式覆盖 `invalid_scope_claim`（非字符串 `scope`）、缺失 `aud`、列表元素非字符串、纯空白 `azp`、Role Claim 忽略等情形；相关代码路径明确，属于测试覆盖披露，不影响源码结论。
6. 本次未运行任何测试，仅阅读现有测试源码；未验证实际 Token 输出。

## 5. 最小权限建议摘要

详见 `KEYCLOAK_MINIMUM_PERMISSION_RECOMMENDATION.md`。核心建议：

- Client：`morrishk-product-read-local`，OIDC，Confidential，Client Authentication ON，Service Accounts ON，Client Credentials；建议关闭标准/隐式/密码流；
- `fullScopeAllowed=false`；
- 不授予 Realm Role、Client Role 或额外 Service Account Role；
- 创建专用 Client Scope `product.read`（`include.in.token.scope=true`），优先作为 Default Client Scope 分配给目标 Client；该 Scope 当前不存在，创建需 Owner 单独授权；
- 在目标 Client 上配置 `oidc-audience-mapper`，仅向 Access Token 添加 `dsbit-business-api`；
- Ds Bit 环境变量 `ICPDF_PRODUCT_READ_ISSUER` 精确设置为 `http://127.0.0.1:8081/realms/dsbit-business-api-local`（无尾斜杠）。

## 6. 未执行事项

- 未运行 pytest 或其他测试；
- 未访问 Keycloak Admin REST、未请求 Token、未调用业务 API；
- 未读取或输出 Secret、Token、Cookie、密码；
- 未修改源码、测试、合同、配置、环境变量、数据库或 Git；
- 未创建/修改任何 Keycloak Scope、Role、Mapper 或 Client；
- 未执行 xgPmSys 同步。

## 7. 交付物

- `JWT_CLAIMS_REVIEW_REPORT.md`（本文件）
- `JWT_CLAIMS_SOURCE_EVIDENCE.md`
- `KEYCLOAK_MINIMUM_PERMISSION_RECOMMENDATION.md`
- `SHA256SUMS.txt`（覆盖前三份，不包含自身）
