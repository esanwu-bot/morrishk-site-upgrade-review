# WP-A3 产品数据权威来源矩阵（WPA_PRODUCT_DATA_AUTHORITY_MATRIX）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 固定输入基线 | WO-03 提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2`（`REAL_PROVIDER_GAP_ANALYSIS.md` SHA-256 `979ac65aa4d33015a1a33e6cb1fef53dd77754bcc6becf76e3d8a0658aa3c2a3`；`DSBIT_INTERFACE_CONTRACT_MATRIX.md` SHA-256 `48aca927…`）；站点 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 配套 Owner 决策 | `OD-WPA-05`（定位键/URL）、`OD-WPA-06`（MPN 规范化）、`OD-WPA-07`（多文档）、`OD-WPA-08`（商业字段/商业模式，完整签署块在 `WPA_PRODUCT_IDENTITY_DECISIONS.md`）、`OD-WPA-09`（真实发布闸门）、`OD-WPA-04`（搜索字段取舍） |
| 配套外部确认 | `EC-DSB-05`、`EC-DSB-06`、`EC-DSB-07`（Ds Bit 可提供字段与 Schema）、`EC-PM-01`（PM 参数/分类种子与命名）、`EC-DSB-13`（分类治理与接口） |
| 当前生效状态 | 本矩阵中的“建议权威来源”**仅供 Owner 选定参考，当前均未生效**。凡标注“未确认/缺失来源”的字段，在来源书面确认前不得在代码中硬编码模拟值填充。 |

---

## 1. 展示模型基线（`fd25ab5` 实际输出字段精确核对）

`ProductView::toSummary()` 输出键：
`mpn, slug, description, brand, package, stock, status`，外加条件键（`category` 非 null 才输出；`price` 仅在非 `inquiry_only` 且有 price 时输出）与恒保留键 `document_version`（取 `$this->identity->documentVersion`）。
`toDetail()` 在 `toSummary()` 基础上追加：
`series, mount_type, rohs, image_url, params, documents, docs_state, alternatives, updated_at`（`updated_at` 取本地 `fetchedAt`）。
**任何出口均不输出 `document_id`。** 内部 `MorrishkDisplayData` 默认值为 `synthetic=false`（Mock 层包装再设 `true`）、`rohs='unknown'`，`docs_state` 非 `available` 归一为 `missing`；其字段多用 `(string)`/`(array)` 弱类型强转（真实接入时必须改为严格类型校验，不能沿用弱强转掩盖上游结构错误）。

---

## 2. 内部身份与发布闸门字段权威矩阵（不直接等同于公开输出键，但决定公开合法性）

| 内部属性 / 键 | 类型与约束 | v4 来源字段 | 候选 v1 来源字段 | 推荐权威来源与处理规则（待 Owner 批准） | 上游未提供/冲突时行为 | 刷新与一致性要求 | Owner 选定（待填） |
|---|---|---|---|---|---|---|---|
| 产品业务身份键 `business_key` | 非空 string（候选 `product_business_key` 或 v4 等价键） | 候选无此名；v4 用 `uid`/`pbk1`（双 CONFIRMED 非空） | `product_business_key`（顶层必填） | 若 `OD-WPA-03` 选 U2 → `product_business_key`；选 U1 → 由 `EC-DSB-05` 确认的 `uid`/`pbk1` 权威键。**`document_id` 不得充当产品业务键** | 双非空不变量不满足或键缺失 → 该行身份拒绝（不公开） | 与 `normalizer_version` 绑定；键算法变更须版本化 | 待 `OD-WPA-05` / `EC-DSB-05` |
| `document_id`（仅内部追踪） | 非空 string | `document_id` | 若候选详情含 `documents` 子项 ID，以 `EC-DSB-07` 确认为准 | 仅内部缓存失效追踪/审计索引，**不出现在公开 JSON/URL** | 缺失不直接等同无产品，但影响按文档失效精度 | 与缓存内部索引绑定 | 待 `EC-DSB-05/07` |
| `identity_status` / `identity_state` | 结构依契约选型 | `identity_status.brand_status` + `mpn_status` | `identity_state` 单枚举 | 唯一模型按 `WPA_UPSTREAM_CONTRACT_DECISION.md` §5 + `EC-DSB-07` 选定；转换表必须书面冻结 | 未知枚举值 → 拒绝该行（fail-closed），不默认公开 | 每次响应逐行校验 | 待 `EC-DSB-07` |
| `normalizer_version` | 非空 string（v4 恒键） | `normalizer_version` | `Identity.normalizer_version` | 上游返回值原样保留并校验与站点 Normalizer 版本兼容 | 缺失或版本不受支持 → 协议拒绝（不公开或走显式版本兼容表） | 版本变更触发缓存命名空间隔离 | 待 `EC-DSB-06` |
| 发布状态权威字段 | 枚举（以 `EC-DSB-07` 收敛为准） | **v4 无发布字段**（禁 `lifecycle_status`） | `release.release_state` / `release.visible_state` / `/status` `gates`（三者命名不一致） | `OD-WPA-09` 选定的**唯一权威字段**，其他字段仅作一致性交叉校验（若两处冲突，取更严格不公开） | 无已确认发布字段且采用 U1 纯 v4 → **不得直接公开**，除非 Owner 给出不依赖发布字段的替代公开授权规则 | 实时或受撤回 SLA 约束 | 待 `OD-WPA-09` / `EC-DSB-07` |
| `synthetic`（内部标识） | bool，真实恒 `false` | 无此字段（站点侧固定置 `false`） | 无此字段（站点侧固定置 `false`） | **由 Morrishk 运行时模式硬编码决定**：真实模式恒 `false`，绝不由上游或映射器设置成 `true` | 任何真实记录 `synthetic=true` 视为代码缺陷阻断上线（T5-S08 测试） | 不可变 | 待 `OD-WPA-08` / `OD-WPA-09` 确认原则 |
| `data_source`（API 响应附加标识） | string（站点响应包装字段，非上游字段） | 站点内部标识 | 站点内部标识 | 真实 Provider 建议值：`dsbit_product_read`（或 Owner 按最终契约命名的固定常量）；Mock 保持 `mock` | 缺失不得推断为 mock | 与 provider 配置一致 | 待 `OD-WPA-08` |

