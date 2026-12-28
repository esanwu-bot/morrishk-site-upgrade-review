# AUTHENTICATION_SECURITY_OPTIONS — OAuth、JWT、Issuer、Audience、Key 与 Credential 生命周期方案

| 字段 | 内容 |
|---|---|
| 文档性质 | `PROPOSED` 决策材料 + 已决事项登记；不构成 AS 部署、客户端注册、密钥生成、凭证发放或认证代码实施授权 |
| 事实基线 | `product.read` v4 冻结契约、P1-2 Q1/Q2/Q3/Q4/Q5/Q10 决定记录、Q3a/Q10c/Q10d（2026-12-24）决定记录、当前 `src/icpdf/api` 实现（commit `a97fda18…`） |

## 1. 已决事项 vs 待决事项

| 项目 | 状态 | 依据 | 标签 |
|---|---|---|---|
| 调用方为 Morrishk 后端服务，直接调用（无网关）、单一受信调用方、不预留多租户 | 既有 `OWNER_ACCEPTED` / D-29 `OWNER_DECIDED` | Scope v2 §1/§6；D-29 | 已在治理记录中决定，本工单不改 |
| 凭证由 Ds Bit 生成、交给 Morrishk 保管；凭证长期有效，怀疑泄露时手动轮换 | 既有 `OWNER_ACCEPTED` | Scope v2 §1 | 方向已接受；具体交接/轮换流程仍开放（Q9） |
| 采用 OAuth 2.0 Client Credentials | 既有 `OWNER_ACCEPTED` | Scope v2 §3；认证设计 v1.2 | 方向已接受；实现未授权 |
| `product.read` 与 Evidence 读取为独立 Scope，可分别授予或撤销 | 既有 `OWNER_ACCEPTED` | Scope v2 §3 | 命名冲突见 `SCOPE_ENDPOINT_MATRIX.md` |
| Q1 401/403 方向 | `OWNER_DECIDED`：B（认证失败 401；授权及资源层 403；D-28 范围仅授权/资源层） | `OWNER_DECISION_P1-2_Q1_401_403_20261212.md`（commit `7d23704`） | 已决；v4 冻结体现 |
| Q2a Access Token TTL | `OWNER_DECIDED`：300 秒（不含 `client_secret`） | `OWNER_DECISION_P1-2_Q2a_TTL_20261212.md`（commit `b944df3`） | 已决 |
| Q2b 是否签发 refresh token | `OPEN`（未决） | Q2a 决定记录仍标 OPEN；未见后续决定 | 待 Owner 决策 |
| Q2c 禁用/撤销后失效时限 | `OWNER_DECIDED`：≤ TTL（300s）；依靠 JWT 自然过期；不需要撤销名单；RS 不需要认证存储，仅需验签公钥 | `OWNER_DECISION_P1-2_Q2c_Q5_20261212.md` | 已决；本决定前提是 Q4 JWT |
| Q3a Authorization Server 方向 | 2026-12-24 `OWNER_DECIDED`：自托管开源 Keycloak；生产/预发/本地使用独立实例与独立认证数据库，不共享实例、认证数据库、客户端或签名密钥 | `OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md`（commit `8884202`） | 已决；**部署、Realm/Client 注册、凭据与签名密钥均未授权** |
| Q3b Token 端点错误格式 | `OWNER_DECIDED`：RFC 6749 §5.2（与 RS 的 v4 契约独立） | `OWNER_DECISION_P1-2_Q3_Q4_20261212.md`（commit `b944df3`） | 已决；Token 端点未实现 |
| Q4 Access Token 形态 | `OWNER_DECIDED`：JWT（技术方向，不等于选定 AS 或授权实现） | 同上 | 已决 |
| Q5 认证存储授权路径 | `OWNER_DECIDED`：A 单独申请（S1 Client 注册、S2 签名私钥、S3 公钥/JWKS），与产品身份阶段 B 分开 | `OWNER_DECISION_Q2c_Q5_20261212.md` | 路径已定；**当前无认证存储授权** |
| Q10a / Q10b | `OWNER_DECIDED`：`realm=dsbit-business-api`，`audience=dsbit-business-api`（两个独立概念） | `OWNER_DECISION_P1-2_Q1_401_403_20261212.md` 等（commit `7d23704`） | 已决 |
| Q10c Issuer | 2026-12-24 `OWNER_DECIDED`：R2 技术建议值；最终生效仍依赖 IQ-10（根域/DNS/TLS/环境拓扑）与 IQ-22（网络路径/白名单/限流责任）运维与安全书面确认 | `OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md` | 技术值已确认；生效条件未完成；具体 issuer URL 当前运行配置未核实 |
| Q10d JWT 验证与密钥治理参数 | 2026-12-24 `OWNER_DECIDED`：RS256、JWKS 缓存/刷新、3 秒总 deadline、声明校验、0 秒 clock skew、90 天密钥轮换、fail-closed；**JWKS 故障时外部 HTTP 状态码/响应体另行决定** | 同上 | 已决；外部故障响应仍 OPEN |
| Q8 认证实现授权 / Q9 client_secret 交接与轮换机制 / Q11 / Q12 | `OPEN`（未查见后续决定） | Q2–Q5/Q10 记录 | 待 Owner 决策 |

