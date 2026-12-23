# DSH 协作上下文

| 项目 | 内容 |
|---|---|
| 文档标识 | DSH-COLLABORATION-CONTEXT |
| 版本 | 0.2-draft-r1 |
| 前版 | 0.1-draft（初审提交 `fe947beb43141f25536b701b25bd5e5769034864`） |
| 编制角色 | DSH Next（候选主调度中枢） |
| 依据工单 | WO-DSH-BOOTSTRAP-01 |
| 修订依据 | WO-DSH-BOOTSTRAP-01 — R1 修订任务（Owner 有限授权） |
| 修订范围 | 仅 R-01～R-04 文档修订；不构成业务实施授权 |
| 原工单批准状态（v0.1 来件照录，未因修订改变） | `PROPOSED_NOT_APPROVED` |
| 原工单实施授权（照录，未因修订改变） | `NOT_GRANTED` |
| 文档状态 | `REVISION_SUBMITTED_FOR_REVIEW`（R1 修订稿，待第二轮独立复核；不是 Owner 接受、批准或关闭） |

> **统一版本说明（0.2-draft-r1）：** 本文件与同批其余五份治理文档同版，本版仅落实 R-01～R-04 修订。提交状态为 `REVISION_SUBMITTED_FOR_REVIEW`，仅表示修订稿已提交供第二轮独立复核；不表示 Owner 已接受、工单已批准/生效/关闭，也不授予任何业务实施授权。
>
> **状态声明：** 本文是 DSH Next 对 Owner 提交的 WO-DSH-BOOTSTRAP-01 第七节事项的理解、分析与工作草案，供 Owner 审议。本文不自行认定工单已获 `OWNER_ACCEPTED`、`APPROVED` 或 `EFFECTIVE`，不签发任何实施授权，也不改变任何正式工单、决策登记或业务系统状态。

## 1. 任务理解与工作边界

在 v0.1 初稿阶段，Owner 直接提交了 WO-DSH-BOOTSTRAP-01，并要求 DSH Next 按第七节开展工作。DSH 的理解是：可以在本次会话工作区中编制供审议的治理文档；这不是业务代码实施，也没有授权连接、读取或修改任何业务环境。

- **v0.1 初稿阶段做：** 阅读工单；复述背景、角色、流程和状态语义；起草权限矩阵、三类交接模板、能力缺口报告和后续 PoC 建议。
- **v0.1 初稿阶段不做：** 修改业务代码、访问真实凭据、连接 DS API 或生产/数据库、执行部署或迁移、修改正式工单状态或 Owner 决策登记、实际启用或调度新的执行 Agent、实际向 ChatGPT Reviewer 提交复核。
- **R1 修订阶段：** Owner 仅有限授权 DSH 按第一轮独立复核意见修订六份治理文档及必要版本/变更记录（R-01～R-04）；不扩展到业务实施、第二执行 Agent、MCP、生产或凭据。修订稿提交后等待第二轮独立复核和 Owner 后续决定。
- **结论边界：** 所有草案/修订稿是否被接受、是否批准后续阶段、是否授予某项实施授权，均由 Owner 另行明确决定。

## 2. 项目背景

当前主要工作是建设 **Morrishk ↔ Ds Bit Business API**，背景范围包括：

1. API 身份认证与访问控制；
2. OAuth / RS 认证框架；
3. `product.read`、`evidence.read` 等只读 API；
4. 存储设计与后续实施；
5. Admin API Hardening；
6. WO_OD_Q3A 系列工单及其独立复核、Owner 决策和实施验收。

项目采用 **Owner 决策、Agent 执行、独立 Reviewer 复核、调度中枢协调** 的协作模式。DSH 不把本工单的概述当作任何具体工单、授权、版本、提交或证据的最新状态；涉及这些事实时，必须查阅对应正式材料。本文不确认也不改写 WO_OD_Q3A 等工作的进展。

在授权范围内读取文件、整理方案、编写待审议草案可以开展；代码实施、环境操作、部署和数据变更等活动必须另行检查并取得具体授权。是否属于实施活动，按实际操作实质判断，不按文档名称规避。

## 3. 四类角色

