# WP-A5 外部依赖确认登记册（WPA_EXTERNAL_CONFIRMATION_REGISTER）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 固定输入基线 | WO-03 提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2`（Reviewer `PASS_WITH_DISCLOSURE`，Owner `OWNER_ACCEPTED`）；站点 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 本文件编号体系 | Ds Bit 责任方：`EC-DSB-01`～`EC-DSB-14`（14 项）；运维/安全/Keycloak 责任方：`EC-OPS-01`～`EC-OPS-05`（5 项）；PM / 客户业务责任方：`EC-PM-01`～`EC-PM-02`（2 项）。共 **21 项** |
| **当前全部确认状态** | **全部 21 项均为 `PREPARED_NOT_SENT`**（确认函草案已在本文件完整拟妥，**本工单执行期间未向任何外部个人/团队发送邮件、消息或网络请求**，故外部回复数为 0） |
| 发送与使用方式 | ① 由 Owner 审阅后自行复制发送给对应责任方，或明确批准由执行 Agent 外发；② 外发后状态只能改为 `SENT_PENDING_RESPONSE`（记录发送时间/渠道/接收人）；③ **只有收到责任方真实书面回复（邮件/签署文档/正式工单回复）并核对证据附件后，方可标为 `CONFIRMED`**；④ 本工单只获取已有文档、书面确认与非敏感配置说明，**不申请或使用真实凭证、不连接外部服务** |
| 状态标签约束 | 下表“状态”列严格为单一标签 `PREPARED_NOT_SENT`（本阶段全部如此，未伪造任何“已确认”状态） |
| Owner 2026-12-26 EC 外发安排 | 仅确定外发准备及审批安排，**不构成发送授权**：① 第一批外发准备与逐份审批范围 11 份（`EC-DSB-01`/`02`/`03`/`05`/`06`/`07`/`08`/`10`/`12`、`EC-OPS-04`、`EC-DSB-14`），其中 `EC-DSB-02` 为条件 P0、仅在触发条件成立时申请（不因纳入准备范围视为无条件必发）；须逐份核对最终版本、具名接收方、披露范围及脱敏内容并提供对应 SHA-256，**未核验最终版本前不得发送**。② `EC-DSB-04` 逐项申请、单独审批。③ `EC-OPS-01`、`EC-OPS-05` **当前不批准原始版本外发**：须先生成独立裁剪版本、明确具名接收方/披露范围/脱敏内容并计算最终版本 SHA-256 后提交 Owner 审批，未经审批不得发送；`EC-OPS-05` 是否外发先按最终环境拓扑判断（不触发 Q10c、公网或共享拓扑条件则不要求外发）。④ `EC-DSB-09`/`11`/`13`、`EC-OPS-02`/`03`、`EC-PM-01`/`02` **暂不外发**。逐份准备与核验记录见 `reviewer_packets/20261226_WPA_EC_DISPATCH_PREPARATION.md`，独立准备文件（含封面与正文）见 `reviewer_packets/20261226_WPA_EC_DISPATCH/`；本文件 §3 原始草案正文保留不改，作为原始依据留档 |

---

## 1. 总览与阻断级别统计（共 21 项）

> 阻断级别说明（按各确认项所映射 CQ 的主级别归类；括号内为补充时点说明，不改变主级别归属，跨 CQ 次级关联见明细表与确认函全文）：`P0` = 阻断提交真实 Provider 实施工单审批（须按 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2 各 CQ 的 `CloseRule` 证据组合规则满足；多数 P0 要求 Owner 决策 `O` 与外部确认 `E` 同时具备）；`条件P0` = 取决于 `OD-WPA-01/03/04` 的范围选择，触发时按 P0 阻断；`P1` = 非 WP-A 纸面 P0 分母，但须在表内注明的编码前或联调时点前闭合；`P2` = 非阻断优化项。

| 前缀 / 类别 | 总数 | 状态 `PREPARED_NOT_SENT` 数 | 主级别 `P0` 数 | 条件P0 数 | 主级别 `P1` 数 | 主级别 `P2` 数 | 本轮已收外部回复数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ds Bit 服务与契约（`EC-DSB-*`） | 14 | 14 | 9 | 2 | 3 | 0 | 0 |
| 运维/安全/Keycloak（`EC-OPS-*`） | 5 | 5 | 3 | 0 | 1 | 1 | 0 |
| PM / 客户业务（`EC-PM-*`） | 2 | 2 | 1 | 1 | 0 | 0 | 0 |
| **合计** | **21** | **21** | **13** | **3** | **4** | **1** | **0** |

> 精确统计由脚本直接解析 §2 总索引表 21 行生成；全部 21 项状态均为 `PREPARED_NOT_SENT`，本轮外部回复数为 **0**。

---

## 2. 确认事项总索引表（21 行）

