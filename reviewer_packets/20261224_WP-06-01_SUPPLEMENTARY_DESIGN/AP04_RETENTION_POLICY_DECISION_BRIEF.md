# AP-04 审计记录留存政策决策材料

- **工单：** `WO-WP-06-01-SUPPLEMENTARY-DESIGN-01`
- **工作范围：** `WP-B`（AP-04 留存政策决策材料）
- **日期：** 2026-12-24
- **固定技术方案：** `WP-06-01 Independent Audit Storage Technical Plan v1.3`，commit `d5347d331ade79a0b28475ba07edf1b57a43b35a`
- **固定 Owner 审批准备包：** commit `8d93be2a0ed907399b3a66e894ca31436ea25f5c`
- **参照的 AP-04 既有材料：** `AP04_EVIDENCE_REGISTER.md`、`AP04_REQUEST_DRAFT.md`、`AP04_SERVICE_POLICY_DRAFT.md`、`CONDITIONAL_GATES.md`（均来自审核仓库既有分支，见 §7）
- **本文状态：** `SUPPLEMENTARY_DESIGN / OWNER_REVIEW_READY`
- **AP-04 状态：** `OPEN / EVIDENCE_MISSING`
- **WP-06-01 技术方案：** `NOT_APPROVED`
- **实施授权：** `NOT_GRANTED`

> 本文是决策材料，不是留存政策本身，不关闭 AP-04，不将 180 天写成已批准或生效的政策，不授权对外发送任何请求，也不产生资源、环境或实施授权。Owner 的决定必须与书面依据、责任主体和适用范围一致；执行方不得代填 Owner 决定字段。

## 1. 结论摘要

1. **AP-04 仍未闭合。** 既有 `WP-06-01_AP04_EVIDENCE_REGISTER.md` 的结论为 `AP-04: OPEN / EVIDENCE_MISSING`、`AP-04_COMPLIANCE_AUDIT_WRITTEN_BASIS: NOT_FOUND`、`AP-04_CLOSURE_READY: NO`。未发现合规/审计责任方出具的正式书面保留政策、制度条款、审批记录或可追溯的书面确认。
2. **180 天仅是设计草案值。** v1.3 §11.2 将其描述为“建议初始基线/草案值 180 天，`TBD-04`”，并说明容量表仅为计算方式示例；它不是合规依据，不构成 Owner 批准，也不是生效的保留政策。不能以 180 天作为资源采购、容量承诺或生产保留期限的依据。
3. **责任主体尚未确定。** 既有材料中责任方字段存在 `CUSTOMER_SERVICE_POLICY_CONTACT_PENDING` 与 `NOT_IDENTIFIED` 两种草案表述，均表示尚未指定；`AP-04_REQUEST_AUTHORIZATION: NOT_GRANTED`、`AP-04_EXTERNAL_REQUEST: NOT_SENT`、`AP-04_WRITTEN_POLICY: NOT_OBTAINED`。在 Owner 指定具体责任方并授权发送前，正式确认请求保持 `DRAFT / NOT_SENT`。
4. **必须按三类归档对象分别确认。** 业务审计归档（A）、ACC 事务日志与闭合索引（B）、独立日志归档（C）的责任主体、保留期、起算点、到期处置、法律保全与技术控制要求可能不同，不能用一条笼统“审计日志保留 180 天”覆盖。
5. **AP-04 是 Category A 前置门槛。** 未取得正式书面依据前，技术方案正式批准路径 A 不成立；WP-06-01 技术方案保持 `NOT_APPROVED`，资源审批、环境配置和实施授权均保持未授权。

## 2. 证据状态总表

