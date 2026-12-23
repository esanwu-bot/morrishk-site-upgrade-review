# Integration Open Questions — Ds Bit ↔ Morrishk Business API v1

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-INT-001-OQ |
| 版本 | v1.4（2026-12-22 同步正式登记：IQ-11、IQ-12 的 Q2a/Q2c 子项、IQ-21） |
| 日期 | 2026-12-22 |
| 关联文档 | `Ds Bit ↔ Morrishk Business API Integration Design v1.md`（主文档 v1.3）；`API_CONTRACT_EXAMPLES.md`；`../14_phase0_authority_adjudication/OWNER_DECISION_IQ11_IQ21_IQ12.md` |
| 状态 | IQ-01 / IQ-02 / IQ-13 / IQ-11 / IQ-21 已正式 `REGISTERED`；IQ-12 仅 Q2a、Q2c 子项已登记、整体仍部分登记（不得标 `CLOSED`）；其余 16 项仍 `OPEN`（合计 17 项未完全关闭，含 IQ-12）；独立 Reviewer 验收均 `PENDING`；本文档仍**不做**单方裁定，只登记问题、证据、选项、建议与已收到的书面裁定 |
| 裁定依据 | 项目决策人 2026-11-17 书面任务书；2026-12-22 Owner 决定 `wuxiaoxian`；证据基线 `main@7713765` / 登记基线 `77fe37499b9f867fcad1551f0516c8f2c10ea125` |

> **使用规则**
>
> 1. 每个 `OPEN` 项必须由标注的决策人给出书面裁定后，才能进入对应阶段的实现。
> 2. 本文档的"建议"只是设计方建议，不是已批准决定，不得当作需求。
> 3. 阻断级别：
>    - `BLOCKER_PHASE0`：未裁定则契约不能冻结，Phase 1 不得开始；
>    - `BLOCKER_PHASE1`：Phase 1 实现前必须裁定；
>    - `BLOCKER_PHASE2`：Phase 2（Morrishk 接入）实现前必须裁定；
>    - `BLOCKER_PHASE4`：生产准备前必须裁定；
>    - `NON_BLOCKING`：可在实施中决定，但必须记录。
> 4. 任何裁定都不得绕过主文档 §14.2 的审批边界。
> 5. 本文档引用的现状事实均可在主文档 §2 的路径处复核；本文档不新增未经验证的事实。
>
> **v1.3 状态说明（2026-11-17）：** IQ-01、IQ-02、IQ-13 已收到项目决策人书面裁定并登记；
> 三者的「裁定记录」表已填写。`DECIDED` 不等于契约冻结，
> 也不等于独立 Reviewer 验收完成。已裁定项中未固定的技术细节（如 `MpnNormalizer` 规则版本、
> `product_business_key` 哈希格式）仍须在实现前以设计评审冻结。

> **v1.4 状态说明（2026-12-22）：** 依据 Owner `wuxiaoxian` 2026-12-22 决定（`OWNER_DECISION_IQ11_IQ21_IQ12.md`），
> IQ-11（B，仅 OAuth 客户端注册与 `client_secret` 轮换；不含 JWT 签名密钥；其余细节仍 `OPEN`）与
> IQ-21（A，允许本地/预发非生产凭证，严格隔离，禁止指向生产数据；三项附加限制全部接受；兼任确认，非独立双人交叉确认）
> 已正式 `REGISTERED`（登记对象分别为 IQ-11、IQ-21）；IQ-12 仅 Q2a（Access Token TTL=300s）、Q2c（禁用或撤销后失效时限 ≤ TTL 300s）
> 子项 `REGISTERED`，IQ-12 整体仍部分登记、**不得标 `CLOSED`**，限流配额、环境区分及 Q2b 继续 `OPEN`。
> 四类状态独立记录：责任方确认（`RESPONSIBLE_PARTY_CONFIRMED` / `RESPONSIBLE_PARTY_CONFIRMED_PARTIAL`）、
> Owner 决定（`OWNER_DECIDED` / `OPEN`）、正式登记（`REGISTERED` / `NOT_REGISTERED`，须注明对象或子项范围）、
> 独立 Reviewer 验收（均为 `PENDING`）。旧标签 `DECIDED` 仅等同 `OWNER_DECIDED`，**不**自动等同 `REGISTERED`，
> 也**不**等同已签署、独立验收完成、契约冻结或实现授权。本次登记不构成凭据操作、OAuth/AS、JWT 验签、密钥管理或部署授权。

---

## 0. 总览

