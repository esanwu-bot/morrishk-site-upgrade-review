# Owner Decision Request — D-01 / D-02 / D-03（Brand 权威来源、Brand 规范化、MPN 归一化规则）

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-ODR-D01D02D03-001 |
| 状态 | **OWNER_DECISION_REQUEST — PENDING_OWNER — NOT_A_DECISION** |
| 性质 | 裁定请求材料；本文档本身不是裁定，不代替 Owner 作出决定 |
| 依据 | `29_/OWNER_DECISION_REGISTER.md`（D-01 §83-100 行、D-02 §105-125 行、D-03 §127-147 行，权威来源 `08_DECISION_REGISTER.md` v2.6-R2.2.4、`24_OWNER_SIGNOFF_PACKAGE.md` v1.1-SIGNOFF-R2.2.10-F）；`reviewer_packets/20261128_WP_PHASE1_DESIGN_DRAFTS/PHASE1_DESIGN_01_BUSINESS_KEY_GLOBAL_ID.md`（最新修订版本，commit `54e1c291d131f8253eea0e53dfd0539693cb4279`，已于 review/20261127-f04-b5-v0-6 分支推送确认；修订历史：初版 commit `0a1b355`，第一次措辞修订 commit `dad2780`，第二次措辞修订 commit `54e1c29`——修正 §1 与 §3 曾经存在的“已冻结/未冻结”文字冲突）；B5 冻结规范 v0.8.1（commit `7ad5941`，冻结记录 commit `f469e1d`） |

## 0. 本请求的边界

1. 本文档仅整理决策材料，**不代替 Owner 作出决定**；
2. 不修改任何代码，不执行任何测试，不操作数据库；
3. 文中列出的"设计草案建议值"**不构成已批准规范**，标注为草案建议，供 Owner 参考，不预先固化；
4. 不启动 S2 实施，不扩大现有任何授权（S2 `NOT_ISSUED`、B-1 `NOT_GRANTED` 维持不变）；
5. D-01/D-02/D-03 以外的其余 46 项 29_ 登记项，继续保持 `PENDING_OWNER`，本请求不涉及、不裁定、不影响其状态。

---

## 1. D-01 — Brand 权威来源与注册表

### 1.1 业务含义及在 Product Identity / Product Master / Lifecycle 中的作用

D-01 决定「一个 Brand 名称是否可信、来自哪里」这件事由谁、按什么规则判定。这是整条身份判定链的**第一道闸门**：

- 在 Phase 1 设计草案 1 的 `ProductIdentity` 模型中，`brand_trust_status`（`TRUSTED`/`UNVERIFIED`/`MISSING`/`REJECTED`）的取值**直接依赖 D-01 的裁定结果**——没有权威来源定义，就无法判定一个 Brand 字符串是否"可信"；
- 只有 `brand_trust_status = TRUSTED` 时，`identity_status` 才可能进入 `RESOLVED`，才允许生成 `product_business_key`（草案 1 §3 约束 1）；
- 在 Product Master 的生命周期状态机（草案 2）中，`DRAFT → CANDIDATE` 的推进同样卡在这道闸门上：D-01 未裁定，Brand 判定逻辑就没有依据可实现；
- 29_ 登记表标注 D-01 的 `Implementation Gate Impact`："Business API 实现前必须 Owner 决定；当前 `BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO`；`P0_2_CLOSED=NO`"——即 D-01 未裁定是 P0-2 相关 Gate 维持 `NO` 的直接原因之一。

### 1.2 当前设计草案采用的建议值及技术依据

> **声明：以下为草案建议值，非已批准规范。**

- 设计草案 1 §3 把 `brand_raw`/`brand_norm`/`brand_source`/`brand_trust_status` 列为 `ProductIdentity` 的字段，但**未预设** D-01 该如何裁定——草案把 `brand_trust_status` 设计为一个开放枚举，具体"什么来源算 TRUSTED"留空，等待本请求的裁定结果；
- 29_ 登记表给出的 Agent Recommendation 是选项 **B**（注册表 + 别名 + 证据），理由（转录自 `08_DECISION_REGISTER.md` D-01、`24_OWNER_SIGNOFF_PACKAGE.md` §2.7）：可追溯、可合并、可审计。**这是 Agent 推荐，不是 Owner 决定**。