| 核验项 | 当前状态 | 依据/说明 |
|---|---|---|
| 正式合规/审计书面政策 | `NOT_FOUND` | `AP04_EVIDENCE_REGISTER.md` 逐项核验未发现 |
| 责任方身份及职责依据 | `NOT_IDENTIFIED` / `PENDING` | 尚未指定具体责任岗位/人员及其授权依据；草案字段表述不一致但不改变“未确定”事实 |
| 保留期限（按 A/B/C 分类） | `NOT_ESTABLISHED` | 180 天仅为 v1.3 §11.2 草案值，未获正式确认 |
| 最低不可变保留期（WORM/Object Lock） | `NOT_ESTABLISHED` | 既有材料未给出；不能由技术方案自行推定 |
| 总保留期限及到期处置 | `NOT_ESTABLISHED` | 删除、归档、匿名化、冷存储或继续保留规则未确认 |
| 保留期起算点 | `NOT_ESTABLISHED` | 事件产生、写入、提交完成、对象锁定、业务完成或归档等起算事件未确认 |
| 法律保全/调查/诉讼/审计例外 | `NOT_ESTABLISHED` | 触发条件、审批主体、记录方式、解除条件均未确认 |
| 技术控制要求 | `NOT_ESTABLISHED` | 合规对象锁/WORM、版本控制、访问审计、删除审批、配置漂移告警等是否属强制要求未确认 |
| 对本项目及 A/B/C 的适用性 | `NOT_ESTABLISHED` | 未取得责任方逐类适用性结论 |
| 可追溯书面证据 | `NOT_FOUND` | 无正式文件编号、版本、生效日期、签发人/职务、签署记录及 SHA-256 可核验材料 |
| 请求授权状态 | `NOT_GRANTED` | 既有请求草案为 `DRAFT / NOT_SENT`；不得对外发送 |
| AP-04 关闭状态 | `OPEN / EVIDENCE_MISSING` | `AP-04_CLOSURE_READY: NO` |

### 2.1 既有候选证据为何不足以关闭 AP-04

`AP04_EVIDENCE_REGISTER.md` 已核对以下候选材料，均只能作为背景/设计输入，不能替代合规/审计责任方的正式书面政策：

- v1.3 §11.2 的 180 天草案建议；
- 既有批准门槛登记册、Owner 审批决定草案、文档接受决定；
- 前序审批准备报告及技术方案文档复核结论；
- 旧项目材料中的开放问题（`Q-49`）与旧原型范围建议（如“≥180 天”）；
- 既有 AP-04 请求草案、服务政策确认请求草案。

上述材料共同说明“需要确认保留期”，但不证明“哪个责任主体、依据什么规则、对哪些记录、从何时起算、保留多久、到期如何处理、有哪些例外”。因此 AP-04 不能关闭。

### 2.2 材料中的状态字段说明

- 既有 `AP04_SERVICE_POLICY_DRAFT.md` 中存在草案状态字段 `OPTION_A: SELECTED_BY_OWNER`；该字段出现在未发送的确认请求草案中，**不等于** AP-04 已关闭、保留政策已批准或书面依据已取得。本文不据此认定任何政策生效。
- 不同草案对责任方使用 `CUSTOMER_SERVICE_POLICY_CONTACT_PENDING` 或 `NOT_IDENTIFIED`；两者均表明尚未指定具体责任方，不应被解读为已有合规联系人。
- 既有材料均保持 `WP-06-01: NOT_APPROVED`、`OWNER_RESOURCE_APPROVAL: NOT_GRANTED`、`EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED`、`OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED`。本工单不改变这些状态。

## 3. 需要确认的三类归档对象

以下分类来自既有 AP-04 请求草案，保留其区分，不将三类合并为一个期限：

