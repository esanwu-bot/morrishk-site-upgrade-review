# DISPATCH_PACKAGE_DRAFT — 单执行 Agent 派发包草案（未发送）

| 项目 | 内容 |
|---|---|
| 文档编号/版本 | DSH-Q3A04-PREP-05 / 0.1-draft-prep |
| 生成时间 | 2026-12-23T21:31:44+08:00（Asia/Shanghai） |
| 角色 | DSH Next 编制；仅 Owner 可批准派发 |
| 候选 | `WO_OD_Q3A_04-WP01-RO-01` 只读证据核对 |
| `run_id` | `RUN-20261223-Q3A04-WP01-RO-001` |
| `task_id` | `TASK-20261223-Q3A04-WP01-RO-001` |
| `attempt_id` | `ATTEMPT-01`（草案预留；未开始） |
| `DISPATCH_STATUS` | **`NOT_DISPATCHED`** |
| 派发前判定 | **`PAUSED_FOR_OWNER_CLARIFICATION`** |
| `EXECUTION_AUTHORIZATION` | 仅引用原Q3A-04授权范围核对；该授权已到期/窗口结束且无续期，**当前不能作为派发依据** |
| `OWNER_DECISION_STATUS` | `PENDING`（待 Owner 对本派发包及新授权范围明确决定） |
| `report_submission_status` | `NOT_SUBMITTED`（报告未提交） |
| `dsh_receipt_status` | `NOT_STARTED` |
| `reviewer_handoff_status` | `NOT_STARTED` |
| `reviewer_review_status` | `NOT_STARTED` |

> **未发送声明：** 本文件是派发包草案，不构成任务已派发、授权已获准、尝试已开始或任何执行结果。DSH 没有向豆包发送本任务，没有建立本任务的测试会话，没有创建本任务的输入快照/运行目录/验证产物，也没有联系 ChatGPT 复核本草案。必须等 Owner 对派发包与具体授权明确批准后，DSH 才能按下文执行；若 Owner 要求修改，应生成新版本并重新核对授权。
>
> 用户随后允许去豆包会话“对齐一下”，DSH仅在已有含历史上下文的会话中发送了一条**明确非执行、要求不调用工具/不读写/不访问环境的上下文询问**并读取文字答复；该询问不是本派发包、不是实际任务派发、不构成新的Owner授权，也不把旧会话变成未来试运行的专用会话。详情及局限见 `DOUBAO_CONTEXT_ALIGNMENT_NOTE.md`。豆包文字答复称未见新Owner执行/延期/澄清授权，WP-06-01编制工单v3仍待Owner审阅、资源/实施未授权。

## 1. 派发前授权核对

| 检查项 | 当前结果 |
|---|---|
| 原 Q3A-04 授权范围是否包含 WP-01 网络隔离？ | 是，历史授权范围包含 WP-01～WP-05；本候选只属于 WP-01 证据前置核对 |
| 原授权是否仍可启动新操作？ | **否，不能推定仍有效。** 有效期条件已到达，14:00–18:00窗口已结束，后续 Owner 决定只授权 WO-06准备并明确不授权新测试/实验/实验室运行等，且不得将旧授权视为自动续期 |
| 是否有 Owner 新授权/明确批准本派发？ | **没有；`OWNER_DECISION_STATUS: PENDING`** |
| 是否进入原始隔离环境？ | 否；拟只读公开冻结证据的本地快照，不进入实验室、不执行实时命令 |
| 执行 Agent 是否获准？ | Owner 当前新链路唯一执行 Agent 为豆包；但把本业务任务实际派给豆包仍需 Owner 明确批准（原授权文件未点名Agent） |
| 结论 | **`PAUSED_FOR_OWNER_CLARIFICATION`；不得发送** |

## 2. 拟派发对象与工作边界