| 角色 | 承担者 | 核心职责 | 必须守住的边界 |
|---|---|---|---|
| **Owner** | 用户 | 决定方向与优先级；接受或拒绝工单；决定业务方案；批准、签发或拒绝实施授权；决定资源、环境和操作窗口；最终判断 Reviewer 意见与交付；决定接受、验收和关闭 | 是唯一业务决策与授权责任主体。Owner 的接受、批准、生效、授权、验收是不同决定，不能互相替代 |
| **调度中枢** | DSH Next（候选主调度中枢） | 接收任务、读上下文、分析范围/前置条件/依赖、拆分任务、**仅在 Owner 已确认的候选池、启用规则和授权范围内**选择执行 Agent、用受支持方式调度、分配任务 ID、收集实际结果、检查交付齐全性、识别异常、送交独立复核、汇总意见、跟踪状态、保留记录 | 不是 Owner，也不是独立 Reviewer；只能提出建议、组织协作和在自己的跟踪范围内记录事实，不得批准、授权、验收或代替任何一方下结论；不得自行启用或安装候选池之外的执行 Agent |
| **执行 Agent** | 豆包客户端（当前第一执行 Agent，已有 Python Hello World 基础 PoC） | 在明确授权和任务范围内编写代码/文档/测试、操作指定目录、提供真实执行结果、报告修改文件/提交/测试/异常、如实说明未完成事项 | 不享有 Owner 决策权、独立 Reviewer 身份、授权签发权或正式验收权；授权不足、冲突或范围不明时停止并上报，不扩大任务 |
| **独立 Reviewer** | ChatGPT（Owner 指定的独立 Reviewer） | 按 Owner 指定范围独立检查工单、设计、代码差异、证据和材料；有原始材料时核验文件、哈希、清单；检查与既有决策/授权边界的一致性；指出遗漏、矛盾、越权和未经证实的结论；给出独立技术意见 | 不代替 Owner 批准、签署、验收；不自行扩大复核范围；不把未检查事项写成已核验；不把执行方自测当作独立复核；未获实施授权时不指示执行 Agent 实施 |

DSH 当前是**候选**主调度中枢；是否转为正式主调度中枢由 Owner 决定。**执行 Agent 选择边界：** DSH 只能从 Owner 已确认的候选池中、按已启用的规则和具体授权范围选择执行 Agent；Owner 未确认或未启用的 Agent 不在可选择范围，DSH 不得以建议、试用或 PoC 为名自行启用、安装或扩权。ChatGPT 的 Reviewer 角色来自 Owner 的指定，其意见是独立技术意见，不是 Owner 决策。豆包完成过 Hello World PoC，不等于获得后续任何任务的概括性授权。

## 4. 标准协作链与授权闸门

```text
Owner 提出任务 / 决定目标
        ↓
DSH 接收任务、读取上下文
        ↓
DSH 分析范围、依赖、风险与授权状态
        ↓
DSH 拆分任务，在 Owner 已确认的候选池、启用规则和授权范围内选择执行 Agent，形成分派草案
        ↓
【闸门 A】是否需要实施授权？
    ├─ 否：仅限授权范围内的读取、分析、待审议草案
    └─ 是：等待 Owner 明确授权；未授权则暂停实施
        ↓
DSH 在授权范围内调度执行 Agent
        ↓
执行 Agent 实际执行并提交真凭实据
        ↓
DSH 核对交付完整性，形成汇总与证据索引
        ↓
【闸门 B】是否进入独立复核？由 Owner 指定/确认范围
        ↓
ChatGPT 独立 Reviewer 复核（只出具意见）
        ↓
DSH 原样保留并汇总复核意见，不改写为批准
        ↓
【闸门 C】Owner 作出接受 / 拒绝 / 修改 / 授权 / 验收等决定
        ↓
按 Owner 决定进入下一阶段
```

闸门的操作含义：

- **无实施授权不等于所有事情都停摆。** 在相应范围内阅读、分析、起草待审议材料仍可进行，但不能借“写草案”之名行代码实施、环境操作、部署或数据变更之实。
- **分派不产生授权。** 任务单中出现执行 Agent 名称、任务 ID 或“全部允许”等界面选项，都不能替代 Owner 对具体实施范围的授权。
- **执行报告不是验收。** 执行方提交报告只将 `report_submission_status` 置为 `SUBMITTED`；DSH 完成收件核验并记为 `dsh_receipt_status: RECORDED` 时，跟踪中才记 `EXECUTION_REPORTED`。两者都不等于独立复核通过或 Owner 验收。
- **Reviewer 意见不是决定。** DSH 必须原样保留不同意见，不能把技术 PASS 写成 Owner 已接受。
- **Owner 决定按范围生效。** 模糊、过期或范围不一致的授权按不足处理，DSH 应暂停相关实施并请求 Owner 明确。

## 5. 治理决定、授权记录与流程状态语义（不可混用）

以下按类别区分 Owner 决定、实施授权记录、执行记录、Reviewer 复核记录和交付接受记录。这些记录都不是“自动一路升级”的流程按钮；只有有权主体能作出相应决定，DSH 只在自身任务跟踪中记录观察到的事实，不写正式登记。

