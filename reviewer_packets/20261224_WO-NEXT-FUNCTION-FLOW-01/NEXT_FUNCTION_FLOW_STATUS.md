# WO-NEXT-FUNCTION-FLOW-01 当前功能流程状态与依赖关系

- **工单编号：** `WO-NEXT-FUNCTION-FLOW-01`
- **检查日期：** 2026-12-24（Asia/Shanghai）
- **记录性质：** 当前功能流程状态核对、任务分类与依赖隔离记录；本轮未确认任何可执行的已授权功能任务
- **执行边界：** 仅只读核对仓库、工作区、近期工单和既有环境记录；未修改源码、配置、测试、数据库或凭据；未部署、未重启服务、未执行测试；未对外发送 AP-04 请求
- **状态结论：** `READY_TASK_COUNT: 0`；本轮不执行功能实现，仅提交下一项可执行功能工单草案及阻塞原因

## 1. AP-04 暂缓状态（本轮基线，不得误写为关闭）

`AP-04` 暂缓不阻塞不依赖甲方服务政策确认的独立技术与文档工作，但暂缓不等于关闭，也不等于保留期已经获得正式政策依据。

```text
AP-04: OPEN / DEFERRED
AP-04_REQUEST_DRAFT: RETAINED / DRAFT / NOT_SENT
AP-04_REQUEST_DRAFT_COMMIT: fc9ffea6c6cff223fb8491f76803be66a21bdf13
AP-04_REQUEST_AUTHORIZATION: NOT_GRANTED
AP-04_RESPONSIBLE_PARTY: CUSTOMER_SERVICE_POLICY_CONTACT_PENDING
AP-04_EXTERNAL_REQUEST: NOT_SENT
AP-04_WRITTEN_POLICY: NOT_OBTAINED
AP-04_CLOSURE: NOT_CLOSED
```

边界确认：

- A/B/C 仅保留为技术数据分类，不解释为三个组织或责任主体。
- 不继续寻找或假设甲方责任部门，不发送外部请求，不将任何非正式意见登记为正式政策依据。
- 不将 `AP-04` 暂缓记为 `CLOSED`、`PASS`、证据已取得或保留期已批准。
- 不修改轻量修订草案提交 `fc9ffea6c6cff223fb8491f76803be66a21bdf13` 及其父提交历史。

## 2. 仓库、分支、HEAD 与工作区状态

### 2.1 审核仓库（本轮可核查的唯一 Git 仓库）

| 字段 | 当前值 | 核验方式 |
|---|---|---|
| 仓库 | `esanwu-bot/morrishk-site-upgrade-review` | `git ls-remote` / 项目文档 |
| 本地 clone | `C:\Users\ADMINI~1\AppData\Local\Temp\wp-06-01-rev-20261224-000050` | `$env:TEMP\wp_06_01_rev_work_path.txt` |
| 当前分支 | `review/20261224-wp-06-01-ap04-service-policy-draft` | `git branch --show-current` |
| 当前 HEAD | `fc9ffea6c6cff223fb8491f76803be66a21bdf13` | `git rev-parse HEAD` |
| 父提交 | `99db2af7664da8da0bab1c3cd54b0adeda27ce44` | `git rev-parse HEAD^` |
| 远程分支头 | `fc9ffea6c6cff223fb8491f76803be66a21bdf13`（与本地一致） | `git ls-remote origin refs/heads/review/20261224-wp-06-01-ap04-service-policy-draft` |
| 工作区状态 | `clean`（无已跟踪修改、无未跟踪文件） | `git status --porcelain=v1` |
| 该提交变更范围 | 仅新增 `reviewer_packets/20261224_WP-06-01_AP04_SERVICE_POLICY_CONFIRMATION_REQUEST_DRAFT/WP-06-01_AP04_SERVICE_POLICY_CONFIRMATION_REQUEST_DRAFT.md` | `git diff --name-status HEAD^ HEAD` |

审核仓库中的 `main` 与各 `review/*` 分支主要承载冻结文档、审核包与证据；`reviewer_packets/20261223_OD_Q3A_04_IMPLEMENTATION_EVIDENCE_REVIEW/` 和最终候选提交 `2a249906ae9da06db70b67fe512ea5082c97b320` 中含 `src/`、`config/`、`evidence/` 快照，但它们属于已冻结审核材料，**不是本轮可修改的应用源码工作树**。

### 2.2 项目目录与业务源码工作树

