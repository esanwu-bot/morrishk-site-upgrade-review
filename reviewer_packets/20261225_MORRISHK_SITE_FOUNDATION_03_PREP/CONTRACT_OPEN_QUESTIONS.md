# WP-03 接口契约待确认问题清单（CONTRACT_OPEN_QUESTIONS）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-03`（Owner 本人 2026-12-25 批准，方案 A，仅本地准备，暂不 push） |
| 固定站点基线 | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（`OWNER_ACCEPTED` / `PASS_WITH_DISCLOSURE`） |
| 用途 | 集中登记阻碍真实 Ds Bit Provider 接入设计与实施的契约、架构、认证交叉问题；每项注明证据出处、待回答方、所需书面结论与关闭标准 |
| 编制纪律 | **不自行裁定、不代 Owner 或 Ds Bit 作答、不把 `CANDIDATE_NOT_FROZEN` 内容当成既定事实、不引用过时 IQ 状态充当最新状态** |
| 当前状态口径 | 下列所有问题当前均为 **`OPEN`**（其中部分问题已有局部子项 Owner 决定，已在条目中明确区分“已定子项”与“未决部分”） |

---

## 1. 问题优先级与责任方说明

- **P0（阻断“进入真实接入实施审批”）**：不回答就无法确定要写哪种客户端、调哪个接口、按什么契约解析数据或保证安全；必须在提交真实实施工单前取得书面结论。
- **P1（阻断对应联调/验收阶段 T3～T6）**：可在实施准备设计时预留接口，但必须在真实联调或预发测试前闭合。
- **P2（非阻断优化/后续运营细化）**：不阻塞首版技术方案冻结，但需明确责任人与计划。

优先级标识与主标签：`[P0]` 等表示阻断级别；`CONTRACT_CONFIRMATION_REQUIRED`（需 Ds Bit/外部责任方书面确认）与 `OWNER_DECISION_REQUIRED`（需 Owner 决策）标注在每条上。

引用文件简称（详细路径与哈希见 `DSBIT_INTERFACE_CONTRACT_MATRIX.md` §0）：
- `v4 契约`：`PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md`（v4-r4，`CONTRACT_FROZEN`，SHA-256 `ac075060…`）及同包 `OWNER_DECISION_PRODUCT_READ_CONTRACT_v4_FREEZE_20261212.md`（分支 `review/20261212-p1-2-auth-contract-v4`）。
- `候选 v1`：`origin/main`（`ACAB` = `acab0473d64dd5a4e9eac621625e04de16924584`）`12_dsbit_business_api_integration_design/` 下 `API_CONTRACT_CANDIDATE_v1.md` 与 `contract/openapi.candidate.v1.json`（v1.5，2026-12-22）。
- `IQ 台账`：`ACAB` `INTEGRATION_OPEN_QUESTIONS.md` v1.4（2026-12-22）与 `14_phase0_authority_adjudication/DECISION_REGISTER.md` v1.3（2026-12-22）。注意：`origin/main` 版本与审核主检出 `c3b6935e9cdc6008326e132580a7df536711217d` 上的同名文件内容不同（blob `6df7064…` vs `e633f2c…`），本清单统一以 `ACAB` v1.4 为 IQ 登记来源，并以 2026-12-24 最新 Owner 决策覆盖旧状态。
- `20261224 决策`：`OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md` 与同包 `IQ_DEPENDENCY_EVIDENCE_AND_RESPONSIBILITY_REVIEW_20261224.md`（Owner `wuxiaoxian` 2026-12-24 签署，依据 R2 提案提交 `8918984`，Reviewer `PASS_WITH_DISCLOSURE`）。
- `Ds Bit 代码`：`icpdf-extractor` 本地分支 `feat/product-read-wp04-functional-integration-20261224` @ `96ec641547880910ec3989c3f797d666291e0067` 及 `origin/feat/product-read-wp02-20261224` @ `27e7227` 的只读代码与文档（`docs/WP03_PRODUCT_READ_LOCAL_E2E.md`、`docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md`、`src/icpdf/api/config.py`、`jwt_verifier.py`）。

---

## 2. A 组：契约体系选型、接口范围与版本基线

### CQ-01：真实接入最终采用哪套上游接口契约——`product.read` v4 单文档契约，还是 Business API 候选 v1，或二者的组合？
- **类型 / 优先级**：`OWNER_DECISION_REQUIRED` + `CONTRACT_CONFIRMATION_REQUIRED` / **`P0`**
- **证据与冲突**：
  - `fd25ab5` 的 `DsBitProductProvider` 只有 `readByDocumentId(string $documentId): array`，对应 `v4 契约`（`CONTRACT_FROZEN`，返回 8 个身份/文档元数据字段，无搜索、无展示字段、无分页）。
  - 站点实际需要 `findPublicByMpn` 与 `searchPublic`（搜索、过滤、排序、分页、facets）以及详情展示字段。
  - `候选 v1` 提供 `/products/search`、`/products/{product_business_key}` 等，但为 `CANDIDATE_NOT_FROZEN`，且列表项 `ProductRef` 只有 `product_business_key`（及可选 `mpn_norm`/`brand_norm`），也不含价格/库存/slug 等展示字段。
  - Ds Bit 当前代码只实现了 `GET /product/read/{document_id}`，**未实现候选 v1 的任何 `/products*` 或 `/taxonomies*` 端点**（只读检索 `src/` 无匹配）。
- **需要回答的具体问题**：
  1. 下一阶段 Morrishk 网站真实产品数据的上游权威接口到底是哪个？
  2. 如果上游短期只有 `product.read` v4 可用，站点的搜索、目录列表、首页推荐与商品详情展示数据由谁提供（是否必须先建设本地同步库/Morrishk 自有商品库）？
  3. 是否要求 Ds Bit 将 Business API 候选 v1 中的部分端点推进到契约冻结与实现？若是，范围是哪些 operationId？
- **需回答方**：Owner（业务与架构方向）+ Ds Bit 负责人（可实现性与交付计划）。
- **关闭标准**：Owner 书面决策记录明确上游接口范围与目标契约版本；若选候选 v1 端点，Ds Bit 同步给出确认或修订后的契约基线与计划。