| 确认编号 | 主题 | 主要责任方（配合方） | 关联 CQ | 阻断级别（主） | 状态 |
|---|---|---|---|---|---|
| `EC-DSB-01` | 正式提供接口范围、契约版本与交付计划 | Ds Bit 负责人 | CQ-01、CQ-13 | P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-02` | 候选 v1 Phase 0 阻断项（IQ-09/05/15）与冻结证明 | Ds Bit 负责人 + Reviewer（授权文档维护人） | CQ-02 | 条件P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-03` | 三环境完整 Base URL、路由前缀与网关映射 | Ds Bit 负责人（运维） | CQ-03 | P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-04` | RS 权威 commit/分支合并基线与反代部署方案 | Ds Bit 负责人（运维） | CQ-04 | P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-05` | 四键关系/编码、多文档唯一性与跨表冲突行为 | Ds Bit 负责人 | CQ-05、CQ-07 | P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-06` | `MpnNormalizer` 正式规范、版本与测试向量 | Ds Bit 负责人 | CQ-06 | P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-07` | 响应 Schema、身份状态模型与发布枚举收敛、可提供字段 | Ds Bit 负责人 | CQ-08、CQ-09、CQ-10 | P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-08` | RS 最终防枚举状态码/挑战头与 `X-Request-Id` 规则 | Ds Bit 负责人 | CQ-11（CQ-16） | P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-09` | JWKS/DB/审计故障响应格式、`Retry-After` 与限流实现现状 | Ds Bit 负责人 | CQ-12、CQ-14 | P1（联调 T2/T4 前必闭合） | `PREPARED_NOT_SENT` |
| `EC-DSB-10` | RS 最终校验 Scope 全集与端点映射 | Ds Bit 负责人 | CQ-18 | P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-11` | Token Endpoint 直连 Keycloak OIDC 拓扑确认 | Ds Bit 负责人（运维/安全） | CQ-19 | P1（实施 TokenProvider 前必闭合） | `PREPARED_NOT_SENT` |
| `EC-DSB-12` | 产品撤回事件/增量同步机制与传播 SLA 承诺 | Ds Bit 负责人 | CQ-15 | P0 | `PREPARED_NOT_SENT` |
| `EC-DSB-13` | 分类技术治理（IQ-03）与分类端点范围（IQ-16 等） | Ds Bit 负责人 | CQ-17 | 条件P0（保留分类时） | `PREPARED_NOT_SENT` |
| `EC-DSB-14` | 具名 Ds Bit 接口/联调对接人与响应窗口 | Ds Bit 负责人 | D-12 / R-08-04 | P1（联调前） | `PREPARED_NOT_SENT` |
| `EC-OPS-01` | 入口反代与 Morrishk 出口网络放通（AS+API 双域名、G0 排除） | 运维 + 安全（Ds Bit 负责人） | CQ-03、CQ-19、CQ-20 | P0（书面网络拓扑） | `PREPARED_NOT_SENT` |
| `EC-OPS-02` | 限流配额与 `Retry-After` 参数（IQ-12 剩余子项） | 运维 + Ds Bit 负责人 | CQ-14 | P1（联调 T4/上线前必闭合） | `PREPARED_NOT_SENT` |
| `EC-OPS-03` | 非生产 RS 审计日志位置、保留期与联合查询流程 | 运维 + Ds Bit 负责人 | CQ-16 | P2 | `PREPARED_NOT_SENT` |
| `EC-OPS-04` | Keycloak 各环境 Realm/Client Scope 计划与 Secret 轮换 Runbook | Keycloak 运维 + 安全（Ds Bit 团队按 IQ-11） | CQ-18（IQ-11/12 剩余） | P0（配置方案书面确认） | `PREPARED_NOT_SENT` |
| `EC-OPS-05` | IQ-10 / IQ-22 完整书面确认（RQ-01～09、Q10c 前置） | 运维 + 安全（注明兼任情况） | CQ-20 | P0 | `PREPARED_NOT_SENT` |
| `EC-PM-01` | PM 分类与参数种子、IQ-04 / IQ-05 业务裁定 | PM / 客户业务负责人（IQ-05 配合 Reviewer） | CQ-17、CQ-02 | 条件P0（保留分类/选候选时） | `PREPARED_NOT_SENT` |
| `EC-PM-02` | IQ-20 MPN 模糊查找业务裁定 | 客户业务负责人（Owner 确认） | CQ-13 | P0（搜索范围前置） | `PREPARED_NOT_SENT` |

---

## 3. 各确认项详细确认函草案（可直接复制外发，含所需证据与回复模板）

> 通用称呼与回复格式：每份确认函末尾均附【责任方回复区】。外部回复可通过原邮件/企业聊天回复或签署 PDF/Markdown 提供，但**必须能追溯到具体责任人与日期**，且涉及契约字段/错误码的回复须附对应版本的文档链接/哈希或 OpenAPI 文件。

### 3.1 Ds Bit 责任方确认函（`EC-DSB-01` ～ `EC-DSB-14`）

#### EC-DSB-01：Ds Bit 正式提供的接口范围、版本与交付计划确认
- **致**：Ds Bit 负责人　**关联 CQ**：CQ-01（P0）、CQ-13（P0 部分）　**优先级**：P0　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：已有 `product.read` v4 `CONTRACT_FROZEN`（单文档 8 字段）及 Business API 候选 v1（16 端点，`CANDIDATE_NOT_FROZEN`）；Ds Bit 代码只实现 `/product/read/{document_id}`，候选 16 端点零实现。缺口：Ds Bit 从未书面承诺为 Morrishk 网站提供哪些端点、按什么版本和时间交付。
- **请书面确认的问题**：
  1. Ds Bit 对 Morrishk 网站产品数据正式提供的接口清单（请逐条写 `METHOD /path`、版本号、对应契约文档名与 SHA-256/链接）是什么？是仅 v4 `/product/read/{document_id}`，还是包含候选 `/products/search`、`/products/{product_business_key}` 等？
  2. 若包含候选端点：Ds Bit 计划交付的契约冻结版本、OpenAPI 文件与冻结时间、开发完成并部署非生产环境的预计里程碑日期分别是什么？
  3. 若短期仅能提供 v4 单文档接口：Ds Bit 是否有其他已存在的接口可提供产品列表/MPN 搜索/增量同步数据源（如有请提供接口文档与路径）？
  4. 搜索能力边界（若提供搜索）：是否支持 MPN `exact`/前缀/子串模糊（`loose` 精确定义）、多 `brand` 过滤、`taxonomy_id`/`category_id` 过滤？`limit` 上限、`cursor` 格式/有效期/跨页排序稳定性是什么？响应 `items` 每项具体包含哪些字段（能否直接包含卡片展示所需字段以避免每项二次调详情造成 N+1）？是否返回 `total` 与 `facets`？
- **需提供的证据附件**：接口范围说明（负责人签署或正式确认邮件）；拟定/冻结的 OpenAPI 或契约文档及版本哈希；接口字段与分页示例（合成数据示例即可，不含真实敏感数据）。
- **对后续实施的影响**：未确认前 `OD-WPA-03` 无法完成上游可行性闭环，CQ-01/CQ-13 保持 `OPEN`，**阻断**真实 Provider 实施范围确定。若回复仅提供 v4，则 Owner 必须改走本地库/裁剪功能路线并重新评估架构。
- **责任方回复区**：接口范围与版本：________；里程碑日期：________；搜索/分页/字段说明（或附件）：________；确认人/职务/日期：________

#### EC-DSB-02：候选 v1 Phase 0 阻断项（IQ-09/05/15）与冻结证明确认
- **致**：Ds Bit 负责人 + Reviewer（配合授权文档维护人）　**关联 CQ**：CQ-02　**优先级**：条件P0（仅当 `OD-WPA-03` 选用候选 v1 端点时触发 P0）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：`DECISION_REGISTER.md` v1.3（`ACAB`）显示 IQ-05、IQ-09、IQ-15 裁定栏空 `OPEN`，且明文规定“在全部 7 行填写并签署前，Phase 0 未完成，契约不得冻结”；IQ-01/02/13/21 签署列“待签署”、Reviewer 验收 `PENDING`，而 `IQ 台账` v1.4 写部分 `REGISTERED`，口径不一。`IQ 台账` 在 `ACAB` 与主检出 `c3b6935` 上版本不同（blob `6df7064…` vs `e633f2c…`）。
- **请书面确认的问题**：
  1. IQ-09（错误包最终形状）、IQ-05、IQ-15 的当前正式裁定结论、签署人与签署日期是什么？（若尚未闭合，预计何时闭合？）
  2. `DECISION_REGISTER.md` 与 `INTEGRATION_OPEN_QUESTIONS.md` 中“签署 / REGISTERED / Reviewer 验收”的权威以哪份文件、哪个分支/commit 版本为准？授权维护人是否已完成状态同步？
  3. 若 Morrishk 只选用候选 v1 的部分端点（如 `search` 与详情），是否仍需全部 7 行 Phase 0 裁定签署完成后才能冻结所选端点子集契约？（若 Ds Bit/Owner 允许子集独立冻结，请给出书面规则依据与签署人意见。）
- **需提供的证据附件**：更新并签署的 `DECISION_REGISTER.md` 对应行或正式豁免/子集冻结决定文件（含 commit/文件哈希）；目标冻结版 OpenAPI 与契约 Markdown 的 SHA-256。
- **对后续实施的影响**：未闭合前候选 v1 不得作为已冻结实施依据；Morrishk 错误解析器不能最终定稿候选整型包结构。
- **责任方回复区**：三项 IQ 裁定状态与签署信息：________；权威登记版本说明：________；冻结证明/附件哈希：________；确认人/日期：________

#### EC-DSB-03：三环境完整 Base URL、路由前缀与网关映射确认
- **致**：Ds Bit 负责人（配合运维）　**关联 CQ**：CQ-03（P0）　**优先级**：P0（书面拓扑确认）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：RS 代码内部路由 `/product/read/{document_id}`（无 `/api/v1`）；候选相对 `/api/v1`；Q10c 给出 prod API `https://api-dsbit.0668xgwl.com`、staging API `https://staging.api-dsbit.0668xgwl.com`（附前置条件未满足）；IQ-10 RQ-09 存在 `dsb.<domain>/api/v1` 与 `dev-dsbit/staging-dsbit/dsbit.<domain>` 两套命名冲突，G0 `dsb.0668xgwl.com` vhost 无 `/api/v1`。
- **请书面确认的问题**：
  1. 请按 local / staging / prod 分别给出每个拟提供接口的**完整外部调用 URL 前缀（scheme + host + port + path prefix）**，例如单文档读取完整外部 URL 究竟是 `https://api-dsbit.0668xgwl.com/product/read/{document_id}` 还是 `.../api/v1/product/read/{document_id}`？
  2. Nginx / 网关如何把外部路径映射到 RS 应用内 `/product/read/{document_id}` 路由？若选用候选端点，外部前缀是 `/api/v1` 还是其他？
  3. 是否书面确认**不复用 G0 域名 `dsb.0668xgwl.com`**，也不改变 G0 冻结 vhost 配置？Morrishk 内部 `/api/v1` 与 Ds Bit 外部 `/api/v1` 是否通过不同域名严格隔离（消除 C-08 歧义）？
  4. 上游是否强制 HTTPS（local loopback 是否允许 HTTP）？是否存在必须遵守的 SNI/Host 头要求？
