# Owner Decision Record — D-03 MPN 归一化规则

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D03-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-03（§127-147 行）；裁定请求材料 `reviewer_packets/20261129_OWNER_DECISION_REQUEST_D01_D02_D03/OWNER_DECISION_REQUEST_D01_D02_D03_20261129.md`（commit `3706b30`）§3；D-01 裁定记录（commit `47bc6f9`）；D-02 裁定记录（commit `88beb6d`）；B5 冻结规范 v0.8.1（commit `7ad5941`，冻结记录 commit `f469e1d`） |

---

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-03 |
| Original Decision Text | MPN 归一化规则 |
| Decision Options | A 单一全局规则；B 通用+按 Brand/厂商 profile+版本化；C 全人工 |
| **Owner Decision** | **A — 单一全局规则** |

### Owner Decision Rationale（原文转录）

> 为什么选 A：
> 1. 保持已冻结规则的一致性：避免 Product Identity 再建立一套与 B5 不一致的基础归一化规则。
> 2. 降低实现复杂度：直接复用已有规范，不必在第一阶段引入厂商规则库及其维护机制。
> 3. 避免过早引入厂商特例：目前没有充分依据证明必须为每个厂商建立独立规则。
> 4. 保留后续扩展空间：如果真实数据证明某些厂商存在业务编码差异，再提出独立的厂商扩展规则，经过 Owner 决策后纳入。

---

## 2. 与 B5 关系的厘清（裁定材料 §3.4 要求本次裁定时一并说明）

裁定材料提出的厘清问题是：D-03 的裁定是否等同于"确认 B5 v0.8.1 已冻结规则即为 MPN 归一化的完整规则"，还是"D-03 在 B5 之上还需要额外的厂商 profile 层"。

**本次裁定结果：选 A，视为前者**——即 Owner 确认 **B5 v0.8.1（commit `f469e1d`，算法版本 `b5-min-v0.2`）已冻结的字符串归一化规则，就是 MPN 归一化的完整规则**，现阶段不在其上叠加厂商 profile 层。

这一结论的依据对应 Owner Rationale 第 1/2/3 条：保持与已冻结规则一致、不引入第一阶段的额外复杂度、无充分依据证明必须按厂商建模。

Rationale 第 4 条同时明确：本次裁定**不是永久封闭**该问题——如果未来有真实数据证明某些厂商存在业务编码差异（而非单纯字符串变体），可以另行提出厂商扩展规则，但必须**重新经过 Owner 决策**，不能由实现方自行引入。

---

## 3. 对既有设计草案的约束落实

| 对象 | 落实方式 |
|---|---|
| Phase 1 设计草案 1 §3 `ProductIdentity.mpn_norm` | 计算路径确认为"直接套用 B5 v0.8.1 算法"（即设计草案 1 §3.3 选项 A 的理解），不需要在此基础上增加厂商判断分支 |
| Phase 1 设计草案 1 §4 Global Product ID 候选生成 | `(brand_norm, mpn_norm, rule_version)` 的稳定映射中，`mpn_norm` 的计算口径确定为全局单一规则，不存在"同一 MPN 因厂商不同而被归一化为不同值"的情况 |
| 厂商 profile 机制 | 本次裁定明确**不引入**；五份 Phase 1 设计草案均未覆盖该机制的设计，保持不覆盖状态，不需要补充相关设计工作 |

---

## 4. 效力边界

本裁定**仅解决 D-03 的业务方向**，明确排除以下事项：

1. 不代表对 B5 冻结规范本身的修改或重新审议——B5 v0.8.1（commit `f469e1d`）的冻结状态、权威性（经 N-1 裁定 `20a103f` 确认）均不受本裁定影响；
2. 不构成对厂商差异问题的永久封闭，未来可依据真实数据另行提出并经 Owner 重新裁定（见 §2 Rationale 第 4 条）；
3. 不授权任何代码实施；
4. 不授权任何数据库表创建、迁移或数据写入；
5. 不改变 S2 有限实施授权现状（`NOT_ISSUED`）；
6. 不改变 B-1 执行授权现状（`NOT_GRANTED`）；
7. 不改变五道 Gate（`ARCHITECTURE_APPROVED`/`CONTRACT_FROZEN`/`P0_2_CLOSED`/`BUSINESS_API_IMPLEMENTATION_AUTHORIZED`/`PRODUCTION_READY`）现状，继续全部 `NO`；
8. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填 29_ 登记表需要另行操作（见 §6）。

## 5. D-01/D-02/D-03 三项裁定汇总

| 裁定项 | Owner Decision | commit |
|---|---|---|
| D-01 Brand 权威来源与注册表 | B 注册表+别名+证据 | `47bc6f9` |
| D-02 Brand 规范化/别名/合并/更名 | B 注册表别名+更名映射 | `88beb6d` |
| D-03 MPN 归一化规则 | A 单一全局规则（确认 B5 已足够） | 本记录 |

三项裁定共同构成的方向：Brand 侧（D-01/D-02）采用注册表+可追溯机制、禁止字符串相似度自动判定；MPN 侧（D-03）直接复用已冻结的 B5 规则、不引入额外复杂度。两类问题的处理方式不同，但均遵循"可追溯、不自动扩大判定范围"的一致原则。

## 6. 不变事项清单

1. D-01、D-02、D-03 已裁定；其余 46 项 29_ 登记项继续保持 `PENDING_OWNER`；
2. Phase 1 设计草案 1-5、Phase 0 盘点、既有 B5 冻结记录（commit `f469e1d`）均不受本裁定影响，不需要因本裁定重新修订；
3. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，与权威登记表的正式回填是两件事；
4. D-01/D-02/D-03 裁定全部完成后，是否推进其他 29_ 登记项的裁定、是否正式回填 29_ 登记表、是否评估 S2 授权申请范围，均由 Owner 决定下一步。

## 7. 后续建议（供参考，不构成裁定的一部分）

1. 若需将 D-01/D-02/D-03 三项裁定正式回填进 29_ `OWNER_DECISION_REGISTER.md`，建议一次性在该表对应三行的 `Owner Decision`/`Owner Decision Rationale`/`Follow-up Action` 字段中登记，并生成正式 `DECISION_ID`；该操作由 Owner 决定是否、何时进行，执行方不自行修改权威登记表；
2. D-01/D-02/D-03 裁定完成后，Phase 1 设计草案 1 中标注为"设计方向，非最终"的部分（如 Global ID 具体映射算法）可以考虑是否已具备进一步细化的条件，但这属于新的设计工作，需 Owner 另行指示是否推进；
3. 三项裁定均未触及 S2/B-1 授权范围，若 Owner 希望评估 S2 申请的具体范围，裁定材料本身可作为"范围限定"部分的依据之一。