| 编号 | 问题 | 目标阶段 | 阻断级别 | 决策人 | 状态 |
|---|---|---|---|---|---|
| IQ-01 | 产品身份权威与 ID 空间 | Phase 0 | `BLOCKER_PHASE0` | 项目决策人 | `DECIDED`（MPN + Brand） |
| IQ-02 | 技术分类体系归属、初始种子、是否多体系 | Phase 0 | `BLOCKER_PHASE0` | 项目决策人 | `DECIDED`（技术参数分类归 Ds Bit；PM 种子；两套分类分离） |
| IQ-03 | `category_id` / `category_code` 治理与生成规则 | Phase 1 | `BLOCKER_PHASE1` | Ds Bit 负责人 | `OPEN` |
| IQ-04 | 同一产品是否允许跨体系多个主分类 | Phase 1 | `BLOCKER_PHASE1` | 客户业务负责人 | `OPEN` |
| IQ-05 | 分类合并/停用保留期与 410 时机 | Phase 0 | `BLOCKER_PHASE0` | 客户业务负责人 + Reviewer | `OPEN` |
| IQ-06 | 发布状态存储位置 | Phase 1 | `BLOCKER_PHASE1` | Ds Bit 负责人 | `OPEN` |
| IQ-07 | 内容审核与发布授权角色 | Phase 2 | `BLOCKER_PHASE2` | 客户业务负责人 | `OPEN` |
| IQ-08 | 证据公开范围与版权 | Phase 2 | `BLOCKER_PHASE2` | 客户法务/业务负责人 | `OPEN` |
| IQ-09 | 错误响应包最终形状 | Phase 0 | `BLOCKER_PHASE0` | Reviewer + Ds Bit 负责人 | `OPEN` |
| IQ-10 | API 域名与环境拓扑 | Phase 4 | `BLOCKER_PHASE4` | 运维 + 安全 | `OPEN` |
| IQ-11 | OAuth 客户端注册与密钥轮换责任人 | Phase 4 | `BLOCKER_PHASE4` | 安全 + 运维 | `OWNER_DECIDED`（2026-12-22，B：Ds Bit 负责 OAuth 客户端注册与 `client_secret` 轮换；不含 JWT 签名密钥；其余细节仍 `OPEN`）；`REGISTERED`（对象：IQ-11）；Reviewer `PENDING` |
| IQ-12 | Token TTL 与限流配额 | Phase 1 | `BLOCKER_PHASE1` | Ds Bit 负责人 + 运维 | 仅 Q2a、Q2c 子项 `OWNER_DECIDED` 且 `REGISTERED`（2026-12-22；整体仍部分登记、不得 `CLOSED`；限流配额、环境区分及 Q2b `OPEN`）；Reviewer `PENDING` |
| IQ-13 | 对接目标是旧站、新平台还是两者 | Phase 0 | `BLOCKER_PHASE0` | 项目决策人 | `DECIDED`（新平台） |
| IQ-14 | 同步任务调度位置 | Phase 2 | `BLOCKER_PHASE2` | Morrishk 技术负责人 | `OPEN` |
| IQ-15 | 新表引擎与字符集 | Phase 0 | `BLOCKER_PHASE0` | 运维 + Morrishk 技术负责人 | `OPEN` |
| IQ-16 | 是否需要 `categories/{id}/products` | Phase 1 | `NON_BLOCKING` | Ds Bit 负责人 | `OPEN` |
| IQ-17 | JSON-LD 字段范围与审核 | Phase 2 | `BLOCKER_PHASE2` | 客户业务负责人 | `OPEN` |
| IQ-18 | URL/301 变更流程与保留期 | Phase 2 | `BLOCKER_PHASE2` | 客户业务负责人 | `OPEN` |
| IQ-19 | 同步日志保留期 | Phase 2 | `NON_BLOCKING` | 运维 | `OPEN` |
| IQ-20 | 是否开放 MPN 模糊查找 | Phase 1 | `BLOCKER_PHASE1` | 客户业务负责人 | `OPEN` |
| IQ-21 | 是否允许非生产凭证 | Phase 0 | `BLOCKER_PHASE0` | 客户业务负责人 + 安全 | `OWNER_DECIDED`（2026-12-22，A + 三项附加限制；兼任确认，非独立双人交叉确认）；`REGISTERED`（对象：IQ-21）；Reviewer `PENDING` |
| IQ-22 | 网络路径（公网/专线/IP 白名单） | Phase 4 | `BLOCKER_PHASE4` | 运维 + 安全 | `OPEN` |

> `DECIDED`（历史标签）仅等同 `OWNER_DECIDED`，不代表 `REGISTERED`，不代表独立 Reviewer 验收完成，也不代表契约冻结或实现授权；`REGISTERED` 必须注明登记对象或子项范围（IQ-12 仅 Q2a、Q2c 子项）。

---

## IQ-01 产品身份权威与 ID 空间（MPN / `product_id` / 旧站 ID / `pd_model.id`）

**问题**

一个"产品"在系统间用什么作为权威身份？Ds Bit 的 `product_id`、Morrishk 旧站 `snsii_product.id`、新平台 `pd_model.id` 之间如何建立唯一、稳定、可审计的对应关系？

**现状证据**

- Ds Bit 引擎侧 `Product.product_id` 是**文档内身份**，随一次解析产生，不是跨文档全局注册表；`requested_mpn` 与 `normalized_mpn` 目前可能被写成相同值（见项目记忆中的 PM-1..PM-5 缺口，尚未验收）。
- 旧站 `snsii_product`：`id` int(8)，`PartNumber` 唯一，`AUTO_INCREMENT` 已到 10,093,686（`mysql_schema_audit/01_schema.sql`）。
- 新平台 `pd_model`：`platform/db/migrations/20261116_0002__pd_model_core.up.sql`，仅 local/dev/staging。
- 同一 MPN 可能对应裸芯片与评估板（如 `AFE7950` vs `AFE7950EVM`），当前链路不能可靠区分 `identity_scope`。

**为什么必须决定**

- 映射表以 `dsbit_product_id` 为主键之一；如果 Ds Bit 没有全局稳定 ID，同步会出现"同一产品多行"或"不同产品合并"。
- 旧站与新平台两套自增 ID 不能混用，必须显式选择目标。
- MPN 归一规则不一致会导致漏匹配或错匹配。

**选项**

| 选项 | 内容 | 优点 | 风险 |
|---|---|---|---|
| A | Ds Bit 建全局产品注册表，`product_id` 由注册表签发（ULID） | 稳定、可跨文档 | 需要新设计与实现；Phase 1 前置 |
| B | 以 `mpn_norm + manufacturer + package` 组合作为业务键，`product_id` 仅文档内 | 无需注册表 | 同型号不同封装/批次会冲突；EVM 与芯片混淆 |
| C | 以 Morrishk 旧站 `snsii_product.id` 为主键反向映射 | 与现网一致 | 把 Ds Bit 绑死在旧站；新平台无法复用 |

**建议**

选 A，并同时明确 `identity_scope`（`DEVICE` / `BOARD` / `ONBOARD_DEVICE`）作为身份的一部分；`mpn_norm` 规则由双方共同冻结。若 Phase 1 无法先建注册表，则退化为 B + 强制人工审核，但必须记录为临时方案。