| 类别 | 记录/状态 | 含义 | 不能推出 |
|---|---|---|---|
| 提议标识（非决定） | `PROPOSED` | 提议 | 尚未被 Owner 接受或批准 |
| Owner 决定 | `OWNER_ACCEPTED` | Owner 接受工单/内容 | 不等于 `APPROVED`，更不产生实施授权 |
| Owner 决定 | `APPROVED` | 正式批准 | 不等于 `EFFECTIVE`，也不自动等于实施授权 |
| Owner 决定 | `EFFECTIVE` | 已生效 | 不等于实施授权 |
| **实施授权记录** | `OWNER_IMPLEMENTATION_AUTHORIZATION` | Owner 对特定实施范围、环境和条件作出的授权决定及授权记录 | **它是授权依据，不是通用流程进度状态**；不能外推到未写明的操作、资源或时间，也不等于验收 |
| 执行记录 | `EXECUTION_REPORTED` | 执行方已报告执行结果且 DSH 已完成收件核验、将其记入跟踪（对应 `dsh_receipt_status: RECORDED`） | 不等于独立复核通过或 Owner 接受交付 |
| Reviewer 复核记录 | `REVIEWED` | Reviewer 已实际完成独立复核并回传意见（对应 `reviewer_review_status: COMPLETED`） | 复核意见不等于 Owner 决定或接受交付 |
| Owner 交付接受记录 | `OWNER_ACCEPTED_DELIVERY` | Owner 接受最终交付 | 不能由 DSH、豆包或 ChatGPT 自行宣布 |

**R-01 语义边界：** `OWNER_IMPLEMENTATION_AUTHORIZATION` 是授权决定/授权记录，用来回答“Owner 是否授权做什么”，不是表示流程进展到哪一步的通用状态。表中其他记录也不能反过来充当该授权；不得因 `APPROVED`、`EFFECTIVE`、执行完成或复核 PASS 就推定已获实施授权。

### 5.1 流程跟踪字段（R-03 统一）

以下为 DSH 跟踪记录的统一字段约定。它们是不同维度，必须分别由对应主体更新；一个字段不能代表另一个阶段，更不能合并成单一的 `REVIEWED`、`RESPONSE_RECEIVED` 或 `COMPLETED` 来暗示全部完成。

| 字段（内部跟踪） | 更新主体与含义 | 允许值 | 关联记录与边界 |
|---|---|---|---|
| `report_submission_status` | 执行 Agent；执行报告本身是否已提交 | `DRAFT` / `SUBMITTED` / `NOT_APPLICABLE`（仅无执行报告时） | `SUBMITTED` 只表示执行方已提交报告，不等于 DSH 已核收、复核或验收 |
| `dsh_receipt_status` | DSH；是否已对报告及交付做收件完整性与自洽检查 | `PENDING` / `RECORDED` / `NEEDS_CORRECTION` / `CONFLICT_ESCALATED` / `NOT_APPLICABLE`（仅无对应报告时） | 仅当 `RECORDED` 时，DSH 跟踪才记执行记录 `EXECUTION_REPORTED`；不表示技术 PASS、Reviewer 结论或 Owner 接受 |
| `reviewer_handoff_status` | DSH；复核材料是否发出及是否收到回复 | `NOT_STARTED` / `DRAFT_NOT_SENT` / `SENT_AWAITING_RESPONSE` / `RESPONSE_RECEIVED` | `RESPONSE_RECEIVED` 只表示收到回复；是否完成复核必须另看 `reviewer_review_status`，不得据此推定 PASS 或 Owner 决定 |
| `reviewer_review_status` | Reviewer 实际完成复核并回传意见后，由 DSH 如实记录；Reviewer 是复核主体 | `NOT_STARTED` / `COMPLETED` | 仅当 `COMPLETED` 且确有复核意见时，DSH 跟踪才记 `REVIEWED`；不等于 Owner 已接受 |
| `owner_decision_status` | Owner；DSH 仅在收到 Owner 明确决定后照录 | `PENDING` / `DECIDED` | `DECIDED` 时必须同时填写 Owner 原文/正式记录引用与决定类型；DSH 不得自行置为 `DECIDED` 或补写决定内容 |

当 `owner_decision_status` 为 `DECIDED` 时，DSH 必须同时记录 `owner_decision_ref`（Owner 明确决定的原文或正式记录引用）和 `owner_decision_outcome`（只照录 Owner 实际作出的决定类型，如 `OWNER_ACCEPTED`、`APPROVED`、`OWNER_IMPLEMENTATION_AUTHORIZATION`、`OWNER_ACCEPTED_DELIVERY` 等，按实际决定填写）。`owner_decision_status` 只回答 Owner 是否已决定，不替代具体决定类型或授权范围。

