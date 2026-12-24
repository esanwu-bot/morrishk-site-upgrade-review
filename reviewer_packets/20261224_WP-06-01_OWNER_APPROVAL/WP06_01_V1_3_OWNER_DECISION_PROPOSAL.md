# WP-06-01 v1.3 Owner 决策建议

- **工单编号：** `WO-WP-06-01-OWNER-APPROVAL-01`
- **交付物：** Owner 审批建议与待决问题
- **编制日期：** 2026-12-24
- **基准交付版本：** `WP-06-01` Independent Audit Storage Technical Plan v1.3
- **固定审查基线：** `esanwu-bot/morrishk-site-upgrade-review` / 分支 `review/20261223-wp-06-01-audit-storage-plan` / commit `d5347d331ade79a0b28475ba07edf1b57a43b35a`
- **工单状态：** `OWNER_REVIEW_READY`
- **文档交付状态：** `OWNER_ACCEPTED`（此前已由 Owner 接受；本次不重复决策）
- **待决事项：** 技术方案、资源需求、`AP-04`、`AP-05`（`PENDING_OWNER_DECISION`；本文件不构成 Owner 决定、不构成批准）

> 本建议基于固定提交的只读审查、独立 SHA-256 复核、资源需求核对及既有披露核对形成。它不代替 Owner 作出任何决定，也不修改原始 v1.3 交付文件或历史提交。

## 1. 建议结论汇总

审批结论按工单要求分别给出，不合并：

| 决策事项 | 允许结论 | 本工单建议 | 说明 |
|---|---|---|---|
| v1.3 文档交付 | 已关闭 — `OWNER_ACCEPTED`（原允许结论：ACCEPT / CHANGES_REQUIRED / REJECT） | **无需重复决策** | 此前 Owner 已通过 `OWNER_DECISION_WO-WP-06-01-DOC-ACCEPTANCE_20261224.md` 接受 v1.3 文档交付，接受范围仅限文档交付，并保留 Reviewer 的 `PASS_WITH_DISCLOSURE` 及全部披露。固定提交、三份文件字节/SHA-256/UTF-8 与清单一致；本次仅确认文档交付状态为 `OWNER_ACCEPTED`，不要求 Owner 再次决定，也不将文档接受视为技术方案批准或运行验证通过。 |
| 技术方案 | APPROVE / APPROVE_WITH_CONDITIONS / DEFER / REJECT | **DEFER** | 设计文档内部逻辑完整、未发现足以否决的架构矛盾；但 `AP-04` 仍 `OPEN` 且无合规/审计书面依据、`AP-05` 待 Owner 决定、供应商与 ACC 能力未获书面确认、v1.3 缺少 D-15/`product.read` 兼容性映射。现阶段建议暂缓正式批准，保持 `WP-06-01: NOT_APPROVED`；若 Owner 同案关闭 `AP-04` 并处理 `AP-05`，可改为 `APPROVE_WITH_CONDITIONS`（仅限设计基线）。 |
| 资源需求 | ACCEPT / ACCEPT_WITH_CONDITIONS / DEFER / REJECT | **ACCEPT_WITH_CONDITIONS** | `RS-01`～`RS-10` 资源类别完整，容量公式与示例算术正确，费用/配额/规格均如实标为 `TBD` 或待确认；但 `RS-03` 规格、报价/配额、环境/网络、逐资源责任与回收流程未量化。仅接受需求范围与清单结构，不构成资源批准、采购或开通授权。 |
| 资源配置授权 | NOT_GRANTED | **NOT_GRANTED** | 未取得供应商报价/配额、预算批准、环境方案与正式资源审批；资源需求接受不产生资源配置授权。 |
| 环境准备授权 | NOT_GRANTED | **NOT_GRANTED** | 隔离环境、网络、IdP/KMS、break-glass、日志导出与操作窗口尚未指定及审批。 |
| 实施授权 | NOT_GRANTED | **NOT_GRANTED** | 未签发独立实施授权；不得进入源码、数据库、测试、部署、凭据或环境操作。技术方案或资源需求接受均不自动产生实施授权。 |