### 1.3 可选方案及影响/风险

| 选项 | 内容 | 影响 | 风险 |
|---|---|---|---|
| A | 自由文本（不做权威校验，PDF 上写什么就记什么） | 实现最简单，`brand_trust_status` 事实上恒为 `UNVERIFIED` | 等同于放弃 D-01 本身要解决的问题；P2（`BRAND_TRUST_INVALID`）相关的信任判定将长期无法启用 |
| B（Agent 推荐，非裁定） | 建立 Brand 注册表 + 别名 + 证据字段 | 可追溯、可合并、可审计；但需要维护注册表本身（新 Brand 入库流程、谁来维护） | 注册表治理成本；初期覆盖率不足时大量产品会落入 `brand_trust_status=MISSING` |
| C | 直接用 PDF metadata 字段作为 Brand 来源 | 实现成本低，依赖 PDF 自带元数据 | PDF metadata 质量不稳定（可能缺失、可能是文档作者而非 Brand），可信度本身存疑，可能变成另一种"自由文本"的变体 |

### 1.4 需要 Owner 明确裁定的问题

> 原文（转录自 `29_` 第 100 行 Owner Decision Question）：

请 Owner 在以下选项中裁定：A 自由文本；B 注册表+别名+证据；C 直接用 PDF metadata；明确采纳/修改/驳回，并记录理由。

### 1.5 阻塞/非阻塞

- **阻塞**：Phase 1 设计草案 1 的 `ProductIdentity.brand_trust_status` 字段语义、草案 2 的 `DRAFT→CANDIDATE` 状态转换条件、任何 Business API 相关 Gate 的推进；
- **D-01 对 D-14 的依赖核查（本次 Reviewer 复核要求新增）**：29_ 登记表 §98 行将 D-01 的 `Dependencies` 标为 D-14（“身份数据来源优先级”，选项 A 解析优先 / B 客户主数据优先+解析证据 / C 人工优先）。核对两者的决策问题维度后判定：
  - D-14 讨论的是“当解析结果、客户主数据、人工输入三者发生冲突时听谁的”，属于**多来源冲突仲裁规则**；
  - D-01 讨论的是“Brand 权威来源该用什么机制”本身（自由文本/注册表+别名+证据/PDF metadata），属于**机制选择**，三个选项均不预设“解析结果与客户数据谁优先”这一前提；
  - 结论：**D-14 不构成 D-01 实质裁定的前置阻塞条件**——Owner 可以在不先裁定 D-14 的情况下，直接选择 D-01 的 A/B/C 之一；但若 D-01 最终选择的机制（尤其选项 B “注册表+别名+证据”）涉及多个来源的证据如何取舍，D-14 的裁定结果会影响该机制**落地执行细节**，不影响裁定本身是否能进行。

---

## 2. D-02 — Brand 规范化/别名/合并/更名

### 2.1 业务含义及在 Product Identity / Product Master / Lifecycle 中的作用

D-02 决定「同一个品牌的不同写法（大小写、全称/简称、历史曾用名）该如何统一」。这是 D-01 判定"来源可信"之后的**第二道闸门**——归一化：

- 在设计草案 1 的 `ProductIdentity` 模型中，`brand_norm` 字段的具体计算规则由 D-02 决定；`brand_norm` 又是 `product_business_key` 公式的直接输入（`"pbk1_" + SHA256(canonical_json({schema, rule_version, brand_norm, mpn_norm}))`，草案 1 §3 约束 2）——D-02 未裁定，`brand_norm` 的计算逻辑无法最终确定，Business Key 公式就无法落地为代码；
- 在 Product Master 生命周期（草案 2）中，`ProductAlias` 实体（`global_product_id`、`alias_mpn_norm`、`alias_brand_norm`）的别名/合并逻辑直接对应 D-02 的裁定范围；
- 29_ 登记表 D-04（变体/封装/版本是否进入身份键）、D-16（Dependencies 含 D-02）、D-17（Dependencies 含 D-02）等多项后续决策都把 D-02 列为前置依赖——即 D-02 是一个"枢纽型"裁定，影响范围比 D-01 更广。

