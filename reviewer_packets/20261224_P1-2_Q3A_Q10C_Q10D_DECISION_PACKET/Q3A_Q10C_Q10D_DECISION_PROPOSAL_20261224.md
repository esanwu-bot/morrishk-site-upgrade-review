# Q3a / Q10c / Q10d 决策建议（AS 选型、各环境 issuer、JWT 验证与密钥治理）

- **授权依据：** 2026-12-24 Owner 授权推进 Q10c/Q10d 上游依赖并形成可执行决定
- **文档状态：** `DECISION_PROPOSAL`（技术值已收敛，待 Owner 签署；Q10c 的最终生效同时依赖 IQ-10/IQ-22 运维+安全书面确认）
- **实现边界：** 本文件不授权 WP-02 真实认证源码实现、不授权新增依赖/安装认证组件、不授权创建 OAuth Client 或凭据、不授权 AS 部署/连接/注册、不授权数据库/存储实施、不授权环境部署
- **修订记录：** R1（2026-12-24）按审核提交 `fb312ce` 的 Reviewer `CHANGES_REQUIRED` 意见修订：明确 JWKS 故障与 v4 冻结契约的边界、补全未知 `kid` 冷却期规则、收紧总超时预算、统一 Keycloak 实例/数据库隔离、收紧私钥保管表述、补充 NTP 失步处置；R2（2026-12-24）按 `cc43878` 的 Reviewer 意见修订：修正紧急轮换旧 Token 有效性语义、将 JWT 签名密钥责任标为待书面确认、明确 30 秒冷却为 RS 验证进程级并提供并发合并规则
- **日期：** 2026-12-24（Asia/Shanghai）

## 1. 既有约束（继续有效，不重开）

| 约束 | 值 |
|---|---|
| 调用方 | 单调用方：Morrishk 后端服务直接调用 Ds Bit Business API；不经过网关；单租户 |
| 授权类型 | OAuth 2.0 Client Credentials，客户端认证 `client_secret_basic` |
| Token 形态（Q4） | JWT；不再开放 JWT / opaque 选型 |
| TTL（Q2a） | Access Token TTL = 300s |
| 撤销边界（Q2c） | 禁用/撤销后失效时限 ≤ TTL（300s）；不引入 S4 撤销名单；依靠 JWT 自然过期 |
| Realm / Audience（Q10a/Q10b） | `dsbit-business-api` / `dsbit-business-api` |
| Token 端点错误（Q3b） | RFC 6749 §5.2 |
| 认证存储（Q5） | 与阶段 B 产品身份存储分开申请；目前无认证存储实施授权 |
| 审计（P1-3 / D-15） | 审计实现未授权、未实现；`correlation_id` 不是审计记录 |
| 签名密钥与 client_secret | JWT 签名密钥治理与 IQ-11 的 client_secret 轮换分开处理 |

## 2. Q3a：Authorization Server 选型结论

**建议决定（Q3a）：选择自托管开源 Keycloak，作为 Ds Bit 独立 Authorization Server；不采用自研最小 AS，不采用第三方云 IdP。**

| 项目 | 决定建议 |
|---|---|
| AS 产品 | 自托管开源 Keycloak（OAuth 2.0 / OIDC 服务端）；部署时锁定具体稳定版本与镜像摘要，不在本决定中指定未核实的版本号 |
| 部署边界 | 独立认证服务实例，与 Ds Bit 产品业务服务、Morrishk 站点隔离；**生产、预发、本地分别使用独立 Keycloak 实例和独立认证数据库**；仅使用不同 realm 不视为满足生产隔离；三方不共享签名密钥、客户端或认证数据 |
| Realm | `dsbit-business-api`（与 Q10a 一致） |
| 支持能力 | `client_credentials` 授权、JWT Access Token、JWKS 公钥发布、签名密钥管理与轮换、scope/audience 配置 |
| Token 端点错误 | RFC 6749 §5.2（Q3b 不变） |
| 认证存储 | 每个环境使用独立认证数据库（建议独立 PostgreSQL 或受支持的独立数据库实例）；与产品业务库、阶段 B 存储分离；**存储/数据库实施仍需按 Q5 单独授权** |
| 客户端（后续由 IQ-11 执行） | `morrishk-prod`、`morrishk-staging`、`morrishk-local`（按环境隔离）；`client_secret_basic`；不将凭据写入仓库或文档 |
| 不允许 | 自研 JWT 签发服务；把 Keycloak 管理接口暴露到公网；生产与预发/本地共用 Keycloak 实例、认证数据库、realm、客户端或签名密钥 |

