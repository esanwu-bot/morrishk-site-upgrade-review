# Reviewer 评审请求（WO-DSB-ADMIN-02 v1.0 实施准备与任务拆分工单 · 草案送审）

| 项 | 值 |
|---|---|
| 请求对象 | 独立 Reviewer |
| 请求性质 | **新工单草案评审**：对 `WO-DSB-ADMIN-02：Ds Bit 产品管理后台首期实施准备与任务拆分工单` v1.0 草案进行评审，确认其范围、工作包、交付物、验收标准、禁止事项与授权边界是否与已验收的 D01～D12 一致，是否把“实施准备”误扩大为开发授权、真实环境操作或新一轮大而全规划 |
| 审查目标 | 包含本文件的提交 `HEAD`（由 `git rev-parse HEAD` 确定；其父提交为 `1986e4d82dfe7d379c77f26fa4d0d51d6a7e7a5e`，即 D01～D12 `OWNER_ACCEPTED` 验收记录提交） |
| 审核分支 | `review/20261226-dsbit-admin-02-readiness`（基于 `1986e4d` 新建；不改写 `1986e4d`、`cc9fd93`、`a088e28`、`1d1fea8`、`8959473`、`2c59ddb`、`1630379`、`6602de0`） |
| 审核仓库 | `esanwu-bot/morrishk-site-upgrade-review` |
| 目录 | `reviewer_packets/20261226_DSBIT_ADMIN_02/` |
| 请求日期 | 2026-12-26 |
| 评审范围 | `WO-DSB-ADMIN-02_v1.0.md` 全文：背景与下一步路径、目标、范围/红线、工作包 `W1`～`W8`、交付物 `R01`～`R07`、禁止事项、外部依赖、验收标准、执行落点、后续阶段、Owner 决策请求；以及与 D01～D12（`cc9fd93`）、`WO-DSB-ADMIN-01` v1.1（`8959473`）、WP-A 固定交付（`6602de0`）及 `OD-WPA-01`～`04` 的一致性 |
| 明确不请求事项 | 不请求批准工单执行、不请求实施授权、不请求编码/建库/DDL/迁移、不请求连接真实数据库/Keycloak/OAuth Client/Business API、不请求读取旧站 MySQL、不请求使用真实数据、不请求部署或修改 Morrishk 应用仓库、不请求外发 21 份 `EC-*`、不请求签署 `OD-WPA-05`～`15` 或 `OD-DSB-ADMIN-01`～`04`、不请求改写已验收的 01 packet 或 WP-A packet |

---

## 1. 背景

1. `WO-DSB-ADMIN-01` v1.1（审批对象固定提交 `8959473`）的 D01～D12 规划交付物固定于 `cc9fd93`，Reviewer 结论 `PASS_WITH_DISCLOSURE`（保留 1 项非阻断披露：D-15 原始 Codeup 文件正文未由 Reviewer 独立读取验证）；Owner 于 2026-12-26 裁定 `OWNER_ACCEPTED`，验收记录提交 `1986e4d`。
2. 该验收仅代表**规划材料交付验收**，不自动授予开发授权；后台实施授权与真实环境授权仍为 `NOT_GRANTED`；阶段 B～F 未授权。
3. 按 Owner 建议的下一步路径：**待决策项收敛 → 实施任务书 → Owner 实施授权 → 分模块开发与集成测试**；Owner 建议下一份工单直接制定 `WO-DSB-ADMIN-02：Ds Bit 产品管理后台首期实施准备与任务拆分工单`，交付目标是形成可供 Owner 批准的实施方案，而不是提前开始未授权的代码实施。
4. 执行方据此起草本工单 v1.0（状态 `PROPOSED_PENDING_OWNER_APPROVAL` / `NOT_STARTED` / 实施与真实环境 `NOT_GRANTED`），按 Owner “push 送审”指令推送供 Reviewer 评审；**推送不等于 Owner 批准执行，也不构成实施授权**。

---

## 2. 工单草案要点（供评审对照）