| 对象 | 状态 | 说明 |
|---|---|---|
| 主项目目录 `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat` | 非 Git 仓库 | 仅含工单、Owner 决定、技术方案、审核请求、证据归档与 `reviewer_packets/`；不能作为应用源码分支执行代码变更 |
| 独立应用代码 Git 工作树（本机） | `NOT_FOUND` | 在用户目录与常见项目目录未发现可用的 Morrishk / Ds Bit 应用源码 `.git` 工作树 |
| 云主机实验室目录 `/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab` | 非 Git 部署/证据副本 | 含 `src/proxy`、`src/sinks`、`src/certtool`、`config/`、`evidence/`；环境标识 `ENV-Q3A-04-ISOLATED-01`。本轮仅只读查看，未运行命令修改文件、未启动服务、未执行测试 |
| 独立业务源码仓库位置与当前基线 | `OWNER_CONFIRMATION_REQUIRED` | 若后续需要实施源码修改，须由 Owner 明确指定可写源码仓库、分支/基线、工作树位置以及对应实施授权 |

> 结论：本轮不能把审核仓库中的冻结代码快照或 VM 实验室副本当作已授权的可修改源码基线；任何源码/配置/测试修改均缺少明确工作树和当前有效实施授权。

## 3. 近期工单与功能任务状态

### 3.1 状态基线

| 工单 / 工作流 | 当前状态 | 有效授权 | 关键前置条件 | 依赖 AP-04 | 分类 |
|---|---|---|---|---|---|
| `WO_OD_Q3A_04` Admin API 安全加固 | `IN_PROGRESS`；独立整体验收 `NOT_ACCEPTED`；最终候选 `2a249906ae9da06db70b67fe512ea5082c97b320` 冻结 | 既有授权仅覆盖 `ENV-Q3A-04-ISOLATED-01` 的 `2026-12-23 14:00–18:00` 操作窗口；当前日期无覆盖本轮的新授权 | 独立整体验收未通过；原候选不得原地修改；需 Owner 决定后续补救与重新授权 | 否（本工单自身未依赖 AP-04） | `BLOCKED` |
| `WO_OD_Q3A_06` WO-04 补救工单 | `CONTENT_REVIEWED`；`OWNER_WORK_ORDER_CONTENT_ACCEPTANCE: EFFECTIVE`；`OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED`；`LAB_ENVIRONMENT: NOT_ASSIGNED`；`OPERATION_WINDOW: NOT_AUTHORIZED` | 仅内容接受；未授权实施、测试、环境操作或运行态证据采集 | 需 Owner 另行签署完整实施授权并指定环境、工作包、操作窗口、测试边界与验收要求 | 否（工单本身不依赖 AP-04） | `BLOCKED` |
| `WO_OD_Q3A_06 / WP-06-01` 独立审计存储技术方案 | 文档交付 `ACCEPTED_BY_OWNER`；`TECHNICAL_PLAN_REVIEW: PASS_WITH_DISCLOSURE`；`WP-06-01: NOT_APPROVED`；`OPTION_A: SELECTED_BY_OWNER`；`OPTION_A_FORMAL_APPROVAL: NOT_READY` | 文档接受不等于正式批准；`OWNER_RESOURCE_APPROVAL: NOT_GRANTED`；`EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED`；`OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED` | 正式批准仍受 `AP-04: OPEN / DEFERRED`、`AP-05: OPEN / PENDING_OWNER_DECISION` 及资源/实施门槛约束 | 是（仅正式批准与实施路径依赖；文档已接受） | `BLOCKED`（正式批准） |
| `AP-04` 审计记录保留政策确认 | `OPEN / DEFERRED`；请求草稿保留但 `DRAFT / NOT_SENT`；草稿 commit `fc9ffea6c6cff223fb8491f76803be66a21bdf13` | `AP-04_REQUEST_AUTHORIZATION: NOT_GRANTED`；甲方联系渠道 `PENDING` | 不寻找/假设甲方责任部门；不发送外部请求；需 Owner 后续决定是否恢复；不得关闭 | — | `BLOCKED`（按 Owner 决定暂缓） |
| `AP-05` 残余风险 Owner 决策 | `OPEN / PENDING_OWNER_DECISION` | 无；风险接受只能由 Owner 作出，执行方不得代填 | Owner 对 `RK-05`、`RK-06`、`RK-12`、`RK-13` 及未验证事项逐项决定接受、附条件或暂缓 | 否（与 AP-04 并列的 Category B 门槛） | `OWNER_DECISION_REQUIRED` |
| `WO_OD_Q3A_06 / WP-06-02` 审计主体标识与可追溯性 | 尚未开始；无单独计划/设计交付物 | `OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED`；无环境与操作窗口 | 需 Owner 接受下一项计划工单并授权文档编制；如进入实现，另需明确源码工作树、环境、测试与实施授权 | 否 | `BLOCKED`（下一候选） |
| `WO_OD_Q3A_06 / WP-06-03` 敏感请求审计生命周期闭合 | 尚未开始 | `OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED` | 需实施授权与源码工作树；恢复幂等与事件流证据须按工单要求执行 | 否 | `BLOCKED` |
| `WO_OD_Q3A_06 / WP-06-04` 内部错误响应与非密钥接口错误处理 | 尚未开始 | `OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED` | 需实施授权、运行配置验证与测试环境 | 否 | `BLOCKED` |
| `WO_OD_Q3A_06 / WP-06-05` 新运行态证据与全量哈希核验 | 尚未开始 | `OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED` | 依赖 WP-06-02/03/04 实施及新的隔离运行证据采集授权；不得以重建副本替代最终运行态文件 | 否 | `BLOCKED` |
| `WO_OD_Q3A_06 / WP-06-06` 验收测试与独立复核支持 | 尚未开始 | `OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED` | 依赖前述工作包实施、测试授权与独立 Reviewer 证据复核 | 否 | `BLOCKED` |
| `WO_OD_Q3A_05` Hydra v2.3.0 PKCS#11 / HSM 隔离实验室评估 | `DRAFT`；`BLOCKED_BY_WO_OD_Q3A_04_ACCEPTANCE`；`WO_OD_Q3A_05_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED` | 未授予；需 `WO_OD_Q3A_04` 独立整体验收通过后由 Owner 另行决定发出与授权 | `WO_OD_Q3A_04` 整体验收通过；HSM 隔离实验室范围、环境和测试授权 | 否 | `BLOCKED` |
| `WO_IQ10_IQ22` 环境拓扑、域名与网络路径联合核对 | 决策材料已形成；`IQ-10: RESPONSIBLE_PARTY_CONFIRMED_PARTIAL / PENDING_IQ22_AND_ENVIRONMENT_TOPOLOGY`；`IQ-22: PARTIALLY_CONFIRMED / OPEN`；`Reviewer: PENDING` | 无部署、DNS/TLS、网络或凭据操作授权 | 责任方书面答复 `RQ-01`～`RQ-09`；Owner 对 `OD-A`～`OD-G` 作出裁定 | 否 | `OWNER_DECISION_REQUIRED` |
| `Q3a` 认证前端方向、`Q5` 认证存储、`Q8c` JWT 验签等 | `Q3a = D（暂缓）`；`Q10c = OPEN`；`Q10d = OPEN`；`K1 = OPEN`；`Q5` / `Q8c` 无实施授权 | 未授予 | Owner 先对方向与责任作出书面决定，再另案申请存储、实现与部署授权 | 否 | `OWNER_DECISION_REQUIRED` |
| `WO-WP-06-01-DOC-ACCEPTANCE` | `CLOSED`；`DOCUMENT_DELIVERY_ACCEPTANCE: ACCEPTED_BY_OWNER`；`WP-06-01: NOT_APPROVED` | 仅文档交付接受 | 无新增前置；已完成 | 否 | `READY`（已完成，不属于待执行） |
| `AP-04` 轻量修订请求稿 | `DRAFT / NOT_SENT`；Reviewer 上轮内容核验候选；保留于 `fc9ffea...` | `AP-04_REQUEST_AUTHORIZATION: NOT_GRANTED` | Owner 明确指定甲方联系渠道并授权发送；当前按 Owner 决定暂缓 | — | `BLOCKED`（暂缓/未授权发送） |

