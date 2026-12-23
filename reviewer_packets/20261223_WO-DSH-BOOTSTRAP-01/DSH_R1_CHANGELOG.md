# DSH R1 修订 CHANGELOG 与一致性自检

| 项目 | 内容 |
|---|---|
| 文档标识 | DSH-R1-REVISION-CHANGELOG |
| 版本 | 0.2-draft-r1 |
| 编制角色 | DSH Next（候选主调度中枢） |
| 修订任务 | WO-DSH-BOOTSTRAP-01 — R1 修订任务 |
| 修订依据 | Owner 有限授权（经既有 ChatGPT 会话下达的 R1 修订任务） |
| 授权边界 | 仅限六份治理文档的 R-01～R-04 修订及必要版本/变更记录；实施授权 `NOT_GRANTED` |
| 父提交（v0.1 初审提交） | `fe947beb43141f25536b701b25bd5e5769034864` |
| 提交状态 | `REVISION_SUBMITTED_FOR_REVIEW`（修订已提交，待第二轮独立复核与 Owner 后续决定） |

> 本记录随修订稿一并提交，是版本/变更记录，不是 Owner 的接受、批准、验收或授权文件。本文件不包含自身的 SHA-256 或本次修订提交的 SHA；这两项由 DSH 在提交后的交付消息中给出，Git 提交图本身可验证父子关系。

## 1. 修订概述与统一版本

1. **唯一修订依据：** 第一轮独立 Reviewer 对 v0.1 初审提交 `fe947beb43141f25536b701b25bd5e5769034864` 的内容复核给出 `PASS_WITH_DISCLOSURE`，并建议对六份文件做一轮小范围修订，逐项落实 R-01～R-04；Owner 随后仅有限授权本次文档修订。
2. **统一版本：** 六份治理文档统一升为 `0.2-draft-r1`，每份头部均记录前版提交、修订依据、修订范围；每份均有相同的“统一版本说明（0.2-draft-r1）”。
3. **统一状态：** 六份文档头部及本记录均标 `REVISION_SUBMITTED_FOR_REVIEW`；该状态只表示修订已提交待复核，不表示 `OWNER_ACCEPTED`、`APPROVED`、`EFFECTIVE` 或任何实施授权。
4. **最小必要修改：** 保留 v0.1 的结构、角色边界、核心授权规则和能力判断；仅实施 R-01～R-04 及为保持文本事实准确和版本可追溯所必需的同步更新。
5. **提交方式：** 在当前审核分支 `review/20261223-wo-dsh-bootstrap-01` 上以 v0.1 初审提交为父提交另建一个修订提交；不修改 `main`，不创建 PR。

## 2. R-01：区分实施授权记录与流程状态

**Reviewer 建议：** 明确区分 `OWNER_IMPLEMENTATION_AUTHORIZATION` 授权记录与流程状态。

| 修改文件 | 修改章节 | 修改内容 | 理由 |
|---|---|---|---|
| `DSH_COLLABORATION_CONTEXT.md` | 第 5 节标题、语义表、R-01 语义边界段 | 标题改为“治理决定、授权记录与流程状态语义（不可混用）”；表增加“类别”列，将 `OWNER_IMPLEMENTATION_AUTHORIZATION` 明确定位为**实施授权记录**而非通用流程进度状态；区分 Owner 决定、执行记录、Reviewer 复核记录、Owner 交付接受记录；新增语义边界说明，禁止从批准/生效/执行/复核推定授权 | 避免把“是否获实施授权”的授权依据误读为“流程走到哪一步”的状态 |
| `DSH_ROLE_PERMISSION_MATRIX.md` | 第 2 节语义归类提示、第 2.3 节表格、第 3 节闸门 C | 标注 R-01 分类；将“接受交付”标为 Owner 交付接受记录；将闸门 C 标题与实现授权旁注调整为“治理决定/授权记录”，并重申 R1 修订不代替 Owner 接受 | 角色权限矩阵内的分类、称谓与协作上下文一致 |
| `DSH_CAPABILITY_GAP_REPORT.md` | 第 4.3 节治理控制 | 将原先并列的状态清单改为按类别区分决策/交付接受记录、实施授权记录、执行记录、复核记录，并引用上下文 §5.1 | 能力报告不再把授权记录与流程状态混列，同时保留“流程规则不等于技术强制控制”的披露 |

## 3. R-02：DSH 只能从 Owner 已确认的候选池选执行 Agent

**Reviewer 建议：** 明确 DSH 只能从 Owner 已确认的执行 Agent 候选池中选择。

