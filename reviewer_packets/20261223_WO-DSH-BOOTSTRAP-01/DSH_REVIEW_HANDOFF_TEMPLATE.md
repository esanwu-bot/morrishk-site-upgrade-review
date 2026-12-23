# DSH Reviewer 交接模板

| 项目 | 内容 |
|---|---|
| 文档标识 | DSH-REVIEW-HANDOFF-TEMPLATE |
| 版本 | 0.2-draft-r1 |
| 前版 | 0.1-draft（初审提交 `fe947beb43141f25536b701b25bd5e5769034864`） |
| 编制角色 | DSH Next（向 Owner 指定的独立 Reviewer 提出交接） |
| 独立 Reviewer 角色 | ChatGPT（由 Owner 指定） |
| 依据工单 | WO-DSH-BOOTSTRAP-01 |
| 修订依据 | WO-DSH-BOOTSTRAP-01 — R1 修订任务（Owner 有限授权） |
| 修订范围 | 仅 R-01～R-04 文档修订；不构成业务实施授权 |
| 文档状态 | `REVISION_SUBMITTED_FOR_REVIEW`（R1 修订稿模板，待第二轮独立复核；模板本身不是实际复核记录） |

> **统一版本说明（0.2-draft-r1）：** 本文件与同批其余五份治理文档同版，本版仅落实 R-01～R-04 修订。提交状态为 `REVISION_SUBMITTED_FOR_REVIEW`，仅表示修订稿已提交供第二轮独立复核；不表示 Owner 已接受、工单已批准/生效/关闭，也不授予任何业务实施授权。
>
> **交接定位：** 本模板只用于 DSH 整理并提交待独立复核的材料和范围，不代替复核意见，不代替 Owner 决定，不授予执行 Agent 实施权限。实际交接须在 Owner 明确的复核安排/范围内进行；模板本身不是交接或复核已发生的证据，实际发生情况按第 8 节与跟踪字段如实记录。

## 1. 交接元数据

```yaml
handoff_id: "{{HANDOFF-YYYYMMDD-NNN}}"
linked_work_order_id: "{{WO-...}}"
linked_task_or_execution_report_ids: ["{{TASK-... / REPORT-...}}"]
handoff_requester: "{{DSH Next / 实例}}"
independent_reviewer: "{{ChatGPT（Owner 指定）；若 Owner 指定他人则照录}}"
handoff_created_at: "{{ISO 8601 时间与时区}}"
review_requested_at: "{{ISO 8601 时间与时区}}"
review_round: "{{第 N 轮 / 补正后复核等}}"
owner_review_request_ref: "{{Owner 指定复核范围/启动复核的依据；没有则不发起实际交接}}"
report_submission_status: "{{SUBMITTED（对应执行报告已提交） | NOT_APPLICABLE（如不适用）}}"
dsh_receipt_status: "{{RECORDED（对应报告已完成 DSH 核收） | NOT_APPLICABLE}}"
reviewer_handoff_status: "{{NOT_STARTED | DRAFT_NOT_SENT | SENT_AWAITING_RESPONSE | RESPONSE_RECEIVED}}"
reviewer_review_status: "{{NOT_STARTED | COMPLETED（仅在 Reviewer 实际完成并回传复核意见后由 DSH 如实记录）}}"
owner_decision_status: "{{PENDING | DECIDED（仅在收到 Owner 明确决定后照录）}}"
owner_decision_ref: "{{NONE | Owner 明确决定的原文或正式记录引用；owner_decision_status=DECIDED 时必填}}"
owner_decision_outcome: "{{NONE | 照录 Owner 实际作出的决定类型，如 OWNER_ACCEPTED、APPROVED、OWNER_IMPLEMENTATION_AUTHORIZATION、OWNER_ACCEPTED_DELIVERY；按实际填写}}"
```

> **R-03 统一字段说明：** 上述字段与《DSH 协作上下文》§5.1 一致。`reviewer_handoff_status` 只描述材料交接/回复到达；`reviewer_review_status` 才描述复核是否实际完成。收到一句回复不等于已完成复核，完成复核也不等于 PASS 或 Owner 接受。`owner_decision_status: DECIDED` 时必须另行照录 Owner 明确决定的原文/正式记录引用和实际决定类型，DSH 不得代填。

