# Owner Decision Record — D-09 16操作/75矩阵修订范围

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D09-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-09（§262-282 行） |

---

## 0. 命名澄清（重要，避免与另一套编号体系混淆）

本裁定对象是 **29_ `OWNER_DECISION_REGISTER.md`（《D-01 至 D-49 Owner Decision Register》）中的 D-09**——内容为"16 操作/75 矩阵修订范围"，技术（API）类，首期必需（API）。

**这不是**此前会话中提到的另一个"D-09"（`79_`/`OWNER_DECISIONS_F04_BLK_A_D` 相关材料里的审计字段集裁定卡，内容为 `AUDIT_FIELD_SET`/`AUDIT_ROLE_MATRIX`/`RETENTION_PERIOD`/`INTERIM_RETENTION_POLICY`）。两者是不同文档体系下偶然撞号的两个决策项，内容完全不相关，核实后确认不存在遗漏同步问题，故针对 29_ 的 D-09 单独裁定并记录。

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-09（29_ 登记表编号，非 79_ 审计裁定卡编号） |
| Original Decision Text | 16 操作/75 矩阵修订范围 |
| Decision Options | A 不改路径；B 改路径参数；C 新增身份管理操作 |
| **Owner Decision** | **A — 不改路径** |

### Owner Decision Rationale（原文转录）

> 保持 API 面最小化，现有路径足够承载。

---

## 2. 对依赖项 D-08 的处理说明

29_ 登记表记录 D-09 的 `Dependencies` 为 **D-08**（API 暴露 `pbk1_`/`product_uid` 的方式），而 D-08 当前仍 `PENDING_OWNER`，尚未裁定。

本次裁定选择 A（不改路径）本身**不预设 D-08 的裁定结果**：不论 D-08 最终选择"仅 `pbk1_`""仅 `uid`"还是"双字段（uid 主、pbk 兼容）"，"不改路径"这一选择都意味着相关字段通过现有路径的参数或响应体承载，而不是通过路径结构本身区分。因此 D-09 先行裁定不构成对 D-08 裁定空间的限制或预判。

**效力限定**：本裁定仅确定"API 操作集/路径结构层面不作改动"这一范围性决定；D-08 的字段选择裁定仍需 Owner 单独处理，且 D-08 裁定完成后，若其结果与"不改路径"产生冲突（目前未发现冲突可能性），应以 D-08 的实质裁定结果为准，必要时重新评估 D-09。

---

## 3. 效力边界

本裁定**仅解决 D-09 的业务/技术方向**，明确排除以下事项：

1. 不代表 D-08（API 暴露 `pbk1_`/`product_uid` 方式）已裁定——D-08 仍 `PENDING_OWNER`；
2. 不代表 29_ 其余 45 项（D-04~D-08、D-10~D-49）已裁定；
3. 不授权任何代码实施；
4. 不授权任何数据库表创建、迁移或数据写入；
5. 不改变 S2 有限实施授权现状（`NOT_ISSUED`）；
6. 不改变 B-1 执行授权现状（`NOT_GRANTED`）；
7. 不改变五道 Gate（`ARCHITECTURE_APPROVED`/`CONTRACT_FROZEN`/`P0_2_CLOSED`/`BUSINESS_API_IMPLEMENTATION_AUTHORIZED`/`PRODUCTION_READY`）现状，继续全部 `NO`；尤其 `CONTRACT_FROZEN=NO` 不受本裁定影响，API 契约/75 矩阵评审仍需单独进行；
8. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填 29_ 登记表需要另行操作（见 §5）。

## 4. 不变事项清单

1. D-01、D-02、D-03、D-09 已裁定；D-04~D-08、D-10~D-49 共 45 项继续保持 `PENDING_OWNER`；
2. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，与权威登记表的正式回填是两件事；
3. 本裁定不影响此前任何关于"审计字段集"（另一编号体系下的 D-09）的历史讨论，两者各自独立。

## 5. 后续建议（供参考，不构成裁定的一部分）

1. 若需将本裁定正式回填进 29_ `OWNER_DECISION_REGISTER.md`，建议在该表 D-09 行的 `Owner Decision`/`Owner Decision Rationale`/`Follow-up Action` 字段中登记，并生成正式 `DECISION_ID`（如 `DEC-20261129-D09`）；该操作由 Owner 决定是否、何时进行，执行方不自行修改权威登记表；
2. 建议后续裁定 D-08 时，核对其结果是否与本次"不改路径"的裁定存在实施层面的摩擦（目前分析未发现冲突，但 D-08 的具体字段选择会影响响应体设计细节）；
3. 此前会话中提到的"另一个 D-09（审计字段集，`CARD_OVERALL=COMPLETE`）"若确有必要正式留档，建议由 Owner 指示在其所属的审计裁定卡体系（而非 29_ 登记表）中核实并登记，避免编号混淆延续到后续材料中。