### CQ-02：候选 v1 的 Phase 0 未决阻断项与错误包（IQ-09 / IQ-05 / IQ-15）何时闭合，冻结前能否作为实施依据？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` + `OWNER_DECISION_REQUIRED` / **`P0`（若候选 v1 被选用）**
- **证据与冲突**：
  - `IQ 台账` v1.4 总览与 `DECISION_REGISTER.md` v1.3 §2、§2.5 显示：**IQ-05**（分类合并/停用保留期与 410 时机，`BLOCKER_PHASE0`）、**IQ-09**（错误响应包最终形状，`BLOCKER_PHASE0`）、**IQ-15**（新表引擎与字符集，`BLOCKER_PHASE0`）的裁定栏仍为空、状态 `OPEN`。
  - `DECISION_REGISTER.md` 明确规定：“在全部 7 行填写并签署前，Phase 0 未完成，契约不得冻结。”（§2 亦注明 IQ-01/02/13/21 的“签署”列为“待签署”、独立 Reviewer 验收 `PENDING`；而 `IQ 台账` v1.4 概览则写 IQ-01/02/13/11/21 已 `REGISTERED`——两份文件的“登记/签署/验收”表述口径存在差异，需授权维护人统一说明，本清单不改写任何一方状态。）
  - 若 IQ-09 未定，候选整型错误包（`code/message/meta.error_key/retryable/degraded_allowed`）就还不是最终错误契约。
- **需回答方**：Reviewer + Ds Bit 负责人（IQ-09）、客户业务负责人 + Reviewer（IQ-05）、运维 + Morrishk 技术负责人（IQ-15）、授权文档维护人（统一登记/签署状态表述）。
- **关闭标准**：`DECISION_REGISTER.md` 相应行有符合规则的书面裁定与签署状态记录；`API_CONTRACT` 对应版本标记为 `FROZEN` 并给出冻结哈希；或由 Owner 书面明确本次接入只使用另一份已冻结契约而不依赖候选 v1。

### CQ-03：上游对外完整 Base URL、路由前缀与入口命名是什么？`/product/read/{document_id}` 与 `/api/v1` 的关系如何？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` / **`P0`（联调前必须确认）**
- **证据与冲突**：
  - Ds Bit 代码 `handlers.py` 路由为 `@router.get("/product/read/{document_id}")`，`app.py` `include_router(router)` 无 `prefix`，即应用内路径是 `/product/read/{document_id}`，**不含 `/api/v1`**。
  - `候选 v1` 路径相对 `/api/v1`（如 `/api/v1/products/search`）。
  - IQ-10 RQ-09 / 冲突登记 `C-01`、`C-06`、`C-08`：存在 `dsb.<domain>/api/v1`（IQ-10 B 方案）与 `dev-dsbit.<domain>` / `staging-dsbit.<domain>` / `dsbit.<domain>`（主设计 §5.1）两套命名冲突；G0 `dsb.0668xgwl.com` 当前 vhost 仅有 `/`、`/api/health`、`/api/parse`、`/api/process`，**没有 `/api/v1`**；若复用 G0 域名需新增路由且改变 G0 冻结边界；Morrishk 内部 API 也用 `/api/v1`，易混淆。
  - 20261224 `Q10c` 决策表给出 prod API `https://api-dsbit.0668xgwl.com`、staging API `https://staging.api-dsbit.0668xgwl.com`（附前置条件，见 CQ-20），但未逐一列出各端点完整 URL path。
- **需要回答的具体问题**：每个目标环境下调用的完整 URL（scheme + host + port + 完整 path 前缀）是什么？是否通过 Nginx/网关把 `/api/v1/...` 映射到 RS 内部路由（如 `/product/read/...`）？G0 域名是否绝对排除在新接入之外？
- **需回答方**：Ds Bit 负责人 + 运维（配合 IQ-10/IQ-22 书面确认）。
- **关闭标准**：书面环境拓扑/入口矩阵给出三环境精确 URL 与反向代理映射表，且无 G0 冻结边界冲突。

### CQ-04：Ds Bit `product.read` 服务端代码的权威分支、合并与部署基线是什么？何时有可对接的非生产运行实例？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` / **`P0`**
- **证据与冲突**：
  - 本地仓库 `icpdf-extractor` 中 `origin/main` = `853a80d`（初始提交），**不包含** `src/icpdf/api/` 的 product.read HTTP 服务代码。
  - WP-02/WP-03 代码与本地 E2E 在远端分支 `origin/feat/product-read-wp02-20261224`（HEAD `27e7227`）；WP-04（业务映射、多记录歧义 `ProductReadAmbiguityError`、客户端工具）本地提交为 `96ec641`，**未推送到任何 `origin/*` 远端分支**，也未合并 main（本地工作树还有 1 个已修改测试文件和未跟踪评审产物）。
  - 现有 WP-03/WP-04 验证均为“本机 loopback + 临时合成 RSA/JWKS server + 本地合成 PG 测试库 `icpdf_wp02_test`”验证，**没有部署到共享测试/预发环境，也没有与本地或远端 Keycloak 联验**。
  - RS 本地入口 `config.py` 将 `ICPDF_PRODUCT_READ_HOST` 硬编码校验为必须等于 `127.0.0.1`（否则抛 `ServerConfigError`），即现有 server 入口不支持非回环监听。
- **需要回答的具体问题**：
  1. Ds Bit RS 计划以哪个 commit 作为联调基线？WP-04 及后续改动何时推送并经过 Reviewer 复核？
  2. 非生产联调实例部署在哪里（`localhost` 本机各自跑，还是共享 staging）？监听地址与反向代理由谁配置（因为代码自身限制 `127.0.0.1`）？
- **需回答方**：Ds Bit 负责人 + 运维。
- **关闭标准**：给出固定 commit、远端分支/合并状态说明与目标环境部署方案（含监听与反代架构）。

---

## 3. B 组：产品身份、多文档规则与字段映射