### 3.2 分类汇总

```text
READY: 0
BLOCKED: 11
OWNER_DECISION_REQUIRED: 3
```

说明：

- `READY` 计数只统计“当前已有明确授权且前置条件满足、可以立即进入执行”的待办任务；已完成的 `WO-WP-06-01-DOC-ACCEPTANCE` 不计为待执行任务。
- `WP-06-02` 是不依赖 AP-04 的最高优先级候选，但当前没有获得编制或实施授权，且缺少已指定的可写源码工作树，因此不是 `READY`。
- 没有任何任务因 `AP-04` 暂缓而被错误标记为 `CLOSED` 或 `PASS`。

## 4. 依赖关系图（与 AP-04 隔离后的可推进路径）

```text
[已接受文档] WP-06-01 v1.3（d5347d3）
        │
        ├── 正式批准/资源/实施 ── BLOCKED BY AP-04（OPEN/DEFERRED） + AP-05（OWNER_DECISION） + 资源/环境/实施授权
        │
        └── 不依赖 AP-04 的独立功能工作 ── WP-06-02（审计主体标识与可追溯性）候选
                                               │
                                               ├── 当前：无编制授权 / 无可写源码工作树 / 无环境窗口
                                               └── 下一步：Owner 接受 WO_OD_Q3A_06-WP-06-02-PLAN 草案并授权文档阶段
                                                       │
                                                       └── 文档完成并经 Reviewer 复核后，另案申请实施授权与环境窗口

[并行但不属于本轮] AP-05 风险决策（Owner）；WO-OD-Q3A-04 最终验收补救（需 Owner 新授权）；IQ-10/IQ-22 与 Q3a 方向（需 Owner 决策）
```

