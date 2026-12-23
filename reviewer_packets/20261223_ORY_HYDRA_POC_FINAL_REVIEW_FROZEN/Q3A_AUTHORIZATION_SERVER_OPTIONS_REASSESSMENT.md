# Q3a Authorization Server 技术选型重新评估

| 项 | 值 |
|---|---|
| 工单 | `WO-Q3A-REASSESS-001` |
| 文档状态 | `PENDING_OWNER_REVIEW` |
| 日期 | `2026-12-23` |
| 性质 | 技术选型研究、依赖核对、Owner 决策准备 |
| 是否构成授权 | **否**：不构成 AS 实施、部署、注册、凭据、JWT 密钥、JWT 验签或 DNS/Nginx/TLS/网络操作授权 |
| 当前 Q3a 状态 | 保持 `Q3a = D（暂缓）`，直到 Owner 另行书面裁定 |
| 权威基线 | `esanwu-bot/morrishk-site-upgrade-review` `main@acab0473d64dd5a4e9eac621625e04de16924584`；正式登记内容对应 PR #3 合入的 12 个文件 |
| 评审状态 | `Reviewer: PENDING`（独立 Reviewer 尚未验收） |

## 0. 结论摘要（仅为技术分析与建议，不是 Owner 裁定）

1. **推荐候选：`AS-2 + JWT`——成熟开源 Authorization Server 自托管，启用 OAuth 2.0 Client Credentials，并签发非对称签名 JWT access token。**
   - 组件候选：首选评估 **Ory Hydra**（聚焦 OAuth2/OIDC 协议、Go 实现、适合 M2M，无用户登录场景不构成负担）；备选 **Keycloak**（生态成熟、管理界面完整，但 JVM 与数据库等运维面更大）。
   - 具体组件选择和 PoC 仍需 Owner 另行授权；本报告只建议 Q3a 方向，不启动 PoC、安装或部署。

2. **不推荐把“纯自建 AS”作为首选，但保留为有条件备选（`AS-1`）。**
   - 单调用方、Client Credentials 场景下自建最小 AS 的控制力最强、外部依赖最少；但需要自行承担 OAuth 协议安全、JWT 签发、密钥保管与轮换、JWKS 分发及长期维护。
   - 若 Owner 明确要求自建，必须限定为最小功能面、基于成熟密码学/JWT 库、禁止手写密码学，并要求独立安全复核与单独的密钥管理责任。

3. **第三方托管 AS/SaaS（`AS-3`）作为有条件备选，不作为首选。**
   - 优点是供应商负责签名密钥与协议维护；但会引入外部网络/供应商依赖、issuer 域名与 IQ-10/IQ-22 拓扑的外部约束，以及合同、数据边界和故障域问题。
   - 若运维/密钥管理无法由 Ds Bit 侧承担，且 Owner 接受第三方依赖，可再评估。

4. **Token 形态以 JWT 为推荐主路径，Opaque 仅作为回退。**
   - JWT 是 2026-12-12 Owner 已决定的**技术方向（Q4）**；300 秒 TTL（Q2a）与 `≤ TTL（300s）` 禁用/撤销失效上限（Q2c）已登记。
   - Opaque 需要 RS 依赖 introspection 或共享状态存储，改变 Q4 既定方向和运行故障域；只有在 K1 要求快于 300 秒失效，或 Owner 不接受 JWT 签名密钥管理时，才建议重新评估 Q4/Q2c。

5. **推荐不等于批准。** 即使 Owner 接受方向，进入实现前仍至少需要解决：Q10c issuer、Q10d 验签与密钥参数、K1 撤销机制、Q5 存储单独申请、JWT 签名密钥责任归属（IQ-11 明确不含）、IQ-10 环境入口与 IQ-22 网络路径、Q8c 验签实现授权，以及 AS 部署/运维责任。

## 1. 评估范围与架构前提

本报告评估对象为 Ds Bit Business API 的调用者认证架构：

```text
[PROPOSED，尚未部署]
Morrishk 后端服务（OAuth2 Client）
    │  client_id + client_secret，HTTPS，grant_type=client_credentials
    ▼
Ds Bit Authorization Server（候选 AS-1 / AS-2 / AS-3；当前不存在）
    │  签发 access token（JWT 或 opaque）
    ▼
Ds Bit Business API / Resource Server（product.read）
    └─ L1 认证 → L2 scope 校验 → L3 资源读取；D-15 审计（未实现）
```