**总体建议：** 文档交付已为 `OWNER_ACCEPTED`，本次不重复要求决定；暂缓技术方案正式批准与资源批准；由 Owner 决定 `AP-04` 正式保留期政策（并取得合规/审计责任方书面依据或确认）、`AP-05` 残余风险接受及资源需求是否按 `ACCEPT_WITH_CONDITIONS` 接受，明确是否要求先完成 D-15/`product.read` 映射及供应商书面确认；在上述前置明确前，不进入资源配置、环境准备或实施授权。

## 2. 分项建议理由

### 2.1 v1.3 文档交付：状态 `OWNER_ACCEPTED`（无需重复决策）

1. **此前 Owner 决定：** `OWNER_DECISION_WO-WP-06-01-DOC-ACCEPTANCE_20261224.md` 已登记 `DOCUMENT_DELIVERY_ACCEPTANCE: ACCEPTED_BY_OWNER`、`WORK_ORDER_STATUS: CLOSED`、`EFFECTIVE_STATUS: EFFECTIVE`，固定对象为 v1.3 commit `d5347d3…`；同时明确 `WP-06-01: NOT_APPROVED` 及资源/开通/实施均未授权。
2. **固定基线可验证：** 从固定 commit `d5347d331ade79a0b28475ba07edf1b57a43b35a` 直接读取并重算三份文件字节数与 SHA-256，结果与原始清单一致；严格 UTF-8 通过；相对原始基线 `39ed0d706b418e03c84cd857f7f09335a224fe05` 仅变更这三份文件，无越界文件变更。
3. **文档内容完整：** 技术方案覆盖背景与 G4 关系、信任域、权限分离、合规对象锁/WORM、管理面审计、ACC 单飞行与提交清单物化屏障、快照与采集完整性、写入/恢复接口、故障与篡改验证方法、备选方案比较、风险/TBD 清单与资源需求；执行报告区分了文本编制、Git 交付阶段与未执行事项。
4. **边界与披露：** 文档明确 `WP-06-01: NOT_APPROVED`、资源/开通/实施均未授权，未将供应商能力、报价、测试或运行验证写成已确认事实；既有 `PASS_WITH_DISCLOSURE` 披露（WORM 运行未验证、对象存储一致性/条件写未验证、leader fencing/T1/T1-M/快照无运行证据、`V-06-06-05` 为计划、`G4` 未修复）继续保留；本次还保留 D-15/`product.read` 兼容性缺口与证据来源披露，详见 §3。

### 2.2 技术方案：建议 `DEFER`（暂缓正式批准）

**为何不是 `REJECT`：** v1.3 作为独立审计存储架构设计文档，在以下方面未发现足以否决的阻塞性矛盾：

- 信任域 A/B/C 与角色权限矩阵能回应 `WO_OD_Q3A_04` G4 的运维隔离/防篡改失败根因；
- 合规模式对象锁/WORM 的强制要求与拒绝治理模式替代的边界清晰；
- ACC 单一 leader + fencing + 持久化事务日志 + 单飞行 `OPEN` `INTENT` + T1/T1-M 顺序物化屏障 + 唯一 `original_pre_seq` 闭合仲裁，形成了自洽的序号、提交与闭包协议；
- 对异常、恢复、冲突、孤立终态、`OUTCOME_UNKNOWN`、人工闭合及 fail-closed 均有明确规则；
- 资源与风险 TBD 如实披露，没有以未验证能力冒充现状。

**为何当前不是 `APPROVE` 或 `APPROVE_WITH_CONDITIONS`：**

1. **`AP-04` 为 Category A 且仍 `OPEN / PENDING_OWNER_DECISION`：** 方案 §11.2 的 180 天仅是草案；当前没有正式保留期政策，也没有合规/审计责任方的书面依据或确认。按既有审批门槛登记册，若未在正式批准决定中同案关闭 `AP-04`，不能选择批准（选项 A 不成立）。
2. **`AP-05` 尚未决定：** `RK-05`（应用 VM root 提交前伪造/抑制）、`RK-06`（平台超级管理员最终控制）、`RK-12`（ACC 可用性/fencing/事务日志）、`RK-13`（Writer API 滥用/阻塞写入）等残余风险需要 Owner 明确接受或附加条件；不能由执行方代填。
3. **供应商与 ACC 真实能力未确认：** Compliance Mode/WORM 不可绕过、对象版本/条件写、强一致性/一致快照、ACC 事务存储/唯一约束/leader fencing/接入队列、日志归档独立保留等均为设计要求，无供应商书面材料或运行证据。虽然这些可作为后续独立门槛，但在缺少任何书证与报价时，建议先保持 `DEFER` 更符合风险控制。
4. **D-15/`product.read` 兼容性未证明：** 固定 v1.3 未提及 D-15 或 `product.read`；应用基线 `96ec641…` 的现有审计是单事件 JSONL（operation 固定、参数名白名单仅 `{"document_id"}`），不具备 v1.3 要求的 `pre`/终结/全局 `seq`/幂等/恢复协议。需要在实施设计前补充应用侧映射与改造方案（详见技术审查 §3.8），当前不能宣称“与现有审计实现兼容”。
5. **资源与运行验证缺口：** 报价/配额/环境/容量全部未确定；全部验证项 `V-06-01-01`～`V-06-06-05` 未执行，`G4` 未修复。这些虽不必然阻止设计基线批准，但应在批准范围与条件中明确隔离，且不得被误解为实施就绪。

