# Reviewer 复核回执：Phase 0 盘点 / Phase 1 设计草案 / D-01-D02-D03 Owner Decision Request

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-REVIEWER-CHECK-20261129-001 |
| 状态 | **REVIEWER_CHECK_RESPONSE — NOT_A_DECISION — NOT_APPROVAL** |
| 性质 | 对 Reviewer 四项问题的逐项核对与最小修订建议；本文档不代替 Owner 裁定，不修改权威决策登记表，不实施代码或数据库操作，不扩大 S2/B-1 授权 |
| 复核范围 | 仅限 Reviewer 提出的四项问题及其直接相关的文档一致性；不扩展到其余内容 |
| 被核对文件 | Phase 0（commit `12c12e2`）；Phase 1 设计草案 1-5（commit `0a1b355`）；D-01/D-02/D-03 Owner Decision Request（commit `6d59e37`） |

---

## 问题 1：B5 与 D-01/D-02/D-03 的边界

### 结论：**FINDING**

### 证据

B5 冻结规范正文 `76_sessionb_b1_b5_contract_r8/B5_MINIMAL_NORMALIZATION_RULES_v0_8_1_DRAFT.md` §0 "本版相对 v0.8 的变更"明确列出**未变更**范围："Stage A–E、§2.1–§2.3、§2.6 三分输出与约束 1–6、§3、§4、§8/§8.1（含 P2 四条执行边界）"；§5 "可信计算与 Business Key"只定义 canonical JSON 结构、`pbk1_` + SHA-256 公式、字段顺序与哈希范围。

全文检索确认：B5 冻结规范正文**不包含** `identity_status`、`RESOLVED`、`PENDING_BRAND`、`NEEDS_REVIEW`、`INVALID_INPUT` 这组四值术语的字面定义。唯一命中这些词的是同目录下的**验证脚本** `b5_v0_8_1_verify.py`（非规范正文），且脚本内部用的是三态（`R, O, I = "NEEDS_REVIEW", "OK", "INVALID_INPUT"`），不含 `RESOLVED`/`PENDING_BRAND`。

但 Phase 1 设计草案 1（`PHASE1_DESIGN_01_BUSINESS_KEY_GLOBAL_ID.md` §1）原文：

> "把已冻结的 B5 归一化规则（Brand/MPN 规范化、`identity_status` 四值状态机、Product Business Key 公式）接入 `icpdf-extractor` 代码仓库。"

把"`identity_status` 四值状态机"与"B5 归一化规则"并列描述为同一个已冻结对象的组成部分，存在边界混淆：

| 子项 | 是否被 B5（commit `f469e1d`）冻结 | 实际来源 |
|---|---|---|
| MPN/Brand 字符串归一化算法（casefold/NFKC/空白处理/M1/M2） | **是**，B5 §2 | B5 v0.8.1 |
| Product Business Key 计算公式（`pbk1_` + SHA256 + canonical JSON 结构） | **是**，B5 §5 | B5 v0.8.1 |
| `identity_status` 四值状态机（`RESOLVED`/`PENDING_BRAND`/`NEEDS_REVIEW`/`INVALID_INPUT`） | **否** | 设计草案 1 自行设计的新概念；命名借用验证脚本术语但做了扩展（脚本为三态，草案为四态） |
| `brand_trust_status`（`TRUSTED`/`UNVERIFIED`/`MISSING`/`REJECTED`） | **否** | 设计草案 1 自行设计；`TRUSTED` 的判定依据恰恰是 D-01 待裁定的"权威来源"问题，B5 未涉及 Brand 可信度判定 |

草案 1 §3 约束 1（"仅 `brand_trust_status = TRUSTED` 且归一化通过 → `identity_status = RESOLVED`"）本身没有宣称这是 B5 规则，这部分表述准确；问题在于 §1 目标陈述把三类不同性质的内容（已冻结算法 / 已冻结公式 / 草案自创状态机）合并成一句话，容易被读成"四值状态机也已随 B5 冻结"。

### 最小修订建议

将草案 1 §1 原句：

