# WP-A3 产品身份与定位规则决策（WPA_PRODUCT_IDENTITY_DECISIONS）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 固定输入基线 | WO-03 提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2`（`CONTRACT_OPEN_QUESTIONS.md` SHA-256 `a908f017a289f2cf14070aa98555c3e6e70ff8d27f9ba8b95dbc6c8de66343c0`）；站点 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 本文件主责决策项 | `OD-WPA-05`、`OD-WPA-06`、`OD-WPA-07`、`OD-WPA-08`、`OD-WPA-09`（完整签署块仅在本文件出现一次） |
| CQ 覆盖 | **CQ-05、CQ-06、CQ-07、CQ-08、CQ-10** 主责；**CQ-09** 枚举模型对照主表在 `WPA_UPSTREAM_CONTRACT_DECISION.md` §5（本文件通过 `OD-WPA-09` 覆盖其“单枚举时公开准入规则”部分，不另建第二套映射表） |
| 安全红线 | **严禁伪造 `synthetic=true` 绕过发布策略**；真实数据 `synthetic` 恒为 `false`；未发布/身份不合规/已撤回数据绝不公开；`document_id` 不出现在站点公开输出。 |

---

## 1. 四类标识符的已知事实与待确认关系（CQ-05 背景）

| 标识 | 出处与当前证据含义 | 已知规则 | 未决问题（需 `EC-DSB-05`） |
|---|---|---|---|
| `document_id` | v4 读取入参及返回字段；Ds Bit `product_documents` / `pending_product_records` 文档标识 | 非空 string；**仅是来源文档标识，不是产品身份**；站点公开响应当前不输出 `document_id`；候选 v1 规定不得出现在产品路由 | 同一 `document_id` 跨两表同时存在时 RS 抛 `ProductReadAmbiguityError` → 空体 500；文档版本更新时 `document_id` 是否变化未确认 |
| `uid` | v4 200 字段（`string\|null`） | 双 `identity_status` 均 `CONFIRMED` 时非空，否则与 `pbk1` 同时 `null`；IQ-01 废弃 `doc-id` 作跨系统主键、改 `MPN + Brand` | `uid` 的生命周期（跨文档版本是否稳定？是否与 `product_business_key` 一一对应？）未书面确认 |
| `pbk1` | v4 200 字段（`string\|null`） | 与 `uid` 同空同非空；名称前缀 `pbk1` 与候选 `pbk1_<sha256>` 编码样式相近但**未证明等价** | `pbk1` 是否就是 `product_business_key`（含 `pbk1_` 前缀格式）？算法与输入串（是否 `MPN-NORM-v1` 的 `brand_norm` + `mpn_norm`）未固定 |
| `product_business_key` | 候选 v1 顶层主键（如 `ProductRef.product_business_key`、`GET /products/{product_business_key}`） | IQ-01 唯一键为 `(mpn_norm, brand_norm)`；候选 `ProductBusinessKey` 编码（`pbk1_<sha256>`）在 `DECISION_REGISTER.md` §2.1 被明确列为**“不在裁定内”的设计待定项** | 编码规范正式版、稳定性（MPN 修正或 Brand 改名时是否变）、与 v4 `uid`/`pbk1` 映射关系 |

**已登记 IQ-01 方向（注意 CQ-22 签署披露）**：
- 同一 `mpn_norm` 对应多个 `brand_norm` → **多个独立产品身份**（各自独立公开、不得串详情）。
- 同一 `(mpn_norm, brand_norm)` 对应多个来源文档 → **可关联同一产品业务身份，不生成多个产品身份**。
- 禁止各模块各自实现 MPN 清洗，统一版本化 `MpnNormalizer`。
- 披露：IQ-01 在 `DECISION_REGISTER.md` v1.3 §2.4 中签署列为“待签署”、Reviewer 验收 `PENDING`（治理效力由 `OD-WPA-15` 裁定）。

---

## 2. 决策简报 OD-WPA-05：详情定位键与公开详情 URL 方案