### 2.2 当前设计草案采用的建议值及技术依据

> **声明：以下为草案建议值，非已批准规范。**

- 设计草案 1 把 `brand_norm` 设计为"条件必填：仅 `identity_status` 判定后填充"，但具体的归一化算法（大小写折叠、别名映射表、历史名收敛规则）**未在草案 1 中给出**，需 D-02 裁定后才能定稿；
- 29_ 登记表给出的 Agent Recommendation 是选项 **B**（注册表别名 + 更名映射），理由（转录自 `08` D-02、`24` §2.7）：解决 TI/Texas Instruments 等同义写法问题；保留历史名；别名/更名映射解决同义与历史名问题。**这是 Agent 推荐，不是 Owner 决定**；
- 与 B5 的关系：B5 v0.8.1（已冻结，commit `f469e1d`）定义的是**字符串层面**的归一化（casefold、NFKC 兼容映射、空白处理），不涉及"语义别名"（如 TI ↔ Texas Instruments 这种非字符串变换的同义词映射）。D-02 与 B5 **不是同一层面的规则**，D-02 裁定的别名/合并逻辑需要在 B5 字符串归一化**之后**叠加一层语义映射，两者不互相替代。

### 2.3 可选方案及影响/风险

| 选项 | 内容 | 影响 | 风险 |
|---|---|---|---|
| A | 简单大写去空格（纯字符串规范化，不处理别名） | 实现简单，等同于只做 B5 字符串层归一化 | TI/Texas Instruments 这类同义词仍会被判定为不同 Brand，身份关联能力有限 |
| B（Agent 推荐，非裁定） | 注册表别名 + 更名映射 | 能处理同义词和历史曾用名，保留历史可追溯 | 别名表维护成本；别名冲突时需要人工裁决（见 §2.5 风险） |
| C | 全人工（每次人工判定是否同一品牌） | 准确度最高 | 不可扩展，无法支撑自动化流水线；与 Roadmap "关联系统先产生候选"的自动化目标冲突 |

### 2.4 需要 Owner 明确裁定的问题

> 原文（转录自 `29_` 第 122 行 Owner Decision Question）：

请 Owner 在以下选项中裁定：A 简单大写去空格；B 注册表别名+更名映射；C 全人工；明确采纳/修改/驳回，并记录理由。

### 2.5 阻塞/非阻塞

- **阻塞**：`brand_norm` 计算规则、`product_business_key` 公式的最终落地、`ProductAlias` 实体设计细化；
- 风险点（转录自 `29_` 第 121 行）："别名冲突/治理成本"——这是 D-02 裁定后仍需要配套治理机制的提示，不是本请求要解决的问题，仅作为裁定时的参考风险；
- 依赖 D-01（§120 行 `Dependencies`）：D-02 的裁定逻辑上应晚于或同时于 D-01，因为"别名合并"的前提是先有"权威来源"判定可信的 Brand。

---

## 3. D-03 — MPN 归一化规则

### 3.1 业务含义及在 Product Identity / Product Master / Lifecycle 中的作用

D-03 决定「跨厂商的 MPN（制造商零件编号）写法差异该如何统一归一化」，这是身份判定链的**第三道闸门**，直接产出 `mpn_norm`：

- 设计草案 1 的 `ProductIdentity.mpn_norm` 字段（"条件必填：仅 `identity_status=RESOLVED` 时"）由 D-03 裁定其具体归一化规则；`mpn_norm` 同样是 `product_business_key` 公式的直接输入；
- 草案 1 §4 指出 Global Product ID 的候选生成方式是"对 `product_business_key` 做稳定映射（相同 `(brand_norm, mpn_norm, rule_version)` → 相同 Global ID）"——D-03 未裁定，`mpn_norm` 的计算口径不确定，相同产品的两份 PDF 可能因为 MPN 写法差异（如厂商后缀、分隔符差异）而被判定为不同产品，这正是 Phase 0 盘点中核验到的现有缺口（`product_id = prod-{document_id}`，与单文档绑定）在 Global ID 层面重演的风险；
- 29_ 登记表中 D-03 的 `Dependencies` 为 D-02（§142 行），且后续多项（如变体键 D-04 依赖 D-03、D-19；命名冲突相关项依赖 D-02、D-03）都把 D-03 列为前置条件。

