# WP-06-01 正式批准条件与后续门槛登记

- **工单编号：** `WO-WP-06-01-FORMAL-APPROVAL-DECISION-PREP`
- **日期：** 2026-12-24
- **固定技术方案：** `WP-06-01 Independent Audit Storage Technical Plan v1.3`，commit `d5347d331ade79a0b28475ba07edf1b57a43b35a`
- **固定批准准备包：** R2，commit `6428dc820224e595415bfcf8d3428c8aca1ce98a`
- **当前工单状态：** `WO-WP-06-01-FORMAL-APPROVAL-DECISION-PREP: BLOCKED_AP04_EVIDENCE`
- **当前方案状态：** `WP-06-01: NOT_APPROVED`
- **Owner 决定状态：** `OWNER_DECISION_STATUS: PENDING_EVIDENCE`
- **决定生效状态：** `EFFECTIVE_STATUS: DRAFT_NOT_EFFECTIVE`

> 本登记将“技术设计基线批准”“AP-04 合规/审计依据关闭”“AP-05 Owner 风险处理”“后续运行验证”“资源审批”“外部资源配置”“实施授权”严格分列。任何一项均不等同于其他项，不得合并为一个笼统的 `APPROVED`。

## 1. 七类门槛/状态总表

| 门槛类别 | 编号 | 当前状态 | 当前依据 | 关闭/生效条件 | 授权或决定主体 | 是否允许以其他类别替代 |
|---|---|---|---|---|---|---|
| 技术设计基线批准 | `G-01 DESIGN_BASELINE_APPROVAL` | `PENDING_OWNER_DECISION / PENDING_EVIDENCE` | 固定 v1.3 commit `d5347d3…`；`AP-03a`～`AP-03c` 文档设计 `PASS`；`AP-03d`～`AP-03g` 文档设计 `PASS_WITH_DISCLOSURE`（仅文档设计）；Owner 目标路径 A | Owner 在同一正式决定中批准 v1.3 作为技术设计基线，且 `G-02` 与 `G-03` 已在该决定中处理；签署/确认信息完整 | Owner | 否；不得以文档复核或资源审批替代 |
| AP-04 合规/审计依据关闭 | `G-02 AP04_RETENTION_POLICY`（Category A） | `OPEN / EVIDENCE_MISSING` | `WP-06-01_AP04_EVIDENCE_REGISTER.md`：未发现合规/审计责任方正式书面保留期政策或确认；v1.3 §11.2 的 180 天仅为草案值 | 取得合规/审计责任方书面依据或确认，覆盖业务审计与日志归档保留期、合规依据、数据类别/范围/边界、起算点、到期处置/法律保全/例外与适用性；由 Owner 在同一正式批准决定中明确政策并登记 `CLOSED` | 合规/审计责任方提供书面依据；Owner 同案决定并关闭 | 否；Category A；未关闭则 Option A 不成立，不能先批准后补办 |
| AP-05 Owner 残余风险处理 | `G-03 AP05_RESIDUAL_RISK`（Category B） | `OPEN / PENDING_OWNER_DECISION` | `WP-06-01_AP05_RESIDUAL_RISK_DECISION.md`：`RK-05`、`RK-06`、`RK-12`、`RK-13` 与 `UV-01`～`UV-08` 已披露，Owner 未逐项决定 | Owner 在正式批准决定中逐项明确接受、附条件或不接受，并确认未验证事项与运行验证为后续独立门槛；不得把接受风险写成风险已消除 | Owner | 否；不得用“设计基线批准”代替风险处理 |
| 后续运行验证 | `G-04 RUNTIME_VALIDATION`（对应 `RT-01`～`RT-11`、`UV-01`～`UV-08`） | `NOT_VERIFIED / NOT_EXECUTED` | v1.3 §8 的 `V-06-01-01`～`V-06-06-05` 均为验证计划，非测试结果；`RUNTIME_VALIDATION: NOT_PERFORMED` | 获单独实施授权后，在 Owner 指定隔离环境与时间窗口执行全部适用验证，保存原始证据，并由独立 Reviewer 验收；失败不得降标准 | 实施方执行；独立 Reviewer 验收；Owner 接受最终结论 | 否；不得用 `DESIGN_REVIEWED`、供应商书证或风险接受替代运行证据 |
| 资源审批 | `G-05 RESOURCE_APPROVAL`（`AP-07`、`IP-01`） | `NOT_GRANTED / OPEN` | 无正式报价、币种、配额或预算批准；`OWNER_RESOURCE_APPROVAL: NOT_GRANTED` | Owner 在取得供应商报价/配额等材料后另行书面批准资源范围与预算 | Owner（财务/采购支持） | 否；设计基线批准不产生资源审批 |
| 外部资源配置 | `G-06 EXTERNAL_PROVISIONING`（`AP-06`、`AP-08`、`IP-02`～`IP-05`） | `NOT_AUTHORIZED / NOT_VERIFIED` | `EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED`；无供应商书证、环境/网络/IdP/KMS/break-glass/日志导出方案 | 先取得供应商能力书面确认与隔离环境/身份方案，再在资源审批后按授权开通；未批准前禁止采购、开通或配置 | Owner 授权；基础设施/存储/采购执行 | 否；资源审批不等于配置/开通授权，更不等于实施授权 |
| 实施授权 | `G-07 IMPLEMENTATION_AUTHORIZATION`（`AP-09`、`IP-06`） | `NOT_GRANTED` | `OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED`；未签发独立实施授权 | Owner 在资源审批与环境/范围明确后另行签发实施授权，载明工作包、隔离环境、时间窗口、禁止事项、证据要求、到期/撤销条件 | Owner | 否；不得由设计批准、资源审批或本准备材料自动推导 |