- **需提供的证据附件**：三环境入口 URL 与反向代理映射矩阵（脱敏，不含密钥/内网拓扑敏感细节超范围部分）、网关配置片段（脱敏路由段）。
- **对后续实施的影响**：URL 前缀错误将直接造成 404/403 或打到 G0 冻结路由；未确认前无法冻结 HTTP Client Base URI 配置规范。
- **责任方回复区**：三环境 URL 映射矩阵（或附件）：________；G0 排除确认：________；确认人/日期：________

#### EC-DSB-04：RS 权威代码基线、远端合并与反代部署方案确认
- **致**：Ds Bit 负责人（配合运维）　**关联 CQ**：CQ-04（P0）　**优先级**：P0（书面基线确认）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：`icpdf-extractor` `origin/main` 为 `853a80d`（不含 RS 代码）；WP-02 远端分支 `27e7227`；WP-04 本地提交 `96ec641547880910ec3989c3f797d666291e0067` 未推远端；`config.py` 强制 `ICPDF_PRODUCT_READ_HOST == "127.0.0.1"`；现有验证仅本机合成 JWKS + 合成 PG。
- **请书面确认的问题**：
  1. Ds Bit 计划作为对 Morrishk 联调基线的 RS **固定 commit SHA** 是哪个？WP-04 `96ec641`（或其后继修正提交）计划何时推送远端分支、是否经独立 Reviewer 复核、何时合并入哪个主干分支？
  2. 非生产联调实例计划部署在哪台主机/环境（本机各自 loopback、共享 dev 还是共享 staging）？由谁负责部署与日常启停？
  3. 鉴于 RS 代码仅允许监听 `127.0.0.1`，跨主机访问的反代架构（Nginx 监听地址、upstream `127.0.0.1:<port>`、超时设置、TLS 终止位置）由哪一方配置？`ICPDF_PRODUCT_READ_ISSUER` 将配成什么精确字符串？
  4. RS 侧 DB 迁移/初始化与非生产数据源准备（含 `product_documents` 与 `pending_product_records` 表结构）由谁负责（注：Morrishk Agent 不连 DB）？
- **需提供的证据附件**：commit SHA 与分支/合并说明、Reviewer 复核结论编号、非生产部署架构说明（含监听/反代示意与端口表）。
- **对后续实施的影响**：未确定 RS commit 与部署反代方案，后续 WP-B 无法编写环境准备工单验收标准。
- **责任方回复区**：固定 commit SHA / 分支：________；Reviewer 复核状态：________；部署位置与反代方案：________；确认人/日期：________

#### EC-DSB-05：标识键关系、编码规范与多文档唯一性确认
- **致**：Ds Bit 负责人　**关联 CQ**：CQ-05（P0）、CQ-07（P0）　**优先级**：P0　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：v4 有 `document_id`、`uid`、`pbk1`；IQ-01 方向 `(mpn_norm, brand_norm)` 唯一、多文档可同身份；候选有 `product_business_key`（`pbk1_<sha256>` 编码属设计待定）；代码跨表重复 `document_id` 触发 `ProductReadAmbiguityError` 空体 500。
- **请书面确认的问题**：
  1. `pbk1` 与 `product_business_key` 是否完全等价（字符串格式是否都带 `pbk1_` 前缀）？`uid` 与它们分别是什么关系（一对一、一对多，还是不同生命周期概念）？请给出精确定义与示例（合成示例）。
  2. `product_business_key` 的正式编码算法（输入字段、规范化版本、哈希算法、编码长度/字符集）何时冻结为正式规范？在 `brand_norm` 或 `mpn_norm` 修正时该键是否保持不变？
  3. 对同一 `(mpn_norm, brand_norm)` 存在多个来源 `document_id` 时，上游是否保证它们关联同一 `uid`/`pbk1`（或 `product_business_key`）？多份文档中主文档如何标识（或 `document_version` 比较规则是什么）？
  4. 上游如何保证同一 `document_id` 不会同时出现在 `product_documents` 与 `pending_product_records`？若发生跨表冲突，对外返回空体 500 是否为正式设计还是缺陷，修复计划是什么？
