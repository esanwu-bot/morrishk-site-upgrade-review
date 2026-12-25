# WO-MORRISHK-SITE-FOUNDATION-03 下一阶段就绪总结（NEXT_PHASE_READINESS_SUMMARY）

| 项 | 值 |
|---|---|
| 工单 | `WO-MORRISHK-SITE-FOUNDATION-03 真实 Ds Bit Provider 接入准备与联调方案设计` |
| Owner 批准记录 | Owner 本人于 2026-12-25 会话内明确签发（回复“我本人签发”），批准范围：方案 A，在审核资料仓库建立独立分支与独立目录，只做本地分析和 9 份文档、本地提交、暂不 push |
| 交付分支 | `review/20261225-morrishk-site-foundation-03-prep`（基于审核仓库 `origin/main` = `acab0473d64dd5a4e9eac621625e04de16924584` 拉出） |
| 交付目录 | `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_03_PREP/` |
| 站点分析固定基线 | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（tree `7135c7b938587b04acd502377651151589339c4b`），`OWNER_ACCEPTED`，Reviewer `PASS_WITH_DISCLOSURE`（F-01/F-02/F-03 `CLOSED`） |
| 本阶段完成状态 | 文档交付后状态仅为 **`INTEGRATION_PREPARATION_DELIVERED`**（且须经独立 Reviewer 复核与 Owner 本阶段交付验收后才完成工单 §8 闭环） |
| 明确不代表 | `REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED`、`REAL_AUTHENTICATION_CONFIGURED`、`REAL_SERVICE_CONNECTED`、`E2E_INTEGRATION_VERIFIED`、`PRODUCTION_RELEASE_APPROVED` |

---

## 核心结论（一句话版）

**已具备扎实且已验收的本地 Mock 安全基线、已冻结的 `product.read` v4 最小读取契约文本、已签署的 Keycloak/JWT 认证决策框架和一套本地部署的 Keycloak AS 实例；但由于上游接口契约体系尚未统一收敛（单文档 v4 vs 未冻结 Business API 候选 v1）、真实展示/商业字段来源与发布撤回规则未定义、Ds Bit RS 侧尚无已部署且与 Keycloak 联验过的可对接实例、`product.read` 整体状态仍为 `NOT_READY`（`WP-02 = NOT_AUTHORIZED`）且 IQ-10/IQ-22 等前置条件未获书面确认，当前尚不具备直接进入“真实 Provider 编码实施与真实环境联调授权”的条件。建议先审批一个纯文档/决策收敛的前置工作包（WP-A），闭合 P0 问题后再申请真实实施。** 

---

## 1. 已具备条件

| # | 已具备项 | 证据与适用范围（含披露） |
|---|---|---|
| 1 | **已验收、边界干净的站点 Mock 安全闭环（`fd25ab5`）** | `PRODUCT_DATA_PROVIDER`/`DSBIT_PRODUCT_READ_ENABLED` 服务端配置控制；非 mock 配置在**缓存读取前**即 fail-closed（spy cache `get=0`）；上游故障对外统一 503 `50301` 不伪装空列表/404、不回退 Mock；`DsBitIdentitySnapshot` 严格校验 v4 八字段并拒绝 `lifecycle_status`；`IdentityAdmissibilityPolicy` 双确认不变量；公开输出不含 `document_id`；9 字段白名单日志与 `request_id`/`correlation_id` 分离。Codeception `57 tests / 1323 assertions` 连续 10 次 OK，四模式 E2E 通过。 |
| 2 | **经过跨进程验证的缓存单飞互斥机制（R4）** | `FileProductCache` 持有式 OS `flock` 句柄锁覆盖“读仓储→过滤→写缓存→释放”全生命周期，不随参考租约时间（30s 元数据）到期被接管；进程崩溃 OS 自动回收；等待者 5000ms 超时 fail-closed。限定披露：仅单机互斥。 |
| 3 | **已冻结的 `product.read` 最小单文档契约 v4** | `CONTRACT_FROZEN`（2026-12-12 11:11 Owner 冻结 r4，SHA-256 `ac0750…`）：200 八字段定义明确；400/401/403(a)/403(b) 状态码、固定 `error.code`/`message` 与 `WWW-Authenticate` 挑战头常量、校验顺序 L1→L2→L3、防枚举 403(b) 语义清晰。披露：Reviewer 复核至 r3，Owner 直接冻结含 2 处文字改动的 r4；冻结不授权实现/凭证/部署。 |
| 4 | **已签署的 OAuth2 / Keycloak / JWT 安全参数决策体系** | 2026-12-24 `OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md`（Owner `wuxiaoxian` 签署）：Q3a 自托管 Keycloak 且三环境独立实例+独立认证 DB；`client_secret_basic`；Realm/audience `dsbit-business-api`；Q10d RS256、RSA≥2048、`kid`、JWKS 路径/缓存 60s/冷却 30s/3s deadline、skew=0、`azp` 身份；Q2a TTL=300s；Q1/Q3b Token 端点 RFC 6749 §5.2；K1 Option A / Q2c 无撤销名单自然过期边界明确。 |
| 5 | **凭证责任归属与非生产凭证政策方向已有 Owner 决定** | IQ-11 = B（Ds Bit 团队负责 OAuth Client 注册与 `client_secret` 轮换，不含 JWT 签名密钥）已决定并 `REGISTERED`；IQ-21 = A（允许非生产凭证，三限制明确）已决定并 `REGISTERED`。注意：二者**均不授权实际凭据操作**，轮换细节子项仍 `OPEN`，Reviewer 验收 `PENDING`。 |
| 6 | **本地 Keycloak 开发实例已部署且完成整改自测** | `DsBit-Keycloak-Local` @ `abae218`（Keycloak `26.8.4` + JDK `17.0.20.1` + 独立 H2，仅绑 `127.0.0.1:8081`）：Realm、scope `product.read`/`evidence.read` 独立性、audience mapper、RS256 JWT 签发、JWKS、Secret 轮换后旧 secret 401、优雅停服持久化与备份恢复均自测通过（KC-01～14 14 PASS）。披露：第一轮 Reviewer 曾判 `CHANGES_REQUIRED`（`6721ff7`），整改后**尚未完成独立 Reviewer 复测与 Owner 验收**；存在 TTL 270s（vs 300s）、本地 Issuer 8081（vs R2 8080）、测试 Client 非正式身份等偏差；**只验证了 AS，未验证 RS 用 Keycloak JWT 验签**。 |
| 7 | **Ds Bit RS 侧核心代码与本地功能验证基础（在特性分支上）** | `icpdf-extractor` 本地分支 `96ec641` / 远端分支 `27e7227` 已有 `GET /product/read/{document_id}`、JWT/JWKS 验签（常量与 Q10d 对齐）、PostgreSQL 只读仓储、v4 错误映射与最小 D-15 JSONL 审计，并通过本地合成 JWT/JWKS + 合成 PG 的 WP-03/WP-04 验证。披露：`origin/main` 尚未包含该代码，WP-04 尚未推远端；未与 Keycloak 联验；未部署为共享服务。 |
| 8 | **完整、可追溯的本阶段本地准备材料与隔离工作环境** | 9 份指定文档覆盖 WP-01～WP-06 全部要求项与标签；在独立审核分支/目录中工作；已验收实施工作区保持 `fd25ab5` 且 `status --porcelain` 为 0；本工单全程零真实网络连接、零 Keycloak 连接、零凭证读取/生成、零源码或配置变更、未读取受保护 Secret 文件。 |