- **决策编号**：`OD-WPA-05`
- **关联 CQ**：CQ-05（`P0`）
- **当前状态**：`OWNER_SIGNED`（2026-12-26，Option D1：`mpn + brand` 参数定位；多 Brand 返回候选；保留旧链接兼容要求；见下方签署块记录）
- **前置外部确认**：`EC-DSB-05`（键编码与等价关系书面确认）——外部确认回答“键是什么”，本决策回答“站点 URL 与详情定位怎么用”。

### 核心矛盾
站点当前详情是 `GET /api/v1/models/<mpn>`（内部 `findPublicByMpn(string $mpn)`），`ProductLocator` 只按 `identity->mpnText` 匹配、**完全不看 Brand**。若两个不同 Brand 有相同 `mpn_norm`（IQ-01 明确这是两个独立产品），单靠 `mpn` 必然无法唯一确定详情。

### 备选方案

| 选项 | 详情 URL 与定位方式 | 内部解析链路 | 优点 | 代价 / 对 `fd25ab5` 的影响 |
|---|---|---|---|---|
| **Option D1：MPN + Brand 双参数定位** | 保留 `/api/v1/models/<mpn>` 但要求携带明确品牌参数（如 `?brand=<brand_slug 或 brand_norm>`），规范化后形成 `(mpn_norm, brand_norm)` → `product_business_key` | 上游搜索接口按 `mpn`（exact）+ `brand` 查唯一 `product_business_key` → 拉详情；无 `brand` 参数且命中多个品牌时返回明确的“需选择品牌”消歧响应（如 300 多选列表或 409/400 业务码，具体对外码见 `OD-WPA-10`） | 键语义与 IQ-01 完全一致；旧单 MPN 链接仍可访问（多结果时给品牌列表页） | 需修改 `ModelController`/`findPublicByMpn` 签名或查询结构（后续 WP-C 实施，不在本工单改代码）；需处理品牌 slug↔`brand_norm` 映射 |
| **Option D2：品牌与型号组合路径 / slug 定位** | 详情 URL 改为带品牌段的规范路径（如 `/models/{brandSlug}/{mpn}` 或 SEO slug），API 内部携带 `(mpn, brand)` 或业务键 | 同 D1，品牌段先经映射表转 `brand_norm` | SEO 友好、无查询参数歧义 | 前端路由、Next.js `client.ts` 与已有链接重定向需同步改 |
| **Option D3：仅保留单 MPN URL，约定“唯一默认品牌/首文档”兜底** | 同 MPN 多 Brand 时自动挑一个 | 任选一个 | 实现表面简单 | **不推荐**：违反 IQ-01“不同 Brand 是独立产品”，会造成张冠李戴、错价/错参展示，安全与商业风险高 |
| **Option D4：公开定位直接用 `product_business_key`** | 详情 API 按 `product_business_key` 查询（URL 可保留可读 MPN 外观但内部跳转业务键链接） | 前端列表项携带 `product_business_key`，详情直接按业务键查上游（前提是上游支持该接口） | 定位最精确，彻底消除 MPN 规范化差异 | 若选纯 v4（U1），上游根本没有 `product_business_key` 路由（候选 v1 才有），需与 `OD-WPA-03` 一致；对 SEO 裸 MPN 入口仍需一次 MPN→key 解析 |

### Owner 签署块