- **需提供的证据附件**：键编码规范文档（版本号 + 哈希）、多文档关系与唯一性保证书面说明（或数据库约束说明）。
- **对后续实施的影响**：决定详情 URL 定位（`OD-WPA-05`）、多文档合并/剔除规则（`OD-WPA-07`）与缓存业务键索引；未确认前无法写映射器。
- **责任方回复区**：四键关系与编码规范：________；多文档唯一性保证说明：________；跨表冲突处理结论：________；确认人/日期：________

#### EC-DSB-06：`MpnNormalizer` 正式规范与测试向量确认
- **致**：Ds Bit 负责人　**关联 CQ**：CQ-06（P0）　**优先级**：P0　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：IQ-01 要求版本化 `MpnNormalizer`（`MPN-NORM-v1` 候选名），细节未定；v4 返回 `normalizer_version`；站点 `fd25ab5` 用 `strtoupper(trim())`。
- **请书面确认的问题**：
  1. 正式 `MpnNormalizer` 版本标识字符串是什么（精确值，如 `MPN-NORM-v1`）？对应规范文档位置与版本哈希是什么？
  2. 对首尾/内部空白、大小写、连接符（半角 `-`、全角 `－`、连字符 `‐`）、斜杠 `/`、加号 `+`、点号 `.`、Unicode NFKC/全半角转换、前后缀/封装后缀保留规则、空值/非法字符的处理规则分别是什么？
  3. 请提供覆盖上述规则的**标准测试向量表**（输入原始 `mpn` → 期望 `mpn_norm` 输出 + 非法输入拒绝用例），供站点实现做 100% 向量一致性测试。
- **需提供的证据附件**：版本化 Normalizer 规范文件、测试向量表（JSON/CSV/表格均可，属非秘密测试数据）。
- **对后续实施的影响**：未确认前站点无法保证 `mpn_norm` 与上游匹配，可能造成漏搜或缓存键错配（`OD-WPA-06`）。
- **责任方回复区**：版本字符串：________；规范文档位置/哈希：________；测试向量附件：________；确认人/日期：________

#### EC-DSB-07：响应 Schema、身份/发布状态模型与可提供字段确认
- **致**：Ds Bit 负责人　**关联 CQ**：CQ-08（P0）、CQ-09（条件 P0，本评估保守按 P0 阻断）、CQ-10（P0）　**优先级**：P0　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：v4 8 字段（双 `identity_status`）；候选 `IdentityState` 单枚举、`VisibleState`/`release_state`/`gates` 三套发布命名空间不一致；`Product` 有 `technical`/`categories`/`documents`/`release`/`updated_at`/`data_version` 但无价格库存/slug；`technical` 字典依赖 PM 种子。
- **请书面确认的问题**：
  1. 对 Morrishk 最终输出的接口，身份状态采用 v4 双维度 `identity_status` 还是候选单枚举 `identity_state`？若采用单枚举，请提供与 v4 双维度及 `uid/pbk1` 置空规则的**精确无损转换表**（并说明 `PENDING_CONFLICT`/`INVALID` 何时出现）。
  2. 产品发布状态对外唯一权威字段与枚举是什么（请统一 `VisibleState`、`release_state`、`/status` 的 `gates` 三套命名）？`WITHDRAWN` 与 `REVOKED` 有何区别？
  3. 请逐项确认上游接口实际能提供 `WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` §3 中的哪些字段（`technical`、`documents`、`categories`、`updated_at`、`data_version` 等的精确 JSON 类型、可空性、示例）？是否完全确认**不提供** `price`、`stock`、`slug`、SEO `description`、`image_url`、`rohs`、`alternatives`？
  4. `technical` 参数结构是否包含单位字段与参数 `code`（还是只有 `parameter_id/name`）？`verification_status` 除 `VERIFIED/AUDITED` 外还有哪些值？
  5. 响应顶层是否有 `{code,data}` 包装还是裸 JSON（v4 为裸 JSON；候选 OpenAPI 响应包结构请确认）？接口版本兼容政策（字段新增、废弃周期、`data_version` 语义）是什么？
- **需提供的证据附件**：各端点 200 响应 JSON Schema（冻结稿或明确候选修订稿）+ 字段/枚举字典 + 脱敏合成 JSON 示例。
- **对后续实施的影响**：决定映射器与 `OD-WPA-09` 真实发布闸门；字段未确认部分站点不得填 Mock 默认值。
- **责任方回复区**：身份模型选择：________；发布状态唯一字段与枚举：________；可提供字段清单与 schema 附件：________；确认人/日期：________

#### EC-DSB-08：RS 最终状态码、防枚举规则与 `X-Request-Id` 确认
- **致**：Ds Bit 负责人　**关联 CQ**：CQ-11（P0）、CQ-16（P2 关联部分）　**优先级**：P0（主）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：v4 规定 403(b) 无 `WWW-Authenticate` 防枚举不返 404，且 401 `MISSING_CREDENTIALS` 无 `error` 参数而 `INVALID_TOKEN` 有 `error="invalid_token"`；候选却是 40401/40302/41001；代码实测存在空体 500。上游是否接收/回显 `X-Request-Id` 未确认。
- **请书面确认的问题**：
  1. 最终 RS 对“资源不存在 / 未发布 / 已撤回 / 无权限”分别返回什么 HTTP 状态码、body 与 `WWW-Authenticate` 头？是严格执行 v4 403(b) 规则，还是采用候选 404/40302/41001，或调整后的新规则？
  2. 请确认 403(a) 与 403(b) 的区分规则（特别是 403(a) `WWW-Authenticate` 含 `scope="product.read"`，403(b) 不含 `WWW-Authenticate`）在 RS 最终代码与网关层是否都会被原样保留（Nginx/网关会不会剥掉或改写 `WWW-Authenticate` 或把 4xx 改成自定义错误页）？
  3. 非契约错误页（如网关 Nginx 返回 502/504 HTML 页、网关自身 429）是否可能发生？Client 是否必须按“非 JSON body 按 status 容错处理”设计？
  4. RS 是否接受请求头 `X-Request-Id`（格式 `req_<16hex>`）并写入其日志/审计记录，还是仅生成自己的 `correlation_id`？成功 200 响应是否返回 `correlation_id`（body 或响应头）？
- **需提供的证据附件**：最终状态码/挑战头映射表确认；网关错误页行为说明；`X-Request-Id` 处理规则确认。
- **对后续实施的影响**：决定 `OD-WPA-10` 映射表、403(a)/(b) 区分代码与跨系统排障日志桥接。
- **责任方回复区**：最终状态码与防枚举确认：________；网关透传确认：________；`X-Request-Id`/`correlation_id` 规则：________；确认人/日期：________