**选择理由（简要）：** Keycloak 是成熟开源 OAuth/OIDC 组件，直接支持 Client Credentials、JWT Access Token、JWKS、密钥轮换和 scope/audience 配置，避免自研授权服务器在密钥管理、协议边界和错误处理上的安全风险；相比第三方云 IdP，不引入外部账号、跨境网络和凭据托管依赖，适合单调用方、单租户、自托管边界。

**明确不包含：** 不授权 AS 部署、容器/主机开通、数据库创建、realm/client/凭据创建、签名密钥生成、网络暴露或 Morrishk 实际调用。上述操作在 WP-02/后续部署授权中单独审批。

## 3. Q10c：各环境 issuer 与域名拓扑

建议采用 **IQ-10 选项 A**：在现有根域 `0668xgwl.com` 下使用独立子域，按环境子域隔离；**不复用 G0 `dsb.0668xgwl.com`**。以下主机名为建议值，最终以 IQ-10/IQ-22 的运维+安全书面确认（DNS/TLS 控制权与网络路径）为准。

| 环境 | API Base URL | AS Issuer（`iss` 精确值） | Token Endpoint | JWKS URL |
|---|---|---|---|---|
| 生产 | `https://api-dsbit.0668xgwl.com` | `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api` | `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api/protocol/openid-connect/token` | `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api/protocol/openid-connect/certs` |
| 预发 | `https://staging.api-dsbit.0668xgwl.com` | `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api` | `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api/protocol/openid-connect/token` | `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api/protocol/openid-connect/certs` |
| 本地 | `http://localhost:8000` | `http://localhost:8080/realms/dsbit-business-api` | `http://localhost:8080/realms/dsbit-business-api/protocol/openid-connect/token` | `http://localhost:8080/realms/dsbit-business-api/protocol/openid-connect/certs` |

**Q10c 规则：**

1. `iss` 必须逐字精确匹配本环境配置的 issuer；不得使用前缀匹配、通配符、忽略尾部斜杠或跨环境匹配。
2. 生产与预发仅使用 HTTPS；本地仅允许 `localhost` 回环 HTTP，不允许把本地 issuer 用于预发/生产。
3. 生产、预发、本地分别使用独立 Keycloak 实例、独立认证数据库，以及独立客户端、签名密钥和认证数据；不共享实例、数据库或密钥，仅使用不同 realm 不视为满足环境隔离；G0 `dsb.0668xgwl.com` 保持冻结预备环境身份，不复用、不做别名或重定向到新 API/AS。
4. 生产/预发网络路径按 **IQ-22 建议 A（公网 HTTPS + IP 白名单 + 限流）**；如运维/安全书面确认选择专线/VPN 或内网，则保持上述 issuer 逻辑值，但其 DNS/TLS/可达性按实际拓扑调整，不得默认假定公网可达。
5. 上述域名的 DNS 控制权、TLS 证书申请/续期、白名单来源、限流责任须由运维+安全书面确认；在确认前 Q10c 保持 `PROPOSED`，不得宣称已生效或已具备部署条件。

## 4. Q10d：JWT 验证与签名密钥治理参数

建议 Q10d 形成如下完整参数集；下列值覆盖 Owner 授权中要求的全部项目：

### 4.1 算法与密钥类型

| 项目 | 决定建议 |
|---|---|
| 允许的 JWT 签名算法白名单 | **仅 `RS256`**（RSASSA-PKCS1-v1_5 + SHA-256）。`alg` 必须严格等于 `RS256`；拒绝 `none`、`HS256/384/512`、`RS384/512`、`ES256/384/512`、`PS256/384/512` 及其他任何值 |
| 密钥类型/长度 | RSA，模长不低于 2048 bit；JWK 须为 `kty=RSA`、`use=sig`（若携带 `alg` 必须为 `RS256`）；不接受对称密钥（`oct`）或私钥材料进入 RS |
| 算法切换 | 任何新增算法或算法白名单变化必须另行 Owner 决定；不得由 token header 或配置文件隐式放宽 |
| 签名密钥来源 | 仅由 AS（Keycloak）的受控密钥管理机制生成、持有和轮换签名私钥；RS 不得接触私钥，只持有公钥并通过 JWKS 获取；不将私钥写入应用环境变量、Git、普通配置文件、日志、镜像或测试数据；具体密钥存储设施（Keycloak 内置密钥库、HSM/KMS 或外部密钥提供方）仍由 Q5/后续单独授权，不在本决定中选定 |
| 密钥标识 | JWT header 必须包含非空字符串 `kid`；按 `kid` 精确选择 JWK |

