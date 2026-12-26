# WP-A2 上游契约与接口范围决策（WPA_UPSTREAM_CONTRACT_DECISION）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 固定输入基线 | WO-03 审核提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2`（`OWNER_ACCEPTED`）；站点固定提交 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 本文件主责决策项 | `OD-WPA-03`、`OD-WPA-04`、`OD-WPA-15`（完整签署块仅在本文件出现一次） |
| 重点 CQ 覆盖 | **CQ-01、CQ-02、CQ-03、CQ-04、CQ-13**；**CQ-09 身份枚举模型对照主表在本文件**，其公开准入联动见 `OD-WPA-09`（`WPA_PRODUCT_IDENTITY_DECISIONS.md`）；**CQ-22 治理闭环见 `OD-WPA-15`** |
| 契约纪律 | 严格区分 `CONTRACT_FROZEN`（v4）、`CANDIDATE_NOT_FROZEN`（Business API v1）、`A-code`（Ds Bit 分支代码现状）与已签署 Owner 决策。**本工单绝不将候选 v1 标记为已冻结契约。** |
| 决策状态（2026-12-26 更新） | `OD-WPA-03` 已由 Owner 在会话中明确裁定为 **Option U2**（采用 Business API v1 作为目标上游合同体系；首版核心接口限定为 `GET /products/search`、`GET /products/{product_business_key}`；候选 v1 须先补齐 5 项并经 Ds Bit 正式书面确认冻结）；`OD-WPA-04` 已由 Owner 明确裁定为 **方案 B：首版整体下线分类维度**（6 项范围 + 风险接受 + CQ-17 处理），并由 Owner 同会话另一段明确指令“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”逐项列名采纳其余七项搜索契约参数（逐项依据对照见 §3）。两项均按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2 在新提交中记录为 `OWNER_SIGNED`；`OD-WPA-15` 已由 Owner 于 2026-12-26 裁定为 **Option G3（混合）** 并记录为 `OWNER_SIGNED`（见 §6 签署块）。候选 v1 仍为 `CANDIDATE_NOT_FROZEN`，冻结前不得视为已生效接口。 |

---

## 1. 上游契约体系的不可混用边界（摘要复核）