已知前提：

- 调用方是 Morrishk 后端服务，直接调用，不经过用户浏览器，不做终端用户委托。
- 单租户、单一业务调用方；按环境区分客户端，规划名称为 `morrishk-prod` / `morrishk-staging` / `morrishk-local`（主设计 §4.2，`PROPOSED`）。
- 采用 OAuth 2.0 Client Credentials Grant（RFC 6749 §4.4）。
- Ds Bit 侧目前**没有** Authorization Server、Token 签发或 Token 校验代码；`serve_b2b.py` 的 OAuth2 路由是静态桩，返回固定串且不校验凭据，不能当作安全边界。
- Ds Bit 仓库 `icpdf-extractor@818bcadfbf056337df2c2c598c24ac6689415c46` 已实现 RS 侧认证框架与抽象校验接口（Q8=A），但**没有真实 JWT 验签、没有密钥加载、没有 JWKS、没有 issuer 配置**；无注入校验器时 fail-closed 返回空体 500。
- 当前无认证存储授权（Q5 仅确定“单独申请”路径），无 JWT 验签实现授权（Q8c），无 AS 实施/部署授权，Q3a 仍为 D（暂缓）。

## 2. 既有决定、登记与责任方确认（严格分类）

### 2.1 已有 Owner 决定 / 已正式登记 / 责任方确认

| 事项 | 类别 | 当前状态 | 关键范围与说明 |
|---|---|---|---|
| Q3a Authorization Server 方向 | 已有 Owner 决定 | `OWNER_DECIDED`：**D（暂缓）**（2026-12-12） | 等待 IQ-10、IQ-11、IQ-21 按原路径完成组织决策；暂缓不等于否决自建最小 AS；不授权 AS 开发/部署/注册/凭据 |
| Q3b Token 端点错误格式 | 已有 Owner 决定 | 遵循 RFC 6749 §5.2 | 与 v4 RS 契约相互独立；不代表 Token 端点获准实施 |
| Q4 Access Token 形态 | 已有 Owner 决定 | **JWT**（技术方向） | 不授权 JWT 签发、密钥部署、验签代码；撤销机制仍未确定 |
| Q2a Access Token TTL | Owner 决定 + 已登记 | `OWNER_DECIDED` / `REGISTERED`：300s（2026-12-22 登记） | 仅适用 Access Token，不适用 `client_secret`；在 IQ-12 内仅 Q2a、Q2c 子项登记，IQ-12 整体仍部分登记 |
| Q2c 禁用/撤销后失效时限 | Owner 决定 + 已登记 | `OWNER_DECIDED` / `REGISTERED`：≤ TTL（300s） | “依靠 JWT 自然过期、不需要撤销名单 S4”仅作为**条件性历史假设**保留，不是已批准机制；待 Q3a/Q10d 衔接 |
| Q5 认证存储授权路径 | 已有 Owner 决定 | **A：单独申请**，在 Q3a 确定后提出 | 目前**没有任何认证存储授权**；S1 Client 注册、S2 签名私钥、S3 公钥/JWKS 均未获存储授权 |
| Q1 认证失败错误方向 | 已有 Owner 决定 | **B**：认证失败 401，授权/资源失败 403 | 需正式契约变更；不授权认证编码 |
| Q8a/Q8c RS 认证框架 | 已有 Owner 决定 | Q8a：仅 RS 侧认证框架 + 抽象校验接口；Q8c：不实现 JWT 验签 | 不写算法、密钥加载、JWKS、issuer；不接真实 AS；无注入校验器 fail-closed |
| Q10a realm / Q10b audience | 已有 Owner 决定 | 均为 `dsbit-business-api` | 已写入契约 v4 讨论并冻结；不代表任何 scope 已授予；Q10c/Q10d 仍 OPEN |
| IQ-11 客户端注册与 secret 轮换 | 责任方确认 + Owner 决定 + 已登记 | `RESPONSIBLE_PARTY_CONFIRMED` / `OWNER_DECIDED` / `REGISTERED`：B | Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换；**不含 JWT 签名密钥管理与轮换**；轮换窗口、双活窗口、执行方式、审计、保管要求仍 `OPEN`；不授权实际凭据操作；`wuxiaoxian` 兼任安全+运维，非独立双人交叉确认 |
| IQ-21 非生产凭证 | 责任方确认 + Owner 决定 + 已登记 | `RESPONSIBLE_PARTY_CONFIRMED` / `OWNER_DECIDED` / `REGISTERED`：A + 三项限制 | 仅政策方向：本地/预发非生产凭证，严格隔离，禁止指向生产数据；`client_secret` 不入 Git/文档/提交历史；测试后撤销；**不授权**任何凭据签发/创建/存储/分发/使用、OAuth/AS 实施或部署；同一人兼任两角色 |
| IQ-10 入口与环境方向 | Owner 方向确认（本工单前提）+ 环境核验部分 | 方向已确认；实际环境/域名拓扑仍部分确认 | 入口与环境方向按工单前提已获 Owner 确认；但 `<domain>`、dev/staging/prod 隔离、G0 复用与 DNS/Nginx/TLS/网络/部署操作仍需单独确认与授权；权威矩阵仍记 `PARTIALLY_CONFIRMED` |
| IQ-22 网络路径 | 开放问题 | `OPEN` / `PARTIALLY_CONFIRMED` | 公网 HTTPS/IP 白名单、专线/VPN、同机内网 A/B/C 未裁定；影响 AS 端点与 JWKS 网络可达性 |
| IQ-12 限流配额、环境区分、Q2b | 开放问题 | `OPEN` | IQ-12 整体部分登记；Q2b refresh token、限流配额、是否按环境区分均未决 |
| Q10c issuer | 开放问题 | `OPEN` | 不得由 IQ-10 B 的 `dsb.<domain>/api/v1` 直接推定；issuer 与 API Base URL 语义不同 |
| Q10d JWT 验签方式及参数 | 开放问题 | `OPEN` | 签名算法、JWKS/静态公钥、`kid`、缓存、时钟偏差、验签实现均未定 |
| K1 撤销传播 | 开放问题 | `OPEN` | client 禁用或 Token 撤销后的失效机制与时限受 Token 形态、TTL、RS 状态查询/撤销名单、AS 可用性共同约束 |
| Q8c JWT 验签实现 | 无授权 | `NOT_GRANTED` | 不授权算法选择、密钥/JWKS、issuer 配置或任何 JWT 验签代码 |
| 独立 Reviewer 验收 | 审查状态 | `PENDING` | 所有相关正式登记与契约的独立 Reviewer 验收均未完成 |