---

## 2. 缺失条件

| 类别 | 缺失项（对应 `REAL_PROVIDER_RESOURCE_CHECKLIST.md`） | 影响 |
|---|---|---|
| 上游可运行服务 | 已部署并可访问的非生产 Ds Bit RS 实例（`MISSING`）；生产/预发环境服务实例可用性与拓扑确认（`NEEDS_CONFIRMATION`）；Ds Bit 服务端代码未合并到 `origin/main` 且 WP-04 未推远端（`NEEDS_CONFIRMATION`）；RS 监听被代码限制为 `127.0.0.1` 的外部暴露反代方案未定（`NEEDS_CONFIRMATION`） | 没有实际可被 Morrishk 调用的对端，T4 联调无法进行 |
| 契约与规则基线 | Business API 候选 v1 未冻结（`CANDIDATE_NOT_FROZEN`）且其 16 个端点在 Ds Bit 代码中均未实现；IQ-09 错误包/IQ-05/IQ-15 Phase 0 阻断项仍 `OPEN`；搜索游标/facets/参数支持矩阵缺失；展示与商业字段（price/stock/slug 等）来源映射表缺失；多文档与同 MPN 多 Brand 规则未裁定；真实发布公开策略（替代 `SyntheticPublicationPolicy`）与产品撤回传播契约/SLA 缺失（多数 `MISSING`） | 无法确定“调什么接口、传什么参数、怎么解析、展示什么、缓存多久、何时下架” |
| 身份与键规范 | `product_business_key` 编码与 `MpnNormalizer` 正式规则（`MISSING`）；`uid/pbk1` 与 `product_business_key` 关系确认（`NEEDS_CONFIRMATION`）；IQ-01/02/13/21 在 `DECISION_REGISTER.md` 中仍“待签署 / Reviewer PENDING”（`NEEDS_CONFIRMATION`） | 本地 MPN 定位与上游键空间不匹配，易产生串型号或查不到数据 |
| Keycloak 与凭证实体 | 预发与生产独立 Keycloak 实例 + 独立认证 DB（`MISSING`）；正式 `morrishk-local/staging/prod` Client 注册（`MISSING`）；联调专用 `client_secret`（`NOT_AUTHORIZED` 且未生成）；`client_secret` 轮换周期/双活窗口规程（`MISSING`）；Morrishk 侧生产 Secret 存储介质审批（`NEEDS_CONFIRMATION`） | 无合法可用的客户端身份与凭证，认证接入只能停留在纸面 |
| 网络与基础保障 | IQ-10/IQ-22 完整书面确认（`NEEDS_CONFIRMATION`）；DNS 记录、TLS 证书、双向防火墙/IP 白名单（含 AS 与 API 双域名出口放通）（`MISSING`）；三主机 NTP 时钟同步核验（`NEEDS_CONFIRMATION`） | Q10c 域名决策无法最终生效；`skew=0` 下无时钟同步会批量 401 |
| 测试与运维支撑 | Ds Bit 侧约定的非生产合成数据集与预期断言表（`MISSING`）；本机三服务（Yii2+RS+KC）联调编排与端口方案（`MISSING`）；上游监控指标、告警规则与值班接收人、跨系统审计查询流程（`MISSING`/`NEEDS_CONFIRMATION`）；具名 Ds Bit 接口对接人与后续实施人力排期（`NEEDS_CONFIRMATION`/`MISSING`） | 联调不可复现、故障不可观测、出问题无人对账 |