**改为 `APPROVE_WITH_CONDITIONS` 的条件（仅供 Owner 选择）：** 如果 Owner 在同一正式决定中：
- 明确选择业务审计与日志归档的正式保留期政策，附合规/审计责任方书面依据或确认，并登记 `AP-04 CLOSED`；
- 明确接受或附条件处理 `AP-05` 所列残余风险；
- 明确批准范围仅限设计基线，并确认供应商书面能力确认、D-15/product.read 映射与实现设计、正式报价/配额、资源审批、独立实施授权仍为后续独立门槛；

则可将技术方案结论改为 `APPROVE_WITH_CONDITIONS`（仅限设计基线），但 `WP-06-01` 的 `APPROVED` 状态也只能限于设计基线，且不产生任何资源、环境或实施授权。

### 2.3 资源需求：建议 `ACCEPT_WITH_CONDITIONS`

1. **清单覆盖完整：** `RS-01`～`RS-10` 覆盖独立账号/安全域、业务审计对象桶、ACC HA、审计读取路径、独立日志归档域、KMS、私有网络端点、管理访问设施、告警监控和可选备份/复制，与方案架构对应。
2. **公式与示例可复核：** §11.2 公式结构合理；示例表三档数值经独立复算与方案一致（51.2 MB/512 MB/5.12 GB 日原始量；13.82 GB/138.24 GB/1.38 TB 规划容量），并明确是假设示例、不是实测或报价依据。
3. **没有虚构价格/配额：** §11.3 全部单价、币种、总额均为 `TBD`；各资源容量/配额为 `TBD-06`/`TBD-07` 或公式；符合“缺估算依据不得补造确定值”的要求。
4. **需要附条件接受的原因：** `RS-03`（ACC）未给出 CPU/内存/事务存储/IOPS/HA/RPO/RTO 规格；所有费用/配额/供应商未定；内部实施与运维人力成本未计入；逐资源申请/配置/运维/回收责任与保留到期后的处置流程未明确；`RS-08`/`RS-10` 的 0/1 选择未基于现状评估；示例未计入 `Growth_factor`。因此只能接受其作为需求范围基线，不能视为已具备采购或开通条件。

**资源需求接受的附加条件：**

1. Owner 确定正式保留期政策并关闭 `AP-04`（须有合规/审计责任方书面依据或确认）。
2. 取得供应商书面能力确认（至少覆盖 Compliance Mode/WORM、版本/条件写、强一致性/快照、日志独立保留/导出、权限隔离、配额）及正式报价/费用计算器结果、币种、计费周期、配额与预算。
3. 明确环境/区域/数据驻留、独立账号/组织单元、私网端点/出口、IdP/vault、KMS 方案、break-glass 与日志导出设计。
4. 补充 ACC 部署/HA/事务日志/备份/恢复容量与 RPO/RTO 设计，并按 `TBD-05`/`TBD-07`/`TBD-11` 复核容量。
5. 为 `RS-01`～`RS-10` 指定申请/配置/运维/告警/回收责任角色，明确保留到期后处置、密钥销毁、备份清理与供应商退出迁移方案。
6. 将内部实施、运维、审计配合人力成本纳入预算评估。
7. 资源批准后再单独签发实施授权；资源需求接受不构成资源采购/开通、环境准备或实施授权。

### 2.4 资源配置授权、环境准备授权、实施授权

三项均为 **`NOT_GRANTED`**：