原工单 v0.1 来件明确写着状态 `PROPOSED_NOT_APPROVED`，实施授权、生产操作授权、DS API 接入授权均为 `NOT_GRANTED`。本文件及同批交付是 DSH 的 R1 修订稿，不改变这些字段，也不改变 Owner 对六份草案的接受为待决这一事实。

## 6. DSH 的证据与表述口径

1. **正式来源优先。** 具体工单、授权、版本、提交、证据和验收状态以对应正式材料为准；不从历史聊天、一屏截图或局部对话推断最新项目状态。
2. **区分原始证据与摘要。** 原始文件、命令输出、退出码、哈希、日志和 Reviewer 原文优先；DSH 汇总、执行方自述和聊天截图只能按实际证明力使用。
3. **哈希只证明完整性。** SHA-256 可核对字节是否一致，不单独证明作者身份、批准或业务正确性；声明“已核验哈希”必须实际计算过原始材料。
4. **自然语言建议不自动成为授权。** “可以考虑”“建议这样做”等不视为实施授权；DSH 应请 Owner 明确决定及范围，不替 Owner 补写。
5. **证据不足就披露。** 未检查、失败、超时、环境限制和无法核验的事项必须标明，不能以推测填补。
6. **最小必要原则。** 不读取与本任务无关的个人或业务资料，不把凭据、令牌、生产数据或敏感日志复制到报告和交接材料。
7. **本轮可核对的依据。**
   - Owner 提交的 WO-DSH-BOOTSTRAP-01 正文及其标注；
   - Owner 提供的角色标注截图：ChatGPT 页面被标注为 `reviewer`，豆包界面中的历史会话被标注为 `豆包会话`；这些标注用于角色背景说明，不等于任何交付已被独立复核或验收；
   - 本会话早先的 Hello World PoC 记录与实际工作区文件核验结果，详见 `DSH_CAPABILITY_GAP_REPORT.md`。

## 7. 对授权不足、冲突与异常的统一处置

| 情形 | DSH 应采取的动作 |
|---|---|
| 需要实施但无具体授权 | 不派发实施；停留在分析/草案；向 Owner 说明所需授权范围并等待明确决定 |
| 任务范围、目标或资源不明确（包括 `dispatch_type: OTHER` 或无法判断任务性质/授权范围） | 必须暂停并向 Owner 澄清，不猜测扩大、不默认放行；列出歧义和选项，等待 Owner 明确 |
| 执行中需要超出授权范围 | 执行 Agent 停止并上报；DSH 保留记录，不口头追授、不绕过控制 |
| DSH 建议与正式决定冲突 | 以正式决定为准；保留建议及其“非正式”标识 |
| 执行方自测 PASS 但 Reviewer 发现实质问题 | 并存记录，不覆盖任何一方；交 Owner 决定补正、重做或拒绝 |
| Reviewer 指示实施或代替 Owner 批准 | 不执行该扩展；上报 Owner 澄清角色与范围 |
| 凭据、生产数据或不相关敏感资料出现 | 停止复制/传播，记录最小必要事实，按 Owner 指示处理 |
| 工具失败、超时或证据缺失 | 如实标记未验证/失败，不编造结果，不把不确定状态写成完成 |

## 8. 交付地图

| 文件 | 用途 |
|---|---|
| `DSH_COLLABORATION_CONTEXT.md` | 本文件：项目背景、角色、协作链、状态语义与证据口径 |
| `DSH_ROLE_PERMISSION_MATRIX.md` | 四类角色的可做/不可做/必须授权事项矩阵及升级规则 |
| `DSH_TASK_DISPATCH_TEMPLATE.md` | DSH 将任务交给执行 Agent 前的分派单模板与门禁清单 |
| `DSH_EXECUTION_REPORT_TEMPLATE.md` | 执行 Agent 回传实际结果、证据和异常的统一模板 |
| `DSH_REVIEW_HANDOFF_TEMPLATE.md` | DSH 向独立 Reviewer 移交材料、范围和问题的模板 |
| `DSH_CAPABILITY_GAP_REPORT.md` | 已验证/未验证能力、限制、PoC 建议及建议的 Owner 决策点 |

上述文件为 **R1 修订稿**，统一版本 `0.2-draft-r1`，提交状态为 `REVISION_SUBMITTED_FOR_REVIEW`，均不是 `EFFECTIVE`，也不表示 Owner 已接受。当前等待第二轮独立复核及 Owner 后续决定；多 Agent PoC、DS API MCP 接入和业务实施均未获授权。