```text
Decision ID: OD-WPA-05
Decision: [x] Option D1（mpn + brand 参数）   [ ] Option D2（品牌段路径/slug）   [ ] Option D4（业务键定位）   [ ] Option D3   [ ] 其他
无 brand 参数且命中多个 Brand 时的站点行为： [x] 返回品牌候选列表（HTTP 码建议 200 特定 type 或 409，结合 OD-WPA-10 定） [ ] 其他：____
旧 /models/{mpn} 链接兼容策略（重定向 / 候选页 / 404）：保留旧链接兼容要求（Owner 裁定“并保留旧链接兼容要求”；具体重定向/候选页形态由后续实施工单在满足旧链接兼容的前提下设计，本次未指定单一形态）
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 1 条）：“OD-WPA-05：接受 D1。详情定位采用 `mpn + brand` 参数；多 Brand 情形返回候选，并保留旧链接兼容要求。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写；WP-A packet 原固定基线 `2c59ddb` 亦不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。该裁定仅确定详情定位键与公开 URL 方向，不代表 `EC-DSB-05` 键关系已确认，也不授权真实 Provider 编码或路由修改；`CQ-05` 仍 `UNMET`（`O` 具备、缺 `E`）。

---

## 3. 决策简报 OD-WPA-06：MPN 规范化规则统一

- **决策编号**：`OD-WPA-06`
- **关联 CQ**：CQ-06（`P0`）
- **当前状态**：`OWNER_SIGNED`（2026-12-26，Option N1：采用 `EC-DSB-06` 规范、单一版本化实现、保留 `mpn_raw`；见下方签署块记录）
- **前置外部确认**：`EC-DSB-06`（Ds Bit 发布 `MpnNormalizer` 正式规范文档、版本号 `MPN-NORM-v1` 或确认版本与测试向量）

### 差距与规则要求
- 当前 `fd25ab5` `ProductLocator::normalizeMpn` 仅为 `strtoupper(trim($mpn))`：不处理内部连续空白、全角/半角连接符（`-` / `－` / `‐`）、`/`、`+`、后缀分隔符或 Unicode NFKC。
- IQ-01 要求 `MpnNormalizer` 规范明确：首尾与内部空白、大小写、连接符、Unicode 归一、空值/非法值/冲突处理、原始 MPN（`mpn_raw`）保留，并带 `normalizer_version`（v4 八字段中也强制含 `normalizer_version`）。

### 备选方案

| 选项 | 内容 | 评价 |
|---|---|---|
| **Option N1（推荐方向）：上游定义、站点单一实现复用** | 由 Ds Bit 书面发布 `MpnNormalizer` 正式规范与测试向量（`EC-DSB-06`）；站点在适配层只保留**一个版本化 Normalizer 实现**（带版本常量与向量单元测试），所有查询键、缓存 key、身份匹配统一调用它，同时保留原始输入用于展示/日志（日志仍遵守脱敏白名单）。 | 符合 IQ-01“禁止各模块各自清洗”；能保证 `mpn_norm` 与上游逐字一致。 |
| Option N2：站点继续用 `strtoupper(trim())`，仅查上游时由上游忽略差异 | 站点不升级规范化 | 与 IQ-01 冲突，且缓存 key、多 Brand 去重与上游 `mpn_norm` 不一致，易产生重复或漏配，不建议。 |

**实施约束**：若上游在 `normalizer_version` 升级规则，站点缓存 key 必须纳入 `normalizer_version`（或随版本失效），旧版本规范化结果不得与新版本混用。

### Owner 签署块

```text
Decision ID: OD-WPA-06
Decision: [x] Option N1（采用 EC-DSB-06 书面规范，统一实现并保留 mpn_raw）   [ ] Option N2   [ ] 其他
非法/空 MPN 输入的处理边界（如不参与查询、返回 400）：本次裁定未单独指定，保留待 `EC-DSB-06` 书面规范与后续实施工单明确（不作为已决事项）
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 2 条）：“OD-WPA-06：接受 N1。采用 `EC-DSB-06` 规范，实行单一版本化实现，并保留 `mpn_raw`。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。`EC-DSB-06` 正式规范与测试向量尚未取得，`CQ-06` 仍 `UNMET`（`O` 具备、缺 `E`）。

---

## 4. 决策简报 OD-WPA-07：多文档消歧规则与 `ProductLocator` 规则修订授权

