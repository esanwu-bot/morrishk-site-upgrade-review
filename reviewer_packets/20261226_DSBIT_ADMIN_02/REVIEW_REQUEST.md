# Reviewer 复核请求（WO-DSB-ADMIN-02 实施准备交付物 `R01`～`R07` · 修订 R1 送审）

| 项 | 值 |
|---|---|
| 请求对象 | 独立 Reviewer |
| 请求性质 | **窄范围修订后复核**：针对固定提交 `76f406a` 的 `RETURN_FOR_REVISION` 结论（P1 `R05` `G-07` 与通用豁免条款冲突；P2 `R05` `G-05` 数量与 `R02` 不一致；P2 `STATUS_RECORD`/`REVIEW_REQUEST` 推送状态记录过时），确认三项修订及连带一致性是否完成；不推翻 `R01`～`R07` 其余内容 |
| 审查目标 | 包含本文件的提交 `HEAD`（由 `git rev-parse HEAD` 确定；其父提交为 `76f406a84eb9129bb46b2617109c7f48a30deb0a`） |
| 审核分支 | `review/20261226-dsbit-admin-02-readiness`（基线 `1986e4d`；不改写 `76f406a`、`be3763f`、`1986e4d`、`cc9fd93`、`a088e28`、`1d1fea8`、`8959473`、`2c59ddb`、`1630379`、`6602de0`） |
| 审核仓库 | `esanwu-bot/morrishk-site-upgrade-review` |
| 目录 | `reviewer_packets/20261226_DSBIT_ADMIN_02/` |
| 请求日期 | 2026-12-26 |
| 复核范围 | `IMPL_AUTHORIZATION_BOUNDARY_DRAFT.md` §2.4/§3/§8（`G-07`、`G-05`）；`STATUS_RECORD.md` §3/§5/§6/§7；本请求；`SHA256SUMS.txt` 重算；确认 `WO-DSB-ADMIN-02_v1.0.md`、`R01`～`R04`、`R06` 零变更 |
| 明确不请求事项 | 不请求实施授权、不请求批准阶段 B～F、不请求豁免或改变 WP-A 准入、不请求编码/建库/DDL/迁移、不请求连接真实数据库/Keycloak/OAuth Client/Business API、不请求读取旧站 MySQL、不请求使用真实数据、不请求部署或修改 Morrishk 应用仓库、不请求外发 21 份 `EC-*`、不请求签署 `OD-WPA-05`～`15` 或 `OD-DSB-ADMIN-01`～`04`、不请求改写 `be3763f` 工单文件或已验收 01 packet |

---

## 1. 背景与提交链

1. `WO-DSB-ADMIN-02` v1.0 固定于 `be3763f`（父 `1986e4d`）；Reviewer 结论 `PASS_WITH_DISCLOSURE`（两项非阻断披露：OD 状态措辞、SHA-256 未独立复算）；Owner 于 2026-12-26 批准执行，范围仅 `R01`～`R07` 文档编制。
2. 首轮交付物 `R01`～`R07` 提交为 **`76f406a`**（父 `be3763f`，快进）；按 Owner 明确“push 送审”指令**已推送**，远端分支 HEAD 为 `76f406a84eb9129bb46b2617109c7f48a30deb0a`。
3. Reviewer 对 `76f406a` 复核结论为 **`RETURN_FOR_REVISION`**（本轮暂不建议 Owner 验收）：通过项包括远端分支与固定 SHA、父提交及快进关系、10 项 SHA-256 独立复算（10/10 匹配）、CR 检查、R01 四项 OD 决策权归属、R02 `FC-01`～`FC-22` 分类、R03 `W1`～`W8`、R04 30 项任务、D10 33 项 `AC-ADM-*` 追溯、R06 依赖与风险索引；需修订三项：**P1** `R05` `G-07` 与通用豁免条款冲突；**P2** `R05` `G-05` 数量与 `R02` 不一致（3/8/10 应为 4/8/10）；**P2** `STATUS_RECORD.md` 与 `REVIEW_REQUEST.md` 推送状态记录过时（仍写“尚未推送/等待 push 送审”）。
4. 本提交为 **修订 R1**：仅处理上述三项及连带一致性；`WO-DSB-ADMIN-02_v1.0.md`、`R01`～`R04`、`R06` 未改写；不改变任何授权边界。
5. 本修订提交为**本地提交**（固定提交见分支 HEAD）；推送须等待 Owner 另行明确“push 送审”指令。