| 项 | 草案内容 |
|---|---|
| 工单性质 | 实施阶段准备（Implementation Readiness）：把已验收的 D01～D12 转化为可执行、可验收的开发任务与决策材料；不是开发授权，不是新一轮大而全规划 |
| 目标（5 项） | 待决策项收敛（`OD-DSB-ADMIN-01`～`04` 逐项决策建议，不代签）；实施基础纸面确认；工作包拆分；实施任务书；实施授权边界草案 |
| 工作包 `W1`～`W8` | W1 登录、账号与权限；W2 产品主数据与归档；W3 Brand/MPN 身份工作流；W4 产品文档与关联；W5 生命周期、审核与发布；W6 审计、异常与运行；W7 Business API 衔接与缓存/撤回配合；W8 数据模型、配置与存储方案 |
| 交付物 `R01`～`R07` | `IMPL_READINESS_DECISION_PACK.md`、`IMPL_FOUNDATION_CHECKLIST.md`、`IMPL_WORK_BREAKDOWN.md`、`IMPL_TASK_BOOK.md`、`IMPL_AUTHORIZATION_BOUNDARY_DRAFT.md`、`IMPL_DEPENDENCY_AND_RISK_REGISTER.md`、送审材料（`REVIEW_REQUEST.md`、`SHA256SUMS.txt`、`.gitattributes`、`STATUS_RECORD.md`） |
| 禁止事项 | 不写生产代码、不改 Morrishk 仓库；不建库/不执行 DDL/迁移/不连真实 DB 或旧站 MySQL；不配 Keycloak/OAuth 凭据、不连真实 Business API；不用真实数据；不部署不发布；不开放 `/evidence`；不外发 21 份 `EC-*`、不签任何 OD；不改写已验收 packet 与历史验收记录；不建多租户 SaaS；未获“push 送审”指令前不推送 |
| 执行落点（建议） | 基线 `1986e4d`；分支 `review/20261226-dsbit-admin-02-readiness`；目录 `reviewer_packets/20261226_DSBIT_ADMIN_02/`；`R01`～`R07` 全部交付 |
| 验收标准 | 见工单 §8（R01 不代签、R02 区分已有/待确认/缺失、R03 覆盖 W1～W8、R04 可追溯 `AC-ADM-*`、R05 明确授权边界并声明本工单不构成授权、R06 不另建平行台账、证据分层、packet 零变更、SHA-256 与零 CR、Reviewer 审查；结论仅代表实施准备材料质量） |
| 当前状态 | `PROPOSED_PENDING_OWNER_APPROVAL`；执行 `NOT_STARTED`；实施授权 `NOT_GRANTED`；真实环境授权 `NOT_GRANTED` |

---

## 3. 文件清单（`reviewer_packets/20261226_DSBIT_ADMIN_02/`，共 4 个文件）

| 文件 | 说明 |
|---|---|
| `WO-DSB-ADMIN-02_v1.0.md` | 工单 v1.0 草案全文（本次评审对象） |
| `REVIEW_REQUEST.md` | 本评审请求 |
| `.gitattributes` | `* -text`（防 CRLF 转换） |
| `SHA256SUMS.txt` | 除自身外全部 3 个文件的 SHA-256 清单 |

> 本目录仅含工单草案送审材料；`R01`～`R07` 实施准备交付物尚未开始编制，未包含在本提交中。

---

## 4. 建议评审命令

```bash
git fetch origin review/20261226-dsbit-admin-02-readiness
git checkout <HEAD-SHA>
cd reviewer_packets/20261226_DSBIT_ADMIN_02
sha256sum -c SHA256SUMS.txt
python -c "import glob;print([f for f in glob.glob('*')+glob.glob('.*') if f not in ('.','..') and b'\r' in open(f,'rb').read()])"
git diff --stat 1986e4d..HEAD -- reviewer_packets/20261226_DSBIT_ADMIN_01 reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA
grep -n "OWNER_ACCEPTED\|NOT_GRANTED\|PROPOSED_PENDING_OWNER_APPROVAL\|NOT_STARTED" WO-DSB-ADMIN-02_v1.0.md
grep -rn "W1\|W2\|W3\|W4\|W5\|W6\|W7\|W8" WO-DSB-ADMIN-02_v1.0.md | head -20
```

预期：3/3 哈希 OK；CR 列表为空；01 packet 与 WP-A packet 无变更；工单状态字段为 `PROPOSED_PENDING_OWNER_APPROVAL` / `NOT_STARTED` / `NOT_GRANTED`。

---

## 5. 披露与状态边界

1. 本提交为**工单草案送审**，不是 `OWNER_ACCEPTED`，不构成工单批准、实施授权、真实环境授权、外发授权或后续推送授权；实施授权 `NOT_GRANTED`，真实环境授权 `NOT_GRANTED`。
2. 工单草案未改写已验收的 01 packet（`cc9fd93`）与验收记录（`1986e4d`），未改写 WP-A packet 与历史验收记录；`WO-DSB-ADMIN-01` v1.1 文件未改写。
3. Git 提交未做 GPG/SSH 签名（仓库未强制）；审查目标提交 SHA 以分支实际引用为准（文件无法自包含自身提交 SHA）。
4. 候选 Business API v1 仍 `CANDIDATE_NOT_FROZEN`；v4 `product.read` 仅单文档 8 字段；`OD-WPA-05`～`15` 待签；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`；WP-A 实施准入 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`；`OD-DSB-ADMIN-01`～`04` 待 Owner 决策；D-15 来源验证披露仍保留（管理后台审计字段为新增设计，不声称已由 D-15 批准）。
5. 本评审不涉及编码、数据库、Keycloak/OAuth、Business API 连接、旧站 MySQL、部署、EC 外发或任何 OD 签署；工单批准与实施授权须由 Owner 另行作出。