- **决策编号**：`OD-WPA-07`
- **关联 CQ**：CQ-07（`P0`）
- **当前状态**：`OWNER_SIGNED`（2026-12-26，接受情形 1～4 处理原则 + 无可靠上游权威排序依据时不自动选定主文档 + 同意后续修订 SYN-012 相关规划文档；见下方签署块记录）
- **前置外部确认**：`EC-DSB-05`（上游对同一 `(mpn_norm, brand_norm)` 共享 `uid/pbk1` 的保证、跨表冲突行为）

### 直接冲突说明（Reviewer 重点复核项）
- `fd25ab5` 的 `ProductLocator` 与 `ProjectionBackedProductRepository`：对同一规范化 MPN 统计不同 `document_id` 个数，`>1` 则**整组剔除**（`ambiguous_document`），SYN-012 测试断言两个不同 `document_id` 的详情都 404；且 Mock SYN-012-A/B 把 `uid/pbk1` 也设成不同值，未覆盖“同 `uid/pbk1`、不同 `document_id`”的真实主场景。
- IQ-01 方向：同一 `(mpn_norm, brand_norm)` 多个来源文档**可关联同一产品身份**。若真实上游对同一产品多份数据手册给出相同 `uid/pbk1`（或同一 `product_business_key`），现有 `ProductLocator` 会把**正常商品全部误杀为 404**（WO-03 RK-03）。
- 注意：变更该规则等于**修改已验收基线 `fd25ab5` 的安全测试预期**，必须 Owner 明确授权（且只在后续获批实施工单中改代码，本工单不改）。

### 备选方案（同产品多文档 vs 真歧义）

| 情形 | 建议规则（供 Owner 裁定） | 备选保守规则 |
|---|---|---|
| **情形 1：多个 `document_id` 具有相同产品业务键（同 `uid/pbk1` 或同 `product_business_key`），且 `mpn_norm`/`brand_norm` 一致** | 视为**同一产品的多份来源文档**，不触发 `ambiguous_document` 剔除。详情主数据源选取优先级：① 上游显式标记的主文档/最新有效发布版本；② 若无标记，按 `document_version`（语义版本可比时）或上游 `updated_at` 最新者，平局时按 `document_id` 字典序确定性兜底并记录非阻断告警指标；其余文档可作为附加文档列表（若展示字段允许） | 不合并，固定取上游返回的第一条（确定性依赖上游排序稳定性，需上游保证） |
| **情形 2：同一 `(mpn_norm, brand_norm)` 对应多个不同的产品业务键 / 不同 `uid`** | 判定为**真身份歧义（`ambiguous_identity`）**，fail-closed **整组不公开**并触发高优告警（人工数据治理介入） | 仅详情不公开（搜索也不展示），与现有“整组剔除”安全强度一致 |
| **情形 3：同 `mpn` 不同 `brand_norm`** | 不是“多文档歧义”，而是 IQ-01 规定的**两个独立产品**，按 `OD-WPA-05` 的 Brand 定位规则分别定位 | 若 URL 未带 Brand 且命中多个 Brand，走 `OD-WPA-05` 消歧分支，不得随机取一个 |
| **情形 4：上游单 `document_id` 跨表（`product_documents` 与 `pending_product_records`）冲突返回空体 500** | 属**上游内部数据异常**，Morrishk 按上游故障处理（503 `50301` fail-closed、不缓存负面、不刷 Token、告警），**绝不公开任一来源** | 同左（此项无业务歧义裁量空间，只需确认上游修复与避免跨表重复） |

### Owner 签署块