### 2.2 本报告的技术分析与建议

本报告以下章节（§3–§8）均为**技术分析与建议**，最高性质为 `PROPOSED_NOT_APPROVED`，不产生任何状态升级或实施授权。

## 3. 方案空间：AS 部署形态与 Token 形态应分开评估

`自建 AS`、`托管/第三方 AS` 是**部署与责任形态**；`JWT`、`Opaque` 是 **Token 形态**。二者不是四个互斥选项，应按组合评估：

| 组合编号 | AS 形态 | Token 形态 | 定位 |
|---|---|---|---|
| `AS-1 + JWT` | 自建最小 AS | JWT | 有条件备选：控制力最强，自担协议与密钥风险 |
| `AS-2 + JWT` | 成熟开源 AS 自托管（Ory Hydra 首选评估，Keycloak 备选） | JWT | **推荐首选** |
| `AS-3 + JWT` | 第三方托管 AS / SaaS（如 Auth0、Entra ID、Cognito 等） | JWT | 有条件备选：依赖外部供应商与网络 |
| `AS-1/2/3 + Opaque` | 任一 AS 形态 | Opaque | 回退方案：仅在 K1 要求 <300s 或 JWT 密钥管理被否决时重开 Q4 |

## 4. Authorization Server 形态比较

### 4.1 `AS-1`：自建最小 Authorization Server

