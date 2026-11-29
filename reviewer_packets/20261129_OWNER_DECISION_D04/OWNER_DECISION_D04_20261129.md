# Owner Decision Record — D-04 变体/封装/版本是否进入身份键

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D04-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-04；D-03 裁定记录（commit `c782256`）；D-19（MPN Profile 治理，仍 `PENDING_OWNER`） |

---

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-04 |
| Original Decision Text | 变体/封装/版本是否进入身份键 |
| Decision Options | A 仅 MPN+Brand；B +variant_key；C 全部独立产品 |
| **Owner Decision** | **B — MPN+Brand+variant_key（有条件采用）** |

### Owner Decision Rationale（原文转录）

> 为什么选 B：
> 1. 避免身份误合并：相同 MPN、相同 Brand，不一定代表封装或版本完全相同。仅用 MPN + Brand 可能把业务上不同的产品变体合并。
> 2. 保留产品关联关系：不同封装可以是不同的产品身份，同时仍然关联到同一基础芯片或产品系列。
> 3. 避免过度拆分：C 将所有变体完全独立，缺少合理的产品归属关系，不利于跨文档查询和产品治理。
> 4. 三态设计更稳妥：`variant_state` 可以区分已确认变体、待确认变体和不适用等情况，避免把 `NULL` 当成隐含的身份匹配规则。

> 必须保留的依赖边界：
> - `variant_key` 的具体生成规则依赖 D-19（MPN Profile 治理）。
> - D-19 尚未裁定，因此现在不能确定完整的 `variant_key` 算法、字段来源或厂商特定规则。
> - 变体信息缺失、冲突或未经确认时，不得静默合并，也不得随意生成一个看似确定的身份键。
> - 后续应明确基础产品与具体变体之间的关联模型，避免把不同封装的产品误认为完全无关。

> （原文转录自 Owner 2026-11-29 书面裁定；Owner 原话强调"这是技术建议"，经本次对话确认后正式定为 Owner Decision）

---

## 2. "有条件采用"的裁定范围界定

本次裁定与 D-01/D-02/D-03/D-09 不同之处：D-04 的裁定**只确定方向性原则**，不确定完整实施细节。具体界定如下：

| 已裁定（本次确定） | 未裁定（留待 D-19 后处理） |
|---|---|
| 变体/封装/版本**应当**进入身份键，而非被 MPN+Brand 完全吸收 | `variant_key` 的具体生成算法 |
| 身份键结构方向为"MPN+Brand+variant_key"，不是选项 A 或 C | `variant_key` 的字段来源（从 PDF 哪些字段提取） |
| 变体状态必须有三态设计（已确认/待确认/不适用），禁止用 `NULL` 隐含规则 | 厂商特定的变体判定规则（如果 D-19 最终裁定需要厂商 profile） |
| 缺失/冲突/未确认变体信息时的默认处理原则：不得静默合并、不得随意生成身份键 | 基础产品与变体的关联模型细节（如何表示"同一基础芯片的不同封装"） |

---

## 3. 对既有设计草案的约束落实

| 对象 | 落实方式 |
|---|---|
| Phase 1 设计草案 1 `ProductIdentity`/`product_business_key` | 身份键公式（已冻结 B5 §5：`{schema, rule_version, brand_norm, mpn_norm}`）**本次裁定不直接修改**该公式本身——`variant_key` 若要并入，需在 D-19 裁定后，由 Owner 另行决定是否扩展 Business Key 公式结构或作为独立维度字段，本记录不预先假定扩展方式 |
| Phase 1 设计草案 2 `ProductMaster`/`ProductVersion` | 草案 2 的 `ProductAlias`/版本模型设计方向与"基础产品与变体关联"原则一致，但尚未覆盖 variant_key 维度，需在 D-19 裁定后补充设计 |

## 4. 效力边界

本裁定**仅解决 D-04 的方向性业务原则**，明确排除以下事项：

1. 不代表 D-19（MPN Profile 治理）已裁定——D-19 仍 `PENDING_OWNER`；`variant_key` 的完整实施细节待其裁定后另行确定；
2. 不构成对 B5 冻结规范（commit `f469e1d`）的修改；
3. 不代表 29_ 其余 44 项（D-05~D-08、D-10~D-19、D-20~D-49，不含已裁定的 D-01/D-02/D-03/D-09）已裁定；
4. 不授权任何代码实施；
5. 不授权任何数据库表创建、迁移或数据写入；
6. 不改变 S2 有限实施授权现状（`NOT_ISSUED`）；
7. 不改变 B-1 执行授权现状（`NOT_GRANTED`）；
8. 不改变五道 Gate 现状，继续全部 `NO`；
9. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填 29_ 登记表需要另行操作（见 §6），且回填时应如实标注"有条件采用、细节待 D-19"这一限定，不应写成与 D-01/D-02/D-03/D-09 同等程度的"完整裁定"。

## 5. 不变事项清单

1. D-01、D-02、D-03、D-04、D-09 已裁定；D-04 为"有条件"裁定，其余 44 项继续保持 `PENDING_OWNER`；
2. D-19 裁定完成后，应回到本记录重新评估 `variant_key` 的具体实现方向，必要时更新本裁定的"未裁定"部分；
3. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，与权威登记表的正式回填是两件事。

## 6. 后续建议（供参考，不构成裁定的一部分）

1. 若需将本裁定正式回填进 29_ `OWNER_DECISION_REGISTER.md`，建议在该表 D-04 行的 `Owner Decision`/`Owner Decision Rationale`/`Follow-up Action` 字段中登记"OWNER_DECIDED — B（有条件采用，细节待 D-19）"，并生成正式 `DECISION_ID`（如 `DEC-20261129-D04`）；该操作由 Owner 决定是否、何时进行；
2. 建议后续优先推进 D-19（MPN Profile 治理）的裁定，以便 D-04 的"有条件"部分能够闭环；
3. D-05（全局 ID 方案）依赖 D-04，D-04 的"有条件"性质意味着 D-05 的裁定材料中，涉及"是否按 variant_key 生成不同 Global ID"的部分也应标注为待 D-19 闭环后确认，裁定 D-05 时建议注意这一点。