> 声明：以上“已决”只确认方向/参数/记录边界，绝不等于 Keycloak 已部署、Client 已注册、Secret/密钥已生成、凭据已发放、`product.read` 已就绪或生产可用。

## 2. D-INT-05：OAuth 2.0 客户端认证模式

### 2.1 推荐方案（`PROPOSED`）

1. **模式**：OAuth 2.0 Client Credentials（RFC 6749 §4.4），仅用于 Morrishk 后端服务到 Ds Bit Authorization Server；不经过浏览器、不由最终用户持有服务端凭证。
2. **调用方/client 边界**：
   - Morrishk 是唯一受信任的调用方 Client；首期不设计多客户端/多租户；
   - Ds Bit 负责客户端注册与 `client_secret`/等价凭据的生成与发放（实际执行仍须另行授权）；
   - Morrishk 负责在其受控密钥存储中保存 `client_secret` 与获取到的 access token；不得写入仓库、前端包、日志、浏览器存储、Cookie 或公共缓存；
   - 不把请求中自报的 `client_id`、`azp` 或任何自定义头当作可信身份；可信调用方身份只取验证成功 Token 中的 `azp`（当前实现）或等价已验证声明。
3. **传输与端点**：
   - Client 认证方式建议采用 `client_secret_basic`（Authorization Basic）或等价标准方式，仅通过 TLS；具体方式属于 Q9/Token 端点实现决策，当前 `OPEN`；
   - Token 端点返回错误遵循 RFC 6749 §5.2（Q3b）；Token 端点不属于 `product.read` v4 契约；当前未实现；
   - 不允许 query/form 向 RS 传递 access token（当前 v4 已按 400 拒绝）。
4. **Token 生命周期**：
   - Access Token TTL = 300s（Q2a），资源服务器拒绝 `exp - iat > 300s` 的 Token；
   - 客户端禁用/撤销后的既有 Token 最迟 300s 自然失效；不建撤销名单（Q2c）；
   - Q2b refresh token 仍 `OPEN`；**推荐** Client Credentials 不签发 refresh token，客户端到期前重新向 Token 端点获取新 Token（该推荐为 `PROPOSED`，须 Owner 明确批准 Q2b）；在 Q2b 决定前不得实现 refresh token 逻辑；
   - Token 端点/AS 不可用时，Morrishk 不得回退 Mock 或继续无限重试；应 fail-closed 并暴露/记录可运维错误。
5. **凭证泄露处置**：
   - 怀疑泄露时：立即在 AS 侧禁用该 Client（或等效吊销）并轮换 `client_secret`；既有 JWT 依赖 ≤300s 自然过期（Q2c），若要求更短失效须重开 Q2c 并补撤销机制；
   - 具体禁用/轮换操作流程、双 secret 过渡窗口（历史 OAUTH2 plan 候选）与责任人仍待 Q9/IQ-11；**当前未授权实施**；
   - 任何 secret、token 不得进入审计日志或错误响应。
6. **Authorization Server 技术选型**：
   - **不再延期**：Q3a（2026-12-24）已 `OWNER_DECIDED` 选择自托管开源 Keycloak，各环境独立实例和独立认证数据库；
   - 本地此前可能出现过的 Keycloak 隔离测试/部署不得外推为生产或预发就绪；Realm、Client、Service Account、签名密钥是否已配置不在本工单核验，标 `UNKNOWN`；本工单不授权任何 Keycloak 操作。
   - 认证存储（Client 注册信息、签名私钥、公钥/JWKS 存储）按 Q5=A 单独申请，当前无存储授权。