---

## 3. 公开输出字段逐字段权威矩阵（对应 `OD-WPA-08` 签署项）

> 列说明：“推荐来源”为 Agent 基于契约能力的建议（**未生效**）；“Owner 选定”列由 Owner 签署或指令确认后由执行方如实回填（回填产生新提交）。

| 公开字段 | 类型 / 空值规则（参考 `fd25ab5`） | v4 提供情况 | 候选 v1 提供情况 | 推荐权威来源与映射规则（未生效） | 空值 / 上游未提供时的安全默认（不得伪造） | 刷新 / 同步要求建议 | Owner 选定（待填） |
|---|---|---|---|---|---|---|---|
| `mpn` | string 非空（展示型号） | `mpn`（原始还是规范化展示形式以 v4 字典与 `EC-DSB-05` 确认为准） | `identity.mpn_raw` / `mpn_norm` | 展示用 `mpn_raw`（保留原始后缀书写），检索/索引用 `mpn_norm`；若 v4 的 `mpn` 已是规范化值需 Ds Bit 确认展示还原规则 | 空串 → 技术准入失败不公开 | 随产品发布版本更新 | 待填 |
| `slug` | string 非空（当前发布策略要求非空） | 无 | **无** | 由 Morrishk 本地维护 SEO slug（基于 `brand_slug + mpn_norm` 规则生成并去重，或本地编辑后台指定），**不用上游未提供字段硬凑**；若采用 `OD-WPA-05` D4 无 slug URL 方案，可调整该字段必要性（需 Owner 确认） | 若无 slug 来源且发布规则仍强制非空 → 不公开；或 Owner 修订公开必填规则允许由 `mpn` 派生只读展示 | 一旦生成保持稳定，避免 SEO 死链；变更保留旧 slug 301/映射 | 待填 |
| `description` | string（当前展示文案） | 无 | **无直接 SEO 描述字段**（`technical` 是参数非营销文案） | 来源候选：Morrishk 本地文案库/人工维护，或 `EC-DSB-07` 确认上游是否可提供简介字段 | 上游与本地均无 → 输出空串或省略规则（需 Owner 确认前端模板是否容忍空文案），**禁止从 Mock 模板复制假描述** | 文案修改走 Morrishk 侧审核 | 待填 |
| `brand` | 对象（含展示名/slug 等，具体结构以 `ProductView` 序列化为准） | `brand`（string 名称） | `brand_raw`、`brand_norm`（无 `id`/`slug`） | 展示名用上游 `brand`/`brand_raw`；品牌 `slug`/内部品牌 id 由 **Morrishk 品牌映射表**（`brand_norm` → 站点品牌资料）维护（遵循 IQ-02 业务数据不共享上游内部 ID 原则） | 映射表无该品牌 → 可展示纯文本名，但 `slug` 缺失时不得编造链接；无法形成有效详情定位则不公开 | 品牌映射表版本化管理 | 待填 |
| `category`（条件键） | object/null（`id`/`slug`/名称等） | 无 | `categories` + `/taxonomies/{id}/categories`（`taxonomy_id`/`category_id`） | 按 IQ-02：Ds Bit 技术分类与 Morrishk 业务导航分类 **ID 不共享**；由 **Morrishk 维护映射表** `category_id（技术）→ 业务导航 category.slug`，业务导航树归 Morrishk。PM 种子与 IQ-03/04/05/16 见 `EC-PM-01`/`EC-DSB-13` | 无映射或技术分类未发布/停用时，业务导航不挂接或归入明确的“未分类/其他”（由 Owner 定），不得伪造 `analog-ics` | 分类映射随发布审核更新；`IQ-05` 停用/合并窗口需触发站点缓存刷新 | 待填 |
| `package` | string / null | 无 | 可能来自 `technical` 中封装参数（候选参数 code 未定，PM 候选名 `Package`） | 上游 `technical` 参数中经 PM 正式字典确认的封装参数 `code`（`EC-DSB-07`+`EC-PM-01`） | 上游未提供 → `null` 或“—”（前端兜底），**不填 `SOIC-8`** | 随 `technical` 数据版本刷新 | 待填 |
| `stock` | 对象（`status`/`qty` 等；Mock 为 `in_stock/qty=100`） | 无 | **无 stock 字段** | 取决于 `OD-WPA-08`：选 B1 询价制 → 固定语义为询价/库存需确认（具体枚举值需与前端 `stock` 4 枚举白名单对齐，若前端无“询价库存”枚举则须改前端枚举，不得假填 `in_stock`）；选 B2 → ERP/本地商业库 | 无真实库存源时**绝不输出 `in_stock` 或具体 `qty`** | 若接 ERP：按 ERP 同步频率并标注更新时间；若 B1：静态语义 | 待填（`OD-WPA-08`） |
| `price`（条件键） | USD 金额字符串/对象（Mock 为 `'1.0000'`） | 无 | **无 price 字段** | 仅当 `OD-WPA-08` 选 B2（ERP/本地商业源）或 B3（上游扩展经冻结）且来源已接通时输出；选 B1 询价制则**不输出 `price`** | 无权威价格源 → **省略 `price` 键**（保持与现有“无 price 不输出”兼容），严禁输出 `0` 或 Mock 价 | ERP 价格变更按 SLA 同步 | 待填（`OD-WPA-08`） |
| `status` | 商业/页面展示状态（当前白名单 `active`/`inquiry_only`） | 无直接对应（有 `identity_status`） | 由 `release` 发布态与商业模式共同映射，非直接字段 | 通过 `OD-WPA-09` 公开闸门后：选 B1 询价制 → `inquiry_only`；正常商业在售且库存/价格来源就绪 → `active`（映射规则需写入冻结字典） | 不满足公开闸门 → 不进入公开仓储（不是映射成某个 status 了事） | 随发布/撤回事件失效 | 待填 |
| `document_version` | string\|null（恒保留键） | `document_version`（键恒存在，值可 null） | 候选 `data_version` 与 `document_version` 非同物；以 `EC-DSB-07` 确认为准 | 选 U1 → v4 `document_version`；选 U2 → 按 `EC-DSB-07` 指定字段，不得把记录级 `data_version` 未加说明地冒充文档版本 | null 允许（v4 语义），但缓存与多文档排序不能盲信 null 大小比较 | 随主文档版本更新 | 待填 |
| `series` | string\|null | 无 | 候选 `Product` required 中无；可能在 `technical` | 仅在 `EC-DSB-07` 明确 `technical` 含对应参数或本地系列库提供时映射 | 无来源 → `null` | 随参数更新 | 待填 |
| `mount_type` | string\|null | 无 | 同 `series`（可能为封装/安装方式参数） | 同上，依赖 PM 参数 `code` 字典 | 无来源 → `null` | 随参数更新 | 待填 |
| `rohs` | string（Mock 为 `compliant`，内部默认 `unknown`） | 无 | **未在候选 `Product` required 中定义** | 仅在有权威合规/环保数据源（`EC-DSB-07` 确认或 ERP/本地合规库）时填合规值 | **无来源时必须为 `'unknown'` 或省略，严禁默认 `compliant`**（虚假环保合规声明风险） | 合规声明更新需可追溯 | 待填 |
| `image_url` | string\|null | 无 | 未在 required 中确认（需 `EC-DSB-07`） | 上游媒体库/本地 CDN 已审核图片地址 | 无 → `null`（前端占位图），不引用 Mock 图片 URL | 随产品媒体更新 | 待填 |
| `params` | array（参数名值对） | 无 | `technical`（`parameter_id, name, category, verification_status`） | 来自上游 `technical`，**仅展示通过验证规则的参数**（建议默认只展示 `verification_status = VERIFIED` 的参数，是否含 `AUDITED` 由 Owner 确认），名称与单位按 PM 正式字典本地化 | `technical` 为空或 PM 字典未确认 → `params: []`，不塞占位参数 | 随 `technical` 与参数版本更新 | 待填 |
| `documents` | array（文档元数据/链接列表） | 无 URL 列表字段 | `documents`（结构细节以 `EC-DSB-07` 冻结 schema 为准） | 上游 `documents` 中**已公开可访问**的数据手册/认证链接；URL 协议白名单（`https` 或批准的内网来源），防 XSS/`javascript:` 链接 | 空 → `[]` 且 `docs_state='missing'` | 文档撤回或链接失效同步清理 | 待填 |
| `docs_state` | string（`available` 或 `missing`） | 无直接字段（需推导） | 由 `documents` 是否含有效公开文档推导 | 纯函数推导：`documents` 非空且全部链接校验通过 → `available`，否则 `missing`（与 `MorrishkDisplayData` 归一规则一致） | 无法确认文档有效性 → `missing` | 与 `documents` 同步 | 待填 |
| `alternatives` | array（替代型号） | 无 | **无对应字段** | 若 Owner 确认需要替代品功能，须指定本地推荐算法/人工维护表来源；上游未提供前不得由 LLM/模板生成假替代型号 | 无来源 → `[]` | 本地维护更新 | 待填 |
| `updated_at` | string（时间戳） | 无（`fd25ab5` 用本地 `fetchedAt`） | 候选 `Product.updated_at`（上游记录更新时间） | 明确语义：若取上游 `Product.updated_at` 则表示“上游数据更新时间”；若继续取 `fetchedAt` 必须改名为内部抓取时间语义说明，避免误导用户以为是厂商资料更新日。推荐公开 `updated_at` 用上游数据更新时间（需 `EC-DSB-07` 确认字段语义） | 上游无该字段 → 不伪造时间，或用明确标注的抓取时间（Owner 定） | 每次成功拉取/同步刷新 | 待填 |