> "把已冻结的 B5 归一化规则（Brand/MPN 规范化、`identity_status` 四值状态机、Product Business Key 公式）接入……"

改为：

> "把已冻结的 B5 归一化规则（Brand/MPN 字符串规范化算法、Product Business Key 计算公式）接入 `icpdf-extractor` 代码仓库；并在此基础上，设计本文档自行提出的 `identity_status` 四值状态机（`RESOLVED`/`PENDING_BRAND`/`NEEDS_REVIEW`/`INVALID_INPUT`，非 B5 冻结内容，取值逻辑依赖 D-01 等待裁定字段）。"

同时建议在草案 1 §3 字段约束前增加一行声明："`identity_status`、`brand_trust_status` 两个枚举及其取值规则均为本草案设计提案，不在 B5 v0.8.1 冻结范围内；`brand_trust_status=TRUSTED` 的判定依据待 D-01 裁定后确定。"

### 是否影响 D-01/D-02/D-03 裁定：**是，需要提请 Owner 注意**

裁定请求文件 §1.1（D-01 业务含义）称 `brand_trust_status` 取值"直接依赖 D-01 的裁定结果"——这一表述本身是准确的，且与本问题的修正方向一致（即 `brand_trust_status` 从来就不是 B5 已冻结内容，需要 D-01 裁定才能定义）。建议 Owner 在裁定 D-01/D-02/D-03 时，确认自己是在裁定"草案自创的 `brand_trust_status`/`identity_status` 枚举该如何取值"，而不是误以为这组状态机已经随 B5 冻结、现在只是补充细节。

---

## 问题 2：引用信息（commit 标注）

### 结论：**FINDING**

### 证据

D-01/D-02/D-03 Owner Decision Request（`OWNER_DECISION_REQUEST_D01_D02_D03_20261129.md`）文件头"依据"行原文：

> "`reviewer_packets/20261128_WP_PHASE1_DESIGN_DRAFTS/PHASE1_DESIGN_01_BUSINESS_KEY_GLOBAL_ID.md`（commit 待确认，见文末说明）"

核查该文件末尾 §5 声明，**没有"文末说明"对应内容**——文末只有 5 条通用声明，不含 commit 确认信息，"见文末说明"是空引用。

实际提交记录（Owner 回执）确认：Phase 1 设计草案批次的 commit 为 **`0a1b35565f65118c6d68bdf74db5c256a582867c`**（短 SHA `0a1b355`），已推送至 `review/20261127-f04-b5-v0-6` 分支，HEAD 现为 `6d59e37`（裁定请求文件本身所在的 commit）。

### 最小修订建议

将文件头"依据"行中的 `（commit 待确认，见文末说明）` 替换为 `（commit 0a1b35565f65118c6d68bdf74db5c256a582867c，已于 review/20261127-f04-b5-v0-6 分支推送确认）`，并删除"见文末说明"这一失效指引（或在文末补一条实际存在的说明，二者选一；建议直接在依据行写全 commit SHA，更简单）。

### 是否影响 D-01/D-02/D-03 裁定：**否**

这是纯引用信息的技术性缺失，不影响裁定请求 §1-§4 的决策内容、选项、风险描述，不影响 Owner 对三项字段的实质裁定。但建议在 Owner 裁定前修正，避免裁定记录引用一份"commit 待确认"的材料，影响未来审计追溯的完整性。

---

## 问题 3：Lifecycle 审计字段（`decision_record_id` 强制性依据）

### 结论：**FINDING**

### 证据

Phase 1 设计草案 2（`PHASE1_DESIGN_02_PRODUCT_MASTER_LIFECYCLE.md` §2）原文：

> "状态转换记录要求（借鉴 66_/63_ 审计规范思路，但本设计不裁定选用哪一版）：每次转换须记录 `product_id`、`previous_state`、`new_state`、`transition_reason`、`decision_record_id`、`actor_id`、`decision_timestamp`。`decision_record_id` 不得为空或自引用（63_ §1 第 11 行同一原则）。"