**影响**

产品 API、映射表、同步游标、撤回语义、审计链路。

**裁定记录**

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| 2026-11-17 | 项目决策人 | **其他（E）**：废弃 `doc-id` 跨系统主键；`prod-{document_id}` 仅内部临时流转凭证；采用 `MPN + Brand`，唯一键 `(mpn_norm, brand_norm)`；强制版本化 `MpnNormalizer`；Brand 缺失/冲突进入待确认 | 证据基线 `main@7713765`；`product_business_key` 编码/哈希与 `MpnNormalizer` 规则仍需设计冻结；独立 Reviewer 验收未完成 |

---

## IQ-02 技术分类体系归属、初始种子与是否多体系

**问题**

技术分类体系（Technical Taxonomy）由谁维护？初始种子从哪里来？v1 是否只允许一个已发布体系？

**现状证据**

- Ds Bit 仓库内**不存在**任何产品分类模型或接口（主文档 §2.2）。
- `ParameterCategory` 是参数分组，不是产品分类。
- `DocumentType` / `SemanticDocType` / `DocType` / `Route` 是文档类型与流水线路由。
- Morrishk 旧站 `snsii_product_category` 是两级业务导航分类（`Pid=0` 为顶级），带 `Links` 唯一键与 URL 语义；新平台 `pd_category` 也是两级。
- 两套业务分类都**不能**直接当作技术分类。

**为什么必须决定**

- 分类 API 是一等子系统；体系归属决定 API 是 Ds Bit 提供还是 Morrishk 自建。
- 初始种子决定第一次同步是否有可用数据。
- 多体系会影响 `taxonomy_id`、产品边、映射表与 UI。

**选项**

| 选项 | 内容 | 优点 | 风险 |
|---|---|---|---|
| A | Ds Bit 维护单一技术分类体系，Morrishk 只读并映射 | 权威清晰 | Ds Bit 需要投入分类治理 |
| B | 按产品线拆多个体系（如 analog / power / logic） | 便于分线治理 | 产品跨体系归属复杂；映射翻倍 |
| C | Morrishk 自建技术分类，Ds Bit 只提供参数 | Ds Bit 负担小 | 分类与参数脱节；与其他消费方不一致 |

**建议**

v1 选 A，只允许一个 `PUBLISHED` 体系；初始种子由客户业务团队提供，**不得**直接把 `snsii_product_category` 名称导入为技术分类（名称相同不代表语义相同）。多体系留到 v2。

**影响**

§7 全部端点、`dsbit_category_mapping`、Morrishk 导航改造范围。

**裁定记录**

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| 2026-11-17 | 项目决策人 | **A 的修订版**：严格分离业务导航分类与技术参数分类；技术参数分类由 Ds Bit 管理与生成；PM 提供首个真实分类种子与参数命名标准；候选核心字段 `Package` / `Voltage` / `Operating_Temperature`；Fixture 必须标记 `DEMO_FIXTURE` 且不得进入正式数据 | 证据基线 `main@7713765`；正式 code/定义/单位以 PM 种子为准；体系数量仍 `OPEN`；独立 Reviewer 验收未完成 |

---

## IQ-03 `category_id` / `category_code` 的治理与生成规则

**问题**

`category_id`（ULID）与 `category_code`（稳定业务编码）由谁生成、何时生成、发布后能否修改？迁移/导入时如何保证不复用？

**现状证据**

- Ds Bit 无分类实现，无既有 ID 规则。
- Morrishk 旧站分类 ID 是 smallint 自增（`snsii_product_category.id`），`Links` 唯一；新平台 `pd_category.id` 为自增。
- 主文档 §7.2.4 已提出"ID 永不复用、改名不变、移动父节点不变"。

**为什么必须决定**

- `category_id` 进入映射表、产品边、审计与缓存；一旦复用会导致历史映射指向错误分类。
- `category_code` 用于外部映射；若允许改名，外部系统会失配。

**选项**

| 选项 | 内容 |
|---|---|
| A | `category_id` = ULID，创建即定；`category_code` 由治理流程分配，发布后冻结 |
| B | 允许 `category_code` 随业务改名，旧 code 进 `aliases` |
| C | 用层级路径（如 `ic.amplifiers.opamp`）作为 code，路径变则 code 变 |

**建议**

A。`category_code` 发布后不可改；改名只改 `name` 与 `aliases`。`external_codes` 承载外部系统编码，不反向污染 `category_code`。

**影响**

分类创建流程、导入脚本、映射维护成本。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-04 一个产品是否允许跨体系多个主分类

**问题**

同一产品在多个 taxonomy 下是否都允许一个 `PRIMARY`？同一 taxonomy 内是否严格只允许一个 `PRIMARY`？

**现状证据**

- 旧站产品只有 `BigCat` + `SmallCat` 两个字段，隐含"一个大类、一个小类"。
- 主文档 §7.2.3 暂定"同一 taxonomy 最多一个 PRIMARY"，标记为 `PROPOSED`。

**为什么必须决定**

- 影响产品边唯一性校验、分类页产品列表、面包屑与 SEO 落地页。
- 若允许多主，导航需要"哪个是默认"的规则。

**选项**

| 选项 | 内容 |
|---|---|
| A | 同一 taxonomy 内至多一个 `PRIMARY`；跨 taxonomy 各一个 |
| B | 全局至多一个 `PRIMARY`（跨体系也只一个） |
| C | 允许多个 `PRIMARY`，由 Morrishk 决定展示 |

**建议**

A。跨体系时允许每个体系各一个主分类，但 v1 只有一个体系，因此实际等价于"每产品一个主分类"。

**影响**

边的唯一性校验、`/products/{id}/categories` 响应、分类页排序。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-05 分类合并/停用保留期与 410 时机