---

## 3. 需要 Ds Bit 确认的问题（按优先级汇总，详细证据见 `CONTRACT_OPEN_QUESTIONS.md`）

| 编号 | 待 Ds Bit 确认问题（括号内为关联 CQ） | 优先级 | 需要给出的书面交付物 / 结论 |
|---|---|---|---|
| D-1 | 对 Morrishk 网站正式提供的产品读取接口范围与版本：是仅提供 v4 `product.read` 单文档读取，还是将 Business API 候选 v1 的部分端点（`/products/search`、`/products/{key}` 等）正式冻结并实现？各自时间表？（CQ-01） | **P0** | Ds Bit 负责人签署的接口提供范围与版本计划说明 |
| D-2 | 各环境完整可调用的 URL（协议、域名、端口、路径前缀 `/product/read/...` vs `/api/v1/...`），网关/反代映射规则，以及联调环境 RS 的固定部署 commit（含 WP-04 何时推送/合并）（CQ-03、CQ-04） | **P0** | 三环境入口 URL 矩阵 + 固定 commit / 远端分支记录 |
| D-3 | 产品键与身份键规范：`product_business_key` / `pbk1` / `uid` 关系、编码算法、`MpnNormalizer` 正式规则版本与测试向量；上游对同一 `(mpn_norm, brand_norm)` 多文档共享 `uid/pbk1` 的唯一性保证（CQ-05、CQ-06、CQ-07） | **P0** | 键编码规范 + Normalizer 规范文档 + 上游唯一性保证说明 |
| D-4 | 可由上游提供的字段清单与结构：`technical` 参数结构/单位/字典、`documents`、`release` 字段定义与三套状态枚举（`IdentityState`、`VisibleState`、`release_state`、`gates.state`）收敛口径（CQ-08、CQ-09、CQ-10） | **P0** | 冻结的响应 JSON Schema + 字段/枚举字典 |
| D-5 | 资源不存在/未发布/撤回的最终状态码与防枚举策略（v4 403(b) vs 候选 404/40302/41001），`X-Request-Id` 与 `correlation_id` 关联规则（CQ-11、CQ-16） | **P0** | 状态码与错误包契约确认（含 `WWW-Authenticate` 精确规则） |
| D-6 | JWKS 不可用、缓存冷却期失败、DB 故障、审计写入失败时 RS 最终对外状态码与响应体（是否维持空体 500、是否改 503 包、是否带 `Retry-After`）（CQ-12） | P1（联调 T2/T4 前必须） | Owner 裁定后 Ds Bit 同步的契约补充说明与代码行为对齐证明 |
| D-7 | 搜索能力边界：是否支持 MPN 前缀/模糊查找（IQ-20）、`mpn_match=loose` 定义、是否支持 package/stock/price/sort/facets、列表项 `ProductRef` 能否直接返回卡片字段避免 N+1、游标格式/有效期/上限（CQ-13） | **P0** | 搜索接口参数与响应字段冻结表 + IQ-20 裁定结果 |
| D-8 | 限流配额（按 Client `azp` 还是 IP、预发/生产配额）、429 包格式与 `Retry-After` 单位（IQ-12 剩余子项）（CQ-14） | P1 | 限流配额表与响应示例 |
| D-9 | 产品发布撤回的通知/同步机制（事件接口/轮询游标）与最大传播延迟 SLA 承诺（CQ-15） | **P0** | 撤回同步契约与延迟 SLA 说明 |
| D-10 | 最终 RS 校验的 Scope 字符串全集（`product.read` vs `product.*.read` 系列、`evidence.read` vs `product.evidence.read`）与每个端点映射；Token Endpoint 是用 Keycloak OIDC 标准地址 `{issuer}/protocol/openid-connect/token` 还是另有代理路径 `/api/v1/oauth/token`（CQ-18、CQ-19） | **P0** | “端点 → RS scope → Keycloak Client Scope”对照表 + Token URL 确认 |
| D-11 | IQ-10（域名/拓扑）与 IQ-22（网络路径/白名单/限流）所需书面确认（含 RQ-01～RQ-09 答复）；确认 Keycloak `client_secret` 轮换是否支持双 Secret 并存窗口及具体流程（IQ-11 剩余子项）（CQ-20） | **P0** | IQ-10/IQ-22 运维+安全书面确认记录（如实披露兼任情况）+ Secret 轮换 Runbook |
| D-12 | 指定具名的 Ds Bit 接口联调对接人与环境运维联系人（R-01-06 / R-08-04） | P1 | 联系人名单与联调响应窗口 |