| 修改文件 | 修改章节 | 修改内容 | 理由 |
|---|---|---|---|
| `DSH_COLLABORATION_CONTEXT.md` | 第 3 节“调度中枢”职责与边界、角色表后说明、第 4 节标准协作链 | 将“按规则选择”具体化为“仅在 Owner 已确认的候选池、启用规则和授权范围内选择”；边界明确不得自行启用或安装候选池之外的 Agent；新增“执行 Agent 选择边界”段并同步标准协作链步骤 | 让权限限制在上下文主文和流程图中直接可见，不依赖跨文件推断 |
| `DSH_ROLE_PERMISSION_MATRIX.md` | 第 1 节原则 6、第 2.2 节“选择执行 Agent”行 | 新增“候选池受控（R-02）”原则；明确只有 Owner 可确认或扩大候选池，DSH 只能在已确认候选池、已启用规则和具体授权范围内选择并记录理由，不得自行启用、安装或扩权 | 将 R-02 落实为矩阵中的明确可审计权限边界 |
| `DSH_TASK_DISPATCH_TEMPLATE.md` | 第 0 节 `executor` 元数据、第 7 节分派前检查清单 | 将 `executor` 说明改为从 Owner 已确认候选池、启用规则和授权范围选出；新增分派前核对候选池授权的检查项 | 防止实际填写分派单时绕过候选池控制 |

## 4. R-03：统一五类流程状态字段并防止混用

**Reviewer 建议：** 统一执行报告、DSH 核收、Reviewer 交接、Reviewer 完成和 Owner 决定的状态字段定义，避免一个标签同时暗示多个阶段。

### 4.1 统一的规范（定义在 `DSH_COLLABORATION_CONTEXT.md` §5.1）

| 规范字段 | 更新主体/回答的问题 | 允许值 | 明确边界 |
|---|---|---|---|
| `report_submission_status` | 执行 Agent；报告是否已提交 | `DRAFT` / `SUBMITTED` / `NOT_APPLICABLE`（仅无执行报告时） | 提交报告不等于 DSH 已核收或验收 |
| `dsh_receipt_status` | DSH；是否完成收件完整性与自洽检查 | `PENDING` / `RECORDED` / `NEEDS_CORRECTION` / `CONFLICT_ESCALATED` / `NOT_APPLICABLE`（仅无对应报告时） | 仅 `RECORDED` 时在跟踪中记执行记录 `EXECUTION_REPORTED`；不表示 PASS |
| `reviewer_handoff_status` | DSH；材料交接与回复到达情况 | `NOT_STARTED` / `DRAFT_NOT_SENT` / `SENT_AWAITING_RESPONSE` / `RESPONSE_RECEIVED` | 收到回复（`RESPONSE_RECEIVED`）不等于复核完成或 PASS |
| `reviewer_review_status` | Reviewer 实际完成并回传复核意见后由 DSH 如实记录 | `NOT_STARTED` / `COMPLETED` | 仅 `COMPLETED` 且确有意见时记 `REVIEWED`；不等于 Owner 接受 |
| `owner_decision_status` | Owner；DSH 仅在 Owner 明确决定后照录 | `PENDING` / `DECIDED` | `DECIDED` 时必须同时照录 `owner_decision_ref` 与 `owner_decision_outcome`；DSH 不得代填或推断 |

当 `owner_decision_status` 为 `DECIDED` 时，`owner_decision_ref` 保存 Owner 明确决定的原文或正式记录引用，`owner_decision_outcome` 只照录 Owner 实际决定的类型（如 `OWNER_ACCEPTED`、`APPROVED`、`OWNER_IMPLEMENTATION_AUTHORIZATION`、`OWNER_ACCEPTED_DELIVERY`，按实际填写）。具体决定类型与授权范围不能被 `DECIDED` 一个值替代。

### 4.2 逐文件落实