## 2. 复核目的、范围与边界

### 2.1 复核目的

用 2—4 句说明请 Reviewer 独立回答什么，以及这次意见将供 Owner 作何决定参考。不得诱导只给正面结论。

`{{例如：核对第 N 版草案是否忠实覆盖 Owner 工单要求、是否擅自创设授权；不检查业务代码，因为本轮无业务代码改动。}}`

### 2.2 复核范围

| 字段 | 填写内容 |
|---|---|
| 纳入复核的对象与问题 | `{{编号列出；例如 IN-01 文档是否...；Q-01 ...}}` |
| 明确不纳入复核的事项 | `{{例如未提供的内部系统、未授权业务代码、实际多 Agent 调度能力}}` |
| 指定复核基准（Owner 决策、工单原文、规范） | `{{材料 ID/版本/SHA-256；Owner 指示日期/引用}}` |
| 期望的 Reviewer 产出 | 独立意见、发现与证据、已查/未查范围、对 Owner 的建议 |
| 完成时限（若 Owner 已指定） | `{{ISO 8601 时间与时区；否则写未指定}}` |

### 2.3 角色与授权边界（交接时必须重申）

- Reviewer 是独立技术意见提供者，不是 Owner，不批准、不签署、不验收、不修改正式状态。
- Reviewer 不自行扩大复核范围；不把未检查事项写成已核验；执行方自测不等于独立复核。
- 本轮/本材料若处于 `PROPOSED_NOT_APPROVED`、`NOT_GRANTED`，不得据此指示实际实施；Reviewer 如发现需要实施，只提出建议和所需授权，由 Owner 决定。
- Reviewer 不应要求或接收无关凭据、生产数据或超出必要范围的敏感材料。

## 3. 送审材料清单与完整性

| 材料 ID | 名称 | 类型（Owner 原文/正式文件/原始证据/执行方报告/DSH 汇总稿/其他） | 提供方式或路径 | 版本/日期 | 大小（字节） | SHA-256 | 是否原始材料 | 脱敏/缺失/局限 |
|---|---|---|---|---|---|---|---|---|
| IN-01 | `{{...}}` | `{{...}}` | `{{...}}` | `{{...}}` | `{{...}}` | `{{实际计算值}}` | `{{是/否}}` | `{{...}}` |

要求：

- 能提供原始材料时优先给原始文件、原始日志或可复核副本；DSH 摘要必须标注为汇总，不得伪装成原文。
- 每个哈希应标注由谁计算、何时计算；“待 Reviewer 核验”与“DSH 已复算”不能混写。
- 如材料被截断、脱敏、截图化或缺失，要说明可能影响哪些核验，不能期待 Reviewer 对未提供材料下结论。
- 不把密码、验证码、令牌、密钥、真实生产数据、无关个人信息放入交接材料；必要敏感值应以不削弱复核的方式脱敏，并披露局限。
- 本模板自身是治理草案，不能作为实际业务事实或实施授权材料使用。

## 4. 待复核的陈述、问题与证据对应

| 问题 ID | 需独立检查的陈述或问题 | 依据/相关材料 ID | DSH 当前看法（仅建议，不是结论） | 希望 Reviewer 明确回答什么 |
|---|---|---|---|---|
| Q-01 | `{{例如：某文档是否准确区分 OWNER_ACCEPTED 与 APPROVED？}}` | IN-01 | `{{待复核}}` | `{{是否一致；若否给具体位置和反例}}` |

**已知局限与未提供材料：** `{{...}}`

**禁止把下列内容当作已证明事实交给 Reviewer：** 未实际执行的测试、未实际核验的哈希、未取得的 Owner 同意、未完成的复核、被工具失败掩盖的缺口。

## 5. 给独立 Reviewer 的复核请求

请 Reviewer 按 Owner 指定范围独立完成以下动作（按实际范围裁剪）：