---

## 4. 类型、单位与空值强制约束（防止 Mock 弱类型问题带入真实链路）

1. **禁止 `(string)`/`(array)` 盲强转**：真实 Provider 适配层对上游每个字段先做 `is_string`/`is_array`/枚举集合/长度/控制字符检查；类型不符抛 `ProviderProtocolException`（协议错误），按记录级隔离跳过该行并计指标（沿用 `ProjectionBackedProductRepository` 记录级隔离原则，除非契约明确整包失败）。
2. **数值与单位**：`price` 若未来接入必须为十进制字符串且带币种（不允许浮点精度丢失或混币种）；`technical` 参数的数值与单位分离校验（单位必须在 PM 字典内，不允许把 `V` 和 `mV` 混作同值比较）。
3. **文本安全**：所有上游文本（`mpn`、`brand`、参数 `name`/值、`documents` 标题/URL）在输出前做长度上限、CRLF/控制字符过滤；前端渲染维持 React 默认转义，禁止 `dangerouslySetInnerHTML` 直插上游未净化 HTML（对应 WO-03 T5-S04/S05）。
4. **公开字段集合稳定性**：`document_version` 恒键保留，`category`/`price` 条件输出规则若调整须在站点 OpenAPI 中同步修订并通知前端（前端 `client.ts` 契约测试联动）。

---

## 5. 与 CQ-08 / CQ-17 关闭标准的差距说明

- 本矩阵已列出**每一个公开输出字段与内部身份字段**的类型、来源候选、缺口与安全默认值。
- 但按 CQ-08 关闭标准，完整关闭需要：① `EC-DSB-07` 书面给出 Ds Bit 实际可提供的字段清单与 schema；② `EC-PM-01` 提供 PM 参数命名/单位/分类种子；③ Owner 在 `OD-WPA-08`（商业模式）及本表“Owner 选定”列确认最终来源与空值规则。
- 在上述书面输入齐备前，本矩阵状态为**“字段级决策模板已备，权威映射尚未生效”**。
