# WP-06-01 技术方案正式批准 Owner 决定记录草案

> **草案状态：仅供 Owner 审阅，不构成批准、不生效。**
> 在 Owner 明确作出决定前：`OWNER_DECISION_STATUS: PENDING`，`WP-06-01: NOT_APPROVED`，`EFFECTIVE_STATUS: DRAFT_NOT_EFFECTIVE`。
> 本草案不代填、不代签 Owner 批准决定。

- **工单编号：** `WO-WP-06-01-APPROVAL-READINESS`
- **修订轮次：** R2（状态同步；R1 独立复核对象 `0997f49965afbc08ba3aec998a874d3c08122398`，结论 `PASS_WITH_DISCLOSURE`）
- **草案编制日期：** 2026-12-24
- **固定技术方案：** `WP-06-01 Independent Audit Storage Technical Plan v1.3`
- **Repository：** `esanwu-bot/morrishk-site-upgrade-review`
- **Branch：** `review/20261223-wp-06-01-audit-storage-plan`
- **Commit：** `d5347d331ade79a0b28475ba07edf1b57a43b35a`
- **Parent：** `604a54e55a39f5d0e4520b96442a1af9d099b7e5`
- **Reviewer 结论：** `PASS_WITH_DISCLOSURE`（文档设计复核）
- **前置文档交付接受：** `WO-WP-06-01-DOC-ACCEPTANCE` 已完成；`DOCUMENT_DELIVERY_ACCEPTANCE: ACCEPTED_BY_OWNER`
- **当前方案状态：** `WP-06-01: NOT_APPROVED`
- **当前工单状态：** `APPROVAL_READINESS: READY_FOR_OWNER_REVIEW`（R2 状态同步完成；Owner 决定待定）
- **当前授权状态：** `OWNER_RESOURCE_APPROVAL: NOT_GRANTED`；`EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED`；`OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED`

## 1. 草案目的

本草案供 Owner 在 `WO-WP-06-01-APPROVAL-READINESS` 工单完成后，对 `WP-06-01` v1.3 技术方案作出**正式批准、暂缓或拒绝**决定。文档交付接受已完成，但技术方案正式批准是独立决定；本草案不预设结论。

## 2. 固定批准对象与核对摘要

| 文件 | 字节数 | SHA-256 |
|---|---:|---|
| `WP-06-01_INDEPENDENT_AUDIT_STORAGE_TECHNICAL_PLAN_20261223.md`（v1.3） | 89,143 | `8539650093c051a218513dc28487db1b4aaa065f4cd569475a31f4e45a9f24f9` |
| `WP-06-01_EXECUTION_REPORT_20261223.md` | 13,071 | `a2ed2b978613f96d59183d4754ea88c83601252de2c3934494c1315623bd3469` |
| `WP-06-01_SHA256SUMS.txt` | 257 | `04b16eafae26e4159ad5808b4bc5707df330444aedc4a26e5ce669a600c33c83` |

核对：相对原始基线 `39ed0d…` 为 ahead 3 / behind 0，仅变更上述三份文件；三份文件严格 UTF-8、字节/哈希与清单一致。详细分析见 `WP-06-01_APPROVAL_READINESS_REPORT.md` 与 `WP-06-01_APPROVAL_GATES_REGISTER.md`。

## 3. 决策选项与影响

### 选项 A：有条件批准 v1.3 为技术设计基线（必须同案关闭 AP-04；不授权资源与实施）

**选择 A 的前置条件（必须全部满足，缺一不可）：**
1. 已满足：独立 Reviewer 已对 R1 commit `0997f49…` 及 `AP-03d`～`AP-03g`（T1/T1-M 完整事务边界/故障恢复、leader fencing、快照隔离、fail-closed）作出文档设计复核结论 `PASS_WITH_DISCLOSURE`（仅限文档设计，不代表供应商能力或运行验证通过）。
2. Owner 认同 v1.3 技术设计基线，并明确批准决定**仅接受设计基线**，不授权资源与实施。
3. Owner **必须在同一正式批准决定中明确选择正式保留期政策**（覆盖业务审计与日志归档保留期、合规依据及变更审批限制），并**在同一决定中登记关闭 `AP-04`**；关闭须有**合规/审计责任方的书面依据或确认**，不能仅凭未说明依据的天数自动认定合规。`AP-04` 为 Category A，不得继续留作选项 A 下的后续未关闭门槛；若保留期政策尚未确定、缺少合规/审计书面依据或 `AP-04` 未关闭，选项 A 不成立，必须选择选项 B 并保持 `WP-06-01: NOT_APPROVED`。
4. Owner 明确接受 `AP-05` 所列残余风险或提出批准附加条件；同时确认供应商书面能力确认、正式报价/配额、资源审批和单独实施授权仍为资源/实施阶段的独立门槛，未关闭前不采购、不开通、不进入实施。