| 编号 | 归档对象 | 范围（草案） | 责任主体（待确认） | 保留期限（待确认） | 起算点（待确认） | 到期处置/例外（待确认） |
|---|---|---|---|---|---|---|
| A | 业务审计归档 | `RS-02` 业务审计桶；`events/`、`commits/`、`closures/`、`conflicts/`、`orphan_terminal/`、提交清单/摘要、校验记录及相关元数据 | 待 Owner 指定/责任方确认 | 待书面确认；180 天仅为草案 | 待确认 | 待确认 |
| B | ACC 事务日志/闭合记录与索引 | ACC 持久化事务日志、`open_intent`、`pending_manifest`、全局 `seq`/提交链头、唯一闭合记录/索引表、冲突记录、恢复/孤立终态记录 | 待 Owner 指定/责任方确认 | 待书面确认；不得默认等于 A | 待确认 | 待确认 |
| C | 独立日志归档 | `RS-05` 信任域 C：管理面/数据面访问日志、身份认证日志、KMS/存储管理操作日志、ACC leader/fencing/提交日志及告警记录 | 待 Owner 指定/责任方确认 | 待书面确认；v1.3 草案建议不短于业务审计，但非生效政策 | 待确认 | 待确认 |

> 说明：上述范围是 v1.3 设计中的对象类别，不代表这些资源已开通或已产生数据。B/C 是否与 A 适用同一责任主体、同一期限、同一保留锁定机制，必须由责任方逐类明确。

## 4. 180 天草案的来源与使用边界

### 4.1 现有依据

- v1.3 §11.2 写明：业务审计归档“建议初始基线不少于完成 WO-06 实施、独立验收及后续复核所需周期（草案值 180 天，`TBD-04`）”；管理面/访问日志“建议不短于业务审计保留期（草案值不短于 180 天，最终 `TBD-04`）”；并说明实际保留期须考虑法务、审计与成本。
- v1.3 §11.2 的容量表示例以“保留 180 天”为假设，仅用于说明计算公式，不是实测业务量或采购承诺。
- v1.3 §11.3 明确所有单价、币种、总额均为 `TBD`，无供应商报价，不得虚构。

### 4.2 禁止的使用方式

- 不得将 180 天写成“已批准政策”“已生效保留期”“合规要求”或“审计责任方确认值”；
- 不得以 180 天作为资源配额、容量采购、合同承诺或生产数据保留的依据；
- 不得以本决策材料或 `OPTION_A` 草案字段替代正式书面政策；
- 不得因技术方案文档被 Owner 接受（仅文档交付接受）而认定 AP-04 已关闭。

## 5. 责任主体与书面依据要求

### 5.1 需要确定的责任主体

至少需要明确：

1. 对 A（业务审计归档）承担合规/审计责任的组织、岗位或人员及其授权依据；
2. 对 B（ACC 事务日志/闭合索引）承担数据完整性、运行保留与技术处置责任的主体；
3. 对 C（独立日志归档）承担安全管理、日志归档与保留责任的主体；
4. 若三类由不同主体负责，应分别出具确认并分别列明期限、起算点、例外和技术控制；若同一主体统一确认，也必须逐类列明，不得以一个笼统期限覆盖。

### 5.2 正式书面依据应包含的最低内容

| 要素 | 最低要求 | 当前状态 |
|---|---|---|
| 出具方/责任主体 | 组织/部门、责任人姓名或岗位、职务；有权确认的类别（A/B/C） | 未取得 |
| 文件标识 | 文件编号、版本、生效日期（及修订日期，如适用） | 未取得 |
| 保留期限 | 按 A/B/C 分别给出最低不可变保留期与总保留期限，说明二者关系 | 未取得 |
| 范围与边界 | 适用对象、不适用范围、是否覆盖重试/恢复/补记/冲突/孤立终态/更正记录 | 未取得 |
| 起算点 | 按类别说明起算事件；不同业务场景是否不同 | 未取得 |
| 合规依据 | 适用法规、监管要求、合同或内部政策；适用司法辖区/区域；依据文件版本 | 未取得 |
| 到期处置 | 删除、归档、匿名化、冷存储或继续保留；审批与执行主体 | 未取得 |
| 法律保全/例外 | 触发条件、审批主体、记录方式、解除条件及对原期限的影响 | 未取得 |
| 技术控制 | WORM/合规对象锁、版本控制、访问审计、删除审批、配置漂移告警等要求 | 未取得 |
| 适用性结论 | 明确确认对本项目 WP-06-01 及 A/B/C 的适用性；部分适用需说明条件 | 未取得 |
| 签发与证据 | 签发人职务、签发日期、签署/批准记录；电子确认保留原文及可验证 SHA-256 | 未取得 |