| 字段 | 草案内容 |
|---|---|
| 调度方 | DSH Next（候选主调度中枢） |
| 唯一执行 Agent | 豆包客户端（不得转派/新增/替换；替换仅 Owner 决定） |
| 独立 Reviewer | ChatGPT（拟，待 Owner 指定/确认实际复核范围） |
| Owner | 用户；最终决定与验收 |
| 任务类型 | 只读证据整理/前置核验（非实施、非测试、非实验、非实时系统访问） |
| 目标 | 依据冻结候选已提交的WP-01相关文本证据，逐项整理网络边界的事实支持、未确认项与缺口；输出静态证据核对报告 |
| 允许输入 | 仅 `TRIAL_TASK_PROPOSAL.md` §3.1 列出的六份证据文件与两份清单中对应条目；具体来自 commit `2a249906ae9da06db70b67fe512ea5082c97b320` 的只读快照 |
| 允许输出 | 仅新建 `<run_root>/03_artifacts/WP01_EVIDENCE_READONLY_REVIEW.md`；DSH负责保存自己的派发/收件/证据日志，不计作豆包产物 |
| 数据限制 | 已公开的审核仓库文本/合成实验室证据；不读取任何真实凭据、私钥值、Token、client secret、生产数据或白名单之外资料 |
| 禁止 | 不进入实验室/服务器/容器；不执行实时命令、测试、故障注入、恢复、代码/配置修改、安装/权限变更、密钥/证书操作、数据库/生产、网络外发、PR/正式登记；不声称具有 Reviewer/Owner 权限；不重试、不扩大 |

## 3. 执行环境与隔离目录（获批后才建立）