### CQ-05：`document_id`、`uid`、`pbk1`、`product_business_key` 四者的权威关系是什么？详情定位键如何用？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` + `OWNER_DECISION_REQUIRED` / **`P0`**
- **证据与冲突**：
  - v4 以 `document_id` 为读取入参，返回 `uid`/`pbk1`（双确认时非空）；IQ-01 裁定“废弃 `doc-id` 作为跨系统主键，采用 `MPN + Brand`”，候选 v1 明确 `document_id` **不得**出现在产品路由，产品键为 `product_business_key`。
  - `候选 v1` 的 `ProductBusinessKey` 编码（如 `pbk1_<sha256>`）与 `MpnNormalizer`（`MPN-NORM-v1`）在 `DECISION_REGISTER.md` §2.1“不在裁定内”中被明确列为**设计待定项**。
  - 站点详情 URL 是 `/api/v1/models/{mpn}`，用户和搜索引擎只掌握 MPN（可能同 MPN 对应多 Brand——IQ-01 规定“同一 `mpn_norm` 对应多个 `brand_norm` → 多个独立产品业务身份”！）。若两个不同 Brand 有相同 MPN，站点按 `mpn` 单参数定位详情在原理上就有歧义。
- **需要回答的具体问题**：
  1. `pbk1` 是否等于 `product_business_key`？`uid` 与 `product_business_key` 分别是什么生命周期和用途？
  2. 当同一 `mpn_norm` 对应多个 Brand（`brand_norm` 不同）时，Morrishk 详情 URL `/models/{mpn}` 如何避免歧义（URL 是否需加入品牌/业务键参数，或按品牌消歧规则）？——当前 `ProductLocator` 只按 MPN 匹配而不看 Brand！
- **需回答方**：Owner（URL 与产品身份业务规则）+ Ds Bit 负责人（键编码与解析规则）。
- **关闭标准**：书面固定 `product_business_key`/`pbk1`/`uid` 编码与等价关系说明；明确同 MPN 多 Brand 及 MPN→上游键的解析方式与 URL 方案。

### CQ-06：`MpnNormalizer` 正式规则（`MPN-NORM-v1` 或后续版本）何时固定？与 `strtoupper(trim())` 的差异如何处理？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED`（规则由 Ds Bit 固定）+ `OWNER_DECISION_REQUIRED`（站点侧采用）/ **`P0`**
- **证据与冲突**：IQ-01 要求版本化 `MpnNormalizer` 定义首尾与内部空白、大小写、连接符、Unicode 归一、空值/非法值/冲突、原始 MPN 保留，禁止各模块各自实现 MPN 清洗；`fd25ab5` `ProductLocator::normalizeMpn` 是简单的 `strtoupper(trim($mpn))`（不去内部空格、不处理连接符全半角、不做 Unicode NFKC）。若上游用规范化 `mpn_norm` 检索而站点按简单大写匹配，会导致匹配遗漏或误判。
- **需回答方**：Ds Bit 负责人（Normalizer 规范）+ Owner（站点采用裁定）。
- **关闭标准**：发布版本化的 `MpnNormalizer` 规范文档与测试向量（含典型半导体 MPN 含 `-`/`/`/`+`/空格/后缀案例），站点映射与定位统一复用。

### CQ-07：同一产品对应多个来源文档时，消歧与详情选取规则是什么（解决 `ProductLocator` 与 IQ-01 的直接冲突）？
- **类型 / 优先级**：`OWNER_DECISION_REQUIRED` + `CONTRACT_CONFIRMATION_REQUIRED` / **`P0`**
- **证据与冲突**：
  - IQ-01 §2.1：“同一 `(mpn_norm, brand_norm)` 对应多个来源文档 → 文档可关联同一产品业务身份，但不得因此生成多个产品身份。”
  - `fd25ab5` `ProductLocator` 与 `ProjectionBackedProductRepository`：同一规范化 MPN 对应不同 `document_id` 数量 >1 时，**整组从所有公开出口剔除**（SYN-012 测试即断言两个不同 `document_id` 都不可见、详情 404）。Mock 的 SYN-012-A/B 还把 `uid`/`pbk1` 也设成了不同值，未测试“同 `uid/pbk1`、不同 `document_id`”这一更贴近真实的情形。
  - 另外 Ds Bit WP-04 文档披露：同一 `document_id` 同时存在于 `product_documents` 与 `pending_product_records` 表时，RS 返回**空体 500**（`ProductReadAmbiguityError`），该歧义形态未在冻结契约中定义。
- **需要回答的具体问题**：
  1. 上游保证同一产品共享 `uid/pbk1`（或 `product_business_key`）吗？若两个 `document_id` 具有相同 `uid/pbk1`，站点详情应合并、按 `document_version`/`updated_at` 选最新，还是仍视为异常不公开？
  2. 什么情形才构成真正必须 fail-closed 的“歧义”（例如同 `(mpn_norm, brand_norm)` 对应不同 `uid`？）？
- **需回答方**：Owner（公开与消歧业务规则）+ Ds Bit 负责人（上游唯一性保证 D-21 与多文档关联事实）。
- **关闭标准**：Owner 书面裁定多文档消歧规则，Ds Bit 确认上游唯一性保证与跨表冲突概率/返回码；同步更新验收用例预期。

### CQ-08：站点展示与商业字段（价格、库存、slug、描述、品牌展示信息、图片、参数、文档、替代品）的权威来源分别是什么？
- **类型 / 优先级**：`OWNER_DECISION_REQUIRED` + `CONTRACT_CONFIRMATION_REQUIRED` / **`P0`**
- **证据与冲突**：
  - v4 只返回 8 个身份字段，不含任何展示/商业字段；`MorrishkDisplayData` 的所有字段目前均来自 `MockFixtures`。
  - 候选 v1 `Product` 模型有 `identity`、`technical`（`TechnicalParameter` 含 `parameter_id, name, category`、`verification_status ∈ {VERIFIED, AUDITED}`）、`categories`、`documents`、`release`、`updated_at`、`data_version`，但**没有** `price`、`stock` 数量与状态、`slug`、品牌 `slug/id`、SEO `description`、`inquiry_only` 商业状态、`alternatives`。
  - 候选设计 README §3.5 / IQ-13 指向数据落在 Morrishk 新平台本地业务库 `pd_*`，但当前 `fd25ab5` `/api/v1` 是无 DB 的实时读取应用（`config/api.php` 不注册 `db`）。
  - 参数名称/单位依赖 PM 种子与命名标准（IQ-02：候选核心字段 `Package`/`Voltage`/`Operating_Temperature`，正式 `code`、定义、单位、别名以 PM 确认为准，未提交）。