#### EC-DSB-09：依赖故障响应格式、`Retry-After` 与限流实现现状确认
- **致**：Ds Bit 负责人　**关联 CQ**：CQ-12（P1）、CQ-14（P1 关联实现现状）　**优先级**：P1（联调 T2/T4 前必闭合）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：Q10d 明确 JWKS 故障对外形态未确认；`jwt_verifier.py` 注释冷却期“never emit a contract 401”；WP-03/04 实测 JWKS 冷却/超时、DB 失败、跨表冲突、成功审计写失败均返回 **HTTP 500 空体**。代码是否有限流中间件未确认。
- **请书面确认的问题**：
  1. Ds Bit 是否同意将 JWKS/DB/审计等**服务端依赖故障**正式定为 `503` + 结构化错误包（含 `error.code` 与 `correlation_id`）并加 `Retry-After`？若同意，预计何时实现并给出契约补充记录？若维持 `500` 空体或 `503` 空体，请明确确认最终格式。
  2. 在 JWT 签名无效与 JWKS 临时拉取失败之间，RS 是否保证绝不把依赖故障返回成 `401 INVALID_TOKEN`（避免 Client 刷 Token 风暴）？
  3. 当前 RS 代码（`96ec641` 及计划基线）是否已实现 429 限流或并发限制？若有，触发条件、`Retry-After` 单位与返回包是什么？若网关层（Nginx/云网关）有限流，返回的是 HTML 还是 JSON？
- **需提供的证据附件**：契约补充决定草案或行为确认说明；对应代码 commit 链接（后续实现后提供）。
- **对后续实施的影响**：影响 `OD-WPA-11` 重试/熔断参数与 T2 测试预期；Client 在任何格式下均保留空体/非 JSON 安全解析兜底。
- **责任方回复区**：依赖故障最终响应格式：________；不返 401 保证：________；限流实现现状说明：________；确认人/日期：________

#### EC-DSB-10：RS 最终校验 Scope 全集与端点映射确认
- **致**：Ds Bit 负责人　**关联 CQ**：CQ-18（P0）　**优先级**：P0　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：v4 仅要求 `product.read`；候选有 `product.read`、`product.publish.read`、`product.version.read`、`product.evidence.read`、`product.category.read`；本地 Realm 只有 Optional `product.read` 与 `evidence.read`（两者命名不同：`evidence.read` vs `product.evidence.read`）。
- **请书面确认的问题**：
  1. Ds Bit RS 代码/最终配置中对每个提供给 Morrishk 的端点**精确校验的 scope 字符串**是什么（逐字符大小写敏感）？`scope` claim 是否始终按空格分隔字符串解析（非数组）？
  2. 证据读取到底校验 `evidence.read` 还是 `product.evidence.read`（还是两者均可）？
  3. 若 Client Token 中只有一个 scope 或多个 scope，多个 scope 空格分隔解析是否已在 RS 实测覆盖？`aud` 是否固定为 `dsbit-business-api`？
- **需提供的证据附件**：`端点 → 精确 scope 字符串` 对照表（负责人书面确认）。
- **对后续实施的影响**：直接决定 Keycloak Client Scope 创建清单与 TokenProvider `scope` 配置值（`OD-WPA-09` 最小权限）；错配会导致 Token 端点 `invalid_scope` 或业务全量 403(a)。
- **责任方回复区**：端点-scope 对照表：________；scope claim 解析格式确认：________；确认人/日期：________

#### EC-DSB-11：Token Endpoint 直连 Keycloak OIDC 拓扑确认
- **致**：Ds Bit 负责人（配合运维/安全）　**关联 CQ**：CQ-19（P1）　**优先级**：P1（实施 TokenProvider 前必闭合）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：候选 OpenAPI 列 `POST /oauth/token`（Basic）在 API 域名体系下；Q3a 已选 Keycloak，标准 Token 端点为 `{issuer}/protocol/openid-connect/token`；本地测试 curl 用 body 传 secret 而非 Basic。
- **请书面确认的问题**：
  1. 是否确认 Morrishk 直接请求 **Keycloak 标准 OIDC Token 端点** `{issuer}/protocol/openid-connect/token`，使用 `Authorization: Basic ...`（`client_secret_basic`）+ body `grant_type=client_credentials&scope=...`，而不使用候选 `POST /api/v1/oauth/token`？（若 Ds Bit 另设了代理路径，请给出完整 URL 与它和 Keycloak 的关系。）
  2. 网络层面，Morrishk 出口访问 AS 域名（如 `auth-dsbit...` / `staging.auth-dsbit...`）与 API 域名是否都需要单独加白名单？是否有 IP 白名单要求（Morrishk 出口固定 IP 需提供什么信息给运维）？
  3. Keycloak 端是否支持通过 `.well-known/openid-configuration` 发现端点，还是建议 Client 静态配置 Token URL？（Client 侧建议静态配置并与 `issuer` 配对自检。）
- **需提供的证据附件**：书面确认邮件/文档（含 Token 端点完整 URL 与网络放通责任方）。
- **对后续实施的影响**：决定 TokenProvider 的 `token_endpoint_url` 配置与 Basic 认证实现。
- **责任方回复区**：Token 端点完整 URL / 路径确认：________；认证方式确认：________；网络放通要求：________；确认人/日期：________

#### EC-DSB-12：产品撤回事件机制、查询新鲜度与传播 SLA 确认
- **致**：Ds Bit 负责人　**关联 CQ**：CQ-15（P0）　**优先级**：P0　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：候选有 410 `41001`（`degraded_allowed=false`）概念，但撤回流端点/字段/SLA 未冻结；`/taxonomies/{id}/changes` 是 `V1_OPTIONAL` 且偏 taxonomy；DS Bit 代码无撤回机制；`fd25ab5` 缓存 60s 且 `invalidateDocument` 无生产调用。
- **请书面确认的问题**：
  1. 当产品被取消发布（`WITHDRAWN` 或 `REVOKED`）时，上游提供什么机制让 Morrishk 感知？（A. Webhook 推送——是否已有或计划开发？B. 增量撤回流/产品变更查询接口——精确 `METHOD /path`、入参游标/`updated_since`、事件字段是 `product_business_key` 还是 `document_id`？C. 均无，只能由 Morrishk 详情回源发现？）
  2. 产品撤回在上游正式生效后，`GET /products/search`（若提供）带 `release_state=RELEASED` 的查询结果**是否实时排除**该产品，还是依赖异步搜索索引刷新（若异步，索引最大延迟多少秒）？
  3. Ds Bit 能从上游侧承诺的“撤回生效到上游查询接口不再返回该产品”的最大延迟 SLA 是多少秒？（例如 ≤1s、≤10s、≤60s）
  4. 若使用 410 / `degraded_allowed=false`，什么条件下触发（是所有已发布后被撤回的产品立即返回 410，还是返回 403(b)/404）？
- **需提供的证据附件**：撤回同步机制说明（端点/字段/事件 schema）、上游查询新鲜度与 SLA 书面承诺值。
- **对后续实施的影响**：直接决定 Owner 能否在 `OD-WPA-12` 选定秒级/分钟级撤回 SLA。若上游索引延迟大且无撤回流，Owner 只能选较长窗口或本地库校验方案。
- **责任方回复区**：撤回通道能力：________；搜索查询新鲜度说明：________；上游侧可承诺 SLA：________；确认人/日期：________