依赖隔离结论：`AP-04` 暂缓不阻塞 `WP-06-02` 的字段/主体/RBAC 映射设计；`WP-06-02` 也不依赖 `WP-06-01` 的保留期政策、供应商报价或外部对象存储。其当前阻塞来自**实施/编制授权、源码工作树、环境和时间窗口**，而不是 `AP-04`。

## 5. 本轮推荐与下一步

1. **不把任何现有任务强行标为 READY，不扩大既有实施授权。**
2. **将 `WO_OD_Q3A_06-WP-06-02-PLAN` 作为下一项可执行功能工单草案提交 Owner / Reviewer。** 该草案仅定义 `WP-06-02` 审计主体标识与可追溯性文档/字段规范阶段；草案本身不构成发出、授权或实施。
3. Owner 如接受该草案，应明确：
   - 是否授权进入文档/字段规范阶段（不涉及源码、环境、测试、数据库、凭据或外部资源）；
   - 若后续进入实现阶段，需另行指定可写源码仓库/分支、隔离环境、操作时间窗口、测试数据/密钥边界及实施授权。
4. 对 `AP-04` 保持暂缓：不联系甲方、不发送请求、不寻找或假设责任部门；对 `WP-06-01` 正式批准保持 `NOT_APPROVED`；对 `WO_OD_Q3A_04` 保持冻结候选与 `NOT_ACCEPTED`；对 `WO_OD_Q3A_05` 保持 `DRAFT / NOT_GRANTED`。

## 6. 当前状态字段

```text
WORK_ORDER: WO-NEXT-FUNCTION-FLOW-01
CHECK_DATE: 2026-12-24
REPO_CHECKED: esanwu-bot/morrishk-site-upgrade-review
REPO_BRANCH: review/20261224-wp-06-01-ap04-service-policy-draft
REPO_HEAD: fc9ffea6c6cff223fb8491f76803be66a21bdf13
REPO_WORKTREE: CLEAN
APPLICATION_GIT_WORKTREE: NOT_FOUND
SOURCE_SNAPSHOT_STATUS: FROZEN_REFERENCE_ONLY
READY_TASK_COUNT: 0
BLOCKED_TASK_COUNT: 11
OWNER_DECISION_REQUIRED_COUNT: 3
AP-04: OPEN / DEFERRED
AP-04_REQUEST_DRAFT: RETAINED / DRAFT / NOT_SENT
AP-04_REQUEST_AUTHORIZATION: NOT_GRANTED
AP-04_RESPONSIBLE_PARTY: CUSTOMER_SERVICE_POLICY_CONTACT_PENDING
AP-04_EXTERNAL_REQUEST: NOT_SENT
AP-04_WRITTEN_POLICY: NOT_OBTAINED
AP-04_CLOSURE: NOT_CLOSED
AP-05: OPEN / PENDING_OWNER_DECISION
WP-06-01: NOT_APPROVED
OPTION_A: SELECTED_BY_OWNER
OPTION_A_FORMAL_APPROVAL: NOT_READY
WO_OD_Q3A_06: CONTENT_REVIEWED
OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
LAB_ENVIRONMENT: NOT_ASSIGNED
OPERATION_WINDOW: NOT_AUTHORIZED
WO_OD_Q3A_04: IN_PROGRESS
WO_OD_Q3A_04_INDEPENDENT_FINAL_ACCEPTANCE: NOT_ACCEPTED
WO_OD_Q3A_04_FINAL_CANDIDATE_COMMIT: 2a249906ae9da06db70b67fe512ea5082c97b320
WO_OD_Q3A_05: DRAFT / NOT_GRANTED
PR: NOT_CREATED
NEXT_CANDIDATE_WORK_ORDER: WO_OD_Q3A_06-WP-06-02-PLAN (DRAFT_ONLY / NOT_ISSUED / NOT_AUTHORIZED)
SOURCE_CONFIG_TEST_DB_CREDENTIAL_CHANGES: NONE
TESTS_EXECUTED: NONE
EXTERNAL_REQUESTS_SENT: NONE
```