- **需要回答的具体问题**：逐项指定上述每个展示字段的来源（Ds Bit `Product` 的哪个子字段 / Morrishk 哪个本地存储 / 外部 ERP 或人工维护）与同步方式；若上游不提供价格和库存，站点是否转为“询价制（`inquiry_only`）”展示，还是接入其他数据源？
- **需回答方**：Owner（业务数据真源与商业模式）+ Ds Bit 负责人（可提供字段范围）+ PM（参数命名/单位种子）。
- **关闭标准**：形成逐字段映射表（源系统、源字段、类型、单位、空值默认值、刷新频率），并由 Owner 书面确认；明确 `data_source`（`mock`/`dsbit_product_read`）与 `synthetic=false` 标识的真实语义。

### CQ-09：身份状态枚举体系如何对齐（v4 双维度 `identity_status` vs 候选单枚举 `IdentityState`）？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` / **`P0`（若混用两套数据）**
- **证据与冲突**：v4 `identity_status` 含 `brand_status`（`CONFIRMED/PENDING_BRAND`）和 `mpn_status`（`CONFIRMED/PENDING`）两个独立维度；候选 `IdentityState` 为单一枚举 `CONFIRMED / PENDING_BRAND / PENDING_CONFLICT / INVALID`（无 `PENDING` MPN 值，多出 `PENDING_CONFLICT`/`INVALID`）。`DsBitIdentitySnapshot` 明确不合并两维度，只接受 v4 枚举。
- **需回答方**：Ds Bit 负责人（确认最终对 Morrishk 输出的身份状态模型）。
- **关闭标准**：选定唯一模型并给出枚举映射/转换规范；若最终是候选单枚举，需 Owner 确认站点公开准入规则如何改写（哪些枚举允许公开）。

### CQ-10：真实发布公开策略是什么（替代 `SyntheticPublicationPolicy`）？候选三套发布状态枚举如何收敛？
- **类型 / 优先级**：`OWNER_DECISION_REQUIRED`（公开规则）+ `CONTRACT_CONFIRMATION_REQUIRED`（上游字段/枚举）/ **`P0`**
- **证据与冲突**：
  - `SyntheticPublicationPolicy` 只放行 `synthetic=true` 且 `display.status ∈ {active, inquiry_only}`，明确声明“不实现真实产品发布策略、生命周期映射或真实产品公开权限”。
  - v4 不含 `lifecycle_status`（`DsBitIdentitySnapshot` 显式拒绝该字段）；候选 `VisibleState` 枚举 `DRAFT/IN_REVIEW/RELEASED/WITHDRAWN`，查询参数 `release_state` 枚举 `RELEASED/REVOKED/PENDING`，`/status` 又返回 `gates` 与 `visible_state`（B6 三命名空间不一致）。
  - 候选 40302 `PRODUCT_NOT_RELEASED` 与 40301 `INSUFFICIENT_SCOPE`、`include_unreleased` 参数、`/status` 所需 `product.publish.read` scope 之间存在权限矩阵（只有拥有 `product.publish.read` 的 Client 才能读未发布状态，而 Morrishk 前台面向公众不应持有查看内部未发布详情的权限，或持有后必须自行过滤）。
- **需要回答的具体问题**：
  1. Morrishk Client 的 `client_credentials` 应被授予哪些最小 scope（是否只授 `product.read`，不授 `product.publish.read` 等管理性读取 scope）？
  2. 公众可见的唯一判定条件是什么（例如上游只返回 `release_state=RELEASED` 的数据，或 Morrishk 本地发布审核通过后公开）？
- **需回答方**：Owner（发布安全边界）+ Ds Bit 负责人（状态机与最小 scope 推荐）。
- **关闭标准**：冻结真实发布策略文档（替代 `SyntheticPublicationPolicy`），明确上游返回未发布数据时的二次过滤原则（纵深防御：即使上游误返非 RELEASED，Morrishk 公开出口仍不得展示）。

---

## 4. C 组：错误码、防枚举、分页、限流、撤回与关联排障

### CQ-11：资源“不存在 / 未发布 / 已撤回 / 无权限”的最终上游状态码与 Morrishk 对外映射规则是什么？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED`（上游行为）+ `OWNER_DECISION_REQUIRED`（对外映射）/ **`P0`**
- **证据与冲突**：
  - v4：资源不存在与资源层拒绝统一 **403(b) `FORBIDDEN`**、无 `WWW-Authenticate`，与 403(a) body 相同，**防枚举不返回 404**。
  - 候选 v1：不存在 **404 `40401`**，未发布 **403 `40302`**（可能泄露存在性），撤回 **410 `41001`**。
  - Morrishk 当前对外：详情找不到统一 **404 `40401`**，上游任何 `ProviderException` 统一 **503 `50301`**。
  - 若 v4 上游不存在返回 403(b) 而 Morrishk 将其映射为 503，用户搜一个不存在的型号会看到“服务暂不可用”；若映射为 404，是否符合 Owner 对防枚举与 SEO/用户体验的预期？403(a)（Client 自身 scope 配错）必须告警并返回 503，绝不能映射为 404 掩盖配置事故——因此 Client 必须精确区分 403(a) 与 403(b)。
- **需回答方**：Ds Bit 负责人（确认 RS 最终防枚举行为，含 v4 与候选如何二选一或演进）+ Owner（Morrishk 前端对外语义）+ Reviewer（安全复核）。
- **关闭标准**：书面的“上游状态码/`WWW-Authenticate`/错误码 → Morrishk `ProviderException` 类别 → 对外 HTTP/code”完整映射表（至少覆盖 200/400/401/403a/403b/404/410/429/5xx/空体响应/超时），经 Reviewer 复核。