---

## 4. 需要 Owner 决策的问题（按优先级汇总）

| 编号 | 待 Owner 决策问题 | 优先级 | 为什么必须由 Owner 拍板 |
|---|---|---|---|
| O-1 | **数据架构方向与目标系统**：①下一阶段采用 `fd25ab5` 的“同步实时拉取 + 60s 缓存”模式，还是候选 README §3.5 与 IQ-13 指向的“同步入 Morrishk 本地库 + 页面读本地库/缓存”模式？②当前 Yii2 仓库上的 `/api/v1` 与 IQ-13 裁定的“只对接新平台业务数据库 `pd_*`”是什么关系（过渡期 BFF 还是目标系统本身）？（CQ-01、CQ-21） | **P0** | 决定代码写在哪、数据存哪、搜索怎么实现；Agent 无权改变已登记目标系统裁定 |
| O-2 | **上游接口选型授权**：是否将 `CANDIDATE_NOT_FROZEN` 的 Business API 候选端点推进冻结并作为本期上游？若上游短期只有 v4 单文档接口，是否批准“先建设本地同步/索引库”或“缩减前台搜索/展示范围”作为过渡方案？（CQ-01） | **P0** | `API_CONTRACT_CANDIDATE_v1.md` 不能被 Agent 提升为最终契约，只有 Owner/Ds Bit 有权裁定 |
| O-3 | **真实发布公开策略**：用什么规则替代 `SyntheticPublicationPolicy`（明确禁止伪造 `synthetic=true`）？哪些上游状态允许公开？`synthetic` 在真实模式下恒为 `false` 时的前端/JSON-LD/审计展示规则？（CQ-10） | **P0** | 直接决定未发布/内部数据是否会泄露到公网 |
| O-4 | **多文档与同 MPN 多 Brand 消歧规则及详情 URL**：①同一产品多个来源文档（不同 `document_id`）共享 `uid` 时，废止或修改 `ProductLocator`“不同 `document_id`>1 即整组 404”的规则，改为按什么优先级选版本？②同一 MPN 不同 Brand 时详情 URL 如何区分？（CQ-05、CQ-07） | **P0** | 修改 `fd25ab5` 已验收的安全用例（SYN-012）预期必须经 Owner 批准 |
| O-5 | **展示与商业字段真源及商业模式**：库存/价格由谁提供？若上游不提供库存/价格，是否统一按询价（`inquiry_only`）展示或接 ERP/本地库？前端哪些筛选/排序/facets 保留或下线？（CQ-08、CQ-13） | **P0** | 商业数据准确性责任与前端功能范围决策 |
| O-6 | **对外错误码与防枚举映射表**：上游 v4 403(b)（不存在）映射为站点 404 还是 503？上游 404/40302/41001（若用候选）分别映射为什么？重申上游故障绝不回退 Mock 且不暴露存在性差异的边界（CQ-11） | **P0** | 改变已验收的“上游 403 也返回 503”行为需 Owner 与 Reviewer 确认 |
| O-7 | **产品撤回时效 SLA 与缓存策略**：最大允许多长时间内下架已撤回产品（秒级实时失效还是分钟级轮询）？在 60s 缓存与 `degraded_allowed=false` 之间如何取舍？（CQ-15） | **P0** | 合规/商业风险承受度决策 |
| O-8 | **本地 Keycloak 偏差登记与 IQ 治理闭环**：①是否批准本地开发 Issuer `http://127.0.0.1:8081/...`（替代 R2 `localhost:8080`）及 TTL 270s（vs 300s）作为仅限本机的登记偏差，或要求本地实例调整对齐 300s？②IQ-01/02/13/21 等“待签署 / Reviewer PENDING”是否需在实施前补齐签署验收或出具书面效力确认？（CQ-20、CQ-22） | P0（本地联调前）/ P1（治理门禁） | 已签署决策的偏差登记只能由 Owner 批准，Agent 不得自行覆盖 |
| O-9 | **凭证存储介质、轮换窗口与回滚原则确认**：批准 Morrishk `client_secret` 存储介质与读取方式；批准无 Secret 双活窗口时的轮换维护窗口方案；确认生产回滚预案为“回滚代码版本或切至维护不可用状态”，**严禁回滚到 Mock 数据展示** | **P0**（上线前，可纳入 WP-A 原则确认） | 安全策略与生产业务连续性最终责任 |

---

## 5. 技术风险及阻断项

### 5.1 当前阶段硬阻断项（未解除前不得批准真实实施）