| 契约体系 | 状态与权威出处 | 已明确的有效内容 | 当前局限 / 冲突 |
|---|---|---|---|
| **`product.read` v4**（体系 A 文本） | `CONTRACT_FROZEN`（2026-12-12 11:11 Owner 冻结 r4，SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`）。披露：Reviewer 复核至 r3，r4 两处文字改动未获 Reviewer 最终确认；冻结不授权实现/凭证。 | 单文档读取语义；200 裸 JSON 8 字段（`uid, pbk1, brand, mpn, identity_status{brand_status, mpn_status}, document_id, document_version, normalizer_version`）；无 `lifecycle_status`；双 `CONFIRMED` 时 `uid/pbk1` 非空；400/401/403(a)/403(b) 固定 body、`message` 与 `WWW-Authenticate` 常量及校验顺序。 | 仅单文档 8 字段，**无搜索、无分页、无价格/库存/slug 等展示字段**。 |
| **Ds Bit RS 代码现状**（体系 A-code） | 本地 `icpdf-extractor` 分支 `feat/product-read-wp04-functional-integration-20261224` @ `96ec641547880910ec3989c3f797d666291e0067`；WP-02 在远端 `origin/feat/product-read-wp02-20261224` @ `27e7227`；`origin/main` = `853a80d` **不含 RS 代码**；`96ec641` **未推远端**。 | 实现 `@router.get("/product/read/{document_id}")`（`app.py` `include_router` 无 `prefix`，应用内路径**不含 `/api/v1`**）；`jwt_verifier.py` 与 Q10d 对齐（RS256、skew `0.0`、JWKS TTL 60s/deadline 3s/connect 2s/read 2s、`azp` 非空作 `client_id`）。 | 候选 v1 全部 16 端点在 `src/` 中**零实现**；`ICPDF_PRODUCT_READ_HOST` 硬编码强制 `127.0.0.1`；DB 不可用、JWKS 冷却不可用、同 `document_id` 跨表歧义（`ProductReadAmbiguityError`）、成功审计写失败实测返回 **HTTP 500 空体**（不在 v4 契约内，Owner 未决）；仅测临时合成 RSA/JWKS+合成 PG，未与 Keycloak 联验。 |
| **Business API 候选 v1**（体系 B） | `CANDIDATE_NOT_FROZEN`：`ACAB`（`acab0473…`）`12_dsbit_business_api_integration_design/`，README v1.5（2026-12-22），`openapi.candidate.v1.json` SHA-256 `fdeec48ecf44439776e61245ca7b98fc94f7ce0d481a7c9aea639900f1e71023`。 | 提供 16 paths = 13 `V1_REQUIRED` + 3 `V1_OPTIONAL` 的设计候选；给出 `Product`/`ProductRef`/`Identity` 等候选 schema。 | Phase 0 阻断 IQ-05/IQ-09/IQ-15 仍 `OPEN`（`DECISION_REGISTER.md` 规定未全签署不得冻结）；`Identity` 内无 `uid/pbk1`；`IdentityState` 单枚举与 v4 冲突；`VisibleState`/`release_state`/`gates` 三命名空间不一致；§8 OAuth opaque Token/TTL 900s/skew 60s/RFC7009 **已被 Q4 JWT、Q2a 300s、Q3a Keycloak、Q10d skew=0、K1 Option A 取代**；代码零实现。 |

---

## 2. 决策简报 OD-WPA-03：上游接口契约体系与接口范围选型

- **决策编号**：`OD-WPA-03`
- **关联 CQ**：CQ-01（`P0`）、关联 CQ-02（条件 P0）、CQ-09（枚举模型）
- **当前状态**：`OWNER_SIGNED`（2026-12-25，Option U2；见下方签署块记录）
- **需配套外部确认**：`EC-DSB-01`（接口提供范围与计划，P0）、`EC-DSB-02`（若选候选 v1，IQ-09/05/15 状态与冻结证据）、`EC-DSB-04`（RS 代码基线）、`EC-DSB-07`（响应 Schema 与枚举收敛）

### 备选方案对照

| 选项 | 契约组合 | 搜索 / 详情 / 首页由谁支撑 | 必须满足的附加条件 | 评估 |
|---|---|---|---|---|
| **Option U1：仅采用 `product.read` v4（`/product/read/{document_id}`）** | 唯一上游契约 = 已冻结 v4。 | **v4 本身不能支撑搜索、目录筛选、分页或首页列表，也不含展示字段**。仅当同时满足以下之一时才成立：① 另建本地同步库（`OD-WPA-02` Mode S/H），由其他已确认渠道把产品身份/文档关系同步进本地库，再用 v4 做单文档身份/版本核验；② Owner 决定大幅裁剪站点功能（例如只保留内部按已知 `document_id` 查身份的工具页，放弃公开型号搜索页）。 | 必须明确“`document_id` 从哪来”（真实环境无法像 `FakeProductViewRepository` 那样预枚举全量文档）；若本地库数据来源未落实，U1 在工程上**不可行**。 | 契约风险最小（文本已冻结），但**单独使用无法满足已验收站点的公开查询需求**。 |
| **Option U2：采用 Business API 候选 v1 的指定子集并推进正式冻结与实现** | 选定最小端点子集（建议用 `METHOD /path` 精确指定，不臆造 `operationId` 名称）：<br>核心建议：`GET /products/search`、`GET /products/{product_business_key}`；<br>按需评估：`GET /taxonomies`、`GET /taxonomies/{taxonomy_id}`、`GET /taxonomies/{taxonomy_id}/categories`、`GET /categories/{category_id}`（对应 `product.category.read` scope）；其余 `status`/`versions`/`evidence`/`changes`/`ancestors`/`children` 等按最小权限逐项勾选是否纳入。 | 由冻结后的上述端点支撑；若价格/库存仍无来源，配合 `OD-WPA-08`（如默认询价制）或本地库（`OD-WPA-02`）。 | ① Phase 0 阻断 IQ-09（错误包）、IQ-05、IQ-15 按治理规则闭合（`OD-WPA-15` / `EC-DSB-02`）；② Ds Bit 书面确认排期并实际实现所选端点（`EC-DSB-01`）；③ `ProductRef` 列表项字段扩展或接受替代方案以消除 N+1（`OD-WPA-04` / `EC-DSB-01`）；④ 冻结后取得带 SHA-256 的正式契约文件并标 `CONTRACT_FROZEN`。 | 能覆盖搜索与部分展示，但当前端点**未实现、未冻结**，时间依赖 Ds Bit 交付。 |
| **Option U3：组合模式（v4 身份读取 + 冻结后的候选搜索/详情端点）** | 单文档身份核验用 v4 `GET /product/read/{document_id}`；搜索/详情用候选冻结子集。 | v4 核验单文档身份 + 候选端点提供列表/详情。 | 必须书面解决 `document_id` ↔ `product_business_key` 映射（`EC-DSB-05`）、双维度 `identity_status` 与单枚举 `IdentityState` 转换（见 §5 CQ-09 对照）、两套错误包解析隔离。 | 复杂度高、跨键空间转换与双状态模型最易出错（WO-03 RK-01）；除非 Ds Bit 明确给出无损映射规范，否则不作为首选推荐。 |

### Agent 客观提示
- **禁止**在没有 `EC-DSB-01`（Ds Bit 书面确认提供范围与可实现性）的情况下，仅凭本文把 Option U2/U3 写入实施工单当作上游已承诺能力。
- 若 Owner 选 U2 且希望避免返工，建议**只圈定前台真正必需的最小 `METHOD /path` 集合**，并要求 Ds Bit 在冻结契约中明确列表项 `items` 元素字段（避免 N+1）与游标规则。

### Owner 签署块

```text
Decision ID: OD-WPA-03
Decision: [ ] Option U1（仅 v4，须注明本地库/数据来源）   [x] Option U2（候选子集推进冻结，勾选下方端点）
          [ ] Option U3（组合，须附映射规则）   [ ] 其他