### 3.2 当前设计草案采用的建议值及技术依据

> **声明：以下为草案建议值，非已批准规范，且需厘清与 B5 的关系（见下）。**

- **关键澄清**：MPN 字符串层面的规范化算法（casefold、NFKC、空白处理、`M1`/`M2` 机制）已经由 B5 v0.8.1 冻结（commit `f469e1d`，算法版本 `b5-min-v0.2`）。但 D-03 本身是 29_ 登记表中**独立编号的决策项**，题目是"MPN 归一化规则"，字面上与 B5 覆盖的内容有重叠；
- F-02 综合报告（commit `6c5b61c`）已经指出过这类重叠风险（63_/66_ 字段对照问题），本请求在此重申：**D-03 的裁定范围与 B5 的关系需要 Owner 在裁定时明确**——是"D-03 等同于确认已冻结的 B5 规则适用于 MPN 归一化"，还是"D-03 是在 B5 字符串归一化之上的另一层业务规则（如按厂商 profile 分版本）"，这两种理解会导致截然不同的实现范围；
- 29_ 登记表给出的 Agent Recommendation 是选项 **B**（通用规则 + 按 Brand/厂商 profile + 版本化），理由（转录自 `08` D-03、`24` §2.7）：厂商差异大；可测试/可复算；厂商差异需要 profile 版本化，可测试复算。**这是 Agent 推荐，不是 Owner 决定**。若选 B，意味着 D-03 确实超出 B5 的字符串归一化范畴，需要额外设计"厂商 profile"机制（不在当前任何 Phase 1 设计草案中）。

### 3.3 可选方案及影响/风险

| 选项 | 内容 | 影响 | 风险 |
|---|---|---|---|
| A | 单一全局规则（即等同于直接套用已冻结的 B5 规则，不区分厂商） | 实现最简单，直接复用 B5 v0.8.1；与设计草案 1 §3 的 `mpn_norm` 计算路径一致 | 厂商差异较大时（如某些厂商的 MPN 存在业务层面的编码规则，而非单纯字符串变体）可能归一化不足 |
| B（Agent 推荐，非裁定） | 通用规则 + 按 Brand/厂商 profile + 版本化 | 可处理厂商差异，可测试复算 | 需要新增"厂商 profile"设计与维护机制，当前五份 Phase 1 设计草案均未覆盖，选此项会增加新的设计工作量 |
| C | 全人工 | 准确度最高 | 不可扩展，与自动化流水线目标冲突（同 D-02 §2.3 选项 C 的风险） |

### 3.4 需要 Owner 明确裁定的问题

> 原文（转录自 `29_` 第 144 行 Owner Decision Question），以及本请求新增的厘清问题：

1. 请 Owner 在以下选项中裁定：A 单一全局规则；B 通用+按 Brand/厂商 profile+版本化；C 全人工；明确采纳/修改/驳回，并记录理由；
2. **厘清问题（本请求新增，供 Owner 裁定时一并说明）**：D-03 的裁定是否等同于"确认 B5 v0.8.1 已冻结规则即为 MPN 归一化的完整规则"，还是"D-03 在 B5 之上还需要额外的厂商 profile 层"？若选项 A，建议视为前者；若选项 B 或 C，则视为后者，需要追加设计工作。

### 3.5 阻塞/非阻塞

- **阻塞**：`mpn_norm` 最终计算口径、`product_business_key` 公式落地、Global Product ID 候选生成方式（草案 1 §4）的确定；
- 风险点（转录自 `29_` 第 143 行）："profile 维护；规则版本迁移"——若裁定结果为选项 B，此风险成为后续设计需要处理的事项，不在本请求范围内展开。

---

## 4. 汇总：阻塞范围与非阻塞范围

