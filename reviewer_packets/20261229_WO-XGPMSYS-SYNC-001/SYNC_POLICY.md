# WO-XGPMSYS-SYNC-001 同步口径

| 项 | 值 |
|---|---|
| 任务编号 | `WO-XGPMSYS-SYNC-001` |
| 文档性质 | 现状同步的执行口径说明（Handler 自述，不是 Owner 决定，也不是 Reviewer 结论） |
| 执行方 | ZCode Handler（本会话），通过 xgPmSys 本地 API（`127.0.0.1:8010`） |
| 数据基准时点 | 2026-12-29（以各仓库本地可见的提交与审核包为准，未执行 fetch） |
| Owner 接受 | `PENDING`（待 Owner 确认差异与待决事项） |
| Gemini 独立复核 | `PENDING`（本会话无 Gemini 通道，仅准备复核包） |

## 1. 四个状态维度分别取证

| 维度 | 证据来源 | 落到 xgPmSys 的位置 |
|---|---|---|
| 功能实现状态 | 源码（分支/提交/路径）、测试文件与记录结果、现场验证记录 | 功能点 `status`、`current_version`、`remarks` |
| 工单执行状态 | 执行方实际交付物（提交、交付包、执行报告） | 工单 `status`、`implementation_branch`、`commit_sha`、`description` |
| Reviewer 状态 | 独立复核报告/回执**原文** | 工单 `reviewer_result` |
| Owner 验收状态 | Owner **明确决定原文**（接受/带披露接受/不通过） | 工单 `owner_acceptance_status`、`owner_acceptance_note` |

- 执行方自述（“实施完成”“待独立复核”）不算 Reviewer 结论；文件接收、哈希核验、送审包存在不算 Owner 验收。
- 限定范围内未找到证据记为 `NOT_FOUND_IN_SEARCHED_SCOPE`，不推断为全局不存在。
- 契约/规则冻结、Stub、测试、真实集成分别记录，不互相替代。
- 本轮**未复跑任何测试**；测试证据一律引用文档/日志里的记录结果并标注 `NOT_RERUN`。

## 2. 历史工单的纳入与排除

纳入（须同时满足）：

1. 有明确工单编号（`WO-*` / `WP-*`）；
2. 已被发起或授权，并存在实际交付物（代码提交，或已进入提交的交付/审核包）；
3. 属于已经发生的任务。

排除（只在报告中列出，不导入）：

- 仅在规划文档中被提及、未见启动或交付证据的编号——遵守“不自动创建下一批业务开发工单”；
- Owner 决策记录、契约草案/冻结包、设计/治理类材料——它们不是工单，作为证据被工单和功能点引用。

## 3. 工单字段映射

| xgPmSys 字段 | 规则 |
|---|---|
| `title` | `原始工单号 + 空格 + 标题` |
| `description` | 首行固定为同步键 `[SYNC] WO-XGPMSYS-SYNC-001 key=<原始工单号>`，其后为摘要、全部提交、证据路径、争议说明 |
| `type` | development→开发；fix→修复；optimization→优化；测试/验证执行→测试；deployment→部署；规划/审计方案/文档类交付→开发（原始性质写入描述，因为 xgPmSys 没有规划/文档类型） |
| `status` | Owner 已接受→已完成；Reviewer 已通过但待 Owner→待验收；已送审待 Reviewer→待审核；Reviewer 要求修改/修订中/进行中→进行中；须等待 Owner 决定或授权才能推进→阻塞 |
| `commit_sha` | 优先级：Owner 接受的固定提交 > 送审固定提交 > 交付分支头；全部提交另列入描述 |
| `implementation_branch` | 交付/实施分支名 |
| `executor_agent` | 有证据的执行 Agent；无证据写 `UNKNOWN` |
| `reviewer_result` | 结论 + 轮次 + 目标提交 + 出处 |
| `test_result` | 记录的测试结果与出处，并注明 `NOT_RERUN` |
| `owner_acceptance_status` | **仅新建工单时按 Owner 明确决定原文写入**；有接受原文→`OWNER_ACCEPTED` / `OWNER_ACCEPTED_WITH_DISCLOSURE`；已送审、待定或存在争议→`PENDING`；从未提交→`NOT_SUBMITTED`；Owner 明确不通过且有原文→`OWNER_REJECTED` |
| `owner_acceptance_note` | Owner 决定原文摘要 + 出处，并注明“由 Handler 转录，非 Owner 本人在本系统操作” |

两点必须披露的副作用：

- 新建工单若带 Owner 接受状态，xgPmSys 会把 `owner_accepted_at` 记为**写入当时**，不是历史上的验收日期；
- 工单日志里的操作人显示为本轮使用的本地账号（`manager`），因此每条新建工单额外写入一条来源备注说明是 Handler 同步创建。

## 4. 功能点字段规则

- `source_status`、`source_file`、`source_section`、`owner_confirmed`、`acceptance_criteria`、`name`、`priority`、`in_contract` 一律不动；`source_status` 在同步前后逐条比对必须一致。
- 只更新 `status`、`current_version`、`remarks`。
- `status` 只凭**正向证据上调**：证据不足或与基线冲突时保留基线值并标记争议，不自动下调。
- 本轮**不把任何功能点标为「已验收」**：功能级验收由 Owner 确认，候选清单列入报告。
- `暂停`（未授权/首期排除/延后/非默认能力）保持不变，除非有新的授权或实现证据。

| 证据评估 | 功能点 `status` |
|---|---|
| 无实现证据（NOT_IMPLEMENTED / DESIGN_ONLY / CONTRACT_FROZEN_NO_RUNTIME） | 维持基线值（`未实现` 或 `暂停`），备注写明已冻结的契约/设计 |
| PARTIAL | `开发中` |
| IMPLEMENTED_UNVERIFIED（有代码，缺测试或现场验证记录） | `待测试` |
| IMPLEMENTED_TESTED（有代码且有记录的测试结果） | `已实现` |

## 5. 幂等与保护

1. 工单按 `description` 首行同步键识别；重复执行不新建，只对受管字段做差异更新；同一键出现多条即报重复并停止写入。
2. 已存在工单的 `owner_acceptance_status` / `owner_acceptance_note` **永不通过更新改写**；与证据不一致时只记为“待 Owner 确认”。
3. 执行顺序：导出变更前快照 → 校验数据集 → 只读计算计划 → 写入 → 回读校验（同步键唯一、字段一致、关联一致、`source_status` 128/128 一致）。

## 6. 本轮未做的事

- 未修改 Morrishk、Ds Bit 业务源码和数据库；未运行测试、构建、应用。
- 未修改 xgPmSys 源码、账号、角色、权限；未修改生产配置。
- 未推送远程仓库、未部署。
- 未改变任何已有记录的 Owner 验收状态；未批准任何未授权事项；未创建下一批开发工单。
- 未执行 git fetch；远端跟踪引用可能过期。