若选 Option U2，纳入范围勾选（METHOD /path）：
  [x] GET /products/search        [x] GET /products/{product_business_key}   （首版核心接口范围）
  [ ] GET /taxonomies             [ ] GET /taxonomies/{taxonomy_id}
  [ ] GET /taxonomies/{taxonomy_id}/categories   [ ] GET /categories/{category_id}
  [ ] 其他指定路径：分类接口留给 OD-WPA-04 决定，本次不预先纳入或排除
上游契约冻结交付形式要求（冻结哈希 / OpenAPI 文件版本）：
候选 v1 必须先补齐并经 Ds Bit 正式书面确认：① product_business_key 与 MPN、Brand 的映射和唯一性规则；② 列表摘要字段及详情 Schema；③ 身份状态模型；④ 搜索分页与游标语义；⑤ 与既有 Keycloak、JWT、Scope 决策一致的认证合同。正式书面确认并冻结前，候选 v1 不得视为已生效接口，也不得据此宣称上游已具备实现能力。
Owner Signature / 明确指令引用：Owner 2026-12-25 会话指令原文：“确认”（对“记录为 OD-WPA-03：Owner 选择 Option U2”及上述 5 项决策内容的确认）
Date: 2026-12-25
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确指令后记录于新提交（父提交 `6602de003ab739ef100e1eb20b6016478d859ab1` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。该裁定仅确定目标契约体系与首版核心端点范围：候选 v1 仍为 `CANDIDATE_NOT_FROZEN`，**不是**已生效接口，也不是真实 Provider 实施授权；`CQ-01` 仍 `UNMET`（缺 `EC-DSB-01`/`EC-DSB-02` 外部确认、候选冻结及与 `OD-WPA-04` 的组合自洽确认），`CQ-02` 因选 U2 依赖候选 v1 而条件已触发、仍 `UNMET`。

---

## 3. 决策简报 OD-WPA-04：搜索、过滤、排序、分面、分页与游标取舍

- **决策编号**：`OD-WPA-04`
- **关联 CQ**：CQ-13（`P0`）、关联 CQ-17（分类保留与否决定 CQ-17 是否升为 P0）、IQ-20（`OPEN`/`BLOCKER_PHASE1`）
- **当前状态**：`OWNER_SIGNED`（2026-12-25，方案 B：首版整体下线分类维度 + 七项搜索契约参数（Owner 同会话明确指令逐项列名）；见下方签署块记录与逐项依据对照）
- **需配套外部确认**：`EC-DSB-01`（上游搜索参数与游标能力）、`EC-PM-02`（IQ-20 客户业务裁定）、`EC-DSB-13`（分类接口）

