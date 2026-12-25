# WP-06 资源、依赖与待决事项清单（REAL_PROVIDER_RESOURCE_CHECKLIST）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-03`（Owner 本人 2026-12-25 批准，方案 A，仅本地准备，暂不 push） |
| 固定站点基线 | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（`OWNER_ACCEPTED` / `PASS_WITH_DISCLOSURE`） |
| 状态标签约束 | “状态”列严格且仅使用以下四个单一标签之一（不混用 WP-02 标签，不在同一单元格堆叠多个标签）：<br>`AVAILABLE` — 已具备（有明确证据，括注适用范围或已知披露）<br>`MISSING` — 缺失（资源/文档/实例/规则尚不存在或未创建）<br>`NEEDS_CONFIRMATION` — 需确认（已有候选值/局部事实，但未经责任方或 Owner 最终书面确认，或存在冲突/前置条件）<br>`NOT_AUTHORIZED` — 未授权（操作或访问本身未获得授权；即便资源在技术上存在也不代表可读取/连接） |
| 保密红线 | 本清单不列任何真实 Secret 值，未读取受保护凭证文件；凭证状态只描述其可用性与授权状态 |

---

## 1. 资源清单明细（覆盖工单要求的 9 大资源类别）

### 1.1 Ds Bit 服务

| 编号 | 资源项 | 当前事实与依据（脱敏） | 状态 | 补齐动作 / 所需确认 | 责任方 |
|---|---|---|---|---|---|
| R-01-01 | `product.read` v4 契约文本 | v4-r4 已于 2026-12-12 11:11 由 Owner 冻结（`CONTRACT_FROZEN`，SHA-256 `ac0750…`）。披露：Reviewer 复核至 r3，r4 两处文字改动未获 Reviewer 最终确认；冻结不含认证实现/凭证授权 | `AVAILABLE` | 使用冻结文本作为 v4 基线；披露 r4 复核口径供 Reviewer 知悉 | Ds Bit 负责人 / Owner |
| R-01-02 | Business API 接口契约文档（候选 v1） | `API_CONTRACT_CANDIDATE_v1.md` 与 `openapi.candidate.v1.json`（v1.5，16 paths）存在，但状态为 `CANDIDATE_NOT_FROZEN`，且 §8 OAuth opaque/900s/skew 60s 描述已被后续 Owner 决策取代 | `NEEDS_CONFIRMATION` | Owner/Ds Bit 决定是否选用、修订并正式冻结；若只走 v4 则明确排除候选端点（CQ-01） | Ds Bit 负责人 + Owner |
| R-01-03 | 服务地址：生产 API 与预发 API Base URL | R2 已签署表给出 `https://api-dsbit.0668xgwl.com` 与 `https://staging.api-dsbit.0668xgwl.com`，但 Q10c 前置条件（IQ-10、IQ-22 运维+安全书面确认）未满足，且对应实例部署证据未提供 | `NEEDS_CONFIRMATION` | IQ-10/IQ-22 书面确认后使 Q10c 最终生效；确认实际监听与反代 URL（CQ-03/CQ-20） | 运维 + 安全 + Ds Bit 负责人 |
| R-01-04 | 服务地址：可直接连接联调的非生产 Ds Bit 运行实例 | `icpdf-extractor` `origin/main`（`853a80d`）不含 product.read 代码；RS 代码 `ICPDF_PRODUCT_READ_HOST` 硬限制 `127.0.0.1`；未发现已部署的共享测试/staging Ds Bit RS 实例 | `MISSING` | 推送/评审 RS 代码基线、解决非回环监听/反代方案、部署非生产实例并提供健康检查地址（CQ-04） | Ds Bit 团队 + 运维 |
| R-01-05 | 服务端接口代码版本基线（可复现 commit） | WP-02/03 代码在 `origin/feat/product-read-wp02-20261224`（`27e7227`）；WP-04 `96ec641` 仅本地未推远端，且本地工作树有未提交改动；候选 v1 `/products/*` 端点在代码中不存在 | `NEEDS_CONFIRMATION` | Ds Bit 明确联调目标 commit、推送远端并说明与 `origin/main` 的合并计划；明确 WP-04 歧义处理行为 | Ds Bit 负责人 |
| R-01-06 | Ds Bit 服务责任人（接口技术对接与故障联系人） | 组织角色明确为“Ds Bit 团队 / Ds Bit 负责人”，IQ-11 已明确 OAuth Client 注册归 Ds Bit；但具体联调对接人姓名、值班/故障响应联系方式未在已读材料中形成清单 | `NEEDS_CONFIRMATION` | 提供具名接口负责人、环境运维联系人与联调期间响应时段 | Ds Bit 负责人 |

