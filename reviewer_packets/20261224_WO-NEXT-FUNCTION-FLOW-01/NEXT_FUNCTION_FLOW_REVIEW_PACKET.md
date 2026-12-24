# WO-NEXT-FUNCTION-FLOW-01 独立 Reviewer 复核包

- **工单编号：** `WO-NEXT-FUNCTION-FLOW-01`
- **复核包版本：** 2026-12-24（Asia/Shanghai）
- **送审对象：** 独立 Reviewer；随后提交 Owner 决定
- **复核基线：** `esanwu-bot/morrishk-site-upgrade-review` 分支 `review/20261224-wp-06-01-ap04-service-policy-draft`，提交 `fc9ffea6c6cff223fb8491f76803be66a21bdf13`（父提交 `99db2af7664da8da0bab1c3cd54b0adeda27ce44`）
- **提交分支：** `review/20261224-wo-next-function-flow-01`（已提交至远程审核分支；未创建 PR）
- **交付性质：** 无 READY 任务时的状态核对结果、执行报告与下一项功能工单草案；不构成任何实施、测试、资源或外部联系授权

## 1. 复核范围与边界

本复核包供独立 Reviewer 核验：

1. 是否准确登记 AP-04 暂缓状态（`OPEN / DEFERRED`，未关闭、未发送、未取得政策）；
2. 是否核对当前审核仓库分支、HEAD、父提交与工作区状态；
3. 是否如实识别无 READY 任务及其阻塞原因；
4. 是否未扩大既有实施授权，未修改源码/配置/测试/数据库/凭据/环境；
5. 是否提交了不依赖 AP-04 的下一项功能工单草案，且草案保持 `DRAFT / NOT_ISSUED / NOT_AUTHORIZED`。

不在本复核包范围内：

- `AP-04` 保留期政策本身已确认或关闭；
- `WP-06-01` 技术方案正式批准；
- `WO_OD_Q3A_06` 或 `WP-06-02` 的实施授权；
- 任何应用功能实现或运行验证通过结论。

## 2. 交付物与证据索引

| 文件 | 字节数 | SHA-256 | 复核用途 |
|---|---:|---|---|
| `NEXT_FUNCTION_FLOW_STATUS.md` | 14,202 | `8a34187f75570031d31863d9b0aebb2326dce986553ff5429bf252ebe305fe40` | 仓库/工作区状态、任务清单、READY/BLOCKED/OWNER_DECISION_REQUIRED 分类、依赖图、AP-04 暂缓状态字段 |
| `NEXT_FUNCTION_FLOW_EXECUTION_REPORT.md` | 10,004 | `2a5bbb888a27b46c9048ce3e63d5c2ab5eccd1e6ba5c45c690e7cd5f0d2e3e38` | 本轮执行动作、变更前后证据、未完成事项、测试结果与最终状态 |
| `WO_OD_Q3A_06_WP-06-02_AUDIT_SUBJECT_TRACEABILITY_PLAN_20261224_DRAFT.md` | 8,549 | `0fd1d654d355ec276efa1f6de654c52133f5d20de621ffbd801ac98a86a42f20` | 下一项可执行功能工单草案（文档/字段规范阶段；DRAFT / NOT_ISSUED / NOT_AUTHORIZED） |
| `NEXT_FUNCTION_FLOW_REVIEW_PACKET.md` | 见 `SHA256SUMS.txt` | 见 `SHA256SUMS.txt` | 本复核包与核验指引 |
| `SHA256SUMS.txt` | 清单文件 | 不登记自身 | 对上述交付文件的原始字节 SHA-256 清单 |

> 说明：前三份文件的哈希为本包冻结时数值；`NEXT_FUNCTION_FLOW_REVIEW_PACKET.md` 的哈希以同目录 `SHA256SUMS.txt` 为准。若任何文件内容发生变更，必须重新计算并更新 `SHA256SUMS.txt`，不得沿用旧值。

## 3. 关键结论与证据对应