**问题**

分类 `DEPRECATED` 后保留多久仍返回 `200`？何时改为 `410 CATEGORY_RETIRED`？保留期内 Morrishk 旧页面是否可以继续使用？

**现状证据**

- 现有系统无分类生命周期概念；旧站分类删除即不可用（无软删除字段）。
- 主文档 §7.5.6 建议 180 天，标记 `OPEN`。

**为什么必须决定**

- 保留期直接决定 SEO 页面可用时间与 301 规划窗口。
- 410 太早会导致已收录页面失效；太晚会让废弃分类长期存在。

**选项**

| 选项 | 内容 | 说明 |
|---|---|---|
| A | 180 天 | 与常见 SEO 迁移窗口一致 |
| B | 365 天 | 更保守，适合长尾流量 |
| C | 永久保留 `200` + `DEPRECATED` | 不产生 410，但数据永久膨胀 |

**建议**

A（180 天），且保留期内 Morrishk 可继续展示旧分类页，但不得新建产品关联。保留期从 `deprecated_at` 起算，日期可由客户按流量数据调整。

**影响**

分类 API 兼容语义、Morrishk 页面下线流程、301 计划。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-06 发布状态存储位置（Ds Bit 库 / 独立知识库）

**问题**

`PIPELINE_PASS` / `CONTENT_APPROVED` / `RELEASE_APPROVED` 与发布批次记录存在哪里？

**现状证据**

- Ds Bit 引擎**不连数据库**（`workbench/serve_parser.py:18`）。
- `src/icpdf/audit/__init__.py` 仅 6 行，未实现。
- 送审仓库 `07_prototypes/admin` 的三层闸门只是前端演示，无服务端记录。
- 新平台迁移中有 `sync_outbox`，但明确与 Ds Bit 无关。

**为什么必须决定**

- 发布状态是产品 API 的可见性开关；没有持久化就没有可信的 `RELEASE_APPROVED`。
- 审计要求"谁在何时改了什么"，必须落库。

**选项**

| 选项 | 内容 | 优点 | 风险 |
|---|---|---|---|
| A | Ds Bit 新建知识库（推荐 PostgreSQL），存产品/分类/版本/审批/发布 | 权威集中 | 需要 Ds Bit 首次引入数据库 |
| B | 复用新平台 MySQL 8 库 | 基础设施现成 | 新平台迁移禁止 production；职责混淆 |
| C | 存 Morrishk 库 | 接入简单 | 反向依赖，其他消费方无法复用 |

**建议**

A，且与解析产物（`runs/`）解耦：`runs/` 仍是不可变证据，知识库只存索引与状态。Phase 1 可先用 SQLite/PostgreSQL 本地实例，但表结构必须按生产设计。

**影响**

Phase 1 数据层、审计、同步源、撤回语义。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-07 内容审核与发布授权角色

**问题**

谁可以批准 `CONTENT_APPROVED`？谁可以批准 `RELEASE_APPROVED`？是否可以同一人兼任？是否需要双人复核？

**现状证据**

- Ds Bit 无审核/发布后端（`09_current_state_inventory/04-dsbit-workspace-inventory.md` DSB-21..DSB-25 全部 `NOT_FOUND`）。
- 原型中的 `contentRelease()` 只操作浏览器内 Demo 状态。
- Morrishk 侧无发布授权概念。

**为什么必须决定**

- 没有角色定义就无法实现权限模型、审计字段与审批流。
- 同一人兼任会使"三层闸门"退化为单人操作。

**选项**

| 选项 | 内容 |
|---|---|
| A | 内容审核员与发布负责人分离，发布需第二人确认 |
| B | 允许同一人兼任，但记录操作日志 |
| C | 发布由系统自动执行，仅内容审核人工 |

**建议**

A，至少 `CONTENT_APPROVED` 与 `RELEASE_APPROVED` 不能由同一账号在同一批次完成。角色清单需客户确认。

**影响**

Phase 2 权限模型、审批 API、审计表结构。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-08 证据公开范围与版权

**问题**

证据 API 是否对外返回 `raw_text`、`screenshot_reference`？是否允许 Morrishk 公开展示截图或原文？是否需要原厂授权？

**现状证据**

- `Evidence` 模型含 `raw_text`、`bbox`、`screenshot_reference`（本地相对路径）。
- 现有系统只在本地 `runs/` 目录，无在线服务。
- 主文档 §6.7 限定只给引用与短原文，公开下载需单独授权。

**为什么必须决定**

- Datasheet 原文与截图可能涉及原厂版权；公开转载有法律风险。
- 证据是"可信"卖点，但也是最大合规风险点。

**选项**

| 选项 | 内容 | 风险 |
|---|---|---|
| A | 只返回引用与短原文（≤500 字符），不提供截图下载 | 低 |
| B | 后台可见截图，公开页不可见 | 中 |
| C | 公开页可展开原文/截图 | 高，需法务确认 |

**建议**

A 为 v1 默认；B 作为 Morrishk 后台校对能力；C 必须单独法务评估，不在本设计范围。

**影响**

证据 API 响应、Morrishk 详情页展示、缓存体积。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-09 错误响应包最终形状

**问题**

业务 API 使用项目现有 `{code, message, data, request_id, meta}`，还是任务书建议的 `{"error": {"code": "PRODUCT_NOT_RELEASED", ...}}`？

**现状证据**

- `platform/docs/phase1/03-api-contract.yaml:9-14` 已定义统一包与 `code=0` 成功。
- `platform/web/src/lib/api/client.ts` 已有对应 `ApiError` 解析。
- 任务书建议的是 `error` 对象形状。
- Ds Bit 现有静态桩返回自定义结构（`x_local_static_stub`），不构成契约。

**为什么必须决定**

- 错误形状是客户端硬依赖；冻结后修改成本高。
- 两种形状并存会导致组织内 API 不一致。