### 站点现有契约 vs 上游候选能力差距（精确对照）

| 站点 `search` 能力（`fd25ab5`） | 站点现状 | 候选 `/products/search` 参数 | v4 支持 | 需要 Owner 决定的处置 |
|---|---|---|---|---|
| 关键词 `q`（≤120 字符） | `SearchController` 接收 `q`，`matchLevel` 对 `display->mpn` 做 exact/prefix/loose 子串匹配 | **无 `q`**，只有 `mpn` + `mpn_match`（`exact` 默认 / `loose`），`loose` 精确定义未定且 IQ-20 `OPEN` | 不支持 | `q` 是映射为 `mpn`（限 MPN 搜索）还是允许泛关键词？若 IQ-20 否决模糊查找，前端如何处理非 exact 输入？ |
| `brand`（slug 数组） | 多选 slug | `brand` 为**单字符串**（brand_raw 还是 brand_norm 未在已确认契约固定） | 仅返回 `brand` 字段 | 多 Brand 筛选是前端单选化、多次查询合并，还是要求上游支持数组？ |
| `category`（slug 数组） | 用 `display.category.slug` 筛选 | `taxonomy_id` + `category_id`（ID 不共享，IQ-02） | 不支持 | 若保留分类筛选，需 Morrishk 维护 slug↔`(taxonomy_id, category_id)` 映射表并闭合 CQ-17；若 Owner 选“本阶段下线分类筛选与首页分类维度”，可在此明示（使 CQ-17 按工单规则不再升 P0，转 P1 跟踪）。 |
| `package`、`stock`、`price_min/max` | 支持 | **均无** | 不支持 | 保留则必须由本地库（`OD-WPA-02` Mode S/H）或上游新增参数支持；若选无 DB 实时模式，只能前端隐藏/下线。 |
| `sort`（`relevance/price_asc/price_desc/stock_desc/newest`） | 枚举 5 种，但 Mock 中 `newest` 无专门分支落回 MPN `strcmp` | **无 `sort` 参数**，排序规则未冻结 | 不支持 | 明确上游默认排序规则及稳定性；保留价格/库存排序必须依赖对应数据源。 |
| `limit`（1–50 默认 20） | Controller 约束 1–50 | 默认 50，最大 200 | 无分页 | 统一站点对外上限（建议维持对外 ≤50，上游拉取按契约上限映射）。 |
| `cursor`（`/^\synth:\d+$/` ≤512） | 强制 `synth:<offset>`，offset 分页，`total` → `total_estimate` | 有 `cursor`（不透明游标）与 `If-None-Match`（304） | 不支持 | **必须废除 `/^synth:\d+$/` 正则限制**，改为允许不透明上游游标的安全白名单（长度上限、禁控制字符/CRLF，原样透传编码）；确认游标有效期、跨页稳定性、`total`/facets 是否返回。 |

### Owner 签署块

```text
Decision ID: OD-WPA-04
Decision（逐项勾选处置）：
1. q 参数定位：[x] 仅映射为 MPN 搜索（mpn + mpn_match，exact only）   [ ] 由本地库支持泛关键词   [ ] 其他：______
2. MPN 模糊/前缀搜索（IQ-20）：[ ] 支持（待 EC-PM-02 裁定与上游 loose 定义）   [x] 仅 exact
3. 本阶段分类维度（category 筛选 / 首页分类区 / CQ-17 是否升 P0）：
   [ ] 保留（则 CQ-17 按 P0 阻断处理，需映射表与 EC-PM-01/EC-DSB-13）
   [x] 本阶段下线/隐藏（方案 B：首版整体下线分类维度 → CQ-17 按 X 记 MOVED_OUT_OF_P0_BY_SCOPE，移出 P0 分母并转 P1 后续待办；附风险接受：首版接受分类导航和分类检索缺失造成的产品发现能力下降，以及相应 SEO 和用户体验影响；分类能力保留为后续阶段事项，不以隐藏前端控件的方式掩盖尚未实现的接口能力）
4. package / stock / price_min_max / price·stock sort： [ ] 保留（依赖本地库或上游扩展）  [x] 本阶段下线/隐藏
5. limit 上限：50（对外最大 50）；上游游标：废除 synth: 白名单，按不透明字符串安全透传 [x] 同意 [ ] 调整：____
6. 排序与分面： [x] 上游默认排序，不要求 facets； [x] Brand 单选查询
Owner Signature / 明确指令引用（Owner 2026-12-25 会话指令原文，分两段）：
  ① 分类维度下线（对应第 3 项及 CQ-17 裁剪）：“Owner 已明确选择方案 B”“OD-WPA-04 的分类维度决策确定为：首版整体下线分类维度”+ 下列 6 项范围、风险接受与 CQ-17 处理；
  ② 其余搜索契约参数（对应第 1、2、4、5、6 项）：“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”
  说明：第 1、2、4、5、6 项的依据是上述②的逐项列名指令，不是从“方案 B”推导；第 3 项依据①。
Date: 2026-12-25
```