- **适配性**：仅实现 `POST /oauth/token`（`client_credentials`）、客户端注册/轮换管理（内部受控入口）、JWT 签名、JWKS 公钥发布（可选 `revoke`/introspection 仅在需要时），不实现授权码、用户登录、同意页、动态客户端注册。对单租户/单调用方最贴合。
- **client 注册与 secret 生命周期**：需自建 client registry（client_id、secret 哈希、scope、enabled、环境标识、轮换双活字段）和轮换操作流程。IQ-11 已把注册与 secret 轮换责任给 Ds Bit 团队，但自建时仍需具体存储授权（Q5）、轮换窗口与审计细节。
- **issuer / audience / 算法 / 密钥**：issuer 需 Q10c 决定，可在域名确定后使用自有环境域名；audience 已定 `dsbit-business-api`；签名算法由 Q10d 决定（建议仅非对称算法并设算法白名单，禁止 `none`/对称共享密钥，但本报告不裁定具体算法）。**JWT 签名私钥与轮换不属于 IQ-11 已确认的 `client_secret` 责任范围**，必须另行指定密钥保管与轮换责任。
- **JWKS / introspection / token status**：采用 JWT 时需实现并维护 JWKS 与公钥缓存/轮换窗口；默认无 introspection/状态存储，K1 依赖 300s 自然过期与 Q10d 时钟偏差控制；若需更快撤销则补 S4 撤销名单。
- **TTL / 过期 / 客户端**：可严格按 300s 签发；Morrishk 每 300s 获取新 token，需单飞与提前刷新；401 后刷新一次。若 AS 不可用，已签发 token 可继续使用至到期，但无法获取新 token；故障策略（Q11）需明确 fail-closed。
- **环境隔离**：天然可为 dev/staging/prod 分进程/实例、独立配置目录、独立密钥与 client 注册表；但“不同配置文件”不等于隔离，仍需独立数据存储、独立凭据、独立网络/主机边界与部署证据。
- **运维/故障/审计/安全责任**：组件最少、外部依赖最少；但 Ds Bit 团队需自行承担 OAuth 协议正确性、密码学库升级、安全漏洞修复、密钥备份/轮换、审计日志（不得记录 token/secret）。错误实现风险最高。
- **与 IQ-10/11/21 符合性**：issuer/端点可适配未来自有域名；IQ-11 边界清晰但留下签名密钥责任空白；IQ-21 仅政策允许非生产凭证，实际本地/预发凭证仍需单独授权。
- **主要风险**：自研协议/状态机缺陷、secret 比较与哈希实现错误、签名密钥泄露或轮换失败、JWKS 缓存不一致、审计缺失、长期维护人力不足。

### 4.2 `AS-2`：成熟开源 AS 自托管（推荐首选）

- **组件候选（技术分析，未验证部署）**：
  - **Ory Hydra**：Go 实现、聚焦 OAuth2/OIDC，支持 Client Credentials、JWT、JWKS、introspection、revocation；需数据库，Admin API 必须限制在内网/受控入口；适合仅需 M2M 的场景。
  - **Keycloak**：成熟全功能 IdP，支持 Client Credentials、JWKS、introspection、revocation、客户端管理与审计；适合需要管理界面和生态支持的团队，但 JVM、管理控制台、数据库和升级运维面更大。
- **适配性**：两者均完整支持 Client Credentials；用户登录、授权码、同意页等能力应关闭或限制，不作为本场景功能。单调用方下管理对象很少，主要成本在部署与运维而非功能。
- **client 注册与 secret 生命周期**：由 Ds Bit 团队通过受控 Admin API 或管理控制台完成注册与轮换，符合 IQ-11 B 的角色边界；secret 由 AS 生成/哈希存储，需配置双活窗口与审计，具体细节仍 `OPEN`。不要使用自注册/动态注册。
- **issuer / audience / 算法 / 密钥**：issuer 可由自托管 AS 配置为自有域名下的独立 issuer（Q10c 仍需 Owner 决定）；audience `dsbit-business-api` 通过客户端/scope 或 token claim 映射；签名密钥由 AS 生成/管理，JWKS 内建，具体算法、密钥长度、轮换周期和旧公钥保留期由 Q10d 决定；运维方仍需负责密钥备份、访问控制与轮换执行，但无需自行实现密钥轮换协议。
- **JWKS / introspection / token status**：JWT 下 RS 通过 JWKS 获取公钥并缓存，不逐请求调用 AS；若未来改为 opaque 或需即时撤销，同一类 AS 通常可提供 introspection/revocation，减少后续改造量。仍需验证 RS 的 JWKS 获取网络路径（IQ-22）与缓存/刷新行为。
- **TTL / 过期 / 故障模式**：支持配置 300s TTL；AS 不可用时，已签发 JWT 在有效期内仍可由 RS 本地验证，但 Morrishk 无法续签，需明确故障降级策略；AS 依赖的数据库故障会影响签发/管理面。需监控 Token 端点、延迟、错误率、密钥到期、数据库健康。
- **环境隔离**：**必须每个环境独立 AS 实例（或至少独立部署单元）、独立数据库/数据目录、独立签名密钥集、独立 client 注册与 secret**；仅在同一实例中用不同 realm/tenant 不能自动满足 IQ-10/IQ-21 对生产与非生产严格隔离的要求。dev 可用本地测试替身/隔离实例；staging 与 prod 必须独立。实际主机/域名/TLS/网络仍需 IQ-10/IQ-22 裁定。
- **运维/审计/安全责任**：协议与密钥轮换代码由开源社区维护，Ds Bit 团队负责版本升级/漏洞修补、数据库备份、监控告警、管理员权限、配置基线、审计留存；安全责任仍归 Ds Bit，不因采用第三方组件而转移。
- **与既有决策符合性**：满足 Q4 JWT、Q2a 300s、Client Credentials、单调用方；client 注册/secret 轮换可由 Ds Bit 团队执行（IQ-11）；不自动满足 IQ-21 实际凭据授权，也不改变 Q5 存储授权要求（AS 数据库属于新的认证存储，须单独申请）。
- **主要风险**：数据库/服务运维增加故障点；Admin API 暴露面；默认配置过宽（需关闭不必要流程、限制端口、加固 TLS）；组件选择后升级与 CVE 响应；签名密钥备份与旧公钥保留期管理。