### 2.2 备选方案与不推荐项

| 备选 | 说明 | 与现有决定/风险关系 | 推荐度 |
|---|---|---|---|
| Opaque token + introspection | 历史 OAUTH2 plan 候选；可即时撤销 | Q4 已 `OWNER_DECIDED` 选择 JWT；改选需重开 Q4/Q2c；增加 RS→AS 运行时依赖 | 不推荐（除非 Owner 重开 Q4） |
| Authorization Code + 用户登录 | 适用于代表最终用户访问 | 当前场景是服务到服务，无最终用户上下文；与 Scope v2 不符 | 不推荐 |
| 静态 API Key 共享 | 实现简单 | 无标准 Scope/生命周期/轮换/JWT 声明校验；与 OAuth2 Client Credentials 决定不符 | 不推荐 |
| 多 Client / 多租户预留 | 为第三方预留 | D-29 明确只服务 Morrishk，不预留多租户 | 不推荐（超范围） |

## 3. D-INT-06：JWT 验证语义统一方案

> 本节参数以 Q10d Owner 决定与当前 `jwt_verifier.py` 实现为准；除标 `VERIFIED` 的实现事实外，正式化为正式验收标准仍需 Owner 批准。

### 3.1 标识三概念：Realm / Issuer / Audience（禁止混用）

| 概念 | 含义 | 当前决定/值 | 状态 |
|---|---|---|---|
| Realm | Keycloak 中租户/安全域的标识（AS 内部组织单位） | `dsbit-business-api`（Q10a，假设 Keycloak realm 采用此名；实际部署未核实） | 已决名；实际配置 `UNKNOWN` |
| Issuer (`iss`) | Token 中签发者 URL；RS 精确匹配的完整 issuer 字符串；由它派生 JWKS URL | 来自环境变量 `ICPDF_PRODUCT_READ_ISSUER`；Q10c 技术建议值已确认，但实际完整 URL 依赖 IQ-10/IQ-22，当前运行值未核实；`.env.example` 的 `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api` 只是示例 | 技术值已决；生效条件未完成；实态 `UNKNOWN` |
| Audience (`aud`) | Token 预期资源服务器/受众，RS 只接受包含此值的 Token | `dsbit-business-api`（Q10b） | 已决 |

要求：
- `iss` 必须是完整字符串精确匹配，不做大小写归一、尾部斜杠修补、路径前缀“宽松匹配”；
- `aud` 必须为字符串等于 `dsbit-business-api`，或字符串数组包含该精确值；
- 不得因为三者同名（如都含 `dsbit-business-api`）而相互替代校验；issuer 必须包含 scheme/host（及 Keycloak 约定的 `/realms/<realm>` 路径，具体以环境配置和 IQ-10 确认为准），audience 是逻辑受众标识；realm 是 AS 内配置名。三者分别校验/配置。

### 3.2 JWT 验证参数与规则