```text
Decision ID: OD-WPA-07
Decision（对上述情形 1～4 的规则确认）：
情形 1（同业务键多 document_id）：[x] 按建议优先级选主文档并保留其余文档关联   [ ] 固定取首条（上游须保证排序）   [ ] 其他：____
  Owner 附加限制（2026-12-26）：无可靠上游权威排序依据时，不自动选定主文档（不采用 document_id 字典序作为自动选定主文档的兜底；保留多文档关联但暂不选定主文档，待上游补充权威排序规则或 Owner 明确接受展示风险后再决定）
情形 2（同 mpn_norm+brand_norm 不同业务键）：[x] 整组 fail-closed 不公开并告警（详情/搜索均不公开）
情形 3（同 MPN 不同 Brand）：[x] 视为独立产品按 OD-WPA-05 定位
情形 4（上游跨表冲突空体 500）：[x] 按上游 5xx 故障 fail-closed（50301），不公开
授权在后续获批实施工单中修订 ProductLocator 与 SYN-012 测试预期：
  [x] 批准上述修订方向   [ ] 暂不批准（保持剔除，但须接受正常产品可能 404 的后果）
  （Owner 裁定原文：“同意后续按本决定修订 SYN-012 相关规划文档。此项不构成上游数据修改或实施授权。”）
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 3 条）：“OD-WPA-07：接受情形 1～4 的处理原则。无可靠上游权威排序依据时，不自动选定主文档；同意后续按本决定修订 SYN-012 相关规划文档。此项不构成上游数据修改或实施授权。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。该裁定仅确定多文档消歧规则方向与后续文档修订方向，不构成上游数据修改、真实 Provider 编码或实施授权；`EC-DSB-05` 未取得，`CQ-07` 仍 `UNMET`（`O` 具备、缺 `E`）。

---

## 5. 决策简报 OD-WPA-08：展示与商业字段权威来源及价格库存策略

- **决策编号**：`OD-WPA-08`
- **关联 CQ**：CQ-08（`P0`）、关联 CQ-17（分类参数种子）
- **当前状态**：`OWNER_SIGNED`（2026-12-26，Option B1：首期纯询价制，不展示未经确认的价格和库存，不使用 Mock 或虚构数据补齐；见下方签署块记录）
- **配套确认**：`EC-DSB-07`（上游可提供字段清单与 `technical`/`documents` schema）、`EC-PM-01`（参数/分类种子）、`EC-DSB-13`（分类治理）

### 逐字段来源现状与候选映射（完整字段级矩阵另见 `WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md`）

| 字段组 | v4 是否提供 | 候选 v1 是否提供 | 当前缺口结论 |
|---|---|---|---|
| `brand` 展示名 / 品牌 id / slug | 有 `brand` 字符串 | 有 `brand_raw`/`brand_norm`；无品牌 `id`/`slug` 对象 | 品牌展示 slug/品牌库需 Morrishk 侧映射表或上游扩展 |
| `mpn` / `normalizer_version` / `document_version` | 有 `mpn`、`normalizer_version`、`document_version` | 有 `mpn_raw`/`mpn_norm`/`normalizer_version`；`data_version` | `document_version` 在候选中的对应字段需 `EC-DSB-07` 明确 |
| 描述 `description`、SEO `slug` | 无 | **无** | 上游候选未定义，需指定来源（人工/ERP/本地编辑库）或允许为空规则 |
| 价格 `price`、库存 `stock`（qty/status）、商业状态 `inquiry_only` | 无 | **无** | **上游完全没有价格与库存**，必须 Owner 拍板商业模式 |
| 分类 `category`（slug/id/名称） | 无 | `categories` + taxonomy/category 接口（ID 与站点 slug 不共享） | 需 Morrishk 维护业务导航映射表（IQ-02）+ PM 种子 |
| 参数 `params` / `technical` | 无 | `technical`（`parameter_id, name, category, verification_status ∈ {VERIFIED, AUDITED}` 等） | 需确定参数 `code`/单位字典（依赖 PM 种子），以及是否只展示 `VERIFIED` |
| 文档 `documents`、`docs_state`、图片 `image_url`、`rohs`、`series`、`mount_type`、`alternatives` | 仅文档概念无 URL 列表字段 | 有 `documents`；其余站点展示字段**未在候选 `Product` required 中定义** | 逐项需 `EC-DSB-07` 确认可提供字段，未提供者标“无来源”并定义站点空态 |

### 价格与库存商业模式备选（`OD-WPA-08` 核心）

| 选项 | 规则 | 对前端/搜索的影响 |
|---|---|---|
| **Option B1：纯询价制（`inquiry_only`）** | 本阶段不接价格库存源，所有真实产品 `stock` 统一为明确的“询价/需确认库存”状态（不伪造 `qty=100` 或 `in_stock`！），不输出 `price`，`inquiry_only=true`，引导提交 `POST /api/v1/inquiries` | 最安全、最快摆脱商业假数据；前端价格/库存筛选与价格排序下线（与 `OD-WPA-04` 联动）。 |
| Option B2：接 Morrishk 本地商业库 / ERP | 价格与库存来自 Owner 指定的 ERP/本地业务表（非 Ds Bit 身份接口），通过 `product_business_key` 或映射键关联 | 需要 ERP/DB 集成接口文档与授权；库存同步频率与超卖免责文案需定义。 |
| Option B3：要求 Ds Bit 扩展价格库存字段并冻结 | 依赖 Ds Bit 新开发商业数据源 | Ds Bit 当前契约与代码均无此数据源证据，排期不可控（需 `EC-DSB-07` 明确回复是否可提供）。 |

### Owner 签署块

```text
Decision ID: OD-WPA-08
商业模式选择：[x] Option B1（统一询价制 inquiry_only，不展示价格，库存不伪造）   [ ] Option B2（接本地/ERP，注明来源系统与接口文档位置：______）   [ ] Option B3（要求 Ds Bit 扩展，以 EC-DSB-07 回复为准）
各展示字段真源确认方式：[ ] 批准采用《WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md》§3 最终选定列（Owner 在该表选定后签字/指令确认）  [ ] 另附字段映射裁定文件：______
  （本次裁定未逐项指定展示字段真源选定列，保留待 Owner 逐字段确认/以 `EC-DSB-07` 回复为依据回填；不得由 B1 推定为已选定）