- 未取得供应商报价/配额/预算和 Owner 书面资源批准；
- 未确定隔离环境、网络、IdP/KMS、break-glass、日志导出与操作窗口；
- 未签发独立实施授权文件，未指定环境标识、工作包、时间窗口、测试数据与证据要求；
- 技术方案与资源需求的任何接受均不自动产生上述授权。

## 3. 必须保留和新增的披露

> 编号说明：本节 `D-01`～`D-08` 为本审批包的技术/资源披露编号；独立复核报告中的 `D-01`～`D-03` 为复核披露编号，两者分别记录于交付说明 §9。

| 编号 | 披露事项 | 来源/状态 | 对 Owner 决定的影响 |
|---|---|---|---|
| `D-01` | Object Lock/WORM 实际能力、对象存储一致性/条件写/版本读取/保留语义、leader fencing/T1/T1-M/快照隔离均无运行证据 | 既有 Owner 文档交付接受 D-04；v1.3 §8/§10；本次核对仍成立 | 不得把文档接受或设计批准写成 WORM 已验证、G4 已修复或生产可用 |
| `D-02` | `V-06-06-05` 是计划性控制措施，不是已执行测试证据；全部 `V-06-01-01`～`V-06-06-05` 未执行 | 既有 D-04；v1.3 §8；本次核对仍成立 | 运行验证必须留到后续独立实施授权与验收阶段 |
| `D-03` | `AP-04` 保留期政策为 Category A 且仍 `OPEN`；草案 180 天不是批准政策；无合规/审计责任方书面依据或确认 | 既有审批门槛登记册；v1.3 §11.2；本次核对仍成立 | 未同案关闭 `AP-04` 前不得按选项 A 批准；只能暂缓并保持 `WP-06-01: NOT_APPROVED` |
| `D-04` | 供应商能力、报价、配额、环境、IdP/KMS/break-glass/日志导出均为 `TBD`/`NOT_VERIFIED`；无供应商原始材料 | 既有 `AP-06`～`AP-08`、`IP-01`～`IP-05`；v1.3 §10.2/§11；本次核对仍成立 | 资源审批/实施前必须取得书面材料与报价；不得采购/开通 |
| `D-05` | v1.3 未包含 D-15 / `product.read` 兼容性分析；应用基线 `96ec641…` 当前为单事件 JSONL 审计（operation 固定 `product.read`、参数名白名单仅 `{"document_id"}`），不具备 v1.3 的 `pre`/终结/全局 `seq`/幂等/恢复模型 | 本次技术审查发现 | 进入实施设计前需补充应用侧映射/改造方案；不能宣称已兼容；该改造需另行授权 |
| `D-06` | 审核仓库现有材料中未定位到 v1.3 原始独立 Reviewer 结果文件；`PASS_WITH_DISCLOSURE` 仅在既有审批准备报告/门槛登记册及 Owner 文档交付接受记录中有记载且相互一致 | 本次来源核对发现 | 本工单不伪造原始 Reviewer 证据；Owner 可在审批档案中补齐/确认原始记录；该项不影响固定 v1.3 文件本身哈希核验 |
| `D-07` | 前置工单 `WO_OD_Q3A_06-WP-06-01-PLAN` v3 的独立 Owner 接受记录未在本地/审核仓库中定位；其文件正文仍为 `READY_FOR_OWNER_REVIEW` / `OWNER_WORK_ORDER_ACCEPTANCE: PENDING`，方案与执行报告称依据任务说明中的 Owner 指令 | 本次来源核对发现 | 需 Owner 确认/补齐审批档案；不得将方案内的声称写成已核验独立书面接受记录 |
| `D-08` | 资源需求无报价/配额、`RS-03` 规格未量化、内部实施/运维成本未估算、逐资源责任与回收流程不完整；容量示例未计 `Growth_factor` | 本次资源审查发现 | 资源需求仅可按 `ACCEPT_WITH_CONDITIONS` 接受为范围基线；资源批准前补齐 |

## 4. Owner 可选路径

### 路径 1：暂缓批准（本工单推荐）

- 文档交付：`OWNER_ACCEPTED`（已接受，无需重复决定；保留 D-01～D-08 披露）。
- 技术方案：`DEFER`，`WP-06-01: NOT_APPROVED`。
- 资源需求：`ACCEPT_WITH_CONDITIONS`（仅需求范围）。
- 资源配置/环境准备/实施授权：`NOT_GRANTED`。
- 后续动作：先取得正式保留期政策 + 合规/审计书面依据或确认；明确 `AP-05`；补充 D-15/product.read 映射；向候选供应商取得书面能力确认与报价/配额；再重新提交 Owner 决定。

