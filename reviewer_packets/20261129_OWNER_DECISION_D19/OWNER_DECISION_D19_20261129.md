# Owner Decision Record — D-19 MPN Profile 治理

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D19-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-19（§483-503 行）；`08_DECISION_REGISTER.md` §2.4 第 41 行（`28_sessionb_p0_2_closeout/product_identity_global_id_design/`）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7 第 150 行、§4 签署栏（同目录）；D-03 裁定记录（commit `c782256`） |

---

## 1. 原件核查结论（裁定依据，非裁定本身）

在裁定前，对 D-19 的两份原始来源文件（29_ 登记表之外的更上游文档）进行了核查，结论如下：

| 核查项 | 结果 |
|---|---|
| `29_` D-19 | A 单一全局规则；B 通用+按Brand/厂商Profile+版本；C 全人工。`Dependencies` = D-03 |
| `08_DECISION_REGISTER.md` §2.4 第 41 行 | 原文仍为"MPN Profile 治理"，推荐 B，风险点仅"Profile 维护/升级" |
| `24_OWNER_SIGNOFF_PACKAGE.md` §2.7 第 150 行 | 依据摘要"通用+Brand/厂商 profile+版本，覆盖厂商差异"，出处 `08` D-19；`02` §4.3-§4.5 |
| `24_OWNER_SIGNOFF_PACKAGE.md` §4 签署栏 | D-19 行为空白，从未签署 |
| 独立治理子项检查 | 两份原始来源文件中均**未发现** Profile 创建、审批、停用、例外等独立决策条款；D-19 的全部内容即为 A/B/C 三选一 |

**结论**：D-19 与 D-03（"MPN 归一化规则"）是对同一问题在两处登记表章节的重复登记，不包含 D-03 未覆盖的独立治理内容。

## 2. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-19 |
| Original Decision Text | MPN Profile 治理 |
| Decision Options | A 单一全局规则；B 通用+按Brand/厂商Profile+版本；C 全人工 |
| **Owner Decision** | **OWNER_DECIDED — 由 D-03 覆盖，不单独选择 A/B/C** |

### Owner Decision Rationale（原文转录，含处置依据）

> 结合已经完成的 D-03 = A：
> - 当前采用 B5 v0.8.1 单一全局 MPN 归一化规则。
> - 当前不引入厂商 Profile 层。
> - 未来若需要厂商特例，必须重新提交 Owner 裁定。
> 
> 所以 D-19 的三个选项实际上已经被 D-03 的裁定覆盖。处理为：
> 1. 不再要求 Owner 对 D-19 重复选择 A/B/C。
> 2. 保留 D-19 原始记录、来源和依赖关系，不能删除历史记录。
> 3. 记录 D-03 的裁定及其 commit `c782256`，作为 D-19 当前处理依据。
> 4. 明确未来若提出厂商 Profile，需要作为新的独立决策重新提交，而不是自动恢复 D-19 的 B 选项。
> 5. 不因此改变 D-04 的其他前置条件，也不产生代码、数据库或 S2 实施授权。
> 
> （原文转录自 Owner 2026-11-29 书面裁定）

---

## 3. 对 D-04 的影响说明

D-04（变体/封装/版本是否进入身份键，commit `f89a14b`）此前将 `variant_key` 生成规则标注为"有条件，依赖 D-19"。本次 D-19 处理后：

- **D-19 不再阻塞 D-04**——因为 D-19 本身已被 D-03 覆盖，不存在一个独立的"Profile 治理决策"需要等待；
- **但这不代表 D-04 的 `variant_key` 算法已经确定**。D-04 仍需在自身范围内单独解决：
  1. `variant_key` 仅基于哪些可验证属性生成；
  2. 缺失、冲突、未确认的变体信息如何处理；
  3. 如何避免不同封装/版本被错误合并；
  4. 如何避免同一产品被错误拆分。
- 这些问题不能借 D-19 的关闭而跳过，需要后续单独裁定或设计（不在本次 D-19 记录范围内）。

---

## 4. 效力边界

本裁定**仅解决 D-19 与 D-03 的重复关系处置**，明确排除以下事项：

1. 不代表 D-04 的 `variant_key` 具体算法已经确定（见 §3）；
2. 不删除或修改 D-19 在 29_ 登记表中的原始记录内容（原文、选项、依赖关系、风险点均保留）；
3. 不构成对 B5 冻结规范（commit `f469e1d`）或 D-03 裁定（commit `c782256`）的修改；
4. 不自动恢复 D-19 选项 B（厂商 Profile）——未来若确有需要，须作为新的独立决策重新提交 Owner 裁定；
5. 不代表 29_ 其余 43 项（D-05~D-08、D-10~D-18、D-20~D-49，不含已裁定的 D-01/D-02/D-03/D-04/D-09/D-19）已裁定；
6. 不授权任何代码实施、数据库创建或写入；
7. 不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；
8. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填时不发明登记表未定义的状态词（如 `DUPLICATE`/`SUPERSEDED`/`NOT_APPLICABLE`），仍使用登记表已定义的 `OWNER_DECIDED`，内容注明为"由 D-03 覆盖"。

## 5. 不变事项清单

1. D-01、D-02、D-03、D-04、D-09、D-19 已裁定（D-04 为有条件裁定，D-19 为覆盖关系处置）；其余 43 项继续保持 `PENDING_OWNER`；
2. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，与权威登记表的正式回填是两件事；
3. D-19 的原始登记内容（选项、依赖、风险）在权威登记表回填时须保留，不得删除，只在 `Owner Decision`/`Rationale`/`Follow-up Action` 字段追加本次处置结果。

## 6. 后续建议（供参考，不构成裁定的一部分）

1. 若需将本裁定正式回填进 29_ `OWNER_DECISION_REGISTER.md`，建议在该表 D-19 行的 `Owner Decision` 字段填写 `OWNER_DECIDED — 由 D-03 覆盖，不单独选择 A/B/C`，`Owner Decision Rationale` 转录本记录 §2 的五点处置依据，`Follow-up Action` 注明保留原始记录、未来需重新提交厂商 Profile 决策；并生成正式 `DECISION_ID`（如 `DEC-20261129-D19`）；
2. D-04 的 `variant_key` 具体算法（§3 列出的四个问题）建议作为后续独立裁定或设计任务处理，不与 D-19 混同。