| 复核检查项 | 结论 | 对应证据 |
|---|---|---|
| AP-04 暂缓而非关闭 | `AP-04: OPEN / DEFERRED`；未发送、未取得书面政策；A/B/C 仅为技术分类 | `NEXT_FUNCTION_FLOW_STATUS.md` §1、§6；`NEXT_FUNCTION_FLOW_EXECUTION_REPORT.md` §1、§6 |
| AP-04 请求草稿保留但不发送 | `AP-04_REQUEST_DRAFT: RETAINED / DRAFT / NOT_SENT`；commit `fc9ffea...`；`AP-04_REQUEST_AUTHORIZATION: NOT_GRANTED` | `NEXT_FUNCTION_FLOW_STATUS.md` §1、§6；执行报告 §6 |
| 审核仓库基线准确 | 分支 `review/20261224-wp-06-01-ap04-service-policy-draft`；HEAD `fc9ffea...`；父提交 `99db2af...`；工作区 clean；远程 HEAD 与本地一致 | `NEXT_FUNCTION_FLOW_STATUS.md` §2.1；执行报告 §2.1 |
| 缺少可写应用源码工作树 | 项目目录非 Git；审核仓库代码为冻结快照；VM 实验室副本非可修改工作树；独立应用源码工作树 `NOT_FOUND` | `NEXT_FUNCTION_FLOW_STATUS.md` §2.2；执行报告 §3.1 |
| 无 READY 任务 | `READY_TASK_COUNT: 0`；`BLOCKED: 11`；`OWNER_DECISION_REQUIRED: 3`；无任务因 AP-04 暂缓而关闭 | `NEXT_FUNCTION_FLOW_STATUS.md` §3、§6；执行报告 §3 |
| 未扩大授权、未执行测试/变更 | 源码/配置/测试/DB/凭据/环境无变更；`TESTS_EXECUTED: NONE`；`EXTERNAL_REQUESTS_SENT: NONE`；`PR_CREATED: NO` | 执行报告 §2.2、§5、§6 |
| 下一候选不依赖 AP-04 | 选择 `WO_OD_Q3A_06-WP-06-02-PLAN`；声明 `AP-04_DEPENDENCY: NONE`、`AP-05_DEPENDENCY: NONE`、无外部资源依赖 | `NEXT_FUNCTION_FLOW_STATUS.md` §4、§5；下一工单草案 §1–§6 |
| 下一工单仅为草案 | `DRAFT_ONLY / NOT_ISSUED / NOT_AUTHORIZED`；Owner 决定字段留空；不授权文档/实现执行 | 下一工单草案 §4–§6 |

## 4. 执行侧自检结果（非独立验收）

执行侧对交付文件执行了原始字节自检：

- 严格 UTF-8 解码：前三份 Markdown 均 `PASS`；
- 文件末尾换行：前三份 Markdown 均以 LF 结尾（`EndsWithLF: PASS`）；
- 字节数与 SHA-256 已计算并写入 `SHA256SUMS.txt`；
- 该自检仅用于交付完整性，不替代 Reviewer 独立取证与复核。

## 5. Reviewer 独立核验建议命令

在审核分支 `review/20261224-wo-next-function-flow-01` 的 clone 中执行：

```bash
cd reviewer_packets/20261224_WO-NEXT-FUNCTION-FLOW-01
sha256sum -c SHA256SUMS.txt
```

Windows PowerShell 可按清单逐项复算：

```powershell
Get-ChildItem -File | Where-Object Name -ne 'SHA256SUMS.txt' |
  ForEach-Object { Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName | Select-Object Path, Hash }
```

复核建议重点确认：

1. `NEXT_FUNCTION_FLOW_STATUS.md` 中 `READY_TASK_COUNT: 0` 与逐项分类是否自洽；
2. `AP-04` 状态是否同时保持 `OPEN / DEFERRED` 与 `NOT_CLOSED`，未出现 `CLOSED` / `PASS` / 已发送 / 已取得书面政策等错误表述；
3. `NEXT_FUNCTION_FLOW_EXECUTION_REPORT.md` 是否明确未修改源码/配置/测试或执行运行操作；
4. 下一项工单草案是否严格为 `DRAFT_ONLY / NOT_ISSUED / NOT_AUTHORIZED`，且未将 `WP-06-02` 描述为已获实施授权；
5. 提交范围是否仅新增本复核包目录，未改动既有冻结文件、历史提交或 `main`。

## 6. Reviewer 复核状态字段（待填写）

```text
WORK_ORDER: WO-NEXT-FUNCTION-FLOW-01
REVIEWER: [待填写]
REVIEW_DATE: [待填写]
REVIEW_OBJECT: reviewer_packets/20261224_WO-NEXT-FUNCTION-FLOW-01
BASELINE_COMMIT: fc9ffea6c6cff223fb8491f76803be66a21bdf13
REVIEW_DECISION: [待填写：PASS / PASS_WITH_DISCLOSURE / CHANGES_REQUIRED / REJECT]
PACKET_INTEGRITY_REVIEW: [待填写]
STATUS_AND_SCOPE_REVIEW: [待填写]
AP04_DEFERRED_STATUS_REVIEW: [待填写]
NEXT_WORK_ORDER_DRAFT_REVIEW: [待填写]
AP-04_STATUS_UNCHANGED: OPEN / DEFERRED
WP-06-01_STATUS_UNCHANGED: NOT_APPROVED
IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
```

## 7. 复核后边界

- 本复核包通过与否均不自动关闭 `AP-04`、不批准 `WP-06-01`、不授予任何资源/环境/测试/实施授权。
- 若 Reviewer 发现状态不一致或证据不足，应退回补充；在此之前保持当前状态，不推进实现。
- 若 Owner 决定接受下一项工单草案，应另行记录 Owner 决定；执行方不得代填或推定接受。
- 本包不创建 PR、不合并、不修改任何既有冻结基准。