### 4.2 JWKS 获取、缓存、刷新与失败策略

| 项目 | 决定建议 |
|---|---|
| 公钥来源 | 仅本环境配置的 JWKS URL（`{issuer}/protocol/openid-connect/certs`）；不使用静态公钥作为常规路径，不接受 token 中 `jku`/`x5u`/`x5c` 或任意 URL 指定的密钥 |
| 传输安全 | 生产/预发使用 HTTPS 并校验证书；本地 `localhost` 可用 HTTP；禁止跟随跨主机重定向 |
| 获取超时 | 使用**单一 3 秒硬性总 deadline** 约束整个 JWKS 请求（覆盖 DNS、连接、TLS 与读取）；连接超时 2 秒、读取超时 2 秒分别为各自上限，**不将两者相加**作为总超时；到达总 deadline 必须取消请求；不无限重试 |
| 缓存 TTL | 60 秒；采用惰性获取/刷新（首次验证请求或缓存过期时获取），不要求后台刷新线程 |
| 未知 `kid`（刷新触发） | JWT header 缺少或为空字符串 `kid` → 401 `INVALID_TOKEN`。若当前缓存命中该 `kid`，直接验签；若未命中且距**本进程**最近一次强制刷新尝试已超过 30 秒冷却窗口，允许触发一次同步 JWKS 刷新（无论成功或失败均计入冷却起点）；刷新成功后按新 JWKS 精确匹配 `kid` |
| 未知 `kid`（冷却期与判定） | 30 秒冷却是 **RS 验证进程级**的进程本地状态，不要求也不引入共享数据库或分布式冷却存储；多个 RS 进程各自独立执行该限制。同一进程并发收到多个未知 `kid` 请求时，只允许一个同步刷新请求在途，其余请求等待并共享该次刷新结果，或按当前缓存状态判定，不得并发重复请求 JWKS。冷却期内不重复请求 JWKS，仅按当前缓存状态判断：① 缓存仍在 60 秒 TTL 内且仍无匹配密钥 → 401 `INVALID_TOKEN`；② 缓存已过期或不存在 → fail-closed 验证不可用（不是 401，也不是接受 Token），不得回退到过期缓存放行；③ 若本次刷新已执行且成功返回仍无匹配 → 401 `INVALID_TOKEN` |
| 刷新失败或缓存不可用 | 若当前缓存仍在 60 秒 TTL 内，仅可在命中 `kid` 时使用该新鲜缓存；因未知 `kid` 触发的刷新失败、或缓存 TTL 已过期且刷新失败/响应不可解析时，一律 **fail-closed**：拒绝接受未经验证的 Token，不得使用过期缓存放行；对外 HTTP 状态码/响应体按 §4.3“待确认服务端故障语义”处理，不在本决定中写成 500 空体 |
| 未知密钥/未知 `kid` 语义 | 不尝试遍历所有密钥“碰运气”；不做 `kid` 大小写/模糊匹配；不使用未列入 JWKS 的密钥 |

### 4.3 `iss`、`aud`、时间与声明校验