1. `product.read` 整体状态 **`NOT_READY`**、`WP-02 = NOT_AUTHORIZED`（2026-12-24 Owner 决策文件明确保留该状态），真实 Provider 实施无授权。
2. 上游接口契约未统一：冻结的 v4 只有单文档 8 字段，不能满足搜索/列表/展示；能满足部分搜索的候选 v1 处于 `CANDIDATE_NOT_FROZEN` 且**代码未实现**。
3. 认证端到端链路未打通且未验证：**没有任何证据**证明 Ds Bit RS 能成功验证本地或预发 Keycloak 签发的 JWT（目前 RS 只测过临时自造密钥/JWKS server；Keycloak 只测过发 Token 和发 JWKS）。
4. Q10c 前置条件未满足：IQ-10、IQ-22 未获运维+安全书面确认，域名、DNS、TLS、网络白名单均无可用非生产入口。
5. 无任何已授权的凭证：正式 Client 未注册，非生产凭证操作未获单独授权，生产凭证完全未授权。

### 5.2 主要技术与安全风险登记（供后续方案与 Reviewer 重点盯防）

| 风险编号 | 等级 | 风险描述 | 潜在后果 | 建议缓解控制（在后续阶段落实） |
|---|---|---|---|---|
| RK-01 | 高 | **契约串线解析**：把 v4 裸 8 字段包与候选 `{code,data}` 包、字符串 `error.code` 与整型 `code` 混在一个解析器里 | 线上大面积解析失败或错误分支误判（如 401/403 误当成功/空列表） | WP-A 选定唯一上游契约并冻结；T1 严格契约测试 + 非 2xx 严格 body 白名单校验 |
| RK-02 | 高 | **合成数据污染真实环境**：缓存 key 无 provider/env 前缀、错误回退 Mock、或为了兼容 `SyntheticPublicationPolicy` 给真实数据伪造 `synthetic=true` | 用户看到假型号/假价格库存，或内部未发布数据以“合成数据”名义违规公开 | 缓存 key 强制带环境与 provider 前缀；真实模式彻底解耦 `synthetic` 发布策略；T5-S08 跨源缓存毒化测试一票否决 |
| RK-03 | 高 | **多文档规则误杀合法产品**：`ProductLocator` 按 `document_id` 计数 >1 整组剔除 | 真实产品中同一身份挂多份文档是常态，导致大批正常型号全部 404 不可见 | 按 CQ-07 改为基于产品业务身份（`uid/pbk1` 或 `product_business_key`）的消歧规则，并更新测试预期 |
| RK-04 | 高 | **MPN 规范化不一致 / 同 MPN 多 Brand 冲突**：本地 `strtoupper(trim)` vs IQ-01 `MpnNormalizer`；详情只按 MPN 查忽略 Brand | 带连接符/空格差异的型号搜不到；不同品牌同型号串数据（张冠李戴） | 实施版本化 `MpnNormalizer`；明确 URL/查询是否引入品牌或业务键参数（CQ-05/06） |
| RK-05 | 高 | **N+1 拉取风暴与预算/单飞窗口失配**：搜索页每项要再调详情（候选 `ProductRef` 只有键），或为拼数据循环调单文档接口；且 Token 获取耗时 + 业务 5000ms 预算 > 单飞等待者 5000ms 窗口 | 单页搜索触发数十次上游请求，超过 5s 预算；leader 还在正常跑，所有等待者已超时 503 | 禁止热路径无界 N+1（推动上游列表项含卡片字段或走本地库）；单调时钟预算接入 HTTP Client；重新配比总预算与等待窗口 |
| RK-06 | 中高 | **失败串行重试放大**：R4 单飞 leader 失败不写缓存释放锁后，排队的等待者依次抢锁各自重打失败上游 | 上游故障时 N 个排队请求串行发起 N 次慢超时调用，形成故障放大与 worker 占满 | 设计熔断器/短暂故障短路（需 Owner 确认不违背“不缓存负面业务数据”的边界，熔断状态与业务数据缓存分离） |
| RK-07 | 高 | **401/500 错误交互误判引发 Token 刷新风暴**：RS 在 JWKS 冷却/故障时返回空体 500 或 401，Client 若把空体 500 或所有 401 都当成 Token 过期去刷 Token | AS Token 端点被打爆；触发 Keycloak 暴力破解防护锁死 Client；故障范围从 RS 扩大到整个认证 | 严格区分：401 `INVALID_TOKEN` 最多触发 1 次 Token 重取并重放；500（含空体 500）**绝不刷 Token**；`invalid_client` 0 立即重试并高优告警 |
| RK-08 | 高 | **`client_secret` 轮换无并存窗口**：本地 KC-09 实测轮换后旧 Secret 立即 401 | 生产 Secret 轮换操作瞬间所有新 Token 请求失败，造成业务大面积 503 | T3-07 实测 Keycloak 多 Secret/双活能力；书面 Runbook + 配置原子热加载；低峰窗口执行与回滚预案 |
| RK-09 | 中 | **`iss` 字符串逐字匹配失败**：`localhost` vs `127.0.0.1`、端口 8080 vs 8081、尾部斜杠差异（Q10d `iss` 逐字匹配，`skew=0`） | 所有请求 401 `INVALID_TOKEN`（RS 对外又不细分原因，排障困难） | AS `--hostname`、Client `issuer` 配置、RS `ICPDF_PRODUCT_READ_ISSUER` 三方配置评审时逐字比对；NTP 监控 |
| RK-10 | 中高 | **Scope 漏请求或命名不一致**：Keycloak Optional scope 必须显式 `scope=product.read` 请求；候选 `product.evidence.read` 在本地 Realm 不存在 | Token 中无所需 scope → 全部业务请求 403(a)；因上游故障统一映射 503 而掩盖真实原因（若监控不区分） | TokenProvider 强制显式携带配置的 scope；日志 `error_category` 区分 `insufficient_scope` 告警；T3-02 专项测试 |
| RK-11 | 中高 | **Hydra 背景治理设计误套 Keycloak**：`OD-Q3A-03`/`04` 等私钥响应清洗、Unix socket Admin API、mTLS 代理细节基于早期 Hydra v2.3 方案 | 在 Keycloak 上照搬不适用的技术控制或遗漏 Keycloak 特有 Realm Keys/Admin 攻击面 | 在 Keycloak 选型下重新做 AS 安全控制映射（Owner 批准）；保留 90 天轮换、最小权限、兼任补偿审计等治理原则 |
| RK-12 | 中 | **多副本部署单飞与锁失效**：单机 `flock` 和本地 `FileCache` 在多 PHP 服务器/容器间不共享 | 多实例同时穿透缓存打上游；本地轮询到另一台机器缓存为空而反复刷新 | 确认生产部署拓扑（单节点还是多副本）；若多副本采用共享缓存/锁适配器并做跨实例测试 |
| RK-13 | 高 | **环境误配指向生产或 G0 冻结域名**：非生产测试拿到生产 URL 或复用 G0 `dsb.0668xgwl.com` | 违反 IQ-21 限制、污染生产数据、破坏 G0 冻结环境 | Client 启动时做环境域名白名单与 Issuer 配对自检；测试脚本硬编码拒绝 G0 域名；凭证与域名绑定审计 |