### 4.3 `AS-3`：第三方托管 AS / SaaS

- **适配性**：多数托管 IdP 支持 Client Credentials 与 JWT；但平台通常面向多租户/用户登录，配置项多，必须关闭无关功能并核验免费/付费套餐是否包含所需特性与日志保留（不作为本报告结论，需采购/技术验证）。
- **client 注册与 secret 生命周期**：Ds Bit 团队在供应商控制台/API 注册客户端与轮换 secret，角色责任可与 IQ-11 对接；但需管理供应商账号权限、MFA、审计导出与人员离职交接。
- **issuer / audience / 算法 / 密钥**：issuer 通常为供应商固定域名/租户 URL，或需自定义域名与额外 DNS/TLS 配置；与 IQ-10 的 `dsb.<domain>` 无自动对应关系，Q10c 仍须单独决定；签名密钥与轮换由供应商管理，降低自持私钥压力，但仍需核验算法、密钥轮换通知、JWKS 行为与可用性 SLA。
- **JWKS / introspection / token status**：RS 需通过公网或专线访问供应商 JWKS 端点并缓存；若选 opaque，还需访问供应商 introspection；跨环境需依赖供应商租户/项目隔离。
- **TTL / 过期 / 故障模式**：TTL 可配置 300s；供应商故障或网络不可达时无法签发新 token，已有 JWT 在到期前仍可本地验证；外部故障不受 Ds Bit 控制，且可能受出口网络策略、DNS、证书影响。需要供应商 SLA、状态页、告警与应急替代方案。
- **环境隔离**：应使用独立租户/项目/应用与独立凭据；若共用同一租户仅用不同 client 前缀，不足以证明生产与非生产隔离；需核验供应商日志、管理员权限与跨租户访问边界。
- **运维/审计/安全责任**：供应商负责平台运行与签名密钥基础设施；Ds Bit 团队仍负责客户端配置、secret 保管、权限最小化、日志导出/留存、合同与数据合规。需评估数据驻留、跨境、供应商访问、审计导出费用和锁定风险。
- **与既有决策符合性**：可满足 Q4 JWT 与 Client Credentials，但 issuer/域名与 IQ-10 存在额外协调成本；IQ-21 非生产凭证需独立测试租户，仍不获操作授权。
- **主要风险**：外部依赖与供应商锁定、issuer 外部化、网络出口/跨境、合同与价格变化、日志/数据边界、环境误配（测试与生产共用租户）。

## 5. Token 形态比较：JWT vs Opaque