核查引用来源 `63_sessionb_blk_a_dual_state_alignment/BLK_A_STATE_TRANSITION_AUDIT_SPEC.md`（v0.1-DRAFT），发现三处限定条件在草案 2 的转述中被弱化或省略：

1. **文件状态**：63_ 原文档头明确标注 **`DRAFT / NOT_APPROVED / NOT_EFFECTIVE`**。草案 2 引用时称其为"审计规范"，未提及源文档本身也是未批准草案——引用一份未批准文档的字段设计，建议措辞上与引用已批准规范区分；
2. **适用范围限定**：63_ §0.1 原文："适用对象：Brand Trust Domain 的状态转换记录（主），以及由 Brand 信任变化触发的 Product Identity 重算引用（次，见 §9）"。即 63_ 设计的 `decision_record_id` 必填字段，**主要适用于 Brand Trust 域**，Product 侧只是"次要、可选扩展"，草案 2 将其套用到 `ProductMaster`/`ProductStateTransition` 的"每次转换"，扩大了原文的主要适用范围，未注明这是扩展套用而非原文直接约束的对象；
3. **自动候选转换的例外**：63_ §3（"系统检测 vs 人工批准"）和 §9 第 3 条（"`identity_status` 仍为计算值，不得由外部断言"）表明原文设计中区分了两类事件——`SYSTEM_EVALUATOR` 角色可以**自动**写入"待复核"类建议状态（如 `UNVERIFIED`、发起 `PENDING_BRAND`），这类自动检测事件不强制要求指向人工批准记录的 `decision_record_id`；只有需要人工批准才能落定的状态（如 `TRUSTED`、`BRAND_TRUST_INVALID`）才强制要求 `authority_ref`/`decision_record_id`。草案 2 §2 的表述"**每次**转换须记录……`decision_record_id`"是一刀切要求，没有保留 63_ 原文对"系统自动检测事件"与"人工批准事件"的区分，这与设计草案 2 自己在 §4 强调的"候选先于确认，不直接自动合并"原则存在呼应但未在审计字段设计上落实同样的区分。

### 最小修订建议

将草案 2 §2 "状态转换记录要求"改写为：

> "状态转换记录要求（借鉴 63_ `BLK_A_STATE_TRANSITION_AUDIT_SPEC.md` v0.1-DRAFT 的必填字段设计思路，该文档本身为 Brand Trust 域未批准草案，Product 侧为其标注的次要/可选扩展场景；本设计仅借鉴字段结构，不裁定采用哪一版，也不代表该草案已批准生效）：
>
> - 对**需要人工批准才能落定**的状态转换（如 `CANDIDATE → REVIEW_REQUIRED → CONFIRMED`，以及任何涉及 `CONFLICTED` 裁决的转换），须记录 `product_id`、`previous_state`、`new_state`、`transition_reason`、`decision_record_id`、`actor_id`、`decision_timestamp`；`decision_record_id` 不得为空或自引用；
> - 对**系统自动产生的候选/检测事件**（如 `DRAFT → CANDIDATE` 的首次归一化判定），可先以系统角色写入并记录判定依据（算法版本、输入哈希），不强制要求指向人工批准记录的 `decision_record_id`，但该事件本身不得被视为最终确认，必须在进入 `CONFIRMED` 前经过人工批准环节补齐 `decision_record_id`。"

### 是否影响 D-01/D-02/D-03 裁定：**否（直接不影响），但有间接提示作用**

本问题针对的是 Product Master 生命周期的审计字段设计（草案 2），不是 D-01/D-02/D-03 本身的裁定选项或业务含义，裁定请求文件未引用此处的具体字段约束。不构成对裁定请求 §1-§3 内容的修改需求。

间接提示：本问题确认的"系统自动候选 vs 人工批准"区分原则，与裁定请求中 D-01 §1.1 所述"Phase 1 设计草案的 `ProductIdentity.brand_trust_status` 判定逻辑依赖 D-01 裁定结果"一致——即无论 D-01 最终裁定哪个选项，`brand_trust_status=TRUSTED` 这一步按 63_ 原文思路都应要求人工批准环节，不应设计为系统自动判定。建议 Owner 裁定 D-01 时，可以视为对这一原则的间接确认或调整依据，但本问题本身不构成裁定请求内容的必要修订。