---

## 6. 下一阶段建议工作包及依赖顺序

> 以下工作包均为**建议方案，本工单不执行其中任何一项**。每个工作包在启动前必须另行向 Owner 提交工单并取得对应范围的书面授权；不得用本工单 WO-03 的批准替代后续授权。

### 6.1 工作包清单与依赖顺序

```text
[WO-03 交付复核与 Owner 验收（本阶段收尾）]
        │
        ▼
  ┌───────────┐    （纯文档/决策/契约收敛，无外部连接、无凭证）
  │   WP-A    │ ◄── 强烈建议最先审批执行
  └─────┬─────┘
        │ （WP-A 冻结的接口范围、字段映射、域名/scope 决策）
        ▼
  ┌───────────┐    （环境/代码基线准备，需环境部署、代码推送与凭据注册专项授权）
  │   WP-B    │
  └─────┬─────┘
        │ （非生产 AS/RS 就绪、测试 Client 与合成数据就绪）
        ▼
  ┌───────────┐    （Morrishk Client 侧编码，需 REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED）
  │   WP-C    │
  └─────┬─────┘
        │
   ┌────┴─────────────────┐
   ▼                      ▼
┌───────────┐      ┌───────────┐   （T1/T2 纯本地 Stub 可与 T3 环境准备并行；T3 需连接授权）
│ WP-D1     │      │ WP-D2     │
│ T1+T2测试 │      │ T3认证测试 │
└─────┬─────┘      └─────┬─────┘
      └────────┬─────────┘
               ▼
        ┌───────────┐    （T4 非生产 E2E + T5 稳定性/安全，需联调与故障演练专项授权）
        │   WP-E    │
        └─────┬─────┘
              │
              ▼
        ┌───────────┐    （T6 生产接入审批与灰度上线，需生产实施/凭证/发布完整授权）
        │   WP-F    │
        └───────────┘
```