**选项**

| 选项 | 内容 | 优点 | 缺点 |
|---|---|---|---|
| A | 沿用 `{code, message, data, request_id, meta}` + `meta.error_key` | 与现有平台一致 | 与任务书建议不同 |
| B | 改为 `{"error": {...}}` | 符合任务书字面 | 与现有平台不一致，需改前端 |
| C | 双写（同时返回两套字段） | 兼容期平滑 | 冗余、易漂移 |

**建议**

A。`meta.error_key` 提供稳定字符串，`code` 提供稳定整数；映射见主文档附录 B。若 Reviewer 坚持 B，只需替换外层形状，不影响重试与降级语义。

**影响**

全部业务端点、Morrishk `DsBitClient`、测试断言。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-10 API 域名与环境拓扑

**问题**

Business API 使用哪个域名？dev/staging/prod 如何隔离？是否与现有 `dsb.0668xgwl.com` 共用？

**现状证据**

- `dsb.0668xgwl.com` 是 G0 冻结预备环境（`ALLOW_PARSE=0`），不是生产解析服务。
- 主文档 §5.1 使用占位域名。
- 现有部署有 Nginx IP 白名单。

**为什么必须决定**

- 域名进入配置、证书、白名单与文档；变更成本高。
- 共用 G0 域名会让"冻结环境"与"生产 API"混淆。

**选项**

| 选项 | 内容 |
|---|---|
| A | 新域名 `api-dsbit.<domain>`，按环境子域隔离 |
| B | 复用 `dsb.<domain>/api/v1` |
| C | 内网域名 + 专线，不公网暴露 |

**建议**

A 或 C。**不建议** B，避免与 G0 冻结环境混用。最终由运维与安全确认。

**影响**

OAuth2 端点、证书、网络策略、监控。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-11 OAuth 客户端注册与密钥轮换责任人

**问题**

谁负责创建 `morrishk-prod` / `morrishk-staging` / `morrishk-local` 客户端？谁负责轮换 `client_secret`？轮换窗口多长？

**现状证据**

- 当前无 OAuth2 实现，无客户端注册表。
- 主文档 §4.2 建议双活窗口 24 小时。
- 现有 Morrishk 配置存在明文凭据问题（本次不复述具体值）。

**为什么必须决定**

- 没有责任人就无法执行密钥生命周期管理。
- 轮换窗口影响可用性。

**选项**

| 选项 | 内容 |
|---|---|
| A | 安全团队注册与轮换，运维执行，双活 24h |
| B | Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换（不含 JWT 签名密钥管理；轮换细节见裁定记录仍 `OPEN`） |
| C | 客户 IT 负责，双方共管 |

**建议**

A。注册与轮换必须留审计记录；secret 只存哈希，不入 Git、不入日志。

**影响**

Phase 4 上线、安全审计、故障恢复。

**裁定记录**

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| 2026-12-22 | `wuxiaoxian`（安全 + 运维，兼任两角色） | **B**：Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换 | 责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`（2026-12-22；`wuxiaoxian` 兼任安全 + 运维，非独立双人交叉确认；确认稿 SHA256 `422ffc67c2210a001898e740bce4c9ffca483cb743c0c66f6dd9b7104b17dd0c`）。责任范围仅限 OAuth 客户端注册与 `client_secret` 轮换；**不含 JWT 签名密钥管理**；轮换窗口、双活窗口、执行方式、审计记录、凭据保管要求继续保持 `OPEN`；**不授权**实际凭据操作。依据：`OWNER_DECISION_IQ11_IQ21_IQ12.md`。 |

> 状态独立记录（2026-12-22）：责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`；Owner 决定 `OWNER_DECIDED`；正式登记 `REGISTERED`（登记对象：IQ-11；已写入本文件）；独立 Reviewer 验收 `PENDING`。本次登记不扩大至 JWT 签名密钥、Q8、Q10d 或任何凭据操作。

---

## IQ-12 Token TTL 与限流配额

**问题**

`expires_in` 取多少？每客户端/每端点的限流配额是多少？是否需要按环境区分？

**现状证据**

- 主文档建议 900 秒、60 请求/分钟、分类树 10/分钟、搜索 30/分钟。
- 现有 Morrishk 页面无高频调用需求；同步为批处理。

**为什么必须决定**

- TTL 影响 Token 缓存与刷新逻辑；配额影响全量同步时长。
- 过严会导致同步频繁 429；过松会放大故障影响。

**选项**

| 选项 | 内容 |
|---|---|
| A | 900s / 60rpm / 树 10rpm / 搜索 30rpm |
| B | 3600s / 120rpm，适合大批量首同步 |
| C | 按环境：prod 严格、staging 宽松 |

**建议**

C：prod 用 A，staging 用 B 以便全量演练；首同步允许临时提高配额，但必须记录并到期收回。

**影响**

`DsBitClient` 缓存策略、同步脚本节流、监控告警。

**裁定记录**

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| 2026-12-22 | `wuxiaoxian`（Owner；Ds Bit 负责人 + 运维） | 将 **`Q2a`（Access Token TTL = 300s）** 与 **`Q2c`（禁用或撤销后失效时限 ≤ TTL 300s）** 子项纳入正式登记 | 责任方确认状态 `RESPONSIBLE_PARTY_CONFIRMED_PARTIAL`（仅 Q2a、Q2c 子项已获责任方确认，其他子项仍开放；确认稿 SHA256 `44bfceeb4d34ec779e754e919199af7ad4838a629a7c89463a5eab6a0aed3d0c`）。仅 Q2a、Q2c 子项：Owner 决定 `OWNER_DECIDED`，正式登记仅 Q2a、Q2c 子项 `REGISTERED`；**IQ-12 整体仍为部分登记，不得标 `CLOSED`**。限流配额、环境区分及 `Q2b` refresh token 继续 `OPEN`。Q2a 的 Access Token TTL 不适用于 `client_secret`。Q2c 的 JWT 自然过期（“依靠 JWT 300s 自然过期、不需要撤销名单 S4”）**仅作为条件性历史实现假设**保留，待 `Q3a` / `Q10d` 架构决策衔接，不表示 JWT 架构、`Q10c` issuer、`Q10d` 验签方式/参数或 `Q8c` 验签实现已获批。依据：`OWNER_DECISION_IQ11_IQ21_IQ12.md` 及 2026-12-12 既有 Owner 决定。 |