#### EC-DSB-13：分类技术治理与分类接口支持范围确认
- **致**：Ds Bit 负责人　**关联 CQ**：CQ-17　**优先级**：条件P0（若 `OD-WPA-04` 保留分类筛选/首页分类维度）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：IQ-02 已定技术分类归 Ds Bit、业务导航归 Morrishk、ID 不共享；IQ-03（`category_id`/`category_code` 生成治理 `BLOCKER_PHASE1`）`OPEN`；IQ-16（`/categories/{id}/products`）`OPEN` 且候选标 `V1_OPTIONAL`；体系数量（单/多 taxonomy）未定；分类接口在代码中零实现。
- **请书面确认的问题**：
  1. IQ-03（`category_id` 与 `category_code` 的生成、唯一性、稳定性与格式）裁定结果是什么？`category_id` 与 `taxonomy_id` 的字符串格式与长度上限是什么？
  2. 对 Morrishk 是否提供分类树相关端点（`/taxonomies`、`/taxonomies/{id}`、`/taxonomies/{id}/categories`、`/categories/{id}`）？`GET /categories/{category_id}/products`（IQ-16）是否计划提供，还是确认由 `/products/search` 的 `category_id` 参数代替？
  3. 当前上游存在几套 taxonomy（单体系还是多体系）？`category_id` 是否跨 taxonomy 唯一？
  4. 技术分类停用或合并时，上游是否有变更通知（与 `EC-DSB-12` 或 taxonomy changes 关系）？`include_unreleased` 与分类可见性的关系是什么？
- **需提供的证据附件**：IQ-03 裁定记录或状态说明；分类端点支持清单与 ID schema 说明。
- **对后续实施的影响**：决定站点业务导航 `slug` ↔ 上游 `category_id` 映射表的数据源；若保留分类功能而上游分类端点不交付，分类树无法实时构建。
- **责任方回复区**：IQ-03 状态与 ID 规范：________；分类端点提供清单：________；taxonomy 数量说明：________；确认人/日期：________

#### EC-DSB-14：具名 Ds Bit 接口与联调对接人确认
- **致**：Ds Bit 负责人　**关联事项**：WO-03 D-12 / 资源 R-08-04（`NEEDS_CONFIRMATION`）　**优先级**：P1（联调前）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：现有文档仅写“Ds Bit 团队 / Ds Bit 负责人”，无具名接口开发对接人、无固定联调时间窗口。
- **请书面确认的问题**：请指定 ① 本接口契约与字段问题具名技术负责人；② 后续非生产联调期间具名值班/联调配合工程师及每周可配合时段；③ RS 侧故障/审计日志协查的联系人。
- **需提供的证据附件**：联系人名单（姓名、角色、工作联系方式/内部通讯 ID——非秘密信息，但不包含私人敏感信息之外的凭证）。
- **对后续实施的影响**：无具名对接人时，WP-E 跨系统联调与撤回/错误对账无法约定 SLA 响应。
- **责任方回复区**：接口技术负责人：________；联调对接人与时段：________；审计协查联系人：________；确认人/日期：________

---

### 3.2 运维 / 安全 / Keycloak 责任方确认函（`EC-OPS-01` ～ `EC-OPS-05`）

#### EC-OPS-01：入口反代与 Morrishk 出口网络放通确认
- **致**：运维 + 安全（配合 Ds Bit 负责人）　**关联 CQ**：CQ-03、CQ-19、CQ-20　**优先级**：P0（书面网络拓扑确认）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：G0 `dsb.0668xgwl.com` 无 `/api/v1` 且冻结不重用；AS 域名（`auth-dsbit...`）与 API 域名（`api-dsbit...`）不同；Morrishk 内部 API 也用 `/api/v1`（C-08）；G0 与 Morrishk 是否同机未证实（IQ-10 RQ 未答复）；IQ-22 建议 A（公网 HTTPS + IP 白名单 + 限流）未书面确认。
- **请书面确认的问题**：
  1. 请确认各环境外部入口域名、网关/Nginx 反代规则由哪台主机承载，Morrishk 后端服务器访问上游 API 与 Keycloak Token 端点的**网络路径（内网直连、公网 HTTPS、专线/VPN）**分别是什么？
  2. Morrishk 出口服务器访问 **AS 域名**（Token 端点）与 **API 域名**（业务端点）是否需要加入防火墙/安全组/IP 白名单？如需白名单，请提供申请流程与所需 Morrishk 出口固定 IP 信息格式（本阶段只确认流程，不配置防火墙）。
  3. 是否确认 G0 域名 `dsb.0668xgwl.com` 完全排除在新接入之外，且 Morrishk 内部 `/api/v1` 与上游外部路径不会因域名/路径复用产生混淆（C-08 闭环）？
  4. 网关层（Nginx/反向代理）对上游响应的 `WWW-Authenticate` 头、状态码 401/403/429/500 与 `Retry-After` 是否会原样透传（不改写为自定义 HTML 错误页）？如网关自身有限流/超时拦截，其返回格式是什么？
- **需提供的证据附件**：网络路径与反代透传规则书面说明（脱敏）、防火墙放通流程说明。
- **对后续实施的影响**：直接决定 Base URL 可达性、401 挑战头区分可靠性与 Q10c 生效；未确认前无法做网络配置工单。
- **责任方回复区**：网络路径与放通流程确认：________；反代透传确认：________；G0/C-08 闭环确认：________；确认人（运维/安全角色注明）/日期：________

#### EC-OPS-02：限流配额与 `Retry-After` 参数确认（IQ-12 剩余子项）
- **致**：运维 + Ds Bit 负责人　**关联 CQ**：CQ-14（P1）　**优先级**：P1（联调 T4 与上线前必闭合）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：IQ-12 仅 Q2a/Q2c 子项 `REGISTERED`，限流配额与环境区分明确 `OPEN`（“不得标 CLOSED”）；候选限流建议值均 `PROPOSED`。
- **请书面确认的问题**：
  1. Ds Bit RS 或网关对单个 OAuth Client 的限流维度是什么（按 JWT `azp`/`client_id`、按来源 IP，还是按 API Key/网关账户）？
  2. staging 与 prod 的稳态 QPS 上限、突发（burst）配额分别是多少？Token 端点（Keycloak）是否另有每 Client/IP 的 Token 获取频率限制？
  3. 超限返回的 HTTP 状态码、`Retry-After` 头单位（秒还是 HTTP-date）及错误包格式是什么？