| 维度 | JWT access token | Opaque access token |
|---|---|---|
| 与既有 Q4 决定一致性 | 高：Q4 已定 JWT 技术方向 | 低：需重新打开/变更 Q4；不建议在 Owner 未重新裁定前采用 |
| Client Credentials / 单调用方适配 | 高：AS 签发自包含 token，RS 本地校验 | 高：AS 签发随机串，RS introspection 或查共享状态；逻辑简单但运行依赖增加 |
| issuer / audience / 签名算法 / 密钥 | 需确定 Q10c issuer、Q10b audience、Q10d 算法与密钥管理；非对称签名 + JWKS；私钥只存 AS 侧安全存储 | 无需签名算法/JWKS；但需客户端认证 introspection 端点，维护 token 状态存储；AS 数据库/密钥保护仍必要 |
| JWKS / introspection / token status 依赖 | RS 通过 JWKS（缓存）验签；不逐请求调用 AS；无需 token 状态存储（若不要求即时撤销） | RS 每次（或缓存内）调用 introspection 或访问共享状态存储；AS/DB 成为认证路径强依赖 |
| Token 撤销 / K1 传播 | 无撤销名单时依赖 300s TTL 自然过期，满足 Q2c 上限的**前提是时钟偏差与 TTL 控制严格一致**；若要求 <300s 需撤销名单 S4 或改为状态校验 | 可较快失效：AS 删除/标记 token 或 introspection 返回 inactive；传播取决于缓存与 introspection 时效，仍需定义上限 |
| TTL 300s 与过期处理 | `exp`、`iat`、`nbf` 可校验；需 Q10d 定义 clock-skew。**若允许 60s 时钟偏差且不缩短 TTL，实际可接受窗口可能超过 300s，与 Q2c 冲突**；须显式避免 | AS 状态记录 `expires_at`/`revoked_at`，RS 依赖 introspection 返回；需定义缓存 TTL 与 AS 故障策略 |
| dev/staging/prod 隔离 | 每环境独立 issuer、独立签名密钥、独立 JWKS、独立 client；不得跨环境复用密钥/token | 每环境独立 AS 数据库/token 命名空间、独立 client 与 introspection 凭据；不得跨环境共用状态存储 |
| 可运维性 / 故障模式 | RS 可离线本地验签，AS 短时故障不影响已签发 token；JWKS 缓存/刷新与签名密钥轮换需运维；故障域相对小 | RS 依赖 introspection/共享存储可用性；AS/DB 故障可能阻断全部 API 请求（除非缓存，但缓存又削弱撤销实时性）；需容量/延迟/熔断 |
| 审计与安全责任 | Token 载荷可被解码，禁止放入敏感信息；client_id/scope 可写入受控审计；需防止 alg 混淆、`kid` 错配、签名绕过 | Token 不透明，泄露后无法读取声明；AS 记录签发/撤销状态；审计需从 introspection 结果取 client_id/scope；数据库含 token 状态需加密/访问控制 |
| 存储依赖（Q5） | AS 侧：client 注册/secret 哈希 + 签名私钥/JWKS 元数据；RS 侧无需 token 存储；若加撤销名单则需 S4 | AS 侧：client 注册/secret + token 状态/撤销表；RS 侧可能需缓存；S1–S4 均需授权 |
| 泄露影响与最小权限 | JWT 在 300s 内可能被重放；短 TTL 限制窗口；需 HTTPS、不落日志、不在 URL | Opaque 不泄露声明；被重放仍可使用至过期/撤销；需防止 token 哈希/状态存储泄露 |
| 总体建议 | **主路径**：与 Q4 一致，故障域较小；需补齐 Q10c/Q10d/K1 | **回退**：仅当 K1 要求 <300s 或 JWT 签名密钥管理被否决；需重开 Q4/Q2c 并新增 introspection 服务依赖 |

**关键一致性提醒（技术分析）**：Q2c 登记的是“禁用或撤销后 Token 最长还能用 300s”。若 JWT 使用 `exp = iat + 300s`，但 RS 允许 60 秒 clock-skew 容差，则最坏情况下过期后仍被接受约 60 秒，实际窗口可能达到 360 秒；Q10d 必须明确是否将 clock-skew 纳入 300 秒预算，或通过缩短 TTL/严格校时保证不突破 Q2c。本报告不自行裁定该参数。

## 6. K1 撤销传播分析

K1 不是单一参数，而是以下要素联动：Token 形态（JWT/opaque）+ RS 是否查询 AS/状态存储 + TTL（Q2a 300s）+ 撤销传播机制（S4 撤销名单、introspection、广播）+ AS/RS 故障策略（Q11）。

在当前已登记边界下：