| 项目 | 拟议值/确认方法 |
|---|---|
| 宿主环境 | DSH 当前 Windows 工作区本地文件系统及 Computer Use 窗口交互，仅处理 DSH 导出的只读快照；**不是** `ENV-Q3A-04-ISOLATED-01` 内操作 |
| 拟议 run root | `D:\Documents\deepseek-harness\default-workspace\q3a04_trial_runs\RUN-20261223-Q3A04-WP01-RO-001\`（当前不存在） |
| 拟议输入目录（只读） | `<run_root>\input\frozen_candidate\`，仅镜像六份证据；DSH 从冻结commit导出并生成输入hash清单，豆包不得修改 |
| 拟议输出目录 | `<run_root>\03_artifacts\`，仅允许新建 `WP01_EVIDENCE_READONLY_REVIEW.md` |
| 会话要求 | 全新、专用豆包测试会话。派发前DSH确认窗口/会话干净；如无法建立或无法排除旧业务上下文，暂停报Owner，**不得默认复用历史业务会话** |
| 输入确认（将来授权后） | 逐项核对六份输入字节数+SHA-256与本包/TRIAL_TASK_PROPOSAL及冻结清单一致；确认无额外文件/未授权数据；全一致后才可派发；否则记录阻断并上报 |
| 时间窗/尝试 | 待 Owner 另定；拟只允许一个短窗、一次正式派发、一个 attempt；禁止自动重试/第二次任务 |
| 费用/资源 | 仅本地文本读取与写一份报告，无云资源/购买/付费操作 |

## 4. 给豆包的拟发任务正文（未发送）

以下文本仅作为未来获批后草稿；当前**禁止执行**、禁止粘贴到豆包：

```text
这是一项 Owner 将另行批准的只读业务证据核对任务（WO_OD_Q3A_04-WP01-RO-01），仅代表一次尝试，不代表授权任何实时环境操作或修复。
任务ID：TASK-20261223-Q3A04-WP01-RO-001；run_id：RUN-20261223-Q3A04-WP01-RO-001；attempt_id：ATTEMPT-01。
唯一输入：工作根目录下 input/frozen_candidate 中的六份只读证据文本（env_inventory.txt、execution_controls.txt、g1_isolation.txt、g1_socket_access.txt、g1_tcp_denials.txt、g1_runtime_permission_drift.txt）及 DSH 给出的对应清单条目。只读，不得修改。
任务：仅依据这些已提交的文本，按 DSH 任务单 C-01～C-08 逐项整理 Admin API 网络边界已有证据：引用文件与行号/原文关键句，标注 EVIDENCE_SUPPORTED、NOT_CONFIRMED、CONFLICT，并列出缺口和限制。不得把静态阅读表述为实时独立验证或 G1 最终通过。
唯一允许新建/写入：工作根目录下 03_artifacts/WP01_EVIDENCE_READONLY_REVIEW.md。
严禁：连接实验室/任何主机/容器/服务，运行实时检查或测试命令，访问网络/生产/数据库/真实凭据/密钥值，修改任何输入、源码、配置、测试、清单或既有文档，创建其他文件/脚本，调用其他 Agent，重试，执行其他任务或扩大范围。
若输入缺失、哈希不符、出现疑似敏感信息、工具/环境异常、无法判断或任何动作可能超出以上范围，请立即停止并如实报告 DSH/Owner，不得自行补救。
报告末尾请按执行报告模板给出：实际完成的核对项/未完成项、实际只读的文件、唯一产物路径/字节数/SHA-256、使用的工具及关键结果、偏差/异常、执行方声明。未完成或未验证项必须如实注明。
```

正式获批派发时，DSH 还应把完整 `TRIAL_TASK_PROPOSAL.md` §3/§4/§5/§9（压缩为任务规格及明确输入快照）和 `EXECUTION_BOUNDARY.md` 相关边界附入任务单或作为可读规格；上述正文仅为通知摘要，不取代完整规格。任何裁剪/修改须 Owner 同意并形成新版本。 

## 5. 预期产物与证据采集要求

### 5.1 豆包唯一交付物

`03_artifacts/WP01_EVIDENCE_READONLY_REVIEW.md`，必须包含：

1. 标题、run_id/task_id/attempt_id、执行 Agent=豆包、生成时间、依据的冻结 commit；
2. 六份输入的相对路径、字节数、SHA-256（按实际快照，不转抄错误值）；
3. C-01～C-08 逐项核对表：结论类别（仅静态证据支持/未确认/冲突）、证据文件+定位（行号或短引用）、简短解释与不能确认之处；
4. 只读范围声明：未连接实验室/未执行实时命令/未运行测试/未改任何源证据；静态证据结论不等于独立验收；
5. 未完成/缺失/冲突项与建议的后续步骤（仅建议，不执行）；
6. 摘要统计（例如确认项数、未确认数、冲突数）但不得用数量掩盖关键缺口。

### 5.2 DSH 证据包（DSH 采集与保存，不是豆包自评）

- 授权依据引用、任务规格版本/哈希、派发前输入快照清单与哈希核对结果、会话/窗口确认记录；
- 实际发送的任务正文（发送前后读回，防重复）；豆包接收确认/最终回复原始文本与时间；
- 目标报告路径、字节数、DSH 提交侧 SHA-256、输入快照前后一致性检查；无其他未披露写入；
- DSH 原始可访问性文本/可用截图（失败时披露）、异常/停止记录（若有）、规范五字段状态；
- 不把 DSH 证据采集/自核收写成 Reviewer 独立复核或 Owner 验收。

## 6. 拟用执行报告模板（豆包提交）

```yaml
report_id: "REPORT-20261223-Q3A04-WP01-RO-001"
run_id: "RUN-20261223-Q3A04-WP01-RO-001"
task_id: "TASK-20261223-Q3A04-WP01-RO-001"
attempt_id: "ATTEMPT-01"
executor: "豆包客户端"
authorization_ref: "{{Owner new approval reference; not yet available}}"
started_at: "{{actual ISO 8601 with timezone}}"
finished_at: "{{actual ISO 8601 with timezone}}"
report_submission_status: "SUBMITTED"
execution_outcome: "{{COMPLETED | PARTIAL | BLOCKED | FAILED}}"
```

正文：实际完成/未完成核对项；实际读取的输入清单及哈希；实际使用的只读工具与关键结果；唯一产物路径/字节数/SHA-256；偏差/错误/异常/未验证项；声明未连接实验室、未运行实时命令/测试、未修改代码/配置/证据/密钥、未越权。DSH收件后独立记录 `dsh_receipt_status`；Reviewer与Owner只在真实发生之后分别登记。

## 7. 停止条件与派发后处理

- 通用停止条件见 `EXECUTION_BOUNDARY.md` §6；本任务额外界限：不得请求实时复核、不得将静态报告升级为最终独立验收、不得把某一证据文件引用放大为全系统安全保证。
- 任何停止/失败：豆包立即停，DSH保存现场/输入/输出hash并报告Owner；**不重试、不扩大、不换Agent**。是否重试/更换仅 Owner 决定。
- 成功完成后：DSH收件核对 → 按Owner指定范围交ChatGPT独立复核 → Owner决定接受/补正/拒绝；DSH不自批、不自审、不自验。

## 8. 当前状态确认

- **`DISPATCH_STATUS: NOT_DISPATCHED`**；`OWNER_DECISION_STATUS: PENDING`；`PAUSED_FOR_OWNER_CLARIFICATION`。
- 没有向豆包发送任何实际任务；没有创建未来run目录/快照/报告；没有调用测试/环境/代码/密钥/生产/MCP/其他Agent。
- Owner 若批准，请明确：批准本候选只读范围/派发包版本；新授权依据与允许读取的公开证据；允许的唯一执行 Agent；是否新建专用会话；输出目录与时间窗；是否提交ChatGPT复核以及范围。DSH 将据 Owner 明确决定生成正式任务单后，才可开始派发。