| 工作包 | 名称与工作内容 | 入口门禁（启动前必须具备） | 主要交付物 | 建议验收方式 |
|---|---|---|---|---|
| **WP-A**（建议立即作为下一单审批） | **契约、架构与治理前置收敛包（纯文档与决策）**：逐项裁定 CQ-01～CQ-22 中的 P0 项与 Owner 问题 O-1～O-7；确定上游接口选型与目标契约版本；确定展示字段真源与真实发布公开策略；确定多文档/多 Brand 规则与撤回 SLA；推动 IQ-09/IQ-12 剩余/IQ-20/IQ-10/IQ-22 书面确认；明确 IQ-13 与当前站点关系及 IQ 登记签署闭环口径；产出冻结契约或正式冻结计划 | ①本 WO-03 交付经独立 Reviewer 复核（允许 `PASS_WITH_DISCLOSURE`）并完成 Owner 对本阶段的交付验收；②Owner 批准 WP-A 纯文档工单。**不需要**真实凭证或网络连接 | 《上游接口选型与目标系统确认书》、《冻结接口契约 / 契约修订稿与 OpenAPI》、《字段映射与真实发布策略表》、《多文档与身份消歧规则裁定》、《环境/Scope/限流/撤回确认汇编》、更新后的 CQ 关闭证据 | 独立 Reviewer 文档与契约一致性复核 + Owner 逐项签署裁定 |
| **WP-B** | **非生产 AS/RS 环境与服务基线准备包**：推送并评审 Ds Bit RS 代码（含 WP-04），部署非生产 RS 并配置真实 Keycloak issuer/JWKS（替换临时合成 JWKS）；完成本地 Keycloak `abae218` 独立 Reviewer 复核与 Owner 验收（或调整本地参数对齐 Q2a 300s）；按 IQ-10/22 落实非生产域名 DNS/TLS/白名单；按 IQ-11 注册非生产专用 Client（最小 scope）；预置合成测试数据集；编写本地/非生产端口与启动编排脚本 | WP-A 完成且冻结了接口范围、域名与 scope；Owner 批准 WP-B 环境部署与**非生产凭据注册/使用专项授权**（遵守 IQ-21 三限制） | 非生产 RS 实例与固定 commit 记录、Keycloak Client 注册配置（脱敏）、网络/DNS/TLS 检查报告、合成测试数据清单、凭证申请/轮换 SOP | 独立 Reviewer 环境与配置复核；运行 T3-10 验证 **Keycloak Token ↔ Ds Bit RS JWKS 验签**打通 |
| **WP-C** | **Morrishk 真实 Provider 与认证 Client 实现包（编码）**：实现 TokenProvider（`client_secret_basic`、RFC 6749 §2.3.1 编码、显式 `scope`、缓存 leeway、单飞刷新、无 secret 日志）；实现 HTTP Client（单调时钟 `ProviderCallBudget`、连接/总超时、响应大小限制、禁止非白名单重定向、空体/5xx/429 处理）；实现上游接口适配器、参数/游标映射、缓存 key 环境/provider 隔离、真实发布策略与 CQ-07 多文档规则、熔断保护；重构 `ProductServiceFactory` 显式白名单装配与缓存前 fail-closed | WP-A 冻结契约与规则；WP-B 提供非生产 AS 参数与测试 Client 参数（编码前半段可用本地 Stub，不依赖 WP-B 联调窗口完成全部编码）；Owner 授予 **`REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED`**（限定开发分支与 mock/stub 测试） | 新增/修改代码（新分支，不篡改 `fd25ab5` 标签）、单元测试与本地 Stub 集成测试代码、更新后的 `config/api.php` 配置说明与 Runbook（不填 secret） | 独立 Reviewer 代码复核 + 静态边界/脱敏扫描；全量回归与 T1/T2 本地测试通过 |
| **WP-D1 / WP-D2** | **WP-D1（T1+T2 契约与 HTTP 故障测试）** 与 **WP-D2（T3 Keycloak 认证与 Scope 测试）** | WP-C 代码通过 Reviewer 复核；WP-D2 另需 WP-B 非生产 Keycloak/Client/网络就绪 + 非生产凭证使用授权窗口 | 测试报告（T1 契约一致性、T2 全部超时/错误/安全矩阵；T3 认证、scope 独立性、轮换窗口实测、claim 摘要证据与 Canary 扫描）、修订后的 Runbook | 独立 Reviewer 核查测试证据真实性（含失败用例未被人为跳过） |
| **WP-E** | **非生产端到端联调（T4）与稳定性/安全演练（T5）**：按冻结预期执行 `E2E-SYN-*` 全场景、撤回 SLA 实测、并发单飞/熔断恢复/密钥轮换/时钟偏移/缓存毒化测试、跨系统 `correlation_id` 对账；测试结束撤销临时凭证 | WP-D1、WP-D2 全绿；Owner 批准非生产 E2E 联调与故障/压测专项授权（明确时间窗口、主机白名单与停止条件） | T4/T5 测试报告、脱敏日志与审计对账样本、性能/容量结论、问题闭环清单 | 独立 Reviewer 复核证据 + Ds Bit 负责人确认 RS 侧无异常 + Owner 阶段验收 |
| **WP-F** | **生产接入审批、上线与灰度发布（T6）**：生产独立 Keycloak 与 `morrishk-prod` 最小权限验收、生产 Secret 注入与轮换演练、生产配置核对（禁止 Mock 回退）、上线 Gate `T6-G01～G11` 逐项签署、灰度发布与监控观察、回滚演练（回滚代码/维护态，绝不回滚 Mock 数据） | WP-E 通过；Owner 签署生产实施、生产凭证与生产发布批准文件；Reviewer 上线前复核 `PASS`（或披露项获 Owner 接受） | 签署的 T6 上线门禁表、生产发布记录、监控观察报告、回滚演练记录、Owner 最终发布状态登记 | Owner 最终签署 `PRODUCTION_RELEASE_APPROVED`（由 Owner 作出，不由 Agent 宣布） |

### 6.2 依赖顺序中的关键并行与不可并行约束