- **需提供的证据附件**：限流配额表（区分环境）与响应头说明。
- **对后续实施的影响**：决定 Client 退避与熔断参数，以及撤回流轮询周期不能与限流配额冲突（例如配额 10 QPS 时不能设计 2 QPS 的全表轮询叠加详情流量导致常态 429）。
- **责任方回复区**：限流维度：________；staging/prod 配额：________；`Retry-After` 格式：________；确认人/日期：________

#### EC-OPS-03：非生产 RS 审计日志位置与联合排障查询流程确认
- **致**：运维 + Ds Bit 负责人　**关联 CQ**：CQ-16（P2）　**优先级**：P2（非阻断编码，建议联调前闭合）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：RS 实现 D-15 最小 JSONL 审计（`ICPDF_PRODUCT_READ_AUDIT_LOG` 配置路径，`request_parameter_names:["document_id"]`，成功先写审计后返回，写审计失败返回空体 500）；非生产审计文件存放位置、保留期与查询权限未明确。
- **请书面确认的问题**：非生产环境 `ICPDF_PRODUCT_READ_AUDIT_LOG` 实际落盘位置/日志平台、文件滚动与保留期是多少天？Morrishk 排障人员需要按 `correlation_id`（或时间窗 + Client `azp`）查询 RS 审计记录时，向谁申请、通过什么平台/流程查询、响应时限多久？审计日志磁盘写满导致 RS 持续空体 500 是否有运维告警？
- **需提供的证据附件**：日志路径/平台说明与联合排障联系流程（脱敏）。
- **对后续实施的影响**：影响 WP-E 联调故障定位效率与 D-15 审计可用性风险（审计盘满拖垮业务请求）的运维防控。
- **责任方回复区**：日志位置/平台与保留期：________；查询申请流程：________；磁盘/写入告警措施：________；确认人/日期：________

#### EC-OPS-04：Keycloak 各环境 Scope 配置计划与 Secret 轮换 Runbook 确认
- **致**：Keycloak 运维 + 安全（IQ-11 指定 Ds Bit 团队负责 Client 注册与 `client_secret` 轮换）　**关联 CQ**：CQ-18（P0）及 IQ-11/IQ-12 剩余子项　**优先级**：P0（配置方案书面确认）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：Q3a 定了三环境独立 Keycloak 实例+独立 DB、`client_secret_basic`；IQ-11=B 定了 Ds Bit 负责注册与轮换（不含签名密钥），但轮换周期/双活窗口/执行方式/审计/保管仍 `OPEN`；本地 KC-09 实测**换 Secret 后旧 Secret 立即 401 无并存窗口**；本地 Realm 开暴力破解防护；本地只有测试 Client `dsbit-local-synthetic-client`；`OD-Q3A-02` 定 JWT 签名密钥 90 天轮换（保留窗口公式 `300s + RS JWKS 缓存上限 + 建议操作余量 300s`），但签名密钥 Runbook 对 Keycloak Realm Keys 的具体操作尚未成文。
- **请书面确认的问题**：
  1. 三个环境（local/staging/prod）计划创建的正式 Client ID 是否确认为 `morrishk-local` / `morrishk-staging` / `morrishk-prod`？由谁在什么时间执行创建（属后续专项凭据授权范围）？
  2. 每个环境 Realm 计划创建哪些 Client Scopes（名称、是否 Optional、audience mapper 写法是否与本地一致写 `aud` 字符串）？分配给 `morrishk-*` 的精确 scope 清单（按 `OD-WPA-09` 最小权限 + `EC-DSB-10` RS 校验结果）是什么？Client 是否统一 `Full Scope Allowed=false`、开启 Service Accounts？
  3. `client_secret` 轮换规程：① 轮换周期多少天（是否与 JWT 密钥 90 天区分或同周期）？② 在 Keycloak 26.8.4 标准轮换旧 Secret 立即 401 的前提下，轮换操作采用什么顺序、维护窗口多长、如何避免多实例同时 `invalid_client`？③ Keycloak 是否配置了支持多 Secret/双 Secret 并存的方法（若无，明确写“无并存窗口”）？④ 轮换失败回滚步骤是什么？⑤ 凭证交付给 Morrishk 的安全渠道（非 Git/非明文聊天）与到期/撤销登记流程是什么？
  4. JWT **签名密钥**在 Keycloak Realm Keys 上的轮换操作步骤与旧公钥保留窗口（代入公式 `300s + RS JWKS 缓存上限(当前 60s) + 余量(建议 300s)` = 当前参数下约 660s，若 RS JWKS 缓存参数调整需重算）由谁在 Runbook 中确认？（注意旧公钥保留主要保障 RS 缓存内旧 `kid` 验签，而非延长已签发 JWT `exp` ≤300s。）
- **需提供的证据附件**：Client 注册配置计划表（脱敏）、`client_secret` 轮换 Runbook 草案、签名密钥轮换 Runbook 章节。
- **对后续实施的影响**：未确认最小 scope 集与轮换流程，后续 WP-B 凭证申请无法写明权限边界，生产轮换存在业务中断风险（RK-08）。
- **责任方回复区**：正式 Client ID 确认：________；Realm Client Scopes 与分配清单：________；轮换 Runbook 要点（含双活有无）与交付渠道：________；确认人（注明运维/安全角色及是否兼任）/日期：________

#### EC-OPS-05：IQ-10 与 IQ-22 完整书面确认（Q10c 生效前置）
- **致**：运维 + 安全（若 `wuxiaoxian` 兼任安全与运维两角色，须如实记录非独立双人确认事实）　**关联 CQ**：CQ-20（P0）　**优先级**：P0　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：`WO_IQ10_IQ22_RQ_STATUS_RECOMMENDATION.md` 与 `WO_IQ10_IQ22_RQ_GAPS_AND_CONFLICTS.md`（2026-12-22）显示 RQ-01～RQ-09 **9/9 未答复**，冲突 C-01～C-08 未闭合（含 C-07：Morrishk 生产 MySQL 实为 `5.7.44` 而非旧文档 `5.6.50`——本项与产品 API 无直接关系，但证明环境资料存在版本漂移，需一并确认登记）；IQ-10 状态 `RESPONSIBLE_PARTY_CONFIRMED_PARTIAL / PENDING_IQ22_AND_ENVIRONMENT_TOPOLOGY`，IQ-22 总体 `OPEN`；Q10c 域名表须 IQ-10、IQ-22 书面确认后才最终生效。
- **请书面确认的问题**：
  1. 请对 IQ-10 / IQ-22 的 **RQ-01～RQ-09 逐条给出书面答复**（环境拓扑、主机归属/是否同机、入口域名清单、反向代理路径、网络连通方向、白名单与限流策略等）并解决冲突 C-01～C-08。
  2. 运维与安全是否正式确认 Q10c 域名表（staging：`staging.auth-dsbit.0668xgwl.com` / `staging.api-dsbit.0668xgwl.com`；prod：`auth-dsbit.0668xgwl.com` / `api-dsbit.0668xgwl.com`，realm `dsbit-business-api`）**可以最终生效**？DNS 记录、TLS 证书签发与有效期、续期责任方目前状态如何（只确认非秘密状态说明，本阶段不配置）？
  3. IQ-22 建议 A（公网 HTTPS + IP 白名单 + 限流）是否被正式批准作为网络接入基线？若批准，Morrishk 出口 IP 白名单申请流程是什么？
  4. 确认人与角色说明：本次确认是否由同一人（如 `wuxiaoxian`）同时代表安全与运维角色签署？若是，请按既有兼任披露规则注明补偿控制（独立保存日志、敏感操作告警、分账审计与 Owner 抽查），以便 Reviewer 如实记录。