**影响：**
- 在满足上述全部条件后，方案设计基线固定为 commit `d5347d3…`，可据此进入供应商询价/能力确认与资源审批准备；
- `WP-06-01` 状态方可登记为 `APPROVED`（仅限技术设计基线，若 Owner 明确选择），但 `OWNER_RESOURCE_APPROVAL`、`EXTERNAL_RESOURCE_PROVISIONING`、`OWNER_IMPLEMENTATION_AUTHORIZATION` 仍保持未授予/未授权；
- 设计批准不表示任何 WORM/Object Lock、ACC、fencing、清单物化或 fail-closed 已通过运行验证；`G4` 仍未修复；
- 若供应商后续无法满足 Compliance Mode/ACC 能力等关键要求，须重新评估供应商/方案并提交 Owner，不得降级。

**未关闭风险/条件：** 若选择 A，`AP-04` 必须已同案关闭；残余风险 `RK-05`、`RK-06`、`RK-12`、`RK-13` 等需 Owner 明确接受或附加条件；供应商书证/报价/配额与所有 RT 运行验证仍为后续门槛，未执行前不得声称已关闭。

**选择 A 时需同时填写：** 批准范围（仅设计基线）、正式保留期政策（业务审计与日志归档）、合规/审计责任方书面依据或确认、`AP-04` 关闭登记、残余风险接受、批准附加条件。

### 选项 B：暂缓批准，先取得供应商书面确认/报价与保留期政策

**适用条件：** Owner 尚未确定正式保留期政策（`AP-04` 仍 `OPEN`）或缺少合规/审计书面依据，或希望先看到候选供应商对 Compliance Mode/WORM、对象一致性/条件写、ACC 线性化/fencing、日志导出、配额/报价的书面确认。

**影响：**
- `WP-06-01` 保持 `NOT_APPROVED`；`AP-04` 保持 `OPEN`；不得以选项 A 或任何“后续补关闭”方式批准；
- 供应商选型/询价与正式保留期政策/合规依据确认需先行推进，可能延长进度；
- 降低在关键供应商能力不满足时批准后返工或更换方案的风险；
- 不产生资源、实施或测试授权。

**未关闭风险：** 供应商能力、报价/配额、保留期政策、运行验证全部未关闭；需明确责任方与时间表。

### 选项 C：拒绝或退回技术方案重新设计

**适用条件：** Owner 认为方案 A 架构、ACC 单飞行/物化协议、独立日志或 WORM 控制目标不满足治理要求，或不愿接受任何相关成本/残余风险。

**影响：**
- `WP-06-01` 保持 `NOT_APPROVED`（或明确退回），需重新评估方案 B/C 或编制新版本；
- 需重新提交独立复核/文档交付接受（若产生新版本）；
- 当前 v1.3 文档交付接受记录保留，但不构成批准；
- 不产生任何资源或实施授权。

**未关闭风险：** 需明确拒绝理由和后续替代方案要求；否则 `WO_OD_Q3A_04` 补救可能停滞。

## 4. 未关闭风险与证据缺口（批准前应与 Owner 决定一并明确）

| 类别 | 事项 | 当前状态 | 对批准/实施的影响 |
|---|---|---|---|
| 设计验证边界 | R1 独立复核对象 `0997f49…`，结论 `PASS_WITH_DISCLOSURE`：`AP-03a`～`AP-03c` 文档设计 PASS，`AP-03d`～`AP-03g`（T1/T1-M、leader fencing、快照隔离、fail-closed）文档设计 `PASS_WITH_DISCLOSURE`（仅文档设计）；运行验证全部未执行 | `DESIGN_REVIEWED / PASS_WITH_DISCLOSURE（仅文档设计）`；运行 `NOT_VERIFIED / NOT_EXECUTED` | `AP-03d`～`AP-03g` 文档设计门槛已关闭；不得声称供应商能力、运行通过或 `G4` 修复 |
| 供应商能力 | Compliance Mode/WORM、保留不可绕过、版本/条件写、强一致性、权限隔离、日志归档、配额 | `NOT_VERIFIED` | 资源审批/实施前必须取得书面确认；若要求无条件批准则阻发放行 |
| ACC 能力 | 强一致事务日志、唯一约束、单飞行、`pending_manifest` 物化屏障、fencing、快照 | `NOT_VERIFIED` | 实施前需实现/供应商证明；运行验收前需实测 |
| 政策 | 保留期 `TBD-04`（草案 180 天未批准）、数据地域/合规/销毁要求；`AP-04` 为 Category A | `OPEN / PENDING_OWNER_DECISION` | **必须在正式批准决定中明确选择正式保留期政策并关闭 `AP-04`，且须有合规/审计责任方的书面依据或确认**；若未确定或缺少书面依据，只能选择选项 B 并保持 `WP-06-01: NOT_APPROVED`，不得选择 A |
| 费用配额 | 报价、币种、配额、预算（`TBD-06`/`TBD-07`） | `TBD` | 资源审批前置；未批准不得采购/开通 |
| 环境与实施 | 环境、网络、IdP、KMS、break-glass、日志导出、实施授权（`TBD-01`/`TBD-08`～`TBD-12`） | `TBD` / `NOT_GRANTED` | 实施前置；未关闭不得实施 |
| 残余风险 | `RK-05`、`RK-06`、`RK-12`、`RK-13` 等 | `OPEN / PENDING_OWNER_DECISION` | 批准决定中明确处理（`AP-05`） |
| 运行验证 | §8 的 `V-06-01-01`～`V-06-06-05` | `NOT_VERIFIED / NOT_EXECUTED` | 运行验收/G4 关闭前置 |
| 计划性控制 | `V-06-06-05` 为验证计划，不是已执行测试 | `NOT_VERIFIED` | 不得写成已通过 |