| 项目 | 推荐/已决值 | 兼容/异常处理 | 标签/依据 |
|---|---|---|---|
| Token 形态 | JWT | 非 JWT/无法解析 → 401 `INVALID_TOKEN` | Q4 `OWNER_DECIDED`；实现 `VERIFIED` |
| 签名算法白名单 | 仅 `RS256` | 拒绝 `none`、`HS256`、`RS384`、`RS512`、`ES*`、`PS*` 等一切其他算法；不读取 token header 中任意算法来扩展白名单；拒绝算法混淆/降级；调用方不可指定算法 | Q10d `OWNER_DECIDED`；实现 `VERIFIED` |
| Issuer | 精确等于配置值；配置必须 HTTPS，仅 loopback 开发可 HTTP；不得含凭据/query/fragment，不以 `/` 结尾，无外围空白 | 不匹配 → 401 `INVALID_TOKEN`；不得回显期望 issuer 或差异原因 | Q10d / 实现 `VERIFIED`（issuer 最终值待 IQ-10） |
| Audience | 精确 `dsbit-business-api`（string 或 list 包含） | 不匹配/缺失/非字符串 list → 401 `INVALID_TOKEN` | Q10b `OWNER_DECIDED`；实现 `VERIFIED` |
| `exp` | 必填有限数值；要求当前时间严格 `< exp` | 缺失/非法/过期 → 401 `INVALID_TOKEN` | Q10d；实现 `VERIFIED` |
| `iat` | 必填有限数值；要求 `iat <= now` | 缺失/非法/未来时间 → 401 `INVALID_TOKEN` | Q10d；实现 `VERIFIED` |
| 最大寿命 | `exp - iat <= 300s` | 超出 → 401 `INVALID_TOKEN` | Q2a/Q10d；实现 `VERIFIED` |
| `nbf` | 可选；出现时须有限数值且 `nbf <= now` | 非法/未来 → 401 `INVALID_TOKEN` | Q10d；实现 `VERIFIED` |
| Clock skew | `0` 秒（不允许宽松时钟偏差） | 依赖 NTP/时钟同步（部署责任） | Q10d；实现 `VERIFIED` |
| `azp` | 必需、非空且非纯空白字符串；作为已验证 `client_id` | 缺失/非法 → 401 `INVALID_TOKEN` | 实现规范 `VERIFIED`；契约建议固化 `PROPOSED` |
| `scope` | 可选字符串；按空格拆分去空；缺失视为空集合；非字符串 → token 无效（401） | 空集合在 L2 因缺少 `product.read` → 403(a) | 实现 `VERIFIED` |
| `kid` | Token header 必需 `kid`，精确匹配 JWKS key | 缺失/未知 → `TokenInvalidError` 或受控 JWKS 刷新；最终不泄露原因 | Q10d；实现 `VERIFIED` |
| 公钥约束 | `kty=RSA`、`use=sig`、RSA ≥ 2048 位；忽略不可信 `jku/x5u/x5c` | 不符合约束的 key 不用于验签；不得访问 token 指定 URL | Q10d；实现 `VERIFIED` |
| 签名失败/未知 key/过期等 | 统一对外 401 `INVALID_TOKEN` + 固定挑战头 | 不对外区分具体失败原因；仅在内部受控审计（如已授权）记录规范原因枚举 | v4/Q1；实现 `VERIFIED` |

### 3.3 JWKS 发布、缓存、Key Rotation

| 项目 | 当前/推荐语义 | 异常与 fail-closed | 标签 |
|---|---|---|---|
| JWKS URL | 仅由配置 issuer 派生 `issuer + /protocol/openid-connect/certs`；不使用 token 提供的 JWK URL | issuer 不合法（非 HTTPS 等）启动/装配时 fail-closed | `VERIFIED` 实现；Q10d 方向 `OWNER_DECIDED` |
| 获取安全 | 不跟随 HTTP 重定向；总 deadline 3s（连接/读取预算2s+2s 不叠加等细节按 Q10d 实现）；TLS 验证 | 获取失败/超时/畸形 JWKS → `JwksUnavailableError` → 当前空体 500，不伪造 401，不回退旧缓存/空 key | `VERIFIED` 实现；外部状态码/体按 Q10d 决定仍 `OPEN` |
| 缓存 | 60s 懒缓存（进程级）；未过期直接使用 | 过期需刷新；缓存的存在不绕过签名/声明校验 | `VERIFIED` |
| 强制刷新冷却 | 30s 进程级冷却；单 in-flight 刷新 | 冷却期间遇到未知 `kid`/过期缓存 → fail-closed（不并发风暴，不返回过期缓存） | `VERIFIED` |
| `kid` 处理 | 仅在当前有效缓存/刷新后的可信 JWKS 中按精确 `kid` 查找 | 缺失/未知 `kid` → 受控刷新或 token 无效；不得猜测 key | `VERIFIED` |
| Key Rotation | Q10d 方向 90 天轮换；AS 发布新 key 后 JWKS 可包含旧+新公钥；RS 依靠 `kid` 与缓存刷新完成过渡 | 当前代码无密钥生成/轮换操作；具体责任方/操作流程未书面确认（Q10d 决定记录说明签名密钥责任方仍待书面确认），`NOT_AUTHORIZED` / `UNKNOWN` | Q10d；操作未授权 |
| 缓存/密钥更新对可用性影响 | 若 JWKS 无法刷新且本地无有效缓存，所有需验签请求失败（fail-closed）；不得接受未验签 Token 或降级为无认证通过 | 可用性影响与 500 响应策略属 Q10d 另行决定事项；监控/告警方案未实现 | 设计 `PROPOSED`；实现边界 `VERIFIED` |