### 5.3 非正式回复的处理

口头答复、聊天意见、未注明责任主体或依据的说明、仅有“建议 180 天”的邮件，不得直接登记为正式政策依据。应记录来源、日期、回复人身份、内容摘要和缺口，继续维持 `AP-04: OPEN / EVIDENCE_MISSING`；是否补充授权并重新发起正式请求，由 Owner 决定。

## 6. Owner 决策选项（待 Owner 选择，不代填）

> 以下选项仅针对 AP-04 政策依据与后续处理，不批准技术方案、资源或实施。各选项可组合；无论选择哪项，在未取得并核验正式书面依据前，AP-04 不得登记为 `CLOSED`。

### 选项 A：指定责任方并授权发出正式确认请求（推荐用于闭合 AP-04）

- **内容：** Owner 指定具体合规/审计责任方及职务，填写授权依据，授权按既有请求草案（或修订版）向对方发出正式请求，并设定回复期限。
- **前提：** Owner 明确授权发送；执行方当前无发送授权，不自行联系外部主体。
- **结果：** 取得正式书面政策/确认后，由独立 Reviewer 核验文件要素、范围、期限、SHA-256 与适用性；再由 Owner 在正式决定中登记 `AP-04: CLOSED`。在此之前 AP-04 仍 `OPEN / EVIDENCE_MISSING`。
- **风险/限制：** 外部回复时间不确定；若对方无权确认，需按回复指引转向有权责任岗位，可能延长周期。

### 选项 B：Owner 先给出阶段性技术输入，但保留 AP-04 OPEN

- **内容：** Owner 在未取得正式合规/审计依据前，可记录一个明确的“阶段性技术最小保留要求/设计假设”（例如继续使用 180 天作为容量测算假设，或给出其他天数），用于继续补充设计、容量估算和方案对比，但明确标注其为 **阶段性技术假设，不是政策，不关闭 AP-04**。
- **前提：** 该阶段性输入不得被写成合规要求、不得形成生产承诺、不得作为资源采购或实施依据；仍需继续履行选项 A 或等价正式确认。
- **结果：** 可减少设计等待，但 WP-06-01 技术方案正式批准路径 A 仍受 AP-04 门槛阻断；资源审批与实施授权仍不产生。
- **风险/限制：** 若最终正式政策与阶段性假设不同，容量、费用、资源规格和保留配置需重算，存在返工和超支风险。

### 选项 C：暂缓正式技术方案批准，维持现状

- **内容：** 在 AP-04 正式依据取得前，不推进技术方案正式批准（保持 `DEFER` / `NOT_APPROVED`），不启动资源审批或实施授权；仅继续可独立开展的设计准备。
- **前提：** Owner 接受项目进度延后；无需对外发送请求（除非另行选择选项 A）。
- **结果：** AP-04 保持 `OPEN / EVIDENCE_MISSING`；风险最低但里程碑延期。
- **风险/限制：** 可能阻塞 WP-06-01 后续工作包和 G4 修复路径；不能通过时间经过自动视为批准。

### 选项 D：拒绝或退回当前保留期方案（若 Owner 认为 180 天不可接受或依据不成立）

- **内容：** Owner 明确不接受以 180 天作为设计基线假设，要求重新评估保留需求、成本或方案；在正式政策取得前，WP-06-01 保持 `NOT_APPROVED`。
- **前提：** 需记录拒绝理由和后续要求（例如缩短/延长、分类设定、改用其他保留机制）。
- **结果：** 可能需要修订 v1.3 §11.2/§4/§11 及相关验证与资源需求，并重新提交复核；本工单不执行修订。
- **风险/限制：** 设计与评审返工；若拒绝但无替代政策，AP-04 仍缺失。

### 执行方建议（不代替 Owner 决定）