---

## 2. 对 `76f406a` 退回意见的修订对照

| 序号 | 退回意见 | 修订落点 | 修订内容 |
|---|---|---|---|
| 1 | **P1：`R05` `G-07` 与通用豁免条款冲突**（`G-07` 要求阶段 C 起遵循 WP-A 准入判定，当前 `BLOCKED`；§3 末尾称所有门禁均可由 Owner 书面豁免或调整，可能被理解为 Owner 可通过管理后台实施工单直接豁免 WP-A 准入阻断） | `IMPL_AUTHORIZATION_BOUNDARY_DRAFT.md` §3 标题/引言、`G-07` 行、门禁性质说明；§2.4 批次注；§8 状态声明 | ① §3 标题改“实施授权的前置门禁（除 `G-07` 外部约束外为建议）”；引言改“除 `G-07` 外，全部满足或由 Owner 书面豁免/调整”；② `G-07` 行改为“**外部约束，不可由本工单或后续实施工单豁免**”，当前状态“**未满足（外部约束，不可豁免）**（当前 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`，P0 满足 1/15）”；③ 门禁性质说明四条：`G-07` 是引用 WP-A 权威准入状态的外部约束、不是本工单自行设立的普通建议门禁；本工单及其后续实施工单不能自行豁免或改变 WP-A 准入状态；如未来确需调整须通过 WP-A 自己的权威决策与准入流程处理；在 WP-A 当前仍为 `BLOCKED` 时不得将阶段 C 描述为已经具备准入条件；④ §2.4 批次注补充“`C1`～`C4` 均受 `G-07` 约束，`BLOCKED` 时不得将任何批次描述为已具备阶段 C 准入条件”；⑤ §8 增补“阶段 C 不具备准入条件；本工单及后续实施工单不得自行豁免或改变 WP-A 准入状态” |
| 2 | **P2：`R05` `G-05` 数量与 `R02` 不一致**（3 已有 / 8 待确认 / 10 缺失 vs `R02` §3 的 4 / 8 / 10） | `IMPL_AUTHORIZATION_BOUNDARY_DRAFT.md` §3 `G-05` 行 | 改为“**未满足**（`R02` §3 口径：4 已有（含 `FC-22` 仅参考不可修改）/ 8 待确认 / 10 缺失）”，与 `R02` §2/§3 统计口径一致 |
| 3 | **P2：`STATUS_RECORD.md` 与 `REVIEW_REQUEST.md` 推送状态记录过时**（仍写“尚未推送/等待 push 送审”，与远端 HEAD 已是 `76f406a` 不一致） | `STATUS_RECORD.md` 新增 §3、§5/§6/§7；`REVIEW_REQUEST.md` 全文 | ① `STATUS_RECORD.md` 新增 §3：`76f406a` 已按 Owner 指令推送、远端分支 HEAD 为 `76f406a…`、`main`/`planning-01`/WP-A 分支未变、Reviewer 独立复算 10/10 匹配、`RETURN_FOR_REVISION` 三项问题及本修订 R1 处理；② §5 当前状态表更新为：首轮 `76f406a` 已推送并完成复核（`RETURN_FOR_REVISION`）；本修订 R1 已本地提交、**尚未推送**、待复核；Owner 验收尚未完成（**不是 `OWNER_ACCEPTED`**）；③ §6 效力边界第 5 条更新：首轮 `76f406a` 已推送，R1 修订提交推送须 Owner 另行明确“push 送审”；④ 本请求重写为修订 R1 复核请求，记录 `76f406a` 已推送与 `RETURN_FOR_REVISION` |
| 4 | 修订后重算 `SHA256SUMS.txt`、校验哈希/零 CR、更新本请求 | `SHA256SUMS.txt`、`REVIEW_REQUEST.md` | `SHA256SUMS.txt` 重算为 10 项（覆盖 `.gitattributes`、`R01`～`R06`、`REVIEW_REQUEST.md`、`STATUS_RECORD.md`、`WO-DSB-ADMIN-02_v1.0.md`，不含自身）；执行侧复算 10/10 OK、零 CR |

---

## 3. 文件清单（`reviewer_packets/20261226_DSBIT_ADMIN_02/`，共 11 个文件）

| 编号 | 文件 | 本次修订状态 |
|---|---|---|
| — | `WO-DSB-ADMIN-02_v1.0.md` | **未改写**（固定提交 `be3763f`） |
| `R01` | `IMPL_READINESS_DECISION_PACK.md` | 未改写（§2 决策属性归属表保持） |
| `R02` | `IMPL_FOUNDATION_CHECKLIST.md` | 未改写（4 已有 / 8 待确认 / 10 缺失口径保持） |
| `R03` | `IMPL_WORK_BREAKDOWN.md` | 未改写 |
| `R04` | `IMPL_TASK_BOOK.md` | 未改写（`AC-ADM-005` 仍标待决策后启用） |
| `R05` | `IMPL_AUTHORIZATION_BOUNDARY_DRAFT.md` | **修订 R1**：§2.4 批次注、§3 标题/引言/`G-05`/`G-07`/门禁性质说明、§8 |
| `R06` | `IMPL_DEPENDENCY_AND_RISK_REGISTER.md` | 未改写 |
| `R07` | `STATUS_RECORD.md` | **修订 R1**：新增 §3（`76f406a` 推送与 `RETURN_FOR_REVISION`）、更新 §5/§6/§7 |
| `R07` | `REVIEW_REQUEST.md` | **重写**为本修订 R1 复核请求 |
| `R07` | `.gitattributes` | 未改写（`* -text`） |
| `R07` | `SHA256SUMS.txt` | **重算**：除自身外 10 个文件的 SHA-256 清单 |

---

## 4. 建议复核命令

```bash
git fetch origin review/20261226-dsbit-admin-02-readiness
git checkout <HEAD-SHA>
cd reviewer_packets/20261226_DSBIT_ADMIN_02
sha256sum -c SHA256SUMS.txt
python -c "import glob;print([f for f in glob.glob('*')+glob.glob('.*') if f not in ('.','..') and b'\r' in open(f,'rb').read()])"
git diff --stat 76f406a..HEAD
git diff --stat 76f406a..HEAD -- reviewer_packets/20261226_DSBIT_ADMIN_02/WO-DSB-ADMIN-02_v1.0.md reviewer_packets/20261226_DSBIT_ADMIN_02/IMPL_READINESS_DECISION_PACK.md reviewer_packets/20261226_DSBIT_ADMIN_02/IMPL_FOUNDATION_CHECKLIST.md reviewer_packets/20261226_DSBIT_ADMIN_02/IMPL_WORK_BREAKDOWN.md reviewer_packets/20261226_DSBIT_ADMIN_02/IMPL_TASK_BOOK.md reviewer_packets/20261226_DSBIT_ADMIN_02/IMPL_DEPENDENCY_AND_RISK_REGISTER.md
git diff --stat 1986e4d..HEAD -- reviewer_packets/20261226_DSBIT_ADMIN_01 reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA
grep -n "G-07\|门禁性质说明\|4 已有" IMPL_AUTHORIZATION_BOUNDARY_DRAFT.md | head -20
grep -n "3 已有" IMPL_READINESS_DECISION_PACK.md IMPL_FOUNDATION_CHECKLIST.md IMPL_WORK_BREAKDOWN.md IMPL_TASK_BOOK.md IMPL_AUTHORIZATION_BOUNDARY_DRAFT.md IMPL_DEPENDENCY_AND_RISK_REGISTER.md || echo "NO_STALE_COUNT"
grep -n "已推送\|76f406a\|RETURN_FOR_REVISION\|尚未推送" STATUS_RECORD.md | head -20
grep -n "已推送\|76f406a\|RETURN_FOR_REVISION" REVIEW_REQUEST.md | head -10
```

预期：10/10 哈希 OK；CR 列表为空；`76f406a..HEAD` 仅 `IMPL_AUTHORIZATION_BOUNDARY_DRAFT.md`、`STATUS_RECORD.md`、`REVIEW_REQUEST.md`、`SHA256SUMS.txt` 变更；`WO-DSB-ADMIN-02_v1.0.md`、`R01`～`R04`、`R06` 零变更；01 packet 与 WP-A packet 零变更；`R05` §3 含 `G-07` 外部约束与四条门禁性质说明、`G-05` 为 4/8/10；`R01`～`R06` 无“3 已有”残留（该表述仅在 `STATUS_RECORD.md` §3.2 与本请求 §2 中作为对退回意见的引用出现）；`STATUS_RECORD.md` 与 `REVIEW_REQUEST.md` 已记录 `76f406a` 已推送、远端 HEAD 与 `RETURN_FOR_REVISION`，且本修订 R1 标“尚未推送”。

---

## 5. 披露与状态边界

1. 本提交为**实施准备交付物修订 R1**，不构成 `OWNER_ACCEPTED`，不构成实施授权、真实环境授权、外发授权、OD 签署或后续推送授权；后台实施授权 `NOT_GRANTED`，真实环境授权 `NOT_GRANTED`。
2. **推送状态**：首轮 `76f406a` 已按 Owner 明确“push 送审”指令推送，远端分支 HEAD 为 `76f406a84eb9129bb46b2617109c7f48a30deb0a`；Reviewer 已对其给出 `RETURN_FOR_REVISION`；本修订 R1 提交为**本地提交**，**尚未推送**，推送须等待 Owner 另行明确“push 送审”。
3. **SHA-256 披露**：执行方已重算 `SHA256SUMS.txt`（10 项）并在本地执行 `sha256sum -c`（10/10 OK）与零 CR 检查；此为**执行侧回执**，不冒充 Reviewer 独立复算。上一轮 Reviewer 已对 `76f406a` 的 10 项独立复算并 10/10 匹配；本轮修订后哈希以 Reviewer 独立复算为准。
4. 工单固定文件 `WO-DSB-ADMIN-02_v1.0.md`（`be3763f`）未改写，其 §11 保留审批前历史状态字段（`PROPOSED_PENDING_OWNER_APPROVAL`/`NOT_STARTED`/`NOT_GRANTED`）；当前状态以 `STATUS_RECORD.md` 为准。
5. 已验收的 `WO-DSB-ADMIN-01` D01～D12 packet（`cc9fd93`）、Owner 验收记录（`1986e4d`）与 WP-A packet 均未改写。
6. Git 提交未做 GPG/SSH 签名（仓库未强制）；审查目标提交 SHA 以分支实际引用为准（文件无法自包含自身提交 SHA）。
7. 候选 Business API v1 仍 `CANDIDATE_NOT_FROZEN`；`OD-WPA-05`～`15` 待签；`OD-DSB-ADMIN-01`～`04` 待 Owner 决策；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`；WP-A 准入 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`（P0 满足 1/15）；阶段 C 不具备准入条件（`G-07` 外部约束，不可由本工单或后续实施工单豁免）；D-15 来源验证披露仍保留（后台审计字段为新增设计，不声称已由 D-15 批准）。
8. 本次复核不涉及编码、数据库、Keycloak/OAuth、Business API 连接、旧站 MySQL、部署、真实数据、`EC-*` 外发或任何 OD 签署。