| 裁定项 | 直接阻塞 | 暂不阻塞（可继续保持未裁定） |
|---|---|---|
| D-01 | `brand_trust_status` 语义、`identity_status=RESOLVED` 判定路径、Product Master `DRAFT→CANDIDATE` 转换条件 | Global ID 的具体映射算法细节（草案 1 §4，本身已标注为"设计方向，非最终"） |
| D-02 | `brand_norm` 计算规则、`product_business_key` 公式落地、`ProductAlias` 实体细化 | 别名冲突治理机制的具体流程（属于裁定后的配套设计，非本请求阻塞项） |
| D-03 | `mpn_norm` 计算口径、Global Product ID 候选生成方式 | 若裁定为选项 B/C，"厂商 profile"机制的详细设计（属于追加工作，非本请求阻塞项） |

其余 46 项 29_ 登记项（含 D-04 至 D-49 中除 D-01/D-02/D-03 外的全部项）**继续保持 `PENDING_OWNER`**，不因本请求而改变状态，也不在本请求中展开裁定。

## 4a. 裁定条件核查（Reviewer 第二次复核要求新增）

Owner 明确要求按 **D-01 → D-02 → D-03** 顺序逐项裁定，不同时裁定三项。逐项核查当前是否具备 Owner 裁定条件：

| 裁定项 | 是否具备裁定条件 | 依据 |
|---|---|---|
| **D-01** | **具备** | 三个选项（A 自由文本；B 注册表+别名+证据；C 直接用 PDF metadata）均已在 §1.3 列出，影响/风险已逐项说明；其对 D-14 的依赖已核查为“不构成前置阻塞”（见 §1.5）；裁定所需的技术背景（`brand_trust_status` 枚举、与 B5 的边界）已在 Phase 1 设计草案 1 §1/§3 修订后澄清一致，不再有文字冲突 |
| **D-02** | **具备，但建议在 D-01 裁定后进行** | 三个选项（A 简单大写去空格；B 注册表别名+更名映射；C 全人工）已在 §2.3 列出；29_ 登记表 §120 行将 D-02 的 `Dependencies` 标为 D-01——即 D-02 选项 B（“注册表别名+更名映射”）在语义上建立在 D-01 若选择“注册表”类机制的基础上；若 D-01 裁定结果不是注册表类机制（如选 A 自由文本），D-02 的选项 B 需要重新评估是否仍适用。建议按 Owner 既定的顺序，在 D-01 裁定结果明确后再裁定 D-02，但这不是材料本身不完整，而是裁定顺序上的合理性建议 |
| **D-03** | **具备，但依赖建议同上** | 三个选项（A 单一全局规则；B 通用+按 Brand/厂商 profile+版本化；C 全人工）已在 §3.3 列出，并已在 §3.2/§3.4 新增厘清问题（D-03 与已冻结 B5 的关系）；29_ 登记表 §142 行将 D-03 的 `Dependencies` 标为 D-02，与 Owner 的裁定顺序一致 |

**结论**：D-01、D-02、D-03 三项的裁定材料均已齐备，不存在“材料缺失导致无法裁定”的情况。D-02 依赖 D-01、D-03 依赖 D-02 的登记表前置关系，与 Owner 选择的裁定顺序（D-01→D-02→D-03）天然吻合，按此顺序逐项裁定不会遇到“后项裁定结果需要先修改前项”的情况。

## 5. 声明

1. 本文档是裁定请求材料，不是裁定结果；所有"Owner Decision"字段在 Owner 填写前均保持 `PENDING_OWNER`；
2. 文中标注的"设计草案建议值""Agent Recommendation"均不构成已批准规范，Owner 可全盘接受、部分修改或完全驳回；
3. 本请求不修改 29_ `OWNER_DECISION_REGISTER.md` 原文件，裁定结果应回填到该权威登记表，或由 Owner 指示另行登记方式；
4. 本请求不启动任何代码实现、不运行测试、不操作数据库，不构成或扩大 S2/B-1 等任何实施授权；
5. 文档编号中的 `D01D02D03` 专指本次请求范围，不代表 29_ 登记表结构变化。