**Owner 裁定范围（2026-12-25，方案 B：首版整体下线分类维度）**：

1. **首页**：隐藏分类导航、分类入口及分类展示区。
2. **搜索页**：隐藏 Category 筛选，不调用 taxonomy/category 接口。
3. **列表页**：不展示分类筛选项或分类分面。
4. **详情页**：不展示分类字段及分类导航。
5. **数据与接口**：首版不维护 Morrishk slug 与 Ds Bit taxonomy/category ID 映射，不纳入分类接口。
6. **替代查询方式**：首版通过 MPN exact 搜索和单选 Brand 查询产品。

**风险接受范围**：首版接受分类导航和分类检索缺失造成的产品发现能力下降，以及相应 SEO 和用户体验影响；分类能力保留为后续阶段事项，不以隐藏前端控件的方式掩盖尚未实现的接口能力。

**其余七项搜索契约参数（Owner 同会话明确指令逐项列名采纳，非由“方案 B”推导）**：

Owner 在 2026-12-25 同一会话中明确指令：“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”据此逐项记录如下（每一项均能对应到该指令的逐字列名，而非仅凭“方案 B”推断）：

| 序号 | 搜索契约参数 | 签署块勾选内容 | Owner 指令原文依据（逐字） | 采纳方式 | 记录状态 |
|---|---|---|---|---|---|
| 1 | MPN exact only | `q` 仅映射为 MPN 搜索（`mpn` + `mpn_match`，exact only）；不启用 loose/前缀搜索 | “MPN exact only” | 同句逐项列名 | `OWNER_SIGNED` |
| 2 | Brand 单选 | Brand 仅支持单选查询（非多选数组） | “Brand 单选” | 同句逐项列名 | `OWNER_SIGNED` |
| 3 | 下线 Package/Stock/Price 筛选与排序 | `package`、`stock`、`price_min/max` 及价格/库存排序本阶段下线/隐藏 | “下线 Package/Stock/Price” | 同句逐项列名 | `OWNER_SIGNED` |
| 4 | 上游默认排序 | 不要求站点自定义排序，采用上游默认排序 | “上游默认排序” | 同句逐项列名 | `OWNER_SIGNED` |
| 5 | 不要求 facets | 首版不要求上游返回分面（facets） | “不要求 facets” | 同句逐项列名 | `OWNER_SIGNED` |
| 6 | 对外 `limit` 最大 50 | 站点对外 `limit` 上限 50 | “对外 limit 最大 50” | 同句逐项列名 | `OWNER_SIGNED` |
| 7 | 不透明 `cursor` 安全透传 | 废除 `/^synth:\d+$/` 限制，按不透明字符串安全白名单透传 | “不透明 cursor 安全透传” | 同句逐项列名；废除 `synth:` 限制是该指令在 `fd25ab5` 现状下的技术必然结果 | `OWNER_SIGNED` |

> 说明：上述七项是 Owner 对搜索 API 契约参数与行为的明确裁定；其上游可提供性、参数名、取值范围与游标语义仍须 `EC-DSB-01` 书面确认（`CQ-13` 仍 `UNMET`/`PARTIAL`，仅 O 具备、缺 E）。价格/库存**字段本身**的展示与权威来源仍由 `OD-WPA-08` 决定，不因本表而下线。

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确指令后记录于新提交（父提交 `6602de003ab739ef100e1eb20b6016478d859ab1` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。该裁定（含同会话另一段明确指令逐项列名采纳的七项搜索契约参数）仅确定首版搜索/分类功能范围：不授权真实 Provider 编码、数据库接入、部署或生产连接；`CQ-13` 仍 `UNMET`（缺 `EC-DSB-01` 对保留的 MPN exact 搜索/单选 Brand/游标/limit 的上游参数与游标语义书面确认）；`CQ-17` 按 X 记 `MOVED_OUT_OF_P0_BY_SCOPE`（P0 分母 16→15，转 P1 后续待办，不计入 `MET` 分子）。