### 1.2 API 契约（字段、错误码、兼容性）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 所需确认 | 责任方 |
|---|---|---|---|---|---|
| R-02-01 | 产品跨系统身份规则（IQ-01） | 已登记裁定：`MPN + Brand`，唯一键 `(mpn_norm, brand_norm)`，废弃 doc-id 跨系统主键；但 `DECISION_REGISTER.md` §2.4 显示 IQ-01 签署列仍“待签署”、Reviewer 验收 `PENDING` | `NEEDS_CONFIRMATION` | 明确签署/Reviewer 验收闭环要求（CQ-22）；由授权维护人统一登记口径 | Owner + 授权文档维护人 |
| R-02-02 | `product_business_key` 编码与 `MpnNormalizer` 正式规则 | 候选 `pbk1_<sha256>`、`MPN-NORM-v1` 仍 `PROPOSED`；IQ-01 裁定明确将哈希算法/编码与 Normalizer 细节留在设计待定项 | `MISSING` | Ds Bit 发布正式编码规范与 `MpnNormalizer` 规则及测试向量，经评审固定（CQ-05/CQ-06） | Ds Bit 负责人 |
| R-02-03 | v4 `uid`/`pbk1` 与候选 `product_business_key` 的关系说明 | v4 返回 `uid` 与 `pbk1` 两个字段，候选顶层用 `product_business_key`，`Identity` 内无 `uid/pbk1`；两者映射关系未书面确认 | `NEEDS_CONFIRMATION` | 书面说明字段等价/映射关系（CQ-05） | Ds Bit 负责人 |
| R-02-04 | 详情定位规则（MPN 单参数 vs 同 MPN 多 Brand / 多文档） | 站点详情仅按 `mpn` 定位；IQ-01 允许同 MPN 不同 Brand 是不同产品、同 Brand 多文档可属同一产品；`ProductLocator` 按 `document_id` 数剔除与 IQ-01 冲突 | `MISSING` | Owner 出具多文档消歧与详情定位/URL 规则书面裁定（CQ-05/CQ-07） | Owner + Ds Bit 负责人 |
| R-02-05 | 最终 HTTP 路径前缀与外部挂载约定 | v4 代码路由 `/product/read/{document_id}` 无 `/api/v1` 前缀；候选相对 `/api/v1`；IQ-10 RQ-09/C-06/C-08 指出路由前缀冲突与 G0 无 `/api/v1` | `NEEDS_CONFIRMATION` | Ds Bit 书面确认完整 URL path 与网关映射表（CQ-03） | Ds Bit 负责人 + 运维 |
| R-02-06 | 最终错误响应包与错误码表（IQ-09） | v4 字符串 `error.code` 包已冻结；候选整型 `code` 包未冻结，且 IQ-09 在 `DECISION_REGISTER.md` 中仍空白 `OPEN` | `MISSING` | IQ-09 书面裁定并签署（若采用候选包）；提供最终统一错误码表 | Reviewer + Ds Bit 负责人 |
| R-02-07 | 资源不存在 / 未发布 / 撤回与防枚举规则一致性 | v4 不存在返回 403(b) 无挑战头（不返回 404）；候选返回 404/40302/41001；Morrishk 当前对外 404 | `NEEDS_CONFIRMATION` | Ds Bit 确认上游最终语义，Owner 裁定 Morrishk 对外映射表（CQ-11） | Ds Bit 负责人 + Owner |
| R-02-08 | JWKS/DB/审计依赖故障对外状态码与响应体契约 | Q10d 明确 JWKS/验签依赖故障对外形态未确认；Ds Bit 代码实测返回空体 500（v4 契约不含 500 空体） | `NEEDS_CONFIRMATION` | Owner 与 Ds Bit 裁定依赖故障响应契约并同步实现（CQ-12） | Owner + Ds Bit 负责人 |
| R-02-09 | 展示与商业字段完整映射字典 | v4 不含 price/stock/slug/description/brand slug 等；候选 `Product` 也不含价格/库存/站点 slug；`technical` 参数命名/单位依赖 PM 未交种子 | `MISSING` | 产出逐字段映射表（来源、字段、类型、单位、空值、刷新频率）并由 Owner 签字（CQ-08） | Owner + Ds Bit 负责人 + PM |
| R-02-10 | 搜索参数、排序、分面（facets）与游标分页契约 | 候选无 `q`（仅 `mpn`/`mpn_match`）、无 package/stock/price/sort；IQ-20 模糊查找 `OPEN`；游标格式/有效期/facets 返回未冻结；`limit` 站点 ≤50 vs 候选 ≤200 | `MISSING` | 冻结搜索请求/响应 schema（items 字段、facets、游标约束），闭合 IQ-20（CQ-13） | Ds Bit 负责人 + Owner + 客户业务负责人 |
| R-02-11 | 产品发布撤回接口/事件契约与传播 SLA | K1 Option A 只规定 Token 自然过期，不是产品撤回机制；候选 410 `degraded_allowed=false` 要求立即停展示不读缓存，但撤回流通道/事件键/SLA 未冻结 | `MISSING` | 定义产品撤回通知/轮询契约与最大传播时延 SLA（CQ-15） | Owner + Ds Bit 负责人 |
| R-02-12 | 限流配额与 429/`Retry-After` 最终参数 | IQ-12 限流配额与环境区分仍 `OPEN`；候选限流建议值均为 `PROPOSED`；v4 未定义 429 | `NEEDS_CONFIRMATION` | Ds Bit 负责人 + 运维书面确认限流配额表与响应格式（CQ-14） | Ds Bit 负责人 + 运维 |
| R-02-13 | 分类治理未决项（IQ-03/04/05/16）与 PM 真实种子 | IQ-03（category code）、IQ-04（多主分类）、IQ-05（保留期/410）`OPEN`；IQ-16（分类下产品接口）`OPEN` 且候选中该端点为 `V1_OPTIONAL`；PM 种子未提交 | `MISSING` | PM 提交种子与命名标准；IQ-03/04/05/16 裁定签署（CQ-17） | PM + 客户业务负责人 + Ds Bit 负责人 |
| R-02-14 | 接口版本与向后兼容约束政策 | v4 为最小冻结契约；候选 v1 声明版本演进方向但版本兼容策略（字段新增、废弃周期、`data_version` 语义）未形成已签署兼容承诺 | `NEEDS_CONFIRMATION` | 确认上游版本号、字段新增兼容规则与变更通知机制 | Ds Bit 负责人 |