| 修改文件 | 修改章节 | 修改内容 | 理由 |
|---|---|---|---|
| `DSH_COLLABORATION_CONTEXT.md` | 第 4 节“执行报告不是验收”要点、第 5.1 节 | 新增五字段及其更新主体、允许值、关联记录和边界；将 `EXECUTION_REPORTED`、`REVIEWED` 明确关联到相应字段和条件 | 提供跨文件唯一、可核对的字段定义源 |
| `DSH_EXECUTION_REPORT_TEMPLATE.md` | 头部、A1 报告元数据及说明、B 区 DSH 核收集、文末字段边界 | 删除含义混合的 `governance_receipt_state`、`receipt_result`、旧 `independent_review_status` 与混填的 `owner_decision_status`；在 A 区只用 `report_submission_status`（执行方填）；在 B 区只用 `dsh_receipt_status`（DSH 填）；明确 `RECORDED` 才记 `EXECUTION_REPORTED`；复核/交接/Owner 字段按 §5.1 在相应记录中更新，不在执行方原文区预填 | 执行报告、DSH 核收、Reviewer 复核、Owner 决定各由正确主体填写，互不替代 |
| `DSH_REVIEW_HANDOFF_TEMPLATE.md` | 头部、第 1 节元数据、R-03 字段说明、第 7 节检查清单、第 8 节字段更新、第 9 节不越位规则 | 用 `reviewer_handoff_status` 取代旧 `handoff_status`；同时分别列出前两阶段引用、`reviewer_review_status`、`owner_decision_status` 及 Owner 决定引用/类型字段；规定收到回复不等于完成复核、完成复核才记 `REVIEWED`、`owner_decision_status` 保持 `PENDING` 除非 Owner 明确决定并留可引用记录；清单明确不得把 `RESPONSE_RECEIVED` 自动当作完成 | 解决“材料送达、收到回复、复核完成、Owner 接受”被单一状态混同的风险 |
| `DSH_ROLE_PERMISSION_MATRIX.md` | 第 2 节语义归类提示 | 引用 §5.1，重申分别记录，不得合并一个标签 | 保证矩阵与模板使用同一语义体系 |
| `DSH_CAPABILITY_GAP_REPORT.md` | 第 4.3 节治理控制 | 列出五个规范字段并指向上下文 §5.1；保留流程约定不等于技术强制控制的披露 | 保证能力与治理声明同步，避免把字段改名误解为技术控制已实现 |

> 交付边界说明：`DSH_TASK_DISPATCH_TEMPLATE.md` 的 `dispatch_type`、`scheduling_label` 等是任务分类和 DSH 内部调度标签，不是上述五个治理流程字段；该模板已注明不得回写正式状态。`DSH_EXECUTION_REPORT_TEMPLATE.md` 明确将 `reviewer_*`、`owner_*` 字段留在 Reviewer 交接/跟踪记录中维护，不在执行方原文区重复维护，避免多份副本漂移。

## 5. R-04：`dispatch_type: OTHER` 禁止默认放行

**Reviewer 建议：** 对 `dispatch_type: OTHER` 增加强制规则：无法判断任务性质或授权范围时须暂停并向 Owner 澄清，不得默认放行。

| 修改文件 | 修改章节 | 修改内容 | 理由 |
|---|---|---|---|
| `DSH_TASK_DISPATCH_TEMPLATE.md` | 头部、第 0 节、第 1.2 节、第 2 节、第 7 节、第 8 节 | 在元数据、任务类型及闸门核对中落实：`OTHER` 只表示暂无法归类/待 Owner 澄清，不是兜底放行项或可执行类型；一旦 `OTHER` 或无法判断任务性质/授权范围，设 `scheduling_label: PAUSED_FOR_OWNER_CLARIFICATION` 并停止，向 Owner 列明问题，不得标 `READY_FOR_DISPATCH` 或分派；仅 Owner 澄清后重判非 `OTHER` 类型并重跑闸门；新增检查项与内部标签取值 | 把 Reviewer 最优先的 R-04 从泛化提醒提升为 `OTHER` 的明确强制暂停规则，防止默认放行 |
| `DSH_ROLE_PERMISSION_MATRIX.md` | 第 3 节判定顺序之后 | 新增 R-04 补充规则：任务性质或授权范围无法判断、或 `dispatch_type` 为 `OTHER` 时必须暂停并请 Owner 澄清，不得猜测归类或发出实施指令 | 保持权限矩阵与分派模板一致 |
| `DSH_COLLABORATION_CONTEXT.md` | 第 7 节异常处置表 | 将“任务范围/目标/资源不明确”行补充包括 `dispatch_type: OTHER`、无法判断任务性质/授权范围，明确“必须暂停并向 Owner 澄清，不默认放行” | 保持协作上下文异常处理与模板/矩阵一致 |

## 6. 修订后文件原始字节清单

以下为 DSH 在修订稿提交前对工作区实际文件计算的原始字节大小与 SHA-256（十六进制小写）；前版值为父提交对应文件的基线，仅供追溯。