### CQ-12：Ds Bit RS 在 JWKS 不可用、缓存冷却期或签名依赖故障时的对外响应到底是什么（状态码、body、`correlation_id`）？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` + `OWNER_DECISION_REQUIRED` / **`P1`（影响错误处理与重试设计，联调 T2/T4 前必闭合）**
- **证据与冲突**：
  - `v4 契约`：不含 500 空体；401 `INVALID_TOKEN` 涵盖“签名或校验失败”（但依赖故障不是客户端 Token 无效，不应让客户端背锅重刷 Token）。
  - `20261224 决策`（Q10d）：JWKS/验签依赖故障对外 HTTP 状态/响应体**未确认**，且不能断言为 500 空体。
  - Ds Bit 代码 `jwt_verifier.py` 注释：“never emit a contract 401”（JWKS 缓存不可用/冷却期），走内部错误路径；WP-03/WP-04 文档记录实测为 **HTTP 500 空响应体**（含 JWKS 503、JWKS 慢响应触发 3s 超时后空体 500），并披露“JWKS 不可用的 HTTP 500 空响应外部形态仍属 Owner 未决项”。
  - 其他空体 500 来源：DB 连接失败、同一 `document_id` 跨表冲突、成功路径审计写入失败。
- **需要回答的具体问题**：依赖故障（JWKS/DB/审计）对外是否正式定为 503 + 错误包，还是维持空体 500，或返回 503 无 body？是否会加 `Retry-After`？Client 对空体 500 是否重试（与 CQ-13 重试策略联动）？
- **需回答方**：Owner（契约裁定）+ Ds Bit 负责人（实现与影响评估）。
- **关闭标准**：Owner 书面裁定（必要时以契约变更或补充决定记录），Ds Bit 代码行为与之对齐；Client 解析器在任何情况下均能安全处理空体与非契约状态码而不崩溃。

### CQ-13：搜索、过滤、排序、分面（facets）、游标与分页上限的最终支持矩阵是什么？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` + `OWNER_DECISION_REQUIRED` / **`P0`（决定搜索页实现方式）**
- **证据与冲突**：
  - 站点 `search` 支持 `q`（本地对 MPN 做 exact/prefix/loose 子串匹配）、`brand`（slug 数组）、`category`（slug 数组）、`package`、`stock`（4 枚举）、`price_min/max`、`sort`（`relevance/price_asc/price_desc/stock_desc/newest`，且 Mock 中 `newest` 实际落回 MPN 字典序）、`limit`（1–50 默认 20）、`cursor`（强制 `/^synth:\d+$/`）。
  - 候选 `/products/search` 只有 `mpn` + `mpn_match`（`exact` 默认 / `loose`）、`brand`（单字符串）、`identity_state`、`updated_since`、`release_state`、`taxonomy_id`、`category_id`、`include_unreleased`、`limit`（默认 50 最大 200）、`cursor`、`If-None-Match`。无 `q`、无 package/stock/price/sort；`loose` 的精确定义（子串？前缀？分词？）未明确，且 **IQ-20（是否开放 MPN 模糊查找）在 `IQ 台账` 中仍为 `OPEN`（`BLOCKER_PHASE1`）**。
  - 候选游标格式、有效期、跨页稳定性、是否每页返回 `total` 与 `facets` 未在已确认契约中固定；`ProductRef` 列表项缺少卡片展示字段（见 WP-03 §3.2）。
- **需要回答的具体问题**：
  1. 若采用实时上游搜索：MPN 前缀/子串搜索是否支持（IQ-20 结论）？不支持的过滤/排序（package/stock/price/sort/facets）是砍功能、前端隐藏还是由 Morrishk 本地库承担？
  2. 游标的具体编码、长度上限、过期时间、排序稳定性；`limit` 上限统一为多少？
  3. 列表返回的 `data.items` 元素到底包含哪些字段（是否扩展 `ProductRef` 使其能直接渲染卡片，避免 N+1）？
- **需回答方**：Ds Bit 负责人（接口能力）+ Owner（前端功能取舍）+ 客户业务负责人（IQ-20 模糊查找决策人）。
- **关闭标准**：冻结搜索接口参数/响应 schema（含 items 字段清单、facets、游标约束），IQ-20 状态更新为书面裁定，前端契约同步确认。

### CQ-14：限流（429）配额、`Retry-After` 语义与客户端重试边界是什么？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` / **`P1`**
- **证据与冲突**：IQ-12 仅 Q2a（TTL=300s）、Q2c（失效时限 ≤300s）子项 `REGISTERED`，**限流配额与是否按环境区分仍 `OPEN`**（`IQ 台账` v1.4 明确“不得标 CLOSED”）。候选 `42901 RATE_LIMITED` + `Retry-After` 与各限流建议值均标 `PROPOSED`；v4 完全未定义 429。Ds Bit RS 代码目前未见限流中间件（本地实现聚焦 JWT/JWKS/DB/审计，是否有限流未确认）。
- **需要回答的具体问题**：Morrishk 单 Client（`azp` 维度还是 IP 维度限流？）的 QPS/突发配额是多少；预发与生产配额是否不同；超限返回的状态码、错误包、`Retry-After` 单位；超限与上游故障时客户端允许多少次重试（与 `ProviderCallBudget` 5000ms 的协调）。
- **需回答方**：Ds Bit 负责人 + 运维（IQ-12 剩余子项）。
- **关闭标准**：限流配额与响应格式书面确认，写入正式配置与 Client 退避参数。