---

## 4. 上游完整 Base URL、路由前缀与服务端代码基线（CQ-03、CQ-04 收敛材料）

### 4.1 已签署 Q10c 域名与现状对照（非秘密值；Q10c 为附前置条件生效）

| 环境 | R2 签署表（`20261224 决策`） | 应用内代码路径（A-code 事实） | 候选 v1 假设路径 | 当前阻断与需书面确认项 |
|---|---|---|---|---|
| local（本机联调） | Issuer `http://localhost:8080/realms/dsbit-business-api`；API `http://localhost:8000` | RS 监听 `127.0.0.1`（`ICPDF_PRODUCT_READ_HOST` 强制校验）端口默认 `8000`，路径 `/product/read/{document_id}` | `/api/v1/products/...` | ① 实际本地 Keycloak 在 **`http://127.0.0.1:8081`**（8080 被 `phpstudy_pro` 占用），`localhost` vs `127.0.0.1` 影响 Q10d `iss` 逐字匹配（`OD-WPA-13`）；② 本机若直接用 `127.0.0.1:8000` 调 RS，则完整 URL 是 `http://127.0.0.1:8000/product/read/<id>`（**无 `/api/v1`**），需 Ds Bit/运维书面确认。 |
| dev / 共享开发 | `20261224` R2 表未单列 dev API；本地文档曾引用 `auth-dev.dsbit.0668xgwl.com` | 同上 | 同上 | `auth-dev.dsbit.0668xgwl.com` 出自 `Q10CD_K1_PARAMETER_DECISION_BRIEF.md` **I-1 候选**，**不是已签署值**，严禁当作已决域名使用。 |
| staging（预发） | Issuer `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api`；API `https://staging.api-dsbit.0668xgwl.com` | 需经 Nginx/网关反代到 `127.0.0.1:<port>`，网关前缀映射未定义 | `/api/v1/...` 还是 `/product/read/...` 未定 | Q10c 生效前置：**IQ-10、IQ-22 运维+安全书面确认**（`EC-OPS-05`，当前 RQ-01～09 **9/9 未答复**）；需书面反代映射表（`EC-DSB-03`）。 |
| prod（生产） | Issuer `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api`；API `https://api-dsbit.0668xgwl.com` | 同上 | 同上 | 同上；G0 `dsb.0668xgwl.com` **冻结不重用**（当前 vhost 仅有 `/`、`/api/health`、`/api/parse`、`/api/process`，无 `/api/v1`）。Morrishk 内部 API 也用 `/api/v1`（C-08 冲突），需通过不同 Host 区分。 |

**需 Ds Bit + 运维提供的书面产物**：三环境“`scheme://host[:port]` + 完整外部 path 前缀 + 网关映射到内部应用 path”的逐项矩阵（由 `EC-DSB-03`、`EC-OPS-01`、`EC-OPS-05` 承载，当前状态 `PREPARED_NOT_SENT` / `OPEN`）。

### 4.2 服务端代码权威分支与部署基线（CQ-04）

| 代码基线项 | 只读核实事实 | 风险 / 对实施的影响 | 需关闭动作 |
|---|---|---|---|
| `origin/main` | `853a80d`（初始提交），**不含 `src/icpdf/api/`** | 不能按“拉 main 即可部署 RS”理解 | `EC-DSB-04` 要求明确合并目标与时间 |
| WP-02 远端分支 | `origin/feat/product-read-wp02-20261224` @ `27e7227` | 非 main，仅 WP-02 阶段内容 | 同上 |
| WP-04 本地提交 | `96ec641547880910ec3989c3f797d666291e0067`（**未推任何远端**；工作区原有 1 M + 2 `??` 非本工单产生） | 含业务映射/歧义处理但未远端固化、未独立合并验收 | Ds Bit 推送远端、Reviewer 复核并给出固定联调 commit SHA |
| 非回环监听与反代 | `config.py` 强制 `ICPDF_PRODUCT_READ_HOST == "127.0.0.1"` | 非本机访问必须靠同机 Nginx/反代；直接跨机连 8000 不可行 | 部署架构与反代配置责任方书面确认（`EC-DSB-04`、`EC-OPS-01`） |
| 与 Keycloak 联验状态 | **零联合验签证据**：RS 测临时合成 JWKS；Keycloak 测发 Token/JWKS，两侧未对接 | 不能把“各自自测通过”当作认证链路可用 | 列入后续 WP-B / T3-10 门禁（见 `NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md`），非 WP-A 纸面可替代 |