- **可并行**：WP-C 中纯 HTTP 传输层/预算/重试/脱敏骨架的编码与本地 Stub 测试（WP-D1 前半部分），在 WP-A 冻结了**接口路径和契约模型**后即可与 WP-B 的环境部署并行推进——但如果 WP-A 尚未确定上游契约（CQ-01），连 WP-C 也不应启动，以免按错误接口返工。
- **严格串行不可跳跃**：
  1. 未闭合 CQ-18（Scope 表）和 WP-B 正式 Client 注册前，不能跑 T3 联调；
  2. 未完成 **T3-10（Keycloak 真实 JWT 在 Ds Bit RS 验签通过）** 前，不得宣布认证链路就绪或进入 T4；
  3. 未闭合 CQ-11/CQ-15（错误映射与撤回 SLA）前，不得将 WP-C 合入发布候选分支；
  4. 未完成 T6 上线门禁与生产凭证/发布书面授权前，任何环境下都不得将 `DSBIT_PRODUCT_READ_ENABLED` 指向生产服务。

---

## 7. 是否具备进入真实接入实施审批的条件

### 7.1 明确结论

| 审批目标 | 当前是否具备条件 | 判定依据 |
|---|---|---|
| **进入“真实 Provider 编码实施与真实环境联调”审批（即申请 `REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED` + 真实连接授权）** | **不具备（`NOT_READY`）** | ①上游正式接口契约未统一（v4 能力不足，候选 v1 未冻结且未实现）；②展示/商业字段、发布策略、多文档规则、错误映射、撤回 SLA 等核心规则未定（O-1～O-7）；③Ds Bit RS 无已部署可对接的非生产实例，代码未合并 main；④Keycloak 与 RS 的 JWT 联合验签从未验证过；⑤`product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED`；⑥IQ-10/IQ-22 前置确认未齐、正式 Client 与凭证未注册未授权。此时直接批准编码实施，极大概率因契约返工或在联调阶段撞上阻断墙。 |
| **进入“前置契约与治理收敛包（WP-A，纯文档/决策确认，零真实连接）”审批** | **具备（建议作为下一工单立即提请 Owner 审批）** | WP-A 只需在文档层面协调 Owner、Ds Bit 负责人、运维/安全与 Reviewer 做出书面裁定，不需要凭证、不连接外部服务、不改代码。所有分析素材（差异、证据出处、候选选项、冲突清单）已由本工单 9 份文档备齐。 |
| **本工单（WO-03）自身的阶段交付验收** | **具备提交 Reviewer 复核与 Owner 验收的条件** | 9 份指定交付物已在独立审核分支/目录本地形成并附 `SHA256SUMS.txt`；固定基线 `fd25ab5` 工作区干净未变；严格遵守全部 10 条禁止事项；发现的所有契约冲突均按 §7 如实报告、未自行推断补造。 |

### 7.2 本阶段交付完成状态的准确表述

本工单交付与本地提交完成后，其状态**仅为**：

`INTEGRATION_PREPARATION_DELIVERED`（完成状态还须经过独立 Reviewer 复核并提交 Owner 进行本阶段交付验收，符合工单 §8）。

**不代表**以下任何状态已经发生或被授予：

- `REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED`
- `REAL_AUTHENTICATION_CONFIGURED`
- `REAL_SERVICE_CONNECTED`
- `E2E_INTEGRATION_VERIFIED`
- `PRODUCTION_RELEASE_APPROVED`

### 7.3 交付文件清单与追溯说明

本目录包含工单要求的全部 9 份 Markdown 文档及完整性校验清单（文件哈希以同目录 `SHA256SUMS.txt` 为准；Git commit SHA 与 tree 在提交完成后于交付汇报中给出，不在提交前写入文档以免自引用不一致）：

1. `MOCK_PROVIDER_BASELINE.md`（WP-01）
2. `REAL_PROVIDER_GAP_ANALYSIS.md`（WP-02）
3. `DSBIT_INTERFACE_CONTRACT_MATRIX.md`（WP-03）
4. `CONTRACT_OPEN_QUESTIONS.md`（WP-03）
5. `REAL_AUTHENTICATION_INTEGRATION_PLAN.md`（WP-04）
6. `AUTH_CONFIGURATION_RESOURCE_MATRIX.md`（WP-04）
7. `REAL_PROVIDER_INTEGRATION_TEST_PLAN.md`（WP-05）
8. `REAL_PROVIDER_RESOURCE_CHECKLIST.md`（WP-06）
9. `NEXT_PHASE_READINESS_SUMMARY.md`（总结）
10. `SHA256SUMS.txt`（上述 9 份文档及 `.gitattributes` 的 SHA-256 清单，格式 `<sha256> *<文件名>`，LF 换行，不含自身）

另含 `.gitattributes`（内容 `* -text`）：声明本目录所有文件不做行尾转换，确保 Reviewer 在 Windows（`core.autocrlf=true`）或 Linux/macOS 检出时，工作区文件字节与 Git blob 完全一致，`sha256sum -c SHA256SUMS.txt` 均可直接通过。

**基线与未验收状态核验声明**：本工单提交物仅限上述目录内新增文件；应用仓库 `E:\workspace\独立站\morrishk-site-foundation-wt` 保持 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` 且工作区 0 变更；审核仓库主检出（`review/20261127-f04-b5-v0-6`）未被本工单触碰；本地分支提交后**不执行 push**，是否推送远端送审由 Owner 另行决定。