### CQ-15：产品“撤回/下架”传播机制与缓存即时失效契约是什么？（注意：不要与 OAuth Token 撤销混淆）
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` + `OWNER_DECISION_REQUIRED` / **`P0`（涉及已撤回产品继续公开展示的合规风险）**
- **证据与冲突**：
  - OAuth Token 撤销已由 K1 Option A / Q2c 决定：无撤销名单（无 S4），靠 JWT `exp` 自然过期（≤300s）——**这是 Token 生命周期，不是产品发布撤回机制**。
  - 产品发布撤回在候选 v1 中体现为：详情返回 `41001 PRODUCT_RELEASE_REVOKED`（`meta.degraded_allowed=false`：立即停止展示且不得读缓存），以及 `/taxonomies/{id}/changes`（`V1_OPTIONAL`）等增量接口；候选 README §3.5 提到“轮询撤回流”。但撤回流的具体端点、推送/轮询方式、事件字段（键是 `product_business_key` 还是 `document_id`）、最大延迟 SLA 均未冻结。
  - `fd25ab5` `ProductViewService` 使用 60s 文件缓存，无主动失效调用（`invalidateDocument` 生产 0 调用），`null` 详情不缓存但已缓存的正常详情在 60s 内会继续对外返回 200！
- **需要回答的具体问题**：
  1. 产品撤回的最大允许传播时间是多少（秒级实时推送？还是分钟级轮询）？通过什么通道（webhook、轮询接口、短 TTL + 实时状态校验）？
  2. 撤回发生时，Morrishk 详情/搜索/首页/缓存/sitemap 如何同步下线？如果暂时做不到“立即停止展示”，Owner 是否接受最大 X 秒窗口，还是要求每次详情请求都实时向上游校验（放弃缓存）？
- **需回答方**：Owner（业务/合规容忍窗口）+ Ds Bit 负责人（撤回事件机制与 SLA）。
- **关闭标准**：Owner 书面确定撤回时效 SLA 与技术机制；形成对应的缓存失效与接口契约设计，纳入后续实施验收 AC。

### CQ-16：`X-Request-Id` 与 `correlation_id` 的生成、传递与跨系统排障规则是什么？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` / **`P2`（非阻断首版编码，但强烈建议联调前确认）**
- **证据与冲突**：
  - v4 规定 `error.correlation_id` 每请求生成一个，未规定是否接受调用方传入的 `X-Request-Id` 或自定义头。
  - 候选 v1 定义 `X-Request-Id`（8–64 字符 `A-Za-z0-9_-`）并在响应包中有 `request_id`；Morrishk 内部生成 `req_<16hex>`（长度 20、字符集符合 `A-Za-z0-9_-`）。
  - Ds Bit 本地 WP-03/WP-04 实现了 D-15 最小 JSONL 审计（字段含 `correlation_id` 等白名单字段，`request_parameter_names: ["document_id"]`，不记参数值/Token/文档 ID），且成功路径审计写失败会返回空体 500；非生产环境的审计日志保存在哪里、Morrishk 排障人员能否按 `correlation_id` 查询未明确。
- **需回答方**：Ds Bit 负责人 + 运维（日志/审计系统归属与查询权限）。
- **关闭标准**：确认上游是否接受/回显 `X-Request-Id`（若不接受，Morrishk 日志同时记录本地 `request_id` 与上游返回的 `correlation_id` 即可桥接）；明确非生产联调期双方按 `correlation_id` 联合查日志的联系人与方式。

### CQ-17：分类接口与分类治理的 OPEN 项（IQ-03 / IQ-04 / IQ-05 / IQ-16 与 PM 种子）对站点分类展示与筛选的影响如何收敛？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` + `OWNER_DECISION_REQUIRED` / **`P1`（若首页/搜索保留分类维度则升为 P0）**
- **证据与冲突**：
  - IQ-02 已定技术分类归 Ds Bit、业务导航分类归 Morrishk、ID 不共享；但 PM 首个真实分类种子与参数命名标准**未提交**（`DECISION_REGISTER.md` §2.4 备注 B7），体系数量（单/多 taxonomy）`OPEN`。
  - IQ-03（`category_id`/`category_code` 生成治理，`BLOCKER_PHASE1`）、IQ-04（是否允许多主分类，`BLOCKER_PHASE1`）、IQ-05（分类合并/停用保留期与 410，`BLOCKER_PHASE0`）均 `OPEN`。
  - IQ-16（是否需要 `GET /categories/{category_id}/products`）`OPEN`，且该端点在候选 OpenAPI 中就是 `x-endpoint-status: V1_OPTIONAL`。
  - 站点 `fd25ab5` 的 `category` 筛选使用 `display->category['slug']`（如 `analog-ics`），而候选按 `taxonomy_id` + `category_id`（UUID/字符串 ID 类型见 `TaxonomyId`/`CategoryId` schema）筛选。
- **需回答方**：PM / 客户业务负责人（种子、IQ-04/05/16/20 决策）+ Ds Bit 负责人（IQ-03 与接口）。
- **关闭标准**：IQ-03/04/05 书面裁定与签署；PM 种子交付并评审；明确站点业务导航 slug 与 Ds Bit 技术分类的映射表维护方（按 IQ-02 应在 Morrishk 侧做映射表，而非共享 ID）。

---

## 5. D 组：OAuth / Scope / 环境与跨系统安全契约交叉问题

### CQ-18：Ds Bit RS 最终接受的 Scope 字符串全集是什么？本地 Keycloak 仅有 `product.read` 与 `evidence.read` 是否够用？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` + `OWNER_DECISION_REQUIRED` / **`P0`（认证权限前置）**
- **证据与冲突**：
  - v4 只要求 `product.read`（且与 `evidence.read` 独立）。
  - 本地 Keycloak（`DsBit-Keycloak-Local` `abae218`）实测只配置了 Optional scope `product.read` 和 `evidence.read`（Default 仅 `service_account`，Full Scope Allowed=false）。
  - 候选 v1 使用 `product.read`、`product.publish.read`、`product.version.read`、`product.evidence.read`、`product.category.read`。
  - 若 Client 请求 Keycloak 不存在的 Optional scope，Keycloak 可能返回 `invalid_scope`（Token 端点错误）或忽略/裁剪 scope，随后 RS 返回 403(a)。
- **需要回答的具体问题**：本次真实接入 Client 需要调用的每个端点对应的**精确 RS scope 字符串**；Keycloak 各环境 realm 将创建哪些 Client Scopes、分配给哪些 Client；`evidence.read` 与 `product.evidence.read` 谁是准。
- **需回答方**：Ds Bit 负责人（RS 校验值）+ 安全/运维（Keycloak Client Scope 配置执行）。
- **关闭标准**：一份按端点列出的“路径 → RS 校验 scope → Keycloak realm scope 名称”对照表，经 Owner/安全确认（最小权限），并在非生产环境实测验证（后续授权阶段）。