> **WP-A 纸面确认与 WP-B 执行动作的边界**：WP-A 在零连接/零部署约束下，能收敛的是 CQ-04 的**书面基线确认**（权威 commit SHA、远端分支/合并计划、部署拓扑与反代方案、固定责任人）。实例**实际部署完成并通过健康检查**属于后续 WP-B 环境准备门禁（`NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md` §3），不混同为 WP-A 纸面事项，也不因此降低任何证据要求。

---

## 5. 身份状态枚举模型对照（CQ-09 主对照表，WP-A2/WP-A3 共用同一结论）

| 体系 | 字段结构 | 枚举取值 | 组合与不变量 | 冲突点 |
|---|---|---|---|---|
| v4 冻结契约 / `DsBitIdentitySnapshot` | `identity_status` 对象，两个独立键：`brand_status`、`mpn_status` | `brand_status`: `CONFIRMED` / `PENDING_BRAND`；`mpn_status`: `CONFIRMED` / `PENDING` | 两维独立不合并；双 `CONFIRMED` 时 `uid`/`pbk1` 非空，否则同时 `null`；`IdentityAdmissibilityPolicy` 另做 `uid/pbk1` 合法性校验 | 无 `PENDING_CONFLICT`、`INVALID` 值 |
| 候选 v1 `IdentityState` | 顶层单字符串 `identity_state`（`Identity` 对象内为 `mpn_raw/mpn_norm/brand_raw/brand_norm/normalizer_version` 等） | `CONFIRMED` / `PENDING_BRAND` / `PENDING_CONFLICT` / `INVALID` | 单枚举丢失“MPN 为 PENDING 但 Brand 非 PENDING_BRAND”的表达维度；多出冲突/无效态 | 与 v4 结构不同；候选 `Identity` 内还**没有 `uid`/`pbk1`** |
| 若采用混合/转换层 | 不允许在解析器里把单枚举字符串硬塞进 v4 `identity_status` 对象 | 需书面转换表 | 必须保证任何“非完全确认”状态不会绕过 `IdentityAdmissibilityPolicy` 进入公开集 | 若转换导致 `PENDING_CONFLICT`/`INVALID` 映射为可公开，将造成严重数据质量事故 |

**收敛路径（唯一规则，主责与引用关系）**：
1. **上游对 Morrishk 输出的身份模型选型**：由 `EC-DSB-07` 要求 Ds Bit 书面确认（选纯 v4 模型、选候选单枚举模型，还是提供带确定转换表的适配输出）。
2. **若选候选单枚举模型时的公开准入规则**：由 Owner 在 `OD-WPA-09`（主责文件 `WPA_PRODUCT_IDENTITY_DECISIONS.md`）中明确哪些 `IdentityState` 值允许公开（安全默认建议：仅 `CONFIRMED` 可公开，`PENDING_BRAND`/`PENDING_CONFLICT`/`INVALID` 一律不公开——但 v4 原本允许某些非完全确认身份按其准入策略处理，因此需 Owner 明确裁定，不由 Agent 默认合并）。
3. 在 `EC-DSB-07` 书面回复且 Owner 签署 `OD-WPA-09` 前，**CQ-09 保持 `OPEN`**（本评估保守按 P0 阻断计入，见准入矩阵）。

---

## 6. 决策简报 OD-WPA-15：IQ 治理签署闭环与实施依据决策效力顺序