| 文件 | 前版字节数 | 修订后字节数 | 修订后 SHA-256 |
|---|---:|---:|---|
| `DSH_COLLABORATION_CONTEXT.md` | 11,625 | 16,696 | `ed598852daab121352f895f53ec47e81157660ec1805dfca22c5bea3b1c5536e` |
| `DSH_ROLE_PERMISSION_MATRIX.md` | 10,964 | 12,916 | `c40deef27332ad56a1c25d40e2f06e1f49961d28c86c4913a2540fa5e25a3f28` |
| `DSH_TASK_DISPATCH_TEMPLATE.md` | 10,103 | 12,335 | `e3433167100acfc3600a26103fd1f183a33ed9f11e4e1bc70a2c9d995b3aa848` |
| `DSH_EXECUTION_REPORT_TEMPLATE.md` | 7,987 | 9,062 | `9e87f16464efd564fa9a6c16f47234b4cd027781d50f8578e98f9203b07603fe` |
| `DSH_REVIEW_HANDOFF_TEMPLATE.md` | 8,181 | 10,732 | `952b079fb4b9143c26f7415a2492915f6588a01f577996c4c4cb004b97c6a7d4` |
| `DSH_CAPABILITY_GAP_REPORT.md` | 20,556 | 22,210 | `ae1becac429ee61c1284a397cd1c393363a06a3d8da63d07f442b7aff21ec070` |

前版 SHA-256 基线（与父提交 `fe947beb43141f25536b701b25bd5e5769034864` 的六个文件一致）：

| 文件 | 前版 SHA-256 |
|---|---|
| `DSH_COLLABORATION_CONTEXT.md` | `b2b00fd1c05e19220f705a16128067f6246279a02208833ce58f5fe16020c790` |
| `DSH_ROLE_PERMISSION_MATRIX.md` | `f8bd1d2f98887fc482d166925c9354bfc83a356bd714cd589ef2b3335e70e746` |
| `DSH_TASK_DISPATCH_TEMPLATE.md` | `2dcc41f402e782888b9a31a7e7076db35cbdac1f61ef07f26cff93e322104648` |
| `DSH_EXECUTION_REPORT_TEMPLATE.md` | `47b434eb43eaedcb5852556daa7ef8f2164e23340b24ecfc585a366ba3d9f287` |
| `DSH_REVIEW_HANDOFF_TEMPLATE.md` | `6f2d146e4f6aa923a5a5133d8c36cbd5215094a4817f5de8ea2ceba661dd46e4` |
| `DSH_CAPABILITY_GAP_REPORT.md` | `56dcd69a183038f7cfa956ade531e4ccfdd0dddf45a5ec4d42337cdcffd1da76` |

本 CHANGELOG 自身是新增的版本/变更记录，其原始字节大小与 SHA-256 由 DSH 在提交后的交付消息中提供供 Reviewer 独立复算。以上 DSH 哈希属于提交方计算记录，不代替 Reviewer 的独立复算。

## 7. 六份文件一致性自检结果（DSH 自检，不代替独立复核）

自检方法：对修订后六份文件做 UTF-8 严格解码、版本/状态标记检索、关键字段与规则检索、Markdown 表格列数检查，并对 R-01～R-04 逐项交叉阅读相关章节与引文。结论为 **DSH 内部自检通过，未发现六份文件之间新引入的角色定义或状态语义冲突**；该结论不等于第二轮独立复核通过。