从合规门槛完整性出发，建议优先选择 **选项 A + 在等待期间可并行采用选项 B 的阶段性技术假设（明确标注不是政策）**；在 AP-04 未取得书面依据前，不建议将技术方案登记为正式 `APPROVED`，也不建议以 180 天为依据批准任何资源或采购。

## 7. 既有 AP-04 材料及来源

| 材料 | 来源分支/提交 | 关键状态 |
|---|---|---|
| `WP-06-01_AP04_EVIDENCE_REGISTER.md` | 审核仓库 `review/20261224-wp-06-01-formal-approval-decision-prep`（工单 `WO-WP-06-01-FORMAL-APPROVAL-DECISION-PREP`） | `AP-04: OPEN / EVIDENCE_MISSING`；`AP-04_CLOSURE_READY: NO` |
| `WP-06-01_AP04_RETENTION_CONFIRMATION_REQUEST_DRAFT.md` | 审核仓库 `review/20261224-wp-06-01-ap04-request-draft`，`99db2af7664da8da0bab1c3cd54b0adeda27ce44` | `DRAFT / NOT_SENT`；`AP-04_REQUEST_AUTHORIZATION: NOT_GRANTED`；责任方 `NOT_IDENTIFIED` |
| `WP-06-01_AP04_SERVICE_POLICY_CONFIRMATION_REQUEST_DRAFT.md` | 审核仓库 `review/20261224-wp-06-01-ap04-service-policy-draft`，`fc9ffea6c6cff223fb8491f76803be66a21bdf13` | `DRAFT / NOT_SENT`；责任方 `CUSTOMER_SERVICE_POLICY_CONTACT_PENDING`；外部请求未发送 |
| `WP-06-01_APPROVAL_GATES_REGISTER` / `CONDITIONAL_GATES.md` | 审核仓库 `review/20261224-wp-06-01-formal-approval-decision-prep`，`6428dc820224e595415bfcf8d3428c8aca1ce98a` | `G-02 AP-04: OPEN / EVIDENCE_MISSING`，Category A |
| v1.3 §11.2、§11.3 | commit `d5347d331ade79a0b28475ba07edf1b57a43b35a` | 180 天仅为草案值；费用/配额 `TBD` |

## 8. Owner 决策记录区（待填写，不得代填）

```text
WORK_ORDER: WO-WP-06-01-SUPPLEMENTARY-DESIGN-01
AP-04: OPEN / EVIDENCE_MISSING
AP-04_COMPLIANCE_AUDIT_WRITTEN_BASIS: NOT_FOUND
AP-04_CLOSURE_READY: NO
AP-04_RESPONSIBLE_PARTY: [待 Owner 指定；草案状态为 PENDING/NOT_IDENTIFIED]
AP-04_REQUEST_AUTHORIZATION: [待 Owner 决定：GRANTED / NOT_GRANTED]
AP-04_EXTERNAL_REQUEST: NOT_SENT
AP-04_WRITTEN_POLICY: NOT_OBTAINED
OWNER_AP04_DECISION: [待 Owner 填写：选项 A / B / C / D 或其组合及明确表述]
OWNER_AP04_INTERIM_TECHNICAL_ASSUMPTION: [如选 B，待 Owner 填写天数及用途边界；不是政策]
OWNER_AP04_POLICY_SCOPE: [如已取得正式政策，待 Owner 按 A/B/C 填写]
OWNER_AP04_CLOSURE: [待 Owner 填写：OPEN / CLOSED；未取得正式书面依据前必须为 OPEN]
WP-06-01: NOT_APPROVED
OWNER_RESOURCE_APPROVAL: NOT_GRANTED
EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED
OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
```

```text
DOCUMENT: AP04_RETENTION_POLICY_DECISION_BRIEF.md
STATUS: OWNER_REVIEW_READY
AP-04: OPEN / EVIDENCE_MISSING
POLICY_180_DAYS: DRAFT_ONLY / NOT_APPROVED / NOT_EFFECTIVE
EXTERNAL_REQUEST: NOT_SENT
RESOURCE_PROVISIONED: NO
IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
```