> 状态独立记录（2026-12-22）：责任方确认 `RESPONSIBLE_PARTY_CONFIRMED_PARTIAL`（仅 Q2a、Q2c）；Owner 决定：Q2a、Q2c 子项 `OWNER_DECIDED`，其他子项与完整 IQ-12 仍 `OPEN`；正式登记：**仅 Q2a、Q2c 子项 `REGISTERED`**（登记对象范围：IQ-12 的 Q2a、Q2c 子项；已写入本文件），IQ-12 整体仍部分登记；独立 Reviewer 验收 `PENDING`。
>
> 不纳入 IQ-12 本子项登记的相邻事项：`Q2b refresh token` 仍 `OPEN`；限流配额与是否按环境区分仍 `OPEN`；若以后要求失效时限短于 300s，需重新裁定并补撤销名单存储（S4）。上述内容不改变 `Q3a = D（暂缓）`、`Q10c = OPEN`、`Q10d = OPEN`、`Q5` 无认证存储授权、`Q8c` 无 JWT 验签授权。

---

## IQ-13 对接目标是旧站、新平台还是两者

**问题**

第一期同步写入 `LEGACY_SNSII`（Yii2 旧站）还是 `PLATFORM_PD`（新平台），还是两者都写？

**现状证据**

- 旧站 `snsii_product` / `snsii_product_category` 生产在用，URL 冻结。
- 新平台 `pd_*` 仅 local/dev/staging，迁移禁止 production。
- 映射表已设计 `morrishk_target` 枚举区分两者。

**为什么必须决定**

- 决定 Phase 2 实现范围、映射表数据、同步命令参数。
- 两者都写会使工作量与一致性风险翻倍。

**选项**

| 选项 | 内容 |
|---|---|
| A | 只写旧站 `LEGACY_SNSII` |
| B | 只写新平台 `PLATFORM_PD` |
| C | 两者都写，分阶段切换 |

**建议**

A 为第一期；B 待新平台具备生产能力后再评估；C 只在明确切换计划时采用。无论选哪个，`morrishk_target` 都必须显式写入，禁止默认值。

**影响**

Phase 2/3 全部工作量、映射审核队列、URL 兼容。

**裁定记录**

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| 2026-11-17 | 项目决策人 | **B（修订）**：目标系统为 Morrishk **新平台业务数据库**；旧站不再作为目标系统，不实施旧站数据库直接映射；旧站与新平台自增内部 ID 均不得作为跨系统产品身份；新平台内部 ID 仅作其内部主键 | 证据基线 `main@7713765`；新平台生产授权与迁移执行未裁定；`LEGACY_SNSII` 仅保留历史映射 |

---

## IQ-14 同步任务调度位置

**问题**

同步任务放在 Morrishk Yii console + 系统 cron，还是新平台调度器，还是外部调度服务？

**现状证据**

- 旧站有 `commands/*.php`（`ProController` 日更、`MapController` sitemap、`CController` URL 生成），但**没有** cron / scheduler 定义。
- 新平台有 `sync_outbox`（只写不消费），与 Ds Bit 无关。
- 无队列。

**为什么必须决定**

- 调度位置决定部署方式、日志、失败重试与监控。
- 选错会导致同步任务无人维护。

**选项**

| 选项 | 内容 |
|---|---|
| A | Yii console command + 系统 cron | 与现网一致 | 无内置重试/告警 |
| B | 新平台调度器 | 现代化 | 新平台未上线 |
| C | 外部调度（如 cron 服务 + 告警） | 可观测性好 | 增加依赖 |

**建议**

A，配合 `dsbit_sync_log` 与失败告警；后续迁移到 B。

**影响**

Phase 2 部署、运维手册、告警配置。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-15 新表引擎与字符集（MyISAM/InnoDB、utf8/utf8mb4）

**问题**

新增 `dsbit_*` 表用 MyISAM 还是 InnoDB？字符集用 `utf8`（mb3）还是 `utf8mb4`？是否与旧站表混用同一库？

**现状证据**

- 旧站 MySQL 5.6.50，31 张表，30 MyISAM + 1 InnoDB，字符集 `utf8`（`mysql_schema_audit/02_table_inventory.csv`）。
- `snsii_product_cache` 为 31.7GB。
- 新平台迁移要求 MySQL 8.0.12，且禁止 production。

**为什么必须决定**

- 引擎影响事务、外键、崩溃恢复；字符集影响 emoji/多语言与索引长度。
- 与旧表混用同库时，连接字符集与排序规则可能冲突。

**选项**

| 选项 | 内容 |
|---|---|
| A | 新表用 InnoDB + `utf8mb4`，与旧表同库但独立前缀 | 事务安全、支持多语言 |
| B | 新表用 MyISAM + `utf8`，与旧表一致 | 一致性好 | 无事务、无崩溃恢复 |
| C | 新表放独立库/schema | 隔离彻底 | 跨库查询与运维复杂 |

**建议**

A。若必须与旧表同库，需确认 MySQL 5.6 下 InnoDB 与 `utf8mb4` 的索引长度与内存影响；不得依赖 JSON 类型、生成列、CHECK、窗口函数。

**影响**

全部新表 DDL、连接配置、备份策略、性能。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-16 是否需要 `categories/{id}/products`

**问题**