| 项目 | 决定建议 |
|---|---|
| `iss` | 必填；必须逐字等于本环境 Q10c issuer（见 §3）；不匹配或缺失 → 401 `INVALID_TOKEN` |
| `aud` | 必填；值须等于 `dsbit-business-api`，或为数组且包含 `dsbit-business-api`；缺失或不包含 → 401 `INVALID_TOKEN`。AS 必须通过 Keycloak audience mapper 将 `dsbit-business-api` 写入 Access Token 的 `aud` |
| `exp` | 必填；`now < exp`；`exp - iat ≤ 300s`；过期 → 401 `INVALID_TOKEN` |
| `iat` | 必填；`iat ≤ now`；`exp - iat ≤ 300s`；缺失/超过上限 → 401 `INVALID_TOKEN` |
| `nbf` | 可选；若存在则 `nbf ≤ now`；不通过 → 401 `INVALID_TOKEN` |
| 时钟偏差容忍度 | **`CLOCK_SKEW_SECONDS = 0`**（`exp`、`nbf`、`iat` 均不使用正向 leeway）。AS 与 RS 必须通过 NTP 同步；必须监控 NTP 同步状态与时钟偏差并配置告警（建议偏移 >1 秒告警、>5 秒严重告警，为运维建议值，不是协议参数）；同步失效或超过严重阈值时，由运维停止依赖该节点的签发/验证并修复时间同步，恢复后再放行；**不得通过自动放宽 leeway 掩盖时间同步故障**；若后续要求放宽，须重新评估 Q2a/Q2c 的 300 秒硬上限并另行 Decide，不采用历史文件中的 60 秒候选值 |
| `scope` | 仅验签及全部声明校验通过后读取；按空格分隔的 `scope` 字符串解析；`product.read` 是否授予由 L2 按现有 403(a) 规则检查 |
| `client_id` | 取自已验签 token 的 `azp`（必填）；不从请求头/查询参数/请求体自报身份推断；`client_id` 不回显到响应或错误体 |
| 其他 header | 不因 `typ`/`cty` 等声明放宽验证；`kid` 之外不信任任何 key URL 类 header |
| 失败对外形态（v4 已定义） | 无效 token（验签失败、`iss`/`aud`/`exp`/`iat`/`nbf` 等声明校验失败）→ 401 `INVALID_TOKEN`；缺失/不足 scope → 403(a) `FORBIDDEN` + `insufficient_scope`；按 v4 固定响应结构，不泄漏具体失败原因、异常、Token 或密钥信息 |
| JWKS/验证依赖不可用（待确认服务端故障语义） | 保持 **fail-closed**：绝不接受未经验证的 Token；但 7d23704 冻结的 product.read v4 仅定义 400/401/403 固定响应，**500 空体不属于 v4 已定义契约**。该场景的外部 HTTP 状态码与响应体标记为**待单独确认的服务端故障语义**：在 Owner 明确其与 v4 的关系（例如作为 v4 之外的框架默认 500，或另行定义）前，不在本决定中锁定为 500 空体，不在实现或测试中将其断言为 v4 契约 |

### 4.4 签名密钥轮换、旧密钥保留与撤销边界

| 项目 | 决定建议 |
|---|---|
| 常规轮换周期 | 每 **90 天** 生成新签名密钥并切换为 active；建议由 Ds Bit AS 运维责任方执行并留存受控操作记录；**具体责任人及其职责须另行书面确认，本条不构成对 IQ-11 既有责任范围的扩展**；JWT 签名密钥责任与 IQ-11 的 `client_secret` 轮换分开记录 |
| 轮换重叠 | 新 key 先发布到 JWKS 并成为 active；旧 key 保留为 passive（继续出现在 JWKS，支持旧 token 验签），直到所有由旧 key 签发的 token 过期（≤300s）且所有 RS 的 JWKS 缓存已刷新（≤60s）；**建议运维重叠保留 24 小时**，24 小时是保守运维余量，不是协议参数或 Q10d 硬性协议要求 |
| 旧密钥删除闸门 | 删除旧公钥前须确认：① JWKS 不再返回该 key；② 所有 RS 已完成缓存刷新或已超过最大缓存 TTL（60s）并验证；不得仅凭“已通知”或仅等待时间推定所有缓存已失效 |
| 紧急轮换（怀疑泄露） | 立即生成新密钥并激活、发布至 JWKS，尽快从 JWKS 移除旧公钥；已签发 Token 的协议有效期仍受 `exp` 和 300 秒 TTL 限制。旧公钥移除后，RS 在刷新 JWKS 前可能仍使用缓存中的旧公钥接受尚未过期且签名有效的旧 Token；**RS 刷新 JWKS 并确认旧公钥不存在后，必须拒绝使用该旧密钥的 Token，即使其 `exp` 尚未到期**。**不承诺紧急轮换期间旧 Token 一定可以存续至完整 TTL**；不宣称“即时撤销所有 Token”，不依赖 S4 撤销名单（Q2c 不变） |
| 撤销边界 | 沿用 Q2c：不引入 Token 撤销名单/在线 introspection；client 被禁用或 client_secret 轮换不撤回已签发 JWT，已签发 JWT 最长在 300 秒内自然过期；若要求更短失效窗口，需重新裁定 Q2c 并另行授权撤销存储 |
| client_secret 区分 | `client_secret` 的轮换周期、双活窗口、执行方式、审计与保管由 IQ-11 继续处理；不得与 JWT 签名密钥共用责任记录或密钥材料；本决定不授权实际凭据操作 |