synthetic 与 data_source 语义：[x] 真实数据 synthetic 恒 false；data_source 明确标识真实来源（如 dsbit_product_read 或上游最终名），前端/JSON-LD 不显示“合成”标记（依据裁定“不使用 Mock 或虚构数据补齐”）
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 4 条）：“OD-WPA-08：接受 B1。首期采用纯询价制，不展示未经确认的价格和库存，不使用 Mock 或虚构数据补齐。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。`EC-DSB-07`/`EC-PM-01` 未取得、展示字段真源选定列未逐项确认，`CQ-08` 仍 `UNMET`（`O` 部分具备、缺 `E`）。

---

## 6. 决策简报 OD-WPA-09：真实发布公开策略与最小 Scope 原则

- **决策编号**：`OD-WPA-09`
- **关联 CQ**：CQ-10（`P0`）、关联 CQ-09（若采用单枚举模型时的准入规则）、CQ-18（Scope 最小权限）
- **当前状态**：`OWNER_SIGNED`（2026-12-26，Option P1：三重门 + 纵深二次过滤；公开枚举仅 `CONFIRMED`；scope 按公开读取最小必要原则；见下方签署块记录）
- **配套外部确认**：`EC-DSB-07`（发布状态枚举收敛、`release`/`gates` 定义）、`EC-DSB-10`（RS scope 全集）

### 背景
- `SyntheticPublicationPolicy` 只放行 `synthetic === true` 双重为真 + 技术准入 + `display.status ∈ {active, inquiry_only}` + `mpn/slug` 非空，且明确声明不实现真实产品发布策略。
- 若为了过闸门把真实数据 `synthetic` 硬编码为 `true`，既违反真实数据语义又破坏审计与前端“合成数据”提示（WO-03 RK-02）。
- 候选三套发布命名空间：`VisibleState`（`DRAFT/IN_REVIEW/RELEASED/WITHDRAWN`）、`release_state`（`RELEASED/REVOKED/PENDING`）、`/status` 的 `gates`（未冻结细节）。
- 候选 `40302 PRODUCT_NOT_RELEASED` 可能泄露资源存在性；`/status` 需要 `product.publish.read` 管理向 scope。