---

## 问题 4：Pipeline 接入边界

### 结论：**PASS**

### 证据

Phase 1 设计草案 3（`PHASE1_DESIGN_03_PIPELINE_INTEGRATION_POINTS.md`）核查结果：

1. §3 "建议接入点"表格已将接入点 B、C、D 明确设计为"流水线外的新增步骤"，并在"对现有流程的影响"列逐项标注"不修改 `logical_evidence.py`/`logical_decision.py` 内部逻辑""复用现有 `RunStore` 的 run 级不可变写入机制，不改 `RunStore` 代码本身""保持 Pipeline 单文档处理边界不变"；
2. §4 "快照锁定的影响"单独成节，明确写出："接入点 A（修改 `parse_pdf` 签名）会改变 `pipeline.py` 的字节内容，触发快照不匹配""修改该文件需要单独的 **B-1 执行授权**，不在 S2 签发范围内自动包含"；并进一步指出"若要让 `parse_pdf` 直接调用新步骤（而非由外部调用方串联），仍需修改 `pipeline.py`，同样落入 B-1 范围"——即已明确覆盖"外部编排 vs 直接修改"两种落地方式的授权边界差异；
3. §5 "明确排除事项"第 4 条重申："本设计中标注的'接入点 A'涉及 B-1 范围，S2 申请若要落实该接入点，须同时说明是否需要配套的 B-1 执行授权申请（两者为不同授权，不得混同）"。

草案 3 全文未将任一接入点描述为"已验证可实施"——§1 明确标注"设计方向，不修改代码"，§2"现状结构"部分为只读复核确认内容（与 Phase 0 盘点一致），§3 接入点本身用"建议方向"措辞，未出现"已验证""可直接实施"等级表述。

### 结论说明

Reviewer 关注的"外部编排不修改 `pipeline.py`，直接修改仍需 B-1"这一边界，草案 3 已经完整、明确地写出，且专门用单独一节（§4）强调，未发现需要修订之处。

### 是否影响 D-01/D-02/D-03 裁定：**否**

本问题核查对象是 Pipeline 接入点设计（草案 3），裁定请求文件未引用此节内容，不影响 D-01/D-02/D-03 的业务裁定。

---

## 汇总

| # | 问题 | 结论 | 涉及文件 | 是否影响 D-01/D-02/D-03 裁定 |
|---|---|---|---|---|
| 1 | B5 与 D-01/D-02/D-03 边界 | **FINDING** | 草案 1 §1、§3 | 是，需提请 Owner 注意：`identity_status`/`brand_trust_status` 非 B5 冻结内容，取值依赖 D-01 裁定 |
| 2 | 引用信息（commit 标注） | **FINDING** | 裁定请求文件头"依据"行 | 否，纯技术性引用缺失，建议裁定前修正 |
| 3 | Lifecycle 审计字段 | **FINDING** | 草案 2 §2 | 否（直接），但確认了 D-01 相关的"系统自动 vs 人工批准"区分原则 |
| 4 | Pipeline 接入边界 | **PASS** | 草案 3 §3、§4、§5 | 否 |

## 声明

1. 本复核回执不代替 Owner 对 D-01/D-02/D-03 作出任何选择；
2. 不修改 29_ `OWNER_DECISION_REGISTER.md` 或任何权威决策登记表；
3. 不实施任何代码、不运行测试、不操作数据库；
4. 不扩大 S2（`NOT_ISSUED`）或 B-1（`NOT_GRANTED`）的现有授权范围；
5. 复核范围严格限定于 Reviewer 提出的四项问题及其直接相关的文档一致性，不涉及其余 46 项 29_ 登记项的状态，这些项继续保持 `PENDING_OWNER`；
6. 上述"最小修订建议"均为建议措辞，最终是否采纳、如何措辞，由 Owner 决定；本复核回执不自行修改被核查的三批已提交文件。