**适用：** 当前无法同案关闭 `AP-04`、未取得合规书面依据、希望先验证供应商 Compliance Mode/ACC 能力与报价、或要求先补齐 D-15/product.read 兼容性设计。

### 路径 2：有条件批准设计基线（仅在设计基线范围内）

- 文档交付：`OWNER_ACCEPTED`（已接受，无需重复决定）。
- 技术方案：`APPROVE_WITH_CONDITIONS`（仅限 v1.3 设计基线，且必须在同一决定中明确正式保留期政策 + 合规/审计责任方书面依据或确认并关闭 `AP-04`，逐项处理 `AP-05`，将 D-15/product.read 映射、供应商能力确认、报价/配额、独立实施授权列为后续强制条件）。
- 资源需求：`ACCEPT_WITH_CONDITIONS`。
- 资源配置/环境准备/实施授权：仍为 `NOT_GRANTED`。

**适用：** Owner 能同案提供并确认 `AP-04` 所需政策与合规依据，愿意接受/附条件处理 `AP-05` 残余风险，并只批准设计基线。**不得**将本路径解释为资源批准、环境访问或实施授权。

### 路径 3：拒绝或退回技术方案/资源方案

- 文档交付：`OWNER_ACCEPTED`（既有接受记录保持有效；本路径不重新决定文档交付；如发现新问题应另行记录和处理，不回改既有接受记录）。
- 技术方案：`REJECT` 或要求重新设计（例如认为 ACC 单飞行串行化、独立审计域或合规对象锁成本/可行性不可接受，或要求改用方案 B/C）。
- 资源需求：`REJECT` 或重新编制。
- 资源配置/环境准备/实施授权：仍为 `NOT_GRANTED`。
- 后续：明确拒绝理由与重新提交/复核要求；必要时评估备选架构或供应商。

## 5. 待 Owner 决策的问题

1. **文档交付（已关闭）：** `WP-06-01` v1.3 文档交付已为 `OWNER_ACCEPTED`（依据 `OWNER_DECISION_WO-WP-06-01-DOC-ACCEPTANCE_20261224.md`），本次不再要求重复决定；D-01～D-08 披露继续保留。
2. **技术方案：** 是否批准 v1.3 作为技术设计基线？若批准，是否同意范围严格限于设计基线、且 D-05～D-07 作为后续补齐/确认事项？在 `AP-04` 未关闭前是否选择暂缓？（建议 `DEFER`）
3. **正式保留期政策（`AP-04` / `TBD-04`）：** 业务审计与日志归档的正式保留期分别是多少？合规依据是什么？合规/审计责任方的书面依据或确认是否已取得？是否在同案登记 `AP-04 CLOSED`？（未提供前不得批准路径 2）
4. **残余风险（`AP-05`）：** 是否接受 `RK-05`、`RK-06`、`RK-12`、`RK-13` 等残余风险，或附加何种条件（监测、批准权限、合同约束、保险/应急处置等）？
5. **D-15/product.read 兼容性：** 是否要求先补充 D-15/`product.read` → ACC 的字段/事件/失败语义映射与应用侧改造设计，再进入资源或实施审批？（建议要求）
6. **资源需求：** 是否按 `ACCEPT_WITH_CONDITIONS` 接受 `RS-01`～`RS-10` 作为需求范围基线？是否确认资源报价/配额、环境/网络、ACC 规格与逐资源责任/回收方案需在资源审批前补齐？
7. **供应商与报价：** 是否授权采购/基础设施负责人向候选供应商取得书面能力确认与正式报价（仅询价/评估，不构成采购或开通）？候选供应商/区域/数据驻留要求是否已确定？
8. **后续授权顺序：** 是否确认按“已完成的文档交付接受 → 技术方案/保留期与风险决定 → 供应商能力与报价确认 → 资源审批 → 独立实施授权”的顺序推进，且任何一步不自动产生下一步授权？

## 6. Owner 决定记录区（当前空白，不得由执行方代填）