### 3.4 备选与权衡（供 Owner 决策理解）

| 选项 | 变化 | 影响 | 推荐 |
|---|---|---|---|
| RS256 + JWKS 派生 URL + 60s/30s 缓存 + 300s TTL + 0 skew（现行/Q10d） | 保持现状 | 实现与决定一致；AS/JWKS 故障时本地 fail-closed；密钥轮换最长可能受缓存/冷却影响（需运维监控） | **推荐维持**，并补齐 JWKS 故障对外状态码决定 |
| RS256 + 静态配置公钥 | 不依赖 JWKS 运行时获取 | 轮换需人工同步，易中断；无自动 key rotation | 备选但运维风险高，不推荐作为默认 |
| 允许 ES256/多算法 | 扩大算法集合 | 增加算法混淆/实现复杂度；与 Q10d 已决 RS256 冲突 | 不推荐（需重开 Q10d） |
| 更长缓存（如 15 分钟） | 降低 JWKS 流量 | 密钥轮换/撤销传播变慢，与新 key 过渡延迟 | 不推荐；Q10d 已定 60s/30s/3s |
| 时钟偏差容忍（如 30s/60s） | 容忍时钟漂移 | 延长 token 有效/接受窗口，违反 Q10d 0 秒且与 300s TTL 风险边界冲突 | 不推荐（需重开 Q10d） |

### 3.5 Credential 生命周期建议

| 对象 | 有效期/轮换 | 存储/权限 | 当前状态 |
|---|---|---|---|
| `client_secret` | 长期有效，疑泄露时手动轮换（Scope v2 方向）；具体轮换流程、交接渠道、双 secret 过渡窗口待 Q9/IQ-11 | 仅 Morrishk 受控密钥存储；Ds Bit 侧 AS 只存哈希/等价保护形式（待存储申请）；不入库到源码/日志/响应 | `PROPOSED`；实施 `NOT_AUTHORIZED` |
| Access Token（JWT） | TTL 300s；禁用/撤销后最长 300s 自然失效；不设撤销名单 | 仅 Morrishk 服务端内存/受控缓存；不落持久日志；不写前端 | Q2a/Q2c/Q4 已决；实现认证客户端 `NOT_IMPLEMENTED` |
| Refresh Token | Q2b 仍 OPEN；推荐不签发（Client Credentials 重新取新 token） | 若签发必须另行决策存储/撤销/轮换 | `PROPOSED`/待决 |
| Signing Key / JWKS | 90 天轮换（Q10d 方向）；私钥仅 AS 受控存储；公钥经 HTTPS JWKS 发布 | 存储/生成/轮换 `NOT_AUTHORIZED`；责任方书面确认未完成 | Q10d 已决参数；实施未授权 |

## 4. 本决策项目录归属

- **D-INT-05**：Client Credentials 模式、Client 边界、secret 保管与泄露处置、AS 选型状态（Keycloak 已选但未授权部署/注册）。
- **D-INT-06**：JWT iss/aud/alg/JWKS/kid/exp/iat/nbf/clock skew/key rotation/cache/fail-closed 语义。
- **D-INT-07**：Scope 命名/隔离与与 Endpoint 映射见 `SCOPE_ENDPOINT_MATRIX.md`；`evidence.read` vs `product.evidence.read` 命名冲突需 Owner 决定。

## 5. 推荐摘要

1. 保持 Client Credentials + 自托管 Keycloak 已决方向；真实部署/Client/凭据/密钥继续 `NOT_AUTHORIZED`。
2. 采用 Q10d 已决 JWT 验证参数与当前实现一致：RS256 only、精确 iss/aud、`exp/iat/nbf` 零 skew、`exp-iat≤300s`、`kid` 必需、JWKS 60s/30s/3s fail-closed、无撤销名单。
3. 建议 Q2b 不签发 refresh token；建议 Q9 secret 由受控密钥存储保管并经安全渠道一次性交付/受控轮换；具体操作待 Owner 决策。
4. **JWKS 故障外部 HTTP 状态码与响应体**按 Q10d 仍 `OPEN`；在 Owner 决定前维持当前非契约的空体 500 fail-closed 实现，不擅自改成 401/503 或带细节错误体。
5. Credential 泄露：禁用 Client + 轮换 secret；既有 token 依赖 300s 自然失效；若要求快于 300s 需重开 Q2c 并补撤销机制。