### 真实发布公开策略备选方案

| 选项 | 上游过滤 + 站点纵深二次过滤规则 | 优点 | 风险与控制 |
|---|---|---|---|
| **Option P1（推荐方向）：白名单发布态 + 身份准入 + 非撤回三重门** | 公开条件**同时满足**：① 上游发布字段（经 `EC-DSB-07` 收敛的唯一权威字段）明确等于 `RELEASED`（或 Owner 书面指定的唯一公开值）；② 身份准入通过（若 v4 模型：过 `DsBitIdentitySnapshot` + `IdentityAdmissibilityPolicy` 与双确认规则；若单枚举模型：见下方签署勾选项，默认建议仅 `CONFIRMED`）；③ 未收到撤回标记/撤回流事件。请求参数固定 `release_state=RELEASED`、`include_unreleased=false`（若选候选搜索）。**纵深防御**：即便上游误返非 `RELEASED` 数据，站点映射层也必须二次检查并剔除/拒绝，绝不信任上游单方过滤。 | 明确、可测试（对应 T1/T4/T5 越权与误返测试）；`synthetic` 与发布解耦。 | 依赖 `EC-DSB-07` 明确唯一权威发布字段；若上游字段语义模糊则不得实施。 |
| Option P2：依赖上游接口默认只返公开数据，站点不二次校验发布态 | 站点只校验字段类型 | 客户端简单 | **不建议**：上游参数或映射一旦出错，未发布数据直接泄露公网，违反纵深防御。 |

**最小 Scope 原则（联动 `OD-WPA-09` 与 CQ-18）**：
- Morrishk 公开前台 Client 默认只申请读取公开数据必需的 scope（如 `product.read`；若分类接口独立校验 `product.category.read` 且站点保留分类功能，则把 `product.category.read` 列入最小集合候选——最终精确集合以 `EC-DSB-10` RS 校验表 + Owner 安全批准为准）。
- **不授予**前台 Client `product.publish.read`（未发布状态管理读）、未使用的 `product.version.read`、`product.evidence.read`/`evidence.read`（除非 Owner 明确确认前台展示证据链必需）。
- Keycloak 配置 `Full Scope Allowed=false`，未使用的 Optional scope 不分配；Token 请求显式带 `scope=<最小集合>`（本地 KC-07 实测：Optional scope 不显式请求不会进 Token，会触发 403(a)）。

### Owner 签署块

```text
Decision ID: OD-WPA-09
Decision: [x] Option P1（白名单发布态 + 身份准入 + 非撤回三重门 + 站点纵深二次过滤）   [ ] Option P2   [ ] 其他
唯一公开上游发布态取值（与 EC-DSB-07 对齐后填）：本次裁定未预填，待 `EC-DSB-07` 书面确认唯一权威发布字段与取值后对齐填写（不得臆造）
若最终采用候选单枚举 IdentityState：允许公开的值
  [x] 仅 CONFIRMED（安全默认建议）   [ ] CONFIRMED + 其他（明确列出：______，须说明理由）
最小 Scope 授权原则确认：
  [x] 仅授公开读取必需 scope（不授 product.publish.read 等管理读 scope；精确字符串以 EC-DSB-10 为准并经 Owner/安全批准）
synthetic 与展示规则：[x] 真实模式 synthetic 恒 false；禁止为通过任何策略伪造 true；前端/JSON-LD 按真实数据输出
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 5 条）：“OD-WPA-09：接受 P1。采用三重门及纵深二次过滤；公开枚举仅允许 `CONFIRMED`；scope 按公开读取的最小必要原则配置。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。`EC-DSB-07`/`EC-DSB-10`/`EC-OPS-04` 未取得，`CQ-09`/`CQ-10`/`CQ-18` 仍 `UNMET`（`O` 部分具备、缺 `E`）。