```text
WORK_ORDER: WO-WP-06-01-OWNER-APPROVAL-01
REVISION: R1
FIXED_COMMIT: d5347d331ade79a0b28475ba07edf1b57a43b35a
DOCUMENT_DELIVERY_STATUS: OWNER_ACCEPTED
DOCUMENT_DELIVERY_DECISION: CLOSED_BY_PRIOR_OWNER_ACCEPTANCE
OWNER_DECISION_STATUS: PENDING_OWNER_DECISION
TECHNICAL_PLAN_DECISION: [待 Owner 填写：APPROVE / APPROVE_WITH_CONDITIONS / DEFER / REJECT]
RESOURCE_REQUIREMENTS_DECISION: [待 Owner 填写：ACCEPT / ACCEPT_WITH_CONDITIONS / DEFER / REJECT]
FORMAL_RETENTION_POLICY: [待 Owner 填写：业务审计保留期 / 日志归档保留期 / 合规依据]
AP-04_CLOSURE: [待 Owner 填写：CLOSED / OPEN]
AP-05_CLOSURE: [待 Owner 填写：CLOSED / OPEN 或具体接受条件]
OWNER_RESOURCE_APPROVAL: NOT_GRANTED
RESOURCE_CONFIGURATION_AUTHORIZATION: NOT_GRANTED
ENVIRONMENT_PREPARATION_AUTHORIZATION: NOT_GRANTED
IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
OWNER_DECISION_DATE: [待 Owner 填写]
OWNER_DECISION_RECORD_OR_COMMIT: [待 Owner 填写]
```

**最终原则：** 先审查、再决策、再单独授权。在 Owner 明确填写决定前，`WP-06-01` 保持 `NOT_APPROVED`，本建议文件不得作为批准依据。

## 7. 明确不产生的授权

本工单不授权，亦不得由本建议或任何文档交付接受推定：

- 修改应用仓库、业务代码、数据库结构或执行 DDL；
- 连接数据库、迁移数据或读取真实业务数据/证据/审计记录；
- 创建、部署、启动审计存储、ACC、对象存储桶、KMS、堡垒机或网络资源；
- 申请/开通云资源、服务器、存储、数据库、网络或采购任何服务；
- 生成、分发、读取或配置生产/非生产凭据、密钥、证书；
- 部署 Keycloak 或修改 OAuth/JWKS 配置；
- 执行测试、故障注入、恢复实验、压测、部署、集成验证或生产验证；
- 修改已交付的 WP-06-01 v1.3 原始固定提交或历史审核记录；
- 创建 PR、合并代码或关闭 `WO_OD_Q3A_04`；
- 将文档交付接受、技术方案设计批准或资源需求接受等同于 `G4` 已修复或运行验证通过。

```text
WORK_ORDER: WO-WP-06-01-OWNER-APPROVAL-01
REVISION: R1
DOCUMENT_DELIVERY_STATUS: OWNER_ACCEPTED
RECOMMENDED_TECHNICAL_PLAN: DEFER
RECOMMENDED_RESOURCE_REQUIREMENTS: ACCEPT_WITH_CONDITIONS
OWNER_RESOURCE_APPROVAL: NOT_GRANTED
RESOURCE_CONFIGURATION_AUTHORIZATION: NOT_GRANTED
ENVIRONMENT_PREPARATION_AUTHORIZATION: NOT_GRANTED
IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
WP-06-01: NOT_APPROVED
```

## 8. R1 状态同步记录

- 独立复核（固定提交 `8d93be2a0ed907399b3a66e894ca31436ea25f5c`）结论为 `PASS_WITH_DISCLOSURE`；其 `D-01` 指出原审批材料把已由 Owner 接受的文档交付再次列为待决。
- 本次 R1 修订仅同步状态：将 v1.3 文档交付登记为 `OWNER_ACCEPTED`，关闭该重复待决项；保留该复核的 `D-02`（应用源码未由复核方独立重跑）与 `D-03`（SHA-256 清单未由复核方独立重算原始字节）披露。
- 技术方案 `DEFER`、资源需求 `ACCEPT_WITH_CONDITIONS`、资源配置/环境准备/实施授权 `NOT_GRANTED` 的建议不变；`WP-06-01` 保持 `NOT_APPROVED`。
- 本次修订不修改已复核提交 `8d93be2…` 或 v1.3 固定提交 `d5347d3…`，仅在其后形成新提交。