## 2. 与 R2 门槛登记册的对应关系

| R2 门槛/事项 | 当前状态 | 在本登记中的归属 | 说明 |
|---|---|---|---|
| `AP-01`、`AP-02`、`AP-03a`～`AP-03g` | 已关闭（文档设计/文档接受层面） | `G-01` 前置设计依据 | `AP-03a`～`AP-03c` 文档设计 `PASS`；`AP-03d`～`AP-03g` 文档设计 `PASS_WITH_DISCLOSURE`（仅文档设计）；不代表运行验证或供应商能力 |
| `AP-04` | `OPEN / EVIDENCE_MISSING`（本轮核实后登记） | `G-02` | Category A；必须在正式批准决定中凭书面依据同案关闭；当前缺失，Option A 不成立 |
| `AP-05` | `OPEN / PENDING_OWNER_DECISION` | `G-03` | Category B；Owner 须逐项处理残余风险 |
| `AP-06` | `NOT_VERIFIED` | `G-06`（资源/实施前置） | 供应商 Compliance Mode/WORM、对象版本/条件写、强一致性、权限隔离等书面确认缺失 |
| `AP-07` | `OPEN / NOT_GRANTED` | `G-05` | 报价、配额、预算未批准 |
| `AP-08` | `OPEN / TBD` | `G-06` / `G-07` | 环境、网络、IdP、KMS、break-glass、日志导出与操作窗口未定 |
| `AP-09` | `NOT_GRANTED` | `G-07` | 独立实施授权未签发 |
| `IP-01`～`IP-08` | `NOT_GRANTED` / `OPEN` / `TBD` / `NOT_VERIFIED` | `G-05`～`G-07` | 均为资源/实施前置，不阻止仅设计基线的评估，但在资源审批或实施前必须关闭 |
| `RT-01`～`RT-11` | `NOT_VERIFIED / NOT_EXECUTED` | `G-04` | 全部运行验收门槛；未执行前不得判 `PASS` |
| `OD-01` 设计基线批准 | `PENDING_OWNER_DECISION` | `G-01` | Owner 目标路径为 A，但受 `G-02` 缺口阻断 |
| `OD-02` 保留期政策 | `PENDING_OWNER_DECISION` | `G-02` | 必须与 `AP-04` 同案关闭；不得仅选天数自动认定合规 |
| `OD-03` 残余风险接受 | `PENDING_OWNER_DECISION` | `G-03` | 逐项接受或附条件 |
| `OD-04` 资源审批 | `NOT_GRANTED / PENDING` | `G-05` | 另行书面批准 |
| `OD-05` 实施授权 | `NOT_GRANTED / PENDING` | `G-07` | 另行签发 |

## 3. 当前组合状态判定（禁止合并为 APPROVED）

| 维度 | 当前值 |
|---|---|
| 文档交付接受 | `ACCEPTED_BY_OWNER / COMPLETED`（仅文档交付） |
| 技术方案正式批准 | `NOT_APPROVED` |
| 技术设计基线正式批准 | `PENDING_EVIDENCE`（未生效） |
| `AP-04` | `OPEN / EVIDENCE_MISSING` |
| `AP-05` | `OPEN / PENDING_OWNER_DECISION` |
| 供应商能力确认 | `NOT_VERIFIED` |
| 运行验证 | `NOT_PERFORMED / NOT_EXECUTED` |
| `G4` | `NOT_ESTABLISHED`（未修复） |
| WORM/Object Lock 运行验证 | `NOT_VERIFIED` |
| 资源审批 | `NOT_GRANTED` |
| 外部资源配置 | `NOT_AUTHORIZED` |
| 实施授权 | `NOT_GRANTED` |
| PR / 合并 | 未创建 / 未执行 |

## 4. 状态码

```text
WORK_ORDER: WO-WP-06-01-FORMAL-APPROVAL-DECISION-PREP
WORK_ORDER_STATUS: BLOCKED_AP04_EVIDENCE
WP-06-01: NOT_APPROVED
OWNER_DECISION_STATUS: PENDING_EVIDENCE
EFFECTIVE_STATUS: DRAFT_NOT_EFFECTIVE
G-01 DESIGN_BASELINE_APPROVAL: PENDING_EVIDENCE
G-02 AP04_RETENTION_POLICY: OPEN / EVIDENCE_MISSING
G-03 AP05_RESIDUAL_RISK: OPEN / PENDING_OWNER_DECISION
G-04 RUNTIME_VALIDATION: NOT_VERIFIED / NOT_EXECUTED
G-05 RESOURCE_APPROVAL: NOT_GRANTED
G-06 EXTERNAL_PROVISIONING: NOT_AUTHORIZED
G-07 IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
AP-04: OPEN / EVIDENCE_MISSING
AP-05: OPEN / PENDING_OWNER_DECISION
RUNTIME_VALIDATION: NOT_PERFORMED
G4_REMEDIATED: NOT_ESTABLISHED
WORM_RUNTIME_VERIFIED: NOT_VERIFIED
OWNER_RESOURCE_APPROVAL: NOT_GRANTED
EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED
OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
```