v1 是否提供"分类→产品"列表端点？

**现状证据**

- 主文档将 `GET /categories/{id}/products` 标为 `V1_OPTIONAL`。
- Morrishk 可在本地反查映射与缓存，避免大列表与分页压力。

**为什么必须决定**

- 影响分类页渲染方式与 API 负载。
- 若提供，需要处理产品数量大、权限过滤与排序。

**选项**

| 选项 | 内容 |
|---|---|
| A | v1 不提供，Morrishk 本地反查 |
| B | 提供分页端点，仅返回已发布产品摘要 |
| C | 提供但不分页，限制最大 500 条 |

**建议**

A。v1 保持最小端点集；若 Morrishk 本地反查性能不足，再评估 B。

**影响**

分类页实现、同步数据完整性。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-17 JSON-LD 字段范围与审核

**问题**

详情页 JSON-LD 使用哪些字段？由 Ds Bit 提供还是 Morrishk 组装？是否需要人工审核？

**现状证据**

- 旧站**无** canonical、JSON-LD、`og:*` 输出（`views/pro/item.php`、`views/layouts/*.php` 检索为空）。
- 新平台契约有 `/models/{mpn}` 等端点，但未定义 JSON-LD。
- Ds Bit 无 SEO 字段。

**为什么必须决定**

- JSON-LD 错误会误导搜索引擎；字段范围涉及数据授权。
- 由谁组装决定数据流与责任边界。

**选项**

| 选项 | 内容 |
|---|---|
| A | Morrishk 用已发布数据自行组装，字段白名单审核 | 责任清晰 | 需 SEO 评审 |
| B | Ds Bit 提供 `seo` 块 | 集中 | Ds Bit 不负责 SEO |
| C | 不输出 JSON-LD | 最保守 | 放弃富结果机会 |

**建议**

A，且只使用 `RELEASE_APPROVED` 数据；字段白名单与模板需单独评审。v1 不新增 Ds Bit 驱动的 canonical/URL。

**影响**

详情页模板、SEO 验收、结构化数据测试。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-18 URL/301 变更流程与保留期

**问题**

分类映射变化或分类合并时，Morrishk 是否/何时生成 301？保留旧 URL 多久？由谁批准？

**现状证据**

- URL 规则冻结：`/products/<8位id>/<PartUrl>.html`、`/big-categories/c-<Mid>-<Cid>/<Links>.html`、`/sub-categories/...`、`/manufacturer/<Links>.html`（`config/params.php:96-118`）。
- 现有系统无 canonical、无 301 管理模块。
- 主文档硬规则：Ds Bit 不参与 URL 生成；映射变化不自动 301。

**为什么必须决定**

- URL 变更直接影响收录与流量；必须有人批准与执行。
- 保留期决定旧链接可用时长。

**选项**

| 选项 | 内容 |
|---|---|
| A | 不自动 301；由 SEO 评审按批次手工配置，保留期 ≥ 180 天 |
| B | 分类合并时自动 301 到新分类 | 快 | 风险高，可能误导向 |
| C | 永不做 301，旧页保留 | 安全 | 长期重复内容 |

**建议**

A。任何 301 都必须独立评审、可回滚、有映射表与验证记录；本文档不授权执行。

**影响**

SEO 迁移、Morrishk 路由、运营流程。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-19 同步日志保留期

**问题**

`dsbit_sync_log` 保留多久？是否需要归档？

**现状证据**

- 新表设计含 `request_ids`、错误码、计数。
- 旧站无类似日志表；日志主要在文件。

**为什么必须决定**

- 日志会持续增长；保留期影响存储与审计能力。
- 故障复盘需要足够历史。

**选项**

| 选项 | 内容 |
|---|---|
| A | 在线 90 天，之后归档 | 平衡 |
| B | 在线 365 天 | 审计友好，占空间 |
| C | 永久保留 | 不推荐 |

**建议**

A。归档文件不入 Git；保留 `run_id` 与汇总。

**影响**

存储、运维、审计。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-20 是否开放 MPN 模糊查找

**问题**

`GET /products/search?mpn=...&mpn_match=loose` 是否在 v1 开放？

**现状证据**

- 主文档 §6.4 定义 `mpn_match=exact|loose`。
- 引擎有 `requested_mpn` / `normalized_mpn`，但归一规则尚未与 Morrishk `MpnNormalizer` 对齐。
- 模糊匹配可能返回多个候选。

**为什么必须决定**

- 模糊匹配影响 API 负载、结果不确定性与误匹配风险。
- 同步只需要精确匹配；人工查询可能需要模糊。

**选项**

| 选项 | 内容 |
|---|---|
| A | v1 只开放 `exact`，`loose` 留到 v2 | 稳定 |
| B | 开放 `loose`，返回候选与置信度 | 灵活 | 需定义排序与阈值 |
| C | 不提供搜索，只按 ID | 最简单 | 无法按型号查 |

**建议**

A。同步与映射只依赖精确匹配；模糊查询由 Morrishk 本地搜索承担。

**影响**

搜索端点、映射候选生成、性能。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## IQ-21 是否允许非生产凭证

**问题**

Phase 1/2 本地联调是否允许创建"非生产" OAuth2 凭证（本地/预发）？还是只能用静态桩？

**现状证据**

- Ds Bit 当前无 OAuth2 实现；`serve_b2b.py` 是静态桩，返回固定串且不校验凭据。
- 主文档 Phase 1 计划实现"契约一致的本地 OAuth2 桩"。
- 生产凭证明确禁止在本设计范围内创建。

**为什么必须决定**

- 非生产凭证也要有签发、存储、轮换与清理规则。
- 若不允许，Phase 2 只能用静态桩联调，无法验证真实 Token 流程。

**选项**