### 1.3 Keycloak（环境、Realm、Client 注册、参数与责任方）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 所需确认 | 责任方 |
|---|---|---|---|---|---|
| R-03-01 | AS 选型决策（自托管开源 Keycloak） | Q3a `OWNER_DECIDED`（2026-12-24 Owner `wuxiaoxian` 签署） | `AVAILABLE` | 无需重复选型 | Owner |
| R-03-02 | 本地 Keycloak 实例（软件运行态） | Keycloak `26.8.4` + Java `17.0.20.1` + 独立 H2 文件库，绑定 `127.0.0.1:8081`；Realm `dsbit-business-api` 存在，KC-01～14 自测通过 | `AVAILABLE` | 可用于本机 AS 开发自测（仍需联调授权才能连接）；注意 8081 为实际端口、8080 被 phpstudy 占用 | Ds Bit 运维（本地实例维护人） |
| R-03-03 | 本地 Keycloak 部署的独立 Reviewer 复核与 Owner 验收闭环 | 第一轮 Reviewer 对 `6721ff7` 判 `CHANGES_REQUIRED`；`abae218` 整改后仅实施方自测 14 PASS，尚未完成独立 Reviewer 对 `abae218` 的复测结论和 Owner 最终验收 | `NEEDS_CONFIRMATION` | 提交独立 Reviewer 复核 `abae218` 并获 Owner 验收（本工单不代替验收） | 独立 Reviewer + Owner |
| R-03-04 | 本地 Issuer 与 R2 本地 Issuer 偏差统一 | R2 本地表为 `http://localhost:8080/realms/dsbit-business-api`；实际本地 Issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api`；另有早期简报 I-1 `auth-dev.dsbit.0668xgwl.com` 被误称为已决值 | `NEEDS_CONFIRMATION` | Owner 书面确认本地专用 Issuer 偏差并纠正文档引用（CQ-20） | Owner + 运维 |
| R-03-05 | Access Token TTL 对齐（300s vs 270s）与本地 skew 表述纠正 | Q2a 签署 300s、Q10d skew=0；本地 Keycloak 实测 TTL 270s，本地部署文档写“skew=30s”（源于早期 B-2 候选；DS RS 代码本身 `CLOCK_SKEW_SECONDS=0.0`） | `NEEDS_CONFIRMATION` | Owner 确认本地开发 TTL 270s 是否作为登记偏差保留，还是调回 300s；修正本地文档 skew=30s 误导表述（CQ-20） | Owner + Ds Bit 运维 |
| R-03-06 | 预发（staging）Keycloak 实例与独立认证数据库 | Q3a 要求预发独立实例 + 独立 DB；`WO_IQ10_IQ22_RQ_GAPS_AND_CONFLICTS.md` RQ-07 指出“Ds Bit 未见 staging 材料”，未发现已部署的预发 Keycloak | `MISSING` | 在 IQ-10/IQ-22 确认后规划、授权并部署独立 staging Keycloak + DB | 运维 + 安全 |
| R-03-07 | 生产（prod）Keycloak 实例与独立认证数据库 | Q3a 要求生产独立实例 + 独立 DB，不共享客户端/签名密钥；当前不存在 | `MISSING` | 制定生产 AS 部署方案（含备份/恢复/高可用）并另行授权部署验收 | 运维 + 安全 + Owner |
| R-03-08 | Keycloak 环境域名与 JWKS/Token 网络可达性（含 prod/staging） | R2 Issuer 域名 `auth-dsbit...` / `staging.auth-dsbit...` 已列，但 IQ-10/IQ-22 RQ 未答复，DNS/TLS 未配置确认；候选 scope/issuer 文档历史值有漂移 | `NEEDS_CONFIRMATION` | 完成 IQ-10/IQ-22 书面确认、DNS/TLS 部署与网络放通验证（CQ-19/CQ-20） | 运维 + 安全 |
| R-03-09 | Morrishk 专用 OAuth Client 注册（`morrishk-local` / `morrishk-staging` / `morrishk-prod`） | Q3a 仅给出命名规划；目前未注册这三个正式 Client（本地只有合成测试 Client `dsbit-local-synthetic-client`） | `MISSING` | 按 IQ-11 由 Ds Bit 团队注册（需取得凭据操作单独授权）；配置 Service Accounts、Full Scope Allowed=false | Ds Bit 团队（IQ-11） |
| R-03-10 | 正式 Client 认证方式 `client_secret_basic` 实测可用性 | Q3a 决策要求 `client_secret_basic`；本地测试 curl 示例使用 POST body 传 secret（`client_secret_post`），正式 Basic Header 流程尚未在联调中实测 | `NEEDS_CONFIRMATION` | 正式 Client 创建时确认 Client Authenticator 支持 Basic，并在 T3-01 实测 Basic Header 取 Token（需授权后） | Ds Bit 团队 + 安全 |
| R-03-11 | 端点所需 Scope 全集与 Keycloak Client Scopes 对齐 | 本地 Realm 仅有 Optional `product.read` 和 `evidence.read`；候选 v1 还使用 `product.publish.read`、`product.version.read`、`product.evidence.read`、`product.category.read` | `NEEDS_CONFIRMATION` | Ds Bit 确认 RS 实际校验 scope 表（CQ-18），运维在 Keycloak 建对应 Client Scopes，遵循最小权限 | Ds Bit 负责人 + Keycloak 运维 |
| R-03-12 | Keycloak 环境下 JWT 签名密钥轮换与 JWKS 保留规程 | Q10d 有 RS 缓存 60s/冷却 30s 规则；`OD-Q3A-02` D-04 定 90 天周期与保留公式，但其及 `OD-Q3A-03` 部分设计基于 Hydra v2.3 背景，Keycloak Realm Keys 具体操作规程未定 | `NEEDS_CONFIRMATION` | 针对 Keycloak 编写签名密钥轮换 Runbook（明确保留窗口公式代入值与 24h 重叠是否采用） | 运维 + 安全 + Owner |

### 1.4 凭证（申请、保存、轮换、授权与泄露响应）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 所需确认 | 责任方 |
|---|---|---|---|---|---|
| R-04-01 | 非生产凭证政策方向（IQ-21） | IQ-21 = A 已 `OWNER_DECIDED` 且 `REGISTERED`：允许本地/预发非生产凭证，附三限制（非生产域名/数据、secret 不入 Git/文档/提交历史、测试后撤销）；兼任确认（非独立双人） | `AVAILABLE` | 政策可用，但明确它**不授权**任何实际凭据操作；每次操作仍需单独授权 | Owner（政策）/ 执行方（遵守） |
| R-04-02 | 非生产 Client Secret 实际值（供联调使用） | 正式 Morrishk Client 未注册（R-03-09），因此对应的联调 Secret 尚未生成/交付；本地测试 Secret 属于 `dsbit-local-synthetic-client` 而非 Morrishk 正式身份 | `NOT_AUTHORIZED` | 在取得单独凭据申请/创建/读取授权后，由 Ds Bit（IQ-11）创建并通过安全渠道交付；严禁写入文档 | Ds Bit 团队 + 安全 |
| R-04-03 | 本工单内读取/生成/使用任何真实或本地 Secret | WO-03 §4 明确禁止（第 3 条）；Owner 也特别提示 `F:\DsBit-Keycloak\secrets\local-secrets.env` 不得读取或写入文档 | `NOT_AUTHORIZED` | 本工单全程未读取、未使用任何 Secret 文件；保持该边界直至单独授权 | 全体执行 Agent |
| R-04-04 | `client_secret` 申请流程表单与交付审批链 | IQ-11 确定责任方为 Ds Bit 团队，但“由谁提出申请、审批单格式、通过何种加密渠道分发 Secret、有效期/回收如何登记”的具体流程文件未见 | `NEEDS_CONFIRMATION` | Ds Bit + 安全提供凭证申请与交付 SOP | Ds Bit 团队 + 安全 |
| R-04-05 | `client_secret` 轮换周期、双活窗口与保管要求细则 | IQ-11 裁定明确这些子项仍为 `OPEN`；本地 KC-09 实测 Secret 轮换后旧 Secret **立即 401**（无双活），存在轮换即业务中断风险 | `MISSING` | 书面裁定轮换周期、双活机制（是否配置多 secret）与执行 Runbook（CQ/认证计划 §7.2） | Ds Bit 团队 + 安全 + 运维 |
| R-04-06 | Morrishk 侧凭证安全存储介质（环境变量 / Secret 文件 / Vault 等） | 尚无经 Owner 批准的 Morrishk 生产 Secret 存储方案；IQ 台账注记提及“Q5 无认证存储授权”的历史边界，需明确 Client 侧配置存储介质授权 | `NEEDS_CONFIRMATION` | Owner 批准 Morrishk 生产 Secret 存储介质、ACL、备份与访问审计方案 | Owner + 安全 + 运维 |
| R-04-07 | 生产凭证（`morrishk-prod` Secret）签发、注入与使用授权 | IQ-21 只覆盖非生产政策方向；生产凭证无任何授权 | `NOT_AUTHORIZED` | 待 T6 阶段另行取得生产凭证专项授权与上线批准 | Owner + 安全 |
| R-04-08 | 凭证泄露应急响应通讯录与处置授权流程 | `OD-Q3A-02` D-06 给了责任框架（Owner 决策、安全方案、运维授权执行），但未形成可直接拨打/通知的应急联系人名单与 K1 Option A 残余 300s 窗口处置手册 | `NEEDS_CONFIRMATION` | 编制泄露应急 Runbook（含禁用 Client、轮换 Secret、旧 JWT ≤300s 窗口评估、事后审计）并确认应急联系人 | Owner + 安全 + 运维 |

### 1.5 网络（DNS、TLS、出口策略、防火墙与连通性）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 所需确认 | 责任方 |
|---|---|---|---|---|---|
| R-05-01 | IQ-10（API 域名与环境拓扑）完整书面确认 | `INTEGRATION_OPEN_QUESTIONS.md` 标 `OPEN`（另有部分确认/拓扑矩阵口径），RQ-01/02/03/08/09 未答复；`WO_IQ10_IQ22` 状态建议保持 `PENDING_IQ22_AND_ENVIRONMENT_TOPOLOGY` | `NEEDS_CONFIRMATION` | 运维+安全书面答复 RQ-01/02/03/08/09 并完成 IQ-10 正式确认（CQ-20） | 运维 + 安全 |
| R-05-02 | IQ-22（网络路径：公网/专线/IP 白名单）完整书面确认 | 总体仍 `OPEN`（G0 有白名单部分确认但生产拓扑未知）；IQ-22 建议 A（公网 HTTPS + IP 白名单 + 限流）未获书面确认；RQ-04/05/06 未答复 | `NEEDS_CONFIRMATION` | 选定网络路径方案，确认来源/出口 IP 边界与防火墙责任矩阵（Q10c 生效前置） | 运维 + 安全 |
| R-05-03 | 各环境 API 与 AS 域名的 DNS 解析记录 | `api-dsbit.0668xgwl.com`、`auth-dsbit.0668xgwl.com` 及 staging 对应域名未见已配置并验证的 DNS A/AAAA/CNAME 记录证据 | `MISSING` | 运维按 IQ-10 批准结果创建 DNS 记录并验证解析 | 运维 |
| R-05-04 | HTTPS TLS 证书与自动续期配置 | 上述域名证书材料未提供；本地 Keycloak 仅回环 HTTP（无 TLS） | `MISSING` | 申请/部署有效证书并配置到期监控与续期责任人 | 运维 + 安全 |
| R-05-05 | 双向防火墙 / IP 白名单规则（含 AS 与 API 双域名出口放通） | Morrishk 后端出口 IP 未形成正式清单；需同时放通到 API 域名与 Keycloak 域名 443 的规则未配置确认 | `MISSING` | 梳理 Morrishk 生产/预发出站公网 IP，配置入站白名单与出站放通 | 运维（双方） |
| R-05-06 | G0 `dsb.0668xgwl.com` 冻结边界保护约束 | Q10c 与多份文件明确 G0 冻结不重用、G0 当前 vhost 无 `/api/v1` | `AVAILABLE` | 作为负向约束保留：测试与生产配置严禁指向 G0 域名 | 全体实施方 |
| R-05-07 | 主机 NTP 时钟同步与时钟偏移监控（Q10d `skew=0` 前提） | Q10d 要求必须 NTP 同步，建议偏移 >1s 告警、>5s 严重告警；三类主机（AS、RS、Morrishk）当前 NTP 状态未核验 | `NEEDS_CONFIRMATION` | 检查并配置 chrony/NTP 同步及偏移告警探针 | 运维 |

### 1.6 测试数据（合成数据、测试账号、测试产品与预期结果）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 所需确认 | 责任方 |
|---|---|---|---|---|---|
| R-06-01 | Fixture 合成数据原则与标记规范 | IQ-02 裁定：开发 Fixture 仅用于 UI/Mock，必须显式标记 `DEMO_FIXTURE`，不得混入正式字典或冒充真实数据验证 | `AVAILABLE` | 所有非生产测试继续遵守 `SYNTH-` 前缀与 `DEMO_FIXTURE`/synthetic 标识原则（真实联调断言 `synthetic` 展示逻辑按环境正确区分） | 全体测试实施方 |
| R-06-02 | Morrishk 现有本地合成数据集（SYN-001～SYN-013 等） | `fd25ab5` `MockFixtures` 已提供 10 条投影记录 + 故障场景映射，覆盖双确认/待确认/非法组合/歧义/特殊字符 | `AVAILABLE` | 可继续用于 T0/T1 对照基线；注意增补“同 `uid` 不同 `document_id`”与“同 MPN 不同 Brand”的新场景 fixture（CQ-05/CQ-07） | Morrishk 测试负责人 |
| R-06-03 | Ds Bit 侧非生产测试产品数据集 | 现有 WP-03/WP-04 测试用的是本机 `icpdf_wp02_test` 临时合成数据，未形成在共享非生产 RS 环境预置并与 Morrishk 约定预期的正式联调数据集 | `MISSING` | Ds Bit 在联调测试库中预置覆盖 `E2E-SYN-*` 各场景的合成数据（禁生产数据）并提供数据字典 | Ds Bit 测试/后端负责人 |
| R-06-04 | 联调专用测试身份（非正式产品的专用 OAuth 测试 Client） | 本地有 `dsbit-local-synthetic-client`（通用测试 Client，非 Morrishk 专属）；共享环境尚无按 IQ-21 三限制创建并登记的专用测试 Client | `MISSING` | 为联调专门创建测试 Client（或正式注册 `morrishk-staging`/`morrishk-local` 作为受控非生产身份），测试结束撤销临时凭证 | Ds Bit 团队（IQ-11） |
| R-06-05 | 联调用例预期结果断言基线（书面期望值表） | 由于多文档、404/403(b)、发布规则等仍 `OPEN`，当前无法给出无争议的端到端预期结果表 | `MISSING` | WP-A 闭合 CQ 后，将 WP-05 §6.2 的 `E2E-SYN-*` 表填充为双方签字的精确预期值 | Owner + Ds Bit 测试负责人 |

### 1.7 运维（日志、监控、告警、Correlation ID 与故障响应）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 所需确认 | 责任方 |
|---|---|---|---|---|---|
| R-07-01 | Morrishk 公开 API 脱敏日志代码与关联 ID 生成 | `ProviderErrorMapper::logContext` 固定 9 字段白名单（含 `request_id`、`correlation_id`），响应头 `X-Request-Id`；已有测试覆盖 | `AVAILABLE` | 真实 Client 需实现从上游错误 JSON 提取真实 `correlation_id`（替换当前 Mock 写死的 `corr-synth-*`） | Morrishk 后端实施方（后续授权） |
| R-07-02 | 上游调用指标采集（QPS、延迟分位、各错误类别计数、Token 刷新次数） | 当前 `took_ms=0` 写死、无 Prometheus/StatsD 等上游指标客户端（`config/api.php` 无 metrics 组件） | `MISSING` | 设计并实现上游 HTTP/Token 耗时与错误码计数指标（纳入后续实施范围） | Morrishk 实施方 + 运维 |
| R-07-03 | 监控告警规则与值班通知渠道 | 尚无针对上游 503、403(a) scope 不足、`invalid_client`、Token 端点超时、锁等待超时的告警规则与接收群/联系人 | `MISSING` | 配置告警阈值、告警路由与值班接收人，完成告警触发演练（T6-G10） | 运维 + Morrishk/Ds Bit 负责人 |
| R-07-04 | 日志轮转、保留期与集中检索平台 | 本地写 `runtime/logs/api-audit.jsonl` 文件；未见生产日志轮转配置、集中日志平台接入与保留期制度 | `NEEDS_CONFIRMATION` | 确认生产日志收集 agent、轮转策略、保留天数与访问权限 | 运维 + 安全 |
| R-07-05 | 跨系统 `correlation_id` 联合排障机制与 RS D-15 审计查询权限 | Ds Bit 本地已有最小 D-15 JSONL 审计（先审计后返回，写失败返回空体 500）；共享环境审计存于何处、Morrishk 排障方如何按 `correlation_id` 查询未定义 | `NEEDS_CONFIRMATION` | 确认 D-15 审计在非生产/生产的存放与查询流程、响应 SLA 与脱敏规则（CQ-16） | Ds Bit 运维 + 安全 |

### 1.8 人员（Morrishk 实施、Ds Bit 接口、认证与测试配合）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 所需确认 | 责任方 |
|---|---|---|---|---|---|
| R-08-01 | Owner 决策人与项目治理通道 | Owner 为 `wuxiaoxian`（多份签署决定记录确认）；本工单已获 Owner 本人明确批准 | `AVAILABLE` | 后续各阶段实施/凭证/上线决策继续由 Owner 本人签署（不由 Agent 代签） | Owner |
| R-08-02 | 独立 Reviewer 复核角色 | 已有独立复核流程与多轮复核记录（R4 `PASS_WITH_DISCLOSURE`、v4 提案等） | `AVAILABLE` | 各后续阶段代码/契约/上线前复核继续由独立 Reviewer 执行 | Reviewer |
| R-08-03 | 安全与运维确认人（含兼任披露） | IQ-11、IQ-21 及 `OD-Q3A-02` 披露：`wuxiaoxian` 兼任安全+运维（或安全+业务）两角色，**非独立双人交叉确认**；补偿控制为独立保存日志、敏感操作告警、分账审计与 Owner 抽查 | `NEEDS_CONFIRMATION` | 确认后续生产凭证/密钥操作是否仍接受兼任及补偿控制，或安排第二名独立人员 | Owner + 安全 + 运维 |
| R-08-04 | Ds Bit 接口实施与联调固定对接人（具名） | 目前文件仅写团队/负责人角色，未指定具名接口开发对接人与每周固定联调时段 | `NEEDS_CONFIRMATION` | Ds Bit 指定具名接口开发与联调配合人并承诺时间窗口 | Ds Bit 负责人 |
| R-08-05 | Keycloak 管理操作执行人（具名）与排期 | 未指定后续负责注册正式 Client、轮换密钥与处理 AS 故障的具体运维人员排期 | `NEEDS_CONFIRMATION` | 运维指定具名执行人（若轮换涉及 Admin API 还需 Admin 凭据使用授权） | 运维负责人 |
| R-08-06 | 后续真实 Provider 实施开发与测试执行人力/排期 | WO-03 只授权准备分析；后续实施工单尚未立项，未指定具体实施人员与工期排期 | `MISSING` | 待 WP-A 决策收敛后编制下一阶段实施工单并指定负责人与排期 | Owner + Morrishk 技术负责人 |

### 1.9 环境（本地、测试、生产依赖与隔离）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 所需确认 | 责任方 |
|---|---|---|---|---|---|
| R-09-01 | 本工单独立分析分支与交付目录环境 | 已建独立 worktree（`E:\workspace\.scratch\morrishk-site-foundation-03-prep-review`）与分支 `review/20261225-morrishk-site-foundation-03-prep`（基于 `origin/main` `acab047`），目录 `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_03_PREP/` | `AVAILABLE` | 仅本地 commit，暂不 push；已验收实施工作区保持 `fd25ab5` 0 变更 | 本工单执行 Agent |
| R-09-02 | 已验收站点实施基线（`fd25ab5`）干净性与可追溯性 | HEAD = `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`，tree `7135c7b9…`，`status --porcelain` 0 行；远端同名分支已推送核验，main 未变 | `AVAILABLE` | 后续实施若基于此开发，另建新工作区分支，不污染已验收固定基线（除非工单指定） | Morrishk 实施方 |
| R-09-03 | 本机三进程联调编排环境（Yii2 + 本地 RS + 本地 Keycloak） | 端口存在冲突约束：本地 Keycloak 在 `8081`（因 `8080` 被 `phpstudy_pro` php 占用）；RS 默认 `8000` 且只允许绑 `127.0.0.1`；Yii2 独立入口端口与 Next.js 端口需统一规划；尚无三服务一键启动/健康检查脚本 | `MISSING` | 编写本地联调环境端口矩阵与启动/停止/健康检查脚本（纳入后续本地联调工单） | Morrishk 实施方 + Ds Bit 本地环境维护人 |
| R-09-04 | 共享测试 / 预发（staging）完整联调环境 | 未发现可用的正式 staging 环境（Morrishk 仅有规划，Ds Bit staging 材料缺失，RQ-07 未确认）；IQ-13 新平台生产数据库/迁移也尚未获授权 | `MISSING` | 在 IQ-10/IQ-13/IQ-22 明确后，单独申请并建设隔离的非生产联调环境 | Owner + 运维 + Ds Bit 负责人 |
| R-09-05 | 本地同步数据库与新表迁移环境（若 WP-A 决策采用本地同步库模式） | 当前 `fd25ab5` `/api/v1` 不连接 DB；IQ-15（新表引擎/字符集）仍 `OPEN`，IQ-14（同步调度位置）仍 `OPEN` | `NEEDS_CONFIRMATION` | 若架构选本地同步库，先裁定 IQ-14/IQ-15 并单独申请数据库/迁移授权；本工单禁止连接真实 DB/迁移 | Owner + 运维 + Morrishk 技术负责人 |
| R-09-06 | 连接外部非生产环境的网络/服务操作权限（本工单阶段） | WO-03 §4 禁止连接真实 Ds Bit、连接/修改 Keycloak、配置真实 HTTP Client/TokenProvider | `NOT_AUTHORIZED` | 保持禁止直至后续独立联调工单获批 | 全体执行 Agent |
| R-09-07 | 生产环境部署、修改配置或发布版本权限（本工单阶段） | WO-03 §4 明确禁止（第 7 条） | `NOT_AUTHORIZED` | 必须另行提交生产上线工单并取得 Owner 签署 | Owner（唯一批准方） |

---

## 2. 标签统计汇总（按资源类别）

> 统计口径：仅统计上表中带“状态”列的数据行（R-01-01 至 R-09-07），每行只计一个主标签。

| 资源类别 | 总行数 | `AVAILABLE` | `MISSING` | `NEEDS_CONFIRMATION` | `NOT_AUTHORIZED` |
|---|---:|---:|---:|---:|---:|
| 1. Ds Bit 服务（§1.1） | 6 | 1 | 1 | 4 | 0 |
| 2. API 契约（§1.2） | 14 | 0 | 7 | 7 | 0 |
| 3. Keycloak（§1.3） | 12 | 2 | 3 | 7 | 0 |
| 4. 凭证（§1.4） | 8 | 1 | 1 | 3 | 3 |
| 5. 网络（§1.5） | 7 | 1 | 3 | 3 | 0 |
| 6. 测试数据（§1.6） | 5 | 2 | 3 | 0 | 0 |
| 7. 运维（§1.7） | 5 | 1 | 2 | 2 | 0 |
| 8. 人员（§1.8） | 6 | 2 | 1 | 3 | 0 |
| 9. 环境（§1.9） | 7 | 2 | 2 | 1 | 2 |
| **合计** | 70 | 12 | 23 | 30 | 5 |

---

## 3. 解读说明（防止误读统计数字）

- `AVAILABLE` 多数集中于**已冻结的 v4 契约文本、已签署的决策原则、本地合成 Fixture、已验收的 Mock 安全外壳与本地开发用 Keycloak 进程**；它们解决的是“设计依据与本地开发基础”，**不代表真实上游服务已可用**。
- `MISSING` 集中在**真正运行真实链路所需的实体资源**：可连接的非生产 Ds Bit RS 实例、预发/生产独立 Keycloak 实例与认证 DB、正式注册的 Morrishk Client、DNS/TLS/防火墙规则、冻结的搜索/字段/撤回契约与 PM 种子、监控告警与具名实施人力。
- `NOT_AUTHORIZED` 全部为**凭据操作与真实外部连接/生产操作授权**——这些授权缺失是工单边界刻意设定的安全护栏，下一阶段不能凭本文档越权突破。