## 5. 明确不随本批准产生的授权

无论 Owner 选择何项，以下均不得由本草案自动授予：

- 外部资源采购、开通、注册、变更或配置；
- 访问数据库、对象存储、ACC、KMS/HSM、实验室、VM 或生产环境；
- 创建/读取/导出/轮换真实凭据、密钥或证书；
- 修改源码、配置、测试或技术方案 v1.3 / 历史交付文件；
- 执行 DDL、迁移、部署、测试、故障注入、恢复实验；
- 创建 PR、合并或推送代码；
- 关闭 `WO_OD_Q3A_04` 或启动 `WO_OD_Q3A_05`；
- 将文档设计批准等同于 `G4` 修复、WORM 实现或运行验证通过。

## 6. Owner 决定字段（由 Owner 填写，当前未填）

```text
WORK_ORDER: WO-WP-06-01-APPROVAL-READINESS
REVISION: R2
APPROVAL_READINESS: READY_FOR_OWNER_REVIEW
R1_REVIEW_COMMIT: 0997f49965afbc08ba3aec998a874d3c08122398
R1_REVIEW_CONCLUSION: PASS_WITH_DISCLOSURE
FIXED_COMMIT: d5347d331ade79a0b28475ba07edf1b57a43b35a
OWNER_DECISION_STATUS: PENDING
WP-06-01: NOT_APPROVED
OWNER_APPROVAL_DECISION: [待 Owner 填写：A / B / C 或自行表述；未关闭 AP-04 时只能选 B]
OWNER_APPROVAL_SCOPE: [待 Owner 填写：仅技术设计基线 / 其他范围]
OWNER_APPROVAL_CONDITIONS: [待 Owner 填写]
OWNER_AP04_DECISION: [待 Owner 填写：选择正式保留期政策并登记 AP-04 CLOSED；未选则保留 OPEN 且不得选 A]
FORMAL_RETENTION_POLICY: [待 Owner 填写：业务审计保留期 / 日志归档保留期 / 合规依据]
AP-04_COMPLIANCE_AUDIT_WRITTEN_BASIS: [待 Owner 填写：合规/审计责任方书面依据或确认]
AP-04_CLOSURE: [待 Owner 在同一决定中填写 CLOSED 或 OPEN]
OWNER_RISK_ACCEPTANCE: [待 Owner 填写：接受/不接受哪些残余风险]
AP-05_CLOSURE: [待 Owner 填写 CLOSED 或 OPEN]
OWNER_RESOURCE_APPROVAL: NOT_GRANTED
EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED
OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
OWNER_DECISION_DATE: [待 Owner 填写]
OWNER_CONFIRMATION_MODE: [待 Owner 填写]
EFFECTIVE_STATUS: DRAFT_NOT_EFFECTIVE
```

**请 Owner 仅选择一项：**

- [ ] **A：有条件批准** v1.3 为技术设计基线（`AP-03a`～`AP-03g` 已获独立文档设计复核；必须同时明确选择正式保留期政策并凭合规/审计责任方书面依据或确认关闭 `AP-04`、接受 `AP-05` 残余风险；不授权资源/实施）
- [ ] **B：暂缓批准**（保留期政策未确定或缺少合规/审计书面依据时选择本项；`WP-06-01` 保持 `NOT_APPROVED`，先取得供应商书面确认、报价/配额及正式保留期政策后再决定）
- [ ] **C：拒绝/退回** v1.3，要求重新设计或切换备选方案
- [ ] **其他/补充意见：** ________________________________

## 7. 待 Owner 审阅确认的问题

1. 是否批准 `WP-06-01` v1.3 作为技术设计基线，及批准范围是否严格限缩为设计文档？（`AP-03a`～`AP-03g` 已完成独立文档设计复核；选项 A 仍须同案关闭 `AP-04` 并接受 `AP-05`）
2. 是否明确选择正式保留期政策（业务审计与日志归档保留期及合规依据），提供合规/审计责任方书面依据或确认，并在本次决定中关闭 `AP-04`？若未确定或缺少书面依据，只能选择选项 B 且 `WP-06-01: NOT_APPROVED`。
3. 是否接受 `RK-05`、`RK-06`、`RK-12`、`RK-13` 等残余风险；是否确认供应商能力/报价/配额/实施授权为后续独立门槛？
4. 是否同意后续资源审批与实施授权须另案办理，且本决定不产生任何资源、环境、测试或源码授权？

在 Owner 明确决定前，`OWNER_DECISION_STATUS` 保持 `PENDING`，`WP-06-01: NOT_APPROVED` 保持不变；本草案不得视为批准。