### 4.5 Keycloak 侧需落地的配置要求（后续实施，不在本决定授权范围）

1. Realm `dsbit-business-api`；Access Token 生命周期 300 秒；启用 `client_credentials`、`client_secret_basic`。
2. Access Token 使用 `RS256`，Realm 签名密钥仅使用 RSA 签名密钥；JWKS 端点开启。
3. 配置 Audience mapper，使 Access Token 的 `aud` 包含 `dsbit-business-api`；配置客户端 scope，使 `product.read` 出现在 `scope` 中。
4. 生产、预发、本地各有独立 Keycloak 实例和独立认证数据库，并使用独立 realm、客户端和签名密钥；不共享实例、数据库、密钥或客户端；仅使用不同 realm 不视为满足隔离；本地使用合成数据。
5. 不启用 S4 撤销名单或在线 introspection 依赖；错误端点遵循 Q3b（RFC 6749 §5.2）。

## 5. 本决策形成的可执行值清单（供 Owner 签署）

| 决定项 | 建议结论 | 状态 |
|---|---|---|
| Q3a | 自托管开源 Keycloak；生产/预发/本地分别使用独立 Keycloak 实例与独立认证数据库 | 待 Owner 签署 |
| Q10c | 生产/预发/本地 issuer 按 §3 表；生产/预发 HTTPS；本地 localhost；不复用 G0 域名 | 待 Owner 签署 + IQ-10/IQ-22 运维/安全书面确认 |
| Q10d | 仅 RS256；JWKS 60s 缓存、3s 总 deadline、未知 kid 单次刷新（RS 验证进程级 30s 冷却，按缓存状态区分 401/验证不可用）、JWKS 故障 fail-closed（外部 HTTP 形态另行确认，不写成 v4 契约）；iss 精确匹配；aud=`dsbit-business-api`；0 秒时钟偏差 + NTP 监控告警；90 天轮换、建议 24h 重叠（签名密钥责任待书面确认）；紧急轮换不承诺旧 Token 存续至完整 TTL；Q2c 撤销边界不变 | 待 Owner 签署 |
| WP-02 实现 | **未授权**；需另行确定源码、依赖及测试环境授权 | 维持 `NOT_AUTHORIZED` |
| product.read 整体 | **NOT_READY**；AS 选型/参数决定不等于认证实现或交付验收 | 维持 |

> **Q10d 签署边界：** 签署 Q10d 仅确认上表所列 JWT 验证与密钥治理参数及 fail-closed 原则，不自动确认 JWKS 故障的外部 HTTP 状态码/响应体。该对外语义按 §4.3“待确认服务端故障语义”由 Owner 另行决定；确认前不得在实现或测试中断言为 500 空体或 v4 已定义契约。

## 6. 待签署与责任方确认

| 角色 | 确认事项 | 签署人 / 日期 |
|---|---|---|
| Owner | 接受 Q3a、Q10c、Q10d 建议值 | ____________________ |
| 运维（IQ-10/IQ-22） | 确认根域 `0668xgwl.com`、DNS/TLS 责任、环境隔离、IQ-22 网络路径 A 或替代方案 | ____________________ |
| 安全（IQ-10/IQ-22） | 确认域名/拓扑、白名单与限流边界；如与运维为同一人兼任，须注明“兼任、非独立双人交叉确认” | ____________________ |

> 说明：本节签署栏为空白，未由执行侧代填。签署前，Q3a/Q10c/Q10d 仅为本决策建议，不能表述为 `OWNER_DECIDED` 或已获 WP-02 实施授权。本文件不修改 `DECISION_REGISTER.md`、`PHASE0_OPEN_QUESTIONS_MATRIX.md` 或任何正式登记；如需登记，由 Owner 另行出具书面决定后执行。