### CQ-19：候选 `POST /oauth/token` 路径与 Keycloak 标准 `{issuer}/protocol/openid-connect/token` 的关系是什么？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED` / **`P1`（实施 TokenProvider 前必须确认 URL）**
- **证据与冲突**：候选 OpenAPI 把 `POST /oauth/token` 列在 Business API `/api/v1` 体系内；而 Q3a 已决定采用自托管 Keycloak，Keycloak 的 Token 端点按 OIDC 标准位于 `{issuer}/protocol/openid-connect/token`（本地实测 issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api`，标准 token 端点即为该 issuer 下的 `/protocol/openid-connect/token`）。候选 §8 的 opaque Token、TTL 900s、RFC7009 撤销端点描述也仅适用于旧方案，不适用于 Q3a。
- **需要回答的具体问题**：Morrishk 是直接请求 Keycloak 的 OIDC Token Endpoint（通过 `{issuer}/.well-known/openid-configuration` 发现或配置 URL），还是 Ds Bit 会在 API 域名下额外提供 `/api/v1/oauth/token` 代理？（推荐直接对接 Keycloak OIDC 标准端点，但需 Ds Bit 书面确认网络可达性与白名单策略——AS 域名 `auth-dsbit...` 与 API 域名 `api-dsbit...` 不同，Morrishk 出口防火墙需同时放行两者！）
- **需回答方**：Ds Bit 负责人 + 运维/安全（网络出口与认证拓扑）。
- **关闭标准**：书面确认 Token Endpoint 完整 URL 获取方式（静态配置 vs discovery）与网络放通范围。

### CQ-20：`Q10c` 域名/Issuer 前置条件（IQ-10、IQ-22 书面确认）何时满足？域名表与本地实例参数如何统一？
- **类型 / 优先级**：`CONTRACT_CONFIRMATION_REQUIRED`（运维+安全书面确认）+ `OWNER_DECISION_REQUIRED`（偏差裁定）/ **`P0`**
- **证据与冲突**：
  - `20261224 决策` Q10c 表：prod Issuer `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api`（API `https://api-dsbit.0668xgwl.com`）；staging Issuer `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api`（API `https://staging.api-dsbit.0668xgwl.com`）；R2 本地 Issuer `http://localhost:8080/realms/dsbit-business-api`（API `http://localhost:8000`）。G0 `dsb.0668xgwl.com` 冻结不重用。
  - Q10c 为**附前置条件**生效：须 IQ-10、IQ-22 运维+安全书面确认才最终生效。而 `WO_IQ10_IQ22_RQ_STATUS_RECOMMENDATION.md` / `WO_IQ10_IQ22_RQ_GAPS_AND_CONFLICTS.md` 显示 RQ-01～RQ-09 **9/9 未答复**，IQ-22 建议 A（公网 HTTPS + IP 白名单 + 限流）未获书面确认。
  - 本地 Keycloak 实际部署：因 8080 端口被 `phpstudy_pro` 的 php 进程占用，选用 **`http://127.0.0.1:8081/realms/dsbit-business-api`**（`--hostname` 固定为该值，`SSL Required = none` 仅回环）。本地部署文档与交付报告还引用了“Q10c 已决 dev Issuer `https://auth-dev.dsbit.0668xgwl.com`”——该值实际出自 `Q10CD_K1_PARAMETER_DECISION_BRIEF.md` 的 **I-1 候选方案**（`prod=auth.dsbit` / `staging=auth-staging.dsbit` / `dev=auth-dev.dsbit`），并非 R2 已签署表。
  - 参数偏差：本地 Access Token Lifespan 实测 **`270s`**（来自早期简报 B-2 方案 `TTL=270s + skew=30s = 300s`）vs 已签署 Q2a **300s** 与 Q10d `CLOCK_SKEW_SECONDS = 0`；本地部署文档写 `skew=30s` 描述 RS 时钟偏差 vs 已签署 `CLOCK_SKEW_SECONDS = 0`；本地测试 Client 为 `dsbit-local-synthetic-client`（curl 示例用 POST body `client_id`/`client_secret`）vs Q3a 规划 `morrishk-local` 等客户端与 `client_secret_basic`。
- **需回答方**：运维 + 安全（IQ-10/IQ-22 书面确认，注意 `wuxiaoxian` 兼任安全+运维时需如实记录非独立双人确认事实）+ Owner（确认本地端口/270s 偏差是否保留为仅限本机的临时开发偏差，还是调整本地实例至 300s 对齐）。
- **关闭标准**：IQ-10、IQ-22 取得书面确认；Owner 书面明确本地开发 Issuer/TTL 偏差处置口径；任何文档不再把 I-1 `auth-dev.dsbit.0668xgwl.com` 称为已签署决定。

### CQ-21：IQ-13 目标新平台（`pd_*`）与当前已验收 `fd25ab5` 站点（Yii2 旧代码库上的无 DB `/api/v1`）之间的演进关系是什么？
- **类型 / 优先级**：`OWNER_DECISION_REQUIRED` / **`P0`**
- **证据与冲突**：IQ-13 已登记决定：“只对接 Morrishk **新平台业务数据库**；旧站不再作为目标系统；两侧自增内部 ID 均不得作跨系统身份。”而本工单分析基线 `fd25ab5` 位于现有 Yii2 代码库 `morrishk-site`（`config/api.php` 显式不加载 `db`、不读 `config/web.php`）。若 IQ-13 继续有效且被严格执行，当前在 `morrishk-site` 仓库上开发的真实 Provider 最终要服务的是哪个应用/数据库？新平台（Next.js 前端已在 `frontend/` 目录存在，后端新平台 `pd_*` 在哪里、是否已建）与本 `/api/v1` 的关系是什么？
- **需回答方**：Owner（Morrishk 技术负责人/项目决策人）。
- **关闭标准**：Owner 书面明确本站点 Foundation 与 IQ-13“新平台”的系统边界（例如：当前 `/api/v1` 是新平台的过渡期 API 网关/BFF，还是需要在另一个新平台代码库实施？），避免真实 Provider 写完后落在错误目标系统上。