- **决策编号**：`OD-WPA-15`
- **关联 CQ**：CQ-22（`P1` 治理门禁）、CQ-02（Phase 0 签署规则）
- **当前状态**：`OWNER_SIGNED`（2026-12-26，Option G3 混合：已签署的安全决策按其有效范围作为治理依据；Phase 0 的 IQ-05、IQ-09、IQ-15 仍须补齐签署并通过 Reviewer 验收；见下方签署块记录）
- **背景精确事实（双文件口径差异如实并列）**：
  - `14_phase0_authority_adjudication/DECISION_REGISTER.md` v1.3（`ACAB`）：§2 规则写明“在全部 7 行填写并签署前，Phase 0 未完成，契约不得冻结”；IQ-05/IQ-09/IQ-15 裁定栏空（`OPEN`）；§2.4 中 IQ-01/02/13/21“签署状态”为“待签署”、签署人/日期未指定、独立 Reviewer 验收 `PENDING`，并注明“在签署与验收完成前，上述已登记裁定仍不能作为契约冻结或生产实现的依据”。`IQ-21` 虽在 §2.4 写待签署，但又出现在 IQ-11/21 登记语境中，文件内部/跨文件表述存在差异。
  - `INTEGRATION_OPEN_QUESTIONS.md` v1.4（`ACAB`，2026-12-22）：IQ-01/02/13 历史 `DECIDED`；IQ-11（B）、IQ-21（A）`OWNER_DECIDED` + `REGISTERED`；IQ-12 仅 Q2a/Q2c 子项 `OWNER_DECIDED`+`REGISTERED`（其余 OPEN）；独立 Reviewer 验收均 `PENDING`。
  - 2026-12-24 `OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md`（Owner `wuxiaoxian` `SIGNED`）：Q3a/Q2a/Q10d 等有明确签署，其 R2 提案 Reviewer `PASS_WITH_DISCLOSURE`；但 Q10c 明确附 IQ-10/IQ-22 前置条件，且文件保留 `product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED`。

### 备选方案

| 选项 | 内容 | 影响 |
|---|---|---|
| **Option G1（先补齐登记表签署与 Reviewer 验收）** | 由授权文档维护人补齐 `DECISION_REGISTER.md` 相关行的裁定、签署与独立 Reviewer 验收（Agent 不代填）；未补齐前严格按该文件规定，不引用其作为契约冻结或生产实现依据。 | 治理最严谨、无歧义；周期依赖 Reviewer 与签署人排期。 |
| **Option G2（Owner 出具书面效力确认清单）** | Owner 签署一份明确的“实施依据决策文件清单与效力顺序”，逐项列明：哪些文件/条款立即有效（如 2026-12-24 已 `SIGNED` 的 Q3a/Q2a/Q10d 等）、哪些登记裁定视为已获 Owner 确认但注明 Reviewer `PENDING` 披露、IQ-01/02/13 与当前架构的适用优先级，以及旧文档（候选 §8、I-1/B-2 简报）一律被取代。 | 快速消除执行歧义；需 Reviewer 复核该效力清单是否满足后续冻结要求（特别是若选候选 v1，IQ-09 等 Phase 0 阻断仍不能跳过）。 |
| **Option G3（混合）** | 对安全/认证已 `SIGNED` 决策直接确认效力（G2 方式）；对 Phase 0 契约冻结相关的 IQ-05/09/15 严格走 G1 补齐签署与冻结。 | 兼顾安全参数既定事实与 Phase 0 契约冻结纪律。 |

### Owner 签署块

```text
Decision ID: OD-WPA-15
Decision: [ ] Option G1   [ ] Option G2   [x] Option G3   [ ] 其他
若选 G2/G3：请附或确认“实施依据决策文件效力顺序清单”（可另附文件并在此写文件名/哈希）：
本次裁定明确：已签署的安全决策按其有效范围作为治理依据；Phase 0 的 IQ-05、IQ-09、IQ-15 仍须补齐签署并通过 Reviewer 验收（效力顺序清单文件与哈希未在本次裁定中另行指定，待后续按本裁定整理时提交）
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 11 条）：“OD-WPA-15：接受 G3 混合方案。已签署的安全决策按其有效范围作为治理依据；Phase 0 的 IQ-05、IQ-09、IQ-15 仍须补齐签署并通过 Reviewer 验收。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。该裁定仅确定治理路径，不代填任何 IQ 签署列或 Reviewer 验收列；IQ-05/09/15 仍 `OPEN`、`EC-DSB-02` 未取得，`CQ-22` 仍 `OPEN`（P1 治理门禁）、`CQ-02` 条件已触发仍 `UNMET`。