- **需提供的证据附件**：答复 RQ-01～09 的 IQ-10/IQ-22 书面确认文档（含确认人、角色、日期、哈希/commit）；Q10c 前置条件满足声明。
- **对后续实施的影响**：这是 Q10c 域名决策最终生效与 IQ-10/IQ-22 关闭的**必要条件**；未取得前 staging/prod 的 Issuer、Token URL、API Base URL 均不能视为已最终确认配置值。
- **责任方回复区**：RQ-01～09 答复附件位置/哈希：________；C-01～08 闭环说明：________；Q10c 最终生效确认（是/否）：________；确认人及角色（注明是否兼任及补偿控制）/日期：________

---

### 3.3 PM / 客户业务负责人确认函（`EC-PM-01` ～ `EC-PM-02`）

#### EC-PM-01：PM 分类与参数种子交付及 IQ-04 / IQ-05 业务裁定确认
- **致**：PM / 客户业务负责人（IQ-05 配合 Reviewer）　**关联 CQ**：CQ-17、CQ-02　**优先级**：条件P0（保留分类时 IQ-04/05/17 触发阻断；IQ-05 同时是 Phase 0 冻结阻断）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：IQ-02 已定分类归属与 ID 不共享，PM 核心字段候选 `Package`/`Voltage`/`Operating_Temperature`，但**正式 code、定义、单位、别名、首个真实分类种子未提交**（`DECISION_REGISTER` §2.4 B7）；IQ-04（是否允许多主分类，`BLOCKER_PHASE1`）、IQ-05（分类合并/停用保留期与 410 时机，`BLOCKER_PHASE0`）、IQ-16 均 `OPEN`。
- **请书面确认的问题**：
  1. PM 何时提交首个正式分类种子文件（含分类 code、名称、层级、与 taxonomy 关系）与参数命名/单位标准字典（`Package`/`Voltage`/`Operating_Temperature` 等的正式参数 `code`、显示名、数据类型、单位、合法枚举/范围、别名映射）？
  2. IQ-04：一个产品是否允许多个主分类（primary category）？若允许多个，站点详情主分类如何选取；若只允许一个，如何约束？
  3. IQ-05：分类合并或停用时的保留期多长？保留期内旧 `category_id` 是继续可查、重定向到新分类，还是返回 410？触发 410 的确切时间点是什么？
  4. 参数可见性：未通过验证（非 `VERIFIED`）的参数是否允许对公众展示？（与 `WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` 联动。）
- **需提供的证据附件**：PM 种子与参数字典文件（版本号/哈希）、IQ-04 与 IQ-05 裁定记录（含签署/确认信息）。
- **对后续实施的影响**：未提供种子与字典前，`params`/`package`/`category` 映射无法定稿，IQ-05 未闭合也阻断候选 Phase 0 冻结。
- **责任方回复区**：种子/字典交付物与日期：________；IQ-04 裁定：________；IQ-05 裁定与保留期：________；参数公开过滤规则：________；确认人/日期：________

#### EC-PM-02：IQ-20 MPN 模糊查找业务裁定确认
- **致**：客户业务负责人（Owner 确认）　**关联 CQ**：CQ-13（P0）　**优先级**：P0（决定搜索范围与前端交互）　**状态**：`PREPARED_NOT_SENT`
- **当前已有资料与缺口**：IQ-20（是否开放 MPN 模糊查找，`BLOCKER_PHASE1`）在 `IQ 台账` v1.4 中仍为 `OPEN`；站点当前支持 `q` 对 MPN 做 exact/prefix/loose；候选只有 `mpn` + `mpn_match`（`exact`/`loose`）且 `loose` 定义未定。
- **请书面确认的问题**：
  1. 客户业务方是否批准对公众开放 MPN **模糊/子串查找**（IQ-20 裁定：开放 / 仅前缀 / 仅精确）？若允许模糊查找，最小输入字符数（防止单字符全表扫）建议设为多少？
  2. 若上游只支持 exact 而业务允许模糊，业务方是否接受“通过本地搜索索引/本地库提供模糊查找”或“本阶段仅提供 exact/前缀搜索”的替代方案？
- **需提供的证据附件**：IQ-20 书面裁定记录（客户业务负责人 + Owner 确认）。
- **对后续实施的影响**：直接决定 `OD-WPA-04` 的 `q` 映射与搜索页交互提示文案。
- **责任方回复区**：IQ-20 裁定结果：________；最小字符数/范围限制：________；替代方案意见（如需）：________；确认人/日期：________

---

## 4. 脚本复核后的精确统计与一致性声明

> 下表数字由本地 Python 脚本直接解析本文件 §2“确认事项总索引表”（21 行）与“状态”列实算生成/核对，不手工估算：

<!--EC_STATS_START-->
按 §2 明细行实算：总数 **21**；状态 `PREPARED_NOT_SENT` **21** 项；主级别分布为 `P0` **13** 项、`条件P0` **3** 项、`P1` **4** 项、`P2` **1** 项（13+3+4+1=21）；§2 索引表状态列与 §3 各确认函详情中的 `状态` 字段一致性检查：**21/21 一致**；外部回复归档证据文件数：**0**。
<!--EC_STATS_END-->

### 关闭外部确认项的证据验收规则（防“口头回复当作已确认”）

1. **证据载体可追溯**：回复须来自可识别的责任方账号/签署文件，记录日期；如回复在即时通讯中给出，需将关键原文与发送人/时间脱敏归档为审核资料文件并计算 SHA-256，写入后续 WP-A 补充提交（本工单不虚构此类归档文件）。
2. **附件哈希核对**：凡确认涉及契约 Schema、Normalizer 测试向量、URL 映射表、Scope 表、限流配额表的，必须归档非秘密附件并记录文件 SHA-256；仅写“同意”但无具体值的回复**不算满足关闭标准**。
3. **与 Owner 决策一致性检查**：外部确认不能与已签署 Owner 决策冲突（例如外部若声称 Token TTL 为 900s opaque Token，与 Q4/Q2a 冲突，则不能简单照收，必须提交 Owner 裁定冲突）。发现外部回复与既有签署决策冲突时，按 WO-04 §7 停止条件记录并上报 Owner，不自行选边。