### CQ-22：IQ-01 / IQ-02 / IQ-13 / IQ-21 等已登记裁定的“待签署 / Reviewer PENDING”状态是否需在实施前完成闭环？
- **类型 / 优先级**：`OWNER_DECISION_REQUIRED`（治理流程确认）/ **`P1`（治理门禁，视 Owner 对现有签署效力的解释）**
- **证据与冲突**：
  - `DECISION_REGISTER.md` v1.3 §2.4 表格中，IQ-01、IQ-02、IQ-13、IQ-21 的“签署状态”均为 **“待签署”**、“签署人/日期”未指定、独立 Reviewer 验收 **“未完成（`PENDING`）”**；该文件还规定“在签署与验收完成前，上述已登记裁定仍不能作为契约冻结或生产实现的依据”。
  - `IQ 台账` v1.4（2026-12-22）则登记 IQ-11、IQ-12（仅 Q2a/Q2c 子项）、IQ-21 为 `REGISTERED`（或子项 `REGISTERED`），但同样注明独立 Reviewer 验收均为 `PENDING`；IQ-11 的裁定记录明确“独立 Reviewer 验收 `PENDING`”。
  - `20261224 决策`（Q3a/Q10c/Q10d）则有明确 `SIGNED`（Owner `wuxiaoxian` 签署），其依据的 R2 提案经 Reviewer `PASS_WITH_DISCLOSURE`。
- **需要回答的具体问题**：Owner 是否要求在真实 Provider 实施授权前，先补齐上述 IQ 登记的正式签署与独立 Reviewer 验收（或出具书面治理豁免/确认说明哪些已签署记录优先适用）？
- **需回答方**：Owner（治理裁定）+ 授权文档维护人（按 Owner 决定更新登记表，执行 Agent 不得代填）。
- **关闭标准**：相关登记表签署/验收列由授权方填写完毕，或 Owner 出具明确书面决定确认实施依据的具体决策文件清单与效力顺序。

---

## 6. 工单 §7“停止条件”逐条对照声明

工单 §7 规定遇到特定情况“应停止相关分析并报告，不得自行推断或补造外部服务事实”。本工单为纯本地分析交付，六条停止条件触发情况与处置如下：

| §7 停止条件 | 本工单是否遇到 | 本工单处置方式 |
|---|---|---|
| 1. 现有接口契约与代码行为出现无法解释的冲突 | **遇到多处跨契约/跨版本冲突**（v4 vs 候选 v1 vs `fd25ab5` 内部契约/实现，见 CQ-01/05/07/11/12；以及 v4 内“契约不含 500 空体”与 Ds Bit 代码实测返回空体 500） | **未自行推断或补造事实**。按契约来源分级将各自事实并列记录，标明冲突双方出处，把最终适用规则列为 `OPEN` 待 Owner/Ds Bit 书面裁定；未编造任何一方“应当如何”的既定结论 |
| 2. Ds Bit 接口资料缺失，无法可靠判断字段或认证行为 | **遇到**（展示/商业字段上游缺失 CQ-08；搜索 facets/游标细节缺失 CQ-13；限流配额缺失 CQ-14；候选端点未实现 CQ-04；scope 全集不一致 CQ-18） | 停止对这些具体字段/行为做确定性断言，在 WP-02 标 `CONTRACT_CONFIRMATION_REQUIRED` / `OWNER_DECISION_REQUIRED`，在 WP-06 标 `MISSING` / `NEEDS_CONFIRMATION` / `NOT_AUTHORIZED`；继续完成不依赖外部事实的 Mock 基线、差距分类与方案框架梳理，并在 Summary 中给出“当前不具备直接批准真实实施条件”的结论 |
| 3. 发现既有认证决策与真实接口要求不兼容 | **发现需 Owner/Ds Bit 协调的兼容性问题**（候选 §8 opaque/900s/skew 60s/RFC7009 与已签署 JWT/300s/skew 0/K1 Option A 冲突；本地 Keycloak 270s/skew 30s 文档表述与 Q2a 300s/Q10d skew 0 偏差；scope 命名不一致 CQ-18；Token 端点路径候选 `/oauth/token` vs Keycloak OIDC 路径 CQ-19） | 一律以**已签署的 Owner 决策**为认证基线（并注明 Q10c 前置条件未满足），明确标注候选 §8 与本地偏差点不得覆盖已签署决策；未擅自修改任何既有认证决策 |
| 4. 需要真实凭证、外部服务访问或生产环境才能继续 | **分析本身不需要真实凭证或外部连接即可完成**（已交付全部 9 份本地分析文档）；但**验证真实行为确实需要**真实凭证、Keycloak 与 Ds Bit RS 联调环境 | 本工单严格未获取凭证、未连接任何外部服务；将验证类活动全部放入 WP-05 T1～T6 的后续测试设计与前置条件中，标明需另行授权 |
| 5. 需要变更 Owner 已确认的安全或业务决策 | **发现若干既有代码策略与已登记 IQ 决定冲突**（如 `ProductLocator` 多 `document_id` 剔除 vs IQ-01 多文档同身份；站点 MPN 定位 vs 多 Brand 同 MPN），若调整会涉及改变 `fd25ab5` 已验收的安全不变量或 IQ-01 相关规则 | 未修改任何代码或策略；作为 `OWNER_DECISION_REQUIRED` 上报（CQ-07 等），由 Owner 决定是否变更以及变更边界 |
| 6. 发现现有 Mock 实现存在可能影响真实接入安全性的重大问题 | **发现两项对未来真实接入有高影响的潜在隐患**（但在纯 Mock 阶段不构成线上安全漏洞）：① `SyntheticPublicationPolicy` 若被错误放宽或伪造 `synthetic=true` 会绕过真实发布闸门（已通过 CQ-10 明确禁止伪造 `synthetic`）；② `ProductViewService` 缓存 key 不含 provider 命名空间、`invalidateDocument` 无调用点、失败时等待者串行接管重试可能放大上游压力（已在 WP-02 §6/§7 标为 `REAL_PROVIDER_REQUIRED` 改造点） | 如实披露并列入后续实施安全要求与 T2/T5 测试项；未在本工单内修改已验收代码 |

> **说明**：上述问题的存在意味着本工单应得出的下一阶段结论为——**可以交付 `INTEGRATION_PREPARATION_DELIVERED` 准备材料，但尚不具备直接进入“真实接入实施审批并立即编码联调”的条件**（必须先闭合 P0 决策与外部确认项）。这与工单 §8 的状态边界完全一致。