1. 核对送审材料版本与哈希；说明哪些实际核验、哪些因缺少原始材料未核验。
2. 对照指定基准检查遗漏、矛盾、越权、状态混淆、未证实结论和授权边界。
3. 必要时做只读、隔离、可逆的独立检查；不访问未提供/未授权资源，不实施代码/环境/数据变更。
4. 给出可定位的发现、证据、影响和建议；区分事实观察、推断与意见。
5. 单独列出“已检查”“未检查/无法核验”和“需 Owner 决定”的事项。
6. 若材料不足，不猜测结论，指出无法判断什么及需补充什么。

## 6. Reviewer 回传格式（建议）

Reviewer 可在不改变实质的前提下调整格式，但须保留以下信息：

```text
复核编号 / 对应交接编号：
Reviewer 身份与复核时间（时区）：
复核范围（纳入 / 不纳入）：
核对过的材料及版本/哈希；哈希核验结果（逐项：已核验 / 未核验及原因）：

发现：
- 编号 / 严重性 / 位置 / 事实与证据 / 影响 / 建议

已检查事项：
- ...
未检查或无法核验事项及原因：
- ...

独立复核意见（选择或按 Owner 指定表述）：
- PASS / PASS_WITH_DISCLOSURE / NOT_ACCEPTED
- 理由与前提/限制：

给 Owner 的建议（不是 Owner 决定）：
- ...
需 Owner 明确决定或授权的事项：
- ...
声明：本意见仅为独立技术复核意见，不代替 Owner 批准、授权或验收。
```

## 7. DSH 交接前检查清单

- [ ] 已取得 Owner 对复核范围/交接的明确安排，未把模板自动变成实际外发。
- [ ] 复核问题具体、可检查，范围没有无限扩张。
- [ ] 材料清单完整，文件名、版本、大小、哈希和提供方式一致。
- [ ] 原始材料与 DSH 摘要明确区分；聚合草稿不冒充原始证据。
- [ ] 已检查敏感内容，未包含凭据、生产数据或无关个人信息。
- [ ] 已重申 Reviewer 角色边界，未请求其代批、代签、验收或实施。
- [ ] 未把尚未发生的独立复核写成 `REVIEWED` 或 `reviewer_review_status: COMPLETED`，未把 `RESPONSE_RECEIVED` 自动当作复核完成，未预设 PASS 结论。

## 8. 交接与回传记录（实际使用时填写）

| 字段 | 内容 |
|---|---|
| 实际发送时间（时区）/渠道/接收方 | `{{未发送；实际发生时填写}}` |
| 发送包清单与完整性标识 | `{{...}}` |
| 送达/接收确认 | `{{...}}` |
| Reviewer 回复原文位置与接收时间 | `{{原样保存，不改写}}` |
| DSH 汇总位置 | `{{仅做摘要并指向原文}}` |
| 已转交 Owner 的时间与方式 | `{{实际发生时填写}}` |

**字段更新：** 发送材料后按事实更新 `reviewer_handoff_status`；收到回复后记录实际回复原文与时间，但只有 Reviewer 实际完成复核并给出意见时才将 `reviewer_review_status` 置为 `COMPLETED` 并记 `REVIEWED`。`owner_decision_status` 保持 `PENDING`，除非 Owner 明确作出决定并留下可引用记录；此时同时记录 `owner_decision_ref` 与 `owner_decision_outcome`。各标签不得混用。

## 9. DSH 收到意见后的处理约束

1. **原样保全：** 先保存 Reviewer 原文及其材料版本，再制作摘要；不得删除不利发现或把保留意见改成无条件 PASS。
2. **不越位：** 只有 Reviewer 实际完成并回传复核意见时，才将 `reviewer_review_status` 记为 `COMPLETED` 并在 DSH 跟踪中记 `REVIEWED`；这不等于 Owner 已接受交付，最终状态仍由 Owner 决定。
3. **不改写意见：** 发现分歧时列明 DSH、执行方、Reviewer 各自陈述和证据，交 Owner 决定；DSH 不自行裁决为“通过”。
4. **闭环建议：** 将 Reviewer 的需 Owner 决策事项单列，明确“等待 Owner 决定”，不得自动授权补正、重做或进入下一阶段。
5. **补正如涉及实施：** 仍需新的/覆盖该范围的 Owner 授权，按任务分派模板重新走闸门。