| 选项 | 内容 |
|---|---|
| A | 允许本地/预发非生产凭证，严格隔离，禁止指向生产数据 | 可验证真实流程 |
| B | 只允许静态桩，不签发任何凭证 | 最保守 | 无法验证 Token 刷新/过期 |
| C | 允许预发凭证，不允许本地 | 折中 |

**建议**

A，但必须满足：非生产域名、非生产数据、secret 不进入 Git、测试结束即撤销；且任何凭证都不得写入本文档或提交历史。

**影响**

Phase 1/2 测试方案、安全审计。

**裁定记录**

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| 2026-12-22 | `wuxiaoxian`（客户业务负责人 + 安全，兼任两角色） | **A**：允许本地/预发非生产凭证，严格隔离，禁止指向生产数据；Owner 逐项接受全部三项附加限制：① 仅使用非生产域名和非生产数据；② `client_secret` 不进入 Git、文档或提交历史；③ 测试结束后撤销凭证。操作授权边界：仅政策方向，不授权凭据签发/创建/存储/分发/使用、OAuth/AS 实施或部署。 | 责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`（2026-12-22；责任方政策方向为 A；`wuxiaoxian` 同一人兼任客户业务负责人与安全，如实标注为**兼任确认，非独立双人交叉确认**；确认稿 SHA256 `830de209e9103fdc85239949699bf24f03f77d45ae3309a4c4671b5326c65f73`）。具体凭据操作仍须取得对应的单独授权；不构成部署、生产数据访问或生产授权。依据：`OWNER_DECISION_IQ11_IQ21_IQ12.md`。 |

> 状态独立记录（2026-12-22）：责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`；Owner 决定 `OWNER_DECIDED`；正式登记 `REGISTERED`（登记对象：IQ-21；已写入本文件）；独立 Reviewer 验收 `PENDING`。Owner 已逐项接受三项附加限制，不再处于“待确认”状态；但本次登记不授权实际凭据操作或任何实现/部署。

---

## IQ-22 网络路径（公网/专线/IP 白名单）

**问题**

Morrishk 到 Ds Bit 的调用走公网 HTTPS、专线，还是 IP 白名单？

**现状证据**

- G0 环境使用 Nginx IP 白名单（`deploy/dsb/nginx/dsb-allow-ips.conf`）。
- 主文档要求生产强制 HTTPS。
- 两地部署位置未在本次检查中确认。

**为什么必须决定**

- 网络路径决定证书、防火墙、故障域与延迟。
- 专线会显著改变部署方案。

**选项**

| 选项 | 内容 |
|---|---|
| A | 公网 HTTPS + IP 白名单 + 限流 | 简单 |
| B | 专线/VPN | 安全 | 成本高 |
| C | 同机内网调用 | 最快 | 部署耦合 |

**建议**

先 A；若安全要求提高再评估 B。无论哪种，都必须保留 OAuth2 与 scope 校验，不能只靠网络隔离。

**影响**

Phase 4 部署、网络配置、监控。

**裁定记录**（待填）

| 日期 | 决策人 | 结论 | 备注 |
|---|---|---|---|
| — | — | — | — |

---

## 附：裁定记录模板

每个 IQ 裁定后，在此追加一行，并同步更新对应 IQ 的"裁定记录"表：

| IQ | 裁定日期 | 决策人 | 结论摘要 | 影响文档/代码 |
|---|---|---|---|---|
| IQ-01 | 2026-11-17 | 项目决策人 | 废弃 `doc-id` 跨系统主键；采用 `MPN + Brand`，唯一键 `(mpn_norm, brand_norm)`；强制版本化 `MpnNormalizer` | 主文档 §6.2/6.2.1/6.3/6.8/9.4.2；API 示例；Phase 1 Mock |
| IQ-02 | 2026-11-17 | 项目决策人 | 业务导航分类与技术参数分类硬隔离；技术参数分类归 Ds Bit；PM 提供首个真实种子；Fixture 标记 `DEMO_FIXTURE` | 主文档 §7.1.1/7.1.2；分类 API；Phase 1 UI |
| IQ-13 | 2026-11-17 | 项目决策人 | 目标系统为 Morrishk 新平台业务数据库；旧站不再作为目标；自增 ID 不作跨系统身份 | 主文档 §6.8/7.8.4/9.4.2；同步范围 |
| IQ-11 | 2026-12-22 | `wuxiaoxian` | B：Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换；不含 JWT 签名密钥；轮换窗口/双活窗口/执行方式/审计/保管要求仍 `OPEN`；不授权实际凭据操作 | 本节 §IQ-11；Q8/Q10d 边界不变；正式登记对象：IQ-11 |
| IQ-12 | 2026-12-22 | `wuxiaoxian` | 仅 Q2a（Access Token TTL=300s）、Q2c（禁用或撤销后失效时限 ≤ TTL 300s）子项登记；JWT 自然过期/不引入 S4 为条件性历史实现假设；限流配额/环境区分/Q2b `OPEN`；整体不得 `CLOSED` | 本节 §IQ-12；正式登记范围仅 Q2a、Q2c 子项；`DsBitClient` 缓存策略/限流仍待后续 |
| IQ-21 | 2026-12-22 | `wuxiaoxian` | A（非生产凭证，严格隔离，禁止指向生产数据）；Owner 逐项接受三项附加限制（非生产域名/数据、`client_secret` 不入 Git/文档/提交历史、测试后撤销）；操作授权边界仅政策方向，不授权凭据操作、OAuth/AS 实施或部署；兼任确认，非独立双人交叉确认 | 本节 §IQ-21；正式登记对象：IQ-21；不授权生产凭证/实际凭据操作 |

> 未写入本表的"口头同意"不视为裁定。
> `REGISTERED` 表示已按 Owner 授权写入正式登记文件，必须注明登记对象或子项范围；不等于独立 Reviewer 验收完成、契约冻结或实现授权。独立 Reviewer 验收均保持 `PENDING`。