- **JWT + 无 S4 撤销名单**：client 被禁用后，AS 不再签发新 token；已签发 token 在 `exp` 前仍可被 RS 本地验签通过。由于 TTL=300s，最迟约 300s 失效（需处理上述时钟偏差问题）。这**原则上可满足 Q2c 的 ≤300s 上限**，但 Owner 尚未批准“无撤销名单”的具体机制；Q2c 历史实现假设仍为条件性。
- **JWT + S4 撤销名单/状态查询**：可支持更短失效窗口或即时撤销，但增加 AS 状态存储与 RS 查询/缓存依赖，需要 Q5 存储授权和 Q8c 验签/校验实现扩展。
- **Opaque**：通过 AS token 状态（`revoked_at`）与 introspection/共享存储传播，需明确传播上限、缓存策略和 AS/DB 故障时的 fail-closed 行为；K1 更容易做到短窗口，但运行耦合更高。
- **签名密钥泄露/轮换**：无论 client 撤销如何，JWT 场景必须定义紧急轮换、旧公钥下架窗口（至少覆盖最大 token 有效期）和 JWKS 缓存刷新；RS 遇到未知 `kid` 时必须刷新 JWKS 后仍失败则拒绝（fail-closed），不得回退到不验签。
- **结论**：在 Q10d/K1 未定前，不能声称“JWT 已具备撤销能力”或“撤销名单不需要”。建议 Owner 先把 Q2c 的 300s 上限与 Q10d 的时钟偏差、K1 机制一起确认，再授权 Q8c 实现。

## 7. 推荐方案、替代方案与前置条件

### 7.1 推荐（分析建议，非裁定）

**首选方向：`AS-2 + JWT`（成熟开源 AS 自托管，例如 Ory Hydra/Keycloak 二选一；仅 Client Credentials；非对称签名 JWT；TTL 300s）。**

理由：

1. 相比 `AS-1`：避免自行实现 OAuth2/JWT 协议和签名密钥轮换，安全成熟度和长期维护性更高；同时保留自有 issuer、环境隔离和私有网络部署的控制力，避免第三方 SaaS 的外部依赖。
2. 相比 `AS-3`：issuer 与部署位置更符合 IQ-10/IQ-22 的环境隔离方向，不引入供应商锁定、跨境/外部网络与合同审批的不确定性。
3. 与既有决定兼容：符合 Q4 JWT、Q2a 300s、Client Credentials、单调用方；client 注册与 `client_secret` 轮换可由 Ds Bit 团队在 AS 管理面执行，符合 IQ-11 B；IQ-21 仍只作为非生产政策边界，不因此授权凭据操作。
4. 组件建议：优先评估 **Ory Hydra**（与 Ds Bit 的 Go 技术栈更接近、聚焦协议、无需用户登录/同意页面）；如团队更看重管理界面与成熟生态，可选择 **Keycloak**，但需评估 JVM/数据库/升级/管理面成本。二者均需单独 PoC 和安全评审后才能选定，本报告不预选具体产品为最终裁定。

### 7.2 替代方案

| 替代方案 | 适用条件 | 主要代价/风险 |
|---|---|---|
| `AS-1 + JWT` 自建最小 AS | Owner 要求最小外部依赖、完全自主控制代码与数据，且能指定安全负责人做协议/密码学评审与长期维护 | 自行承担协议实现与签名密钥/轮换风险；需独立安全复核；开发/测试成本可能被低估 |
| `AS-3 + JWT` 第三方托管 AS | 运维/密钥团队无法自托管，且 Owner 接受外部网络、供应商锁定、issuer 外部域名和合同/合规审查 | issuer/环境隔离/网络依赖外部供应商；需确认数据边界、日志导出、SLA 与退出方案 |
| 任一 AS 形态 + `Opaque` | K1 要求失效快于 300s，或 Owner 不接受 JWT 签名密钥管理，或决定放弃 Q4 JWT 方向 | 需重新裁定 Q4/Q2c；RS 增加 introspection/共享状态依赖；故障域和延迟上升 |
| 保持 `Q3a = D（暂缓）` | Owner 认为 Q10c/Q10d/K1/IQ-10/IQ-22 尚未具备决策条件 | Phase 4 认证架构继续冻结；不影响其他已授权工作，但无法形成端到端认证方案 |

### 7.3 若 Owner 接受方向，后续最小决策顺序（仅流程建议，不是实施授权）

1. Owner 书面决定 Q3a 方向（更新 `Q3a` 状态；本报告不代为更新）。
2. 明确 Q10c issuer（与环境域名、IQ-10/IQ-22 对齐）与 Q10d 验签/密钥参数（算法、JWKS、缓存、`kid`、clock-skew、密钥轮换，且确认 clock-skew 不破坏 Q2c 300s）。
3. 明确 JWT 签名密钥责任人与保管方式（不得扩大解释 IQ-11；IQ-11 仅覆盖 client_secret）。
4. 明确 K1 机制（是否采用无 S4 的 300s 自然过期，或需要撤销名单/introspection）。
5. 按 Q5 路径单独申请认证存储（S1–S3，必要时 S4），明确存储位置、权限、备份与审计。
6. 由 Owner 另行授权：AS PoC/选型验证（如需要）、实现与部署、Q8c JWT 验签实现、环境域名的 DNS/Nginx/TLS/网络操作、IQ-21 非生产凭据实际使用。
7. 完成独立 Reviewer 复核与验收后，才进入实现/部署阶段。