| 自检项 | 结果 | 依据 |
|---|---|---|
| 统一版本、前版、修订依据/范围、文档状态 | 通过（6/6） | 六份头部均为 `0.2-draft-r1`、均引用父提交、均标 `REVISION_SUBMITTED_FOR_REVIEW`，统一版本说明一致 |
| R-01 授权记录与流程状态区分 | 通过 | 上下文 §5 类别表与语义边界、矩阵 §2 提示、能力报告 §4.3 均把实施授权定位为授权决定/记录，不把批准/生效/执行/复核当作授权 |
| R-02 执行 Agent 候选池控制 | 通过 | 上下文 §3/§4、矩阵 §1/§2.2、分派模板 §0/§7 均限定 DSH 仅能在 Owner 已确认的候选池、启用规则及授权范围内选择；未发现“DSH 可自行启用/扩权”的表述 |
| R-03 状态字段名称、更新主体和含义一致 | 通过 | 五个规范字段统一定义于上下文 §5.1；交接模板直接使用全部五字段并添加 `owner_decision_ref`/`owner_decision_outcome`；执行报告只用自身阶段的 `report_submission_status`/`dsh_receipt_status` 并明确其他字段在交接/跟踪记录维护；旧混合字段 `governance_receipt_state`、`independent_review_status`、`receipt_result`、`handoff_status` 已从模板移除；`RESPONSE_RECEIVED` 不再等于复核完成，`RECORDED` 不再等于 PASS，`COMPLETED` 不再等于 Owner 接受 |
| R-04 `OTHER` 强制暂停 | 通过 | 分派模板 §0/§1.2/§2/§7/§8 对 `OTHER` 规定 `PAUSED_FOR_OWNER_CLARIFICATION`、禁止 `READY_FOR_DISPATCH`/分派、须 Owner 澄清后重判；矩阵 §3 与上下文 §7 同步；未发现把 `OTHER` 作为兜底放行的表述 |
| 四方角色定义一致 | 通过 | Owner 仍是唯一业务决定/授权/最终验收主体；DSH 仍是候选调度中枢，只组织/核完整性/汇总，不批准、不独立复核、不实施、不验收；豆包仍是执行 Agent，仅授权内执行并如实报告；ChatGPT 仍是 Owner 指定的独立 Reviewer，只出具技术意见。权限矩阵新增限制与上下文一致，无角色合并或相互替代 |
| 状态语义无自批、自审、自授 | 通过 | 所有模板继续把 Owner 决定与执行方、DSH、Reviewer 分区；DSH 只可记录 Owner 明确决定的引用与类型，不能将 `owner_decision_status` 自行置 `DECIDED`；R1 修订稿头部未宣称 Owner 接受、正式批准或生效 |
| 能力声明与证据边界一致 | 通过（文本自检） | 已验证仅单个 Hello World PoC；多 Agent 调度、冲突回收、长任务恢复、DS API MCP、无人值守、Reviewer 自动化交接、技术权限强制仍标未验证/未接入；第一轮内容复核结果及 raw-byte R1 未独立完成的限制已如实记录；未将文档修订当能力实现 |
| Markdown 表格与文本格式 | 通过（机械检查） | 六份文件可严格 UTF-8 解码；表格行未发现列数不一致；`git diff --check` 无空白错误（在提交前对修订差异检查） |

**自检边界：** 以上为 DSH 内部自检。独立复核应由 Reviewer 自行获取原始字节并复核；在第一轮中 Reviewer 已明确其读取接口返回解码文本，未自行完成 R1 原始字节 SHA-256。本轮是否可独立完成及最终意见均以 Reviewer 第二轮回复为准。

## 8. 未修改事项与未执行事项

### 8.1 未修改（范围内保留）

- 四类角色的核心边界和职责分配未改变：Owner 决策/授权/验收，DSH 调度协调，豆包执行，ChatGPT 独立复核。
- 授权闸门的基本规则未放宽：无/模糊/过期授权暂停，分派不产生授权，执行报告/自测不等于独立复核或验收，Reviewer 意见不等于 Owner 决定。
- 能力缺口评估的实质结论未改变：仅单执行 Agent 的 Hello World 基础 PoC 已验证；未验证能力仍列明；继续不声称可无人值守或技术强制隔离。
- 下一阶段多 Agent PoC 的建议与“须 Owner 另行明确授权”的前提未改变；R1 修订不授权启动任何 PoC。
- `hello_world.py`、第一轮审查/回复原文快照及不属于本次修订的其它工作区材料未修改；未改动业务代码或生产配置。

### 8.2 未执行（不在 R1 授权范围或仍未获授权）

- 未进行任何业务代码实施、环境操作、部署、数据库迁移/DDL、数据/权限变更或真实资源操作。
- 未启动第二个执行 Agent，未执行多 Agent PoC、冲突/恢复演练或无人值守测试。
- 未接入 DS API MCP，未访问生产环境、数据库或真实凭据，未安装软件或修改系统/账号权限。
- 未修改正式 Owner 决策登记、原工单批准状态或任何正式授权记录；未自行认定 Owner 接受六份草案、工单批准/生效/关闭或验收通过。
- 未代替 Reviewer 进行第二轮独立复核；未把 DSH 的哈希复算或自检声明为 Reviewer 独立核验。
- 未修改 `main`，未创建 PR，除本记录外未新增其他治理文件；修订提交与原始字节哈希以提交后的交付消息为准。

## 9. R1 提交时状态

| 事项 | 状态 |
|---|---|
| R-01～R-04 文档修订 | 已按有限授权完成并随本记录提交，状态 `REVISION_SUBMITTED_FOR_REVIEW` |
| 六份修订稿 Owner 接受 | `PENDING`（待 Owner 后续决定） |
| 工单正式批准 / 生效 / 关闭 | 未因本次修订发生；不得自行宣告 |
| 第二轮独立复核 | 待 Reviewer 实际复核；DSH 自检不代替 |
| 业务实施授权 | `NOT_GRANTED` |
| 多 Agent PoC / DS API MCP | 未授权 |

完成后 DSH 停止修订动作，仅提交供复核的 commit、父提交、变更清单及原始字节哈希，等待第二轮独立复核和 Owner 后续决定。