## 8. 风险与未决事项摘要

| 编号 | 风险/未决事项 | 影响 | 当前状态 | 责任/下一步 |
|---|---|---|---|---|
| R-01 | Q10c issuer 未定；IQ-10 `dsb.<domain>/api/v1` 不能直接当作 issuer | AS 签发与 RS 验签配置无法冻结 | `OPEN` | Owner 裁定 Q10c；与 IQ-10/IQ-22 联合确认 |
| R-02 | Q10d 算法/密钥/JWKS/clock-skew 未定 | 无法授权 Q8c；clock-skew 可能使实际有效窗口超过 Q2c 300s | `OPEN` | Owner 裁定 Q10d；技术方案与独立复核 |
| R-03 | IQ-11 明确不含 JWT 签名密钥；签名密钥责任人未定 | AS 私钥 custody、轮换、应急撤销无人负责 | 责任空白 / `OPEN` | Owner 指定密钥管理责任人；不扩大 IQ-11 |
| R-04 | K1 撤销机制未定；Q2c “无 S4 自然过期”仅为条件性假设 | 无法确认禁用/撤销后的真实失效时间与审计证据 | `OPEN` | Owner 裁定 K1；Q10d/AS 选型联动 |
| R-05 | Q5 无认证存储授权 | 无法建立 client registry、签名私钥、JWKS/状态存储 | 无授权 | Q3a 确定后按 Q5 路径单独申请 |
| R-06 | Q8c 无 JWT 验签实现授权 | RS 只有抽象校验接口；无真实校验器时 fail-closed 返回 500 | 无授权 | 先裁定 Q10c/Q10d，再单独申请 Q8c |
| R-07 | IQ-10 环境隔离/域名未完全核实；IQ-22 网络路径未定 | AS 部署位置、issuer、JWKS 获取路径、生产/非生产隔离无法确定 | 部分/`OPEN` | 责任方书面答复 RQ-01~09；Owner 裁定 IQ-10/IQ-22 |
| R-08 | IQ-21 仅为非生产政策方向，不授权凭据操作 | 本地/预发凭据可能被误当作已授权 | 已登记政策方向，操作无授权 | 任何非生产凭证操作另行申请授权 |
| R-09 | 自建 AS 的协议/密码学实现风险（若选 AS-1） | 认证绕过、密钥泄露、不可用 | 可避免（选 AS-2） | 若 Owner 选 AS-1，强制独立安全评审与成熟库 |
| R-10 | 第三方 SaaS 外部依赖（若选 AS-3） | issuer/网络/合规/供应商故障影响认证 | 可避免（选 AS-2） | 若 Owner 选 AS-3，做供应商/数据/网络尽调 |
| R-11 | 本地/预发实际环境尚不存在（staging `NOT_FOUND`）、G0 非生产且无 `/api/v1` | 无法做真实端到端验证；误用 G0 或生产风险 | `NOT_VERIFIED`/`OPEN` | 先回答 RQ-01~09 并完成 IQ-10/IQ-22 核定 |
| R-12 | 审计实现未获授权（D-15） | 认证失败原因/调用方审计链不完整 | 未授权 | 后续按 D-15 单独申请；不得在日志写 token/secret |

## 9. 结论

- **Q3a 仍为 `D（暂缓）`，本报告不改变任何既有状态或授权边界。**
- 若 Owner 要在现有约束下选择一条可解释、可运维、风险可控的主路径，建议优先考虑 **`AS-2 + JWT`：成熟开源 AS 自托管（Ory Hydra/Keycloak 二选一，需另行 PoC 与安全复核）+ OAuth 2.0 Client Credentials + 非对称 JWT（300s TTL）**。
- 推荐成立的前提是 Owner 同时补齐 Q10c/Q10d/K1/Q5、JWT 签名密钥责任、IQ-10/IQ-22 环境与网络边界，以及单独的 AS 实现/部署授权；在这些前置条件完成前，不得启动 AS 编码、安装、部署、客户端注册或任何真实凭据操作。