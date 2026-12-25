# REVIEW_REQUEST — Morrishk 独立站第一阶段开发实施工单（R1 针对性复核请求）

| 项 | 值 |
|---|---|
| 文档状态 | `DRAFT_PENDING_OWNER_ACCEPTANCE` |
| 复核状态 | `SUBMITTED_FOR_INDEPENDENT_REVIEW`（R1 针对性复核请求） |
| 复核轮次 | `R1_TARGETED_REREVIEW`（仅核验 F-01～F-05 修订及防回归，不扩大范围） |
| 任务编号 | `WO-MORRISHK-SITE-PLANNING-01` |
| 送审对象 | `WO-MORRISHK-SITE-FOUNDATION-01`（v0.2-r1-draft）及三份支撑文档 |
| 送审分支 | `review/20261225-morrishk-site-foundation-plan` |
| 本轮送审标签 | `morrishk-site-foundation-v0.2-r1-review`（新建 tag，不移动旧 tag） |
| 上一轮固定提交 | `0435cd34ec41caa72143cd602055a67bbbd8e1bf`（保留，不覆盖） |
| 上一轮标签 | `morrishk-site-foundation-v0.1-review`（保留，仍指向 `0435cd3…`） |
| 上一轮有效复核结论 | `CHANGES_REQUIRED`（F-01～F-05；取代更早的 `PASS_WITH_DISCLOSURE` 与旧 Owner 接受记录） |
| 本轮固定提交 | 见送审回执（本分支 HEAD 即本包所在新 commit；hash 不自引用写入本文件） |
| 分支基线 | `main` / `acab0473d64dd5a4e9eac621625e04de16924584` |
| 应用代码基线 | `morrishk-site` / `phase2/runtime-api-readiness-20261125` / `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| Ds Bit 代码参考基线 | `icpdf-extractor` / `96ec641547880910ec3989c3f797d666291e0067`；仅作现状证据，不是联调基线 |
| 上游契约 | product.read v4 `CONTRACT_FROZEN`，文本 SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171` |
| Owner 接受 | `PENDING`（需针对本轮新固定 commit 重新确认；对 `0435cd3…` 的旧接受不作为本轮依据） |
| Reviewer 结论 | `PENDING`（待对本轮 R1 提交作针对性复核） |
| 开发/实施授权 | `NOT_GRANTED` |
| 真实 Ds Bit 联调 | `NOT_AUTHORIZED` |
| 生产部署 | `NOT_AUTHORIZED` |

## 1. 本轮送审目的与范围

本轮是针对 `0435cd34ec41caa72143cd602055a67bbbd8e1bf` 的 `CHANGES_REQUIRED`（F-01～F-05）所作的**最小定点修订**，未重新编制规划、未重新调查仓库、未改变应用代码基线。请独立 Reviewer 针对性复核：

1. **F-01（高）**：WP-06 及 §8 是否已严格收缩为 Provider 抽象、`DisabledDsBitProductProvider` 禁用保护和测试目录内的内存 fake；是否明确不实现 `DsBitProductApiClient`、真实 HTTP Client、`TokenProvider`、`ClientCredentialsTokenProvider`、Token 获取/刷新/缓存或 fake HTTP/token server，且相关支撑文档无矛盾残留。
2. **F-02（中）**：唯一首期调用拓扑是否统一为 `Browser → Next.js（RSC / Server Actions）→ Yii2 /api/v1`，并在 §6.2、§9、WP-01、WP-04、AC-02、AC-13 和对接缺口文档中一致；是否明确禁止浏览器直接访问 Yii2/Ds Bit、禁止 CORS、`client.ts` 仅服务端导入、`API_BASE_URL` 非 `NEXT_PUBLIC_*`。
3. **F-03（中）**：本轮是否只实现 `IdentityAdmissibilityPolicy` 与 `SyntheticPublicationPolicy`；`ProductView.status=active` 是否明确只是 synthetic Display Data 字段而非 Ds Bit ACTIVE；是否明确不实现真实产品发布策略、生命周期映射或真实产品公开权限。
4. **F-04（低）**：首期 API 是否统一挂载在 `/api/v1` 下，OpenAPI `servers`、OpenAPI 相对路径、完整路径、测试与运行手册是否一致。
5. **F-05（低）**：fake Token 获取（500ms、1 次尝试、不独立重试、仅测试代码内模拟）与 fake 业务读取（2000ms）是否共享同一 5000ms deadline（含总尝试 ≤2 次、退避 200ms 与剩余预算约束）；是否同时写明未来真实 Token 请求同样受单一外层 deadline 约束。
6. **防回归**：已通过的 Mock 双闭环、双开关隔离、身份映射、单读/目录边界、安全与 fail-closed 原则是否未被削弱；任务拆分仍为 WP-00～WP-08（9 项），验收标准仍为 AC-01～AC-22（22 项）。

**本次不请求：**批准开发、签发实施授权、授权真实 Ds Bit 联调、签发凭证、运行测试/应用、连接数据库、创建 PR、合并 main 或生产部署。

## 2. 复核文件、变更范围与哈希对照

| 文件 | 本轮变更 | 用途 |
|---|---|---|
| `WO-MORRISHK-SITE-FOUNDATION-01.md` | **已修订**（v0.1 → v0.2-r1-draft） | 正式开发实施工单草案：F-01～F-05 主落点 |
| `MORRISHK_SITE_CURRENT_STATE.md` | **未修改，字节与 v0.1 完全一致** | 应用仓库现状、复用点和代码/配置依据 |
| `MORRISHK_DS_BIT_INTEGRATION_GAP.md` | **已修订**（v0.1 → v0.2-r1-draft） | 消除 `TokenProvider` 预留、旧架构图、旧 `PublicationPolicy`、fake-server 与 `/api/v1` 表述与 F-01～F-05 的不一致 |
| `REVIEW_NOTES.md` | **已修订**（v0.1 → v0.2-r1-draft） | OD 默认边界同步、复核历史说明及 §2.2 F-01～F-05 处置映射表 |
| `REVIEW_REQUEST.md` | **已修订**（本文件） | R1 针对性复核请求、哈希对照和核验步骤 |
| `SHA256SUMS.txt` | **重新生成** | 覆盖除自身之外的全部五份文件 |

来源与历史说明：

- v0.1 的四份正文在 `0435cd3…` 中由 Handler 原始交付目录按字节复制而来；v0.1 原始目录 `E:\workspace\zcode-handler\WO-MORRISHK-SITE-PLANNING-01\` 本轮保持原样未动。
- R1 仅修改上述四份 Markdown（其中 `MORRISHK_SITE_CURRENT_STATE.md` 不变），不改动审核仓库中本包以外的任何文件，不修改 `main`，不创建 PR。
- 固定 commit 本身包含本文件，因此本文件的 commit hash 不在本文件内自引用；Reviewer 可通过下节 `git ls-remote` 与 tag 核验固定 commit。

四份正文 SHA-256 对照：

| 文件 | v0.1（`0435cd3…`）SHA-256 | R1 SHA-256 |
|---|---|---|
| `WO-MORRISHK-SITE-FOUNDATION-01.md` | `cf20989d2daed499a66d1fcbfd39a5329547b14aea69c11af41bdde16620967c` | `8f5a9421ff954ff64b2d73d570c4aa29a8a8898fb2d812a4bfb6ba566fb19eb3` |
| `MORRISHK_SITE_CURRENT_STATE.md` | `27aa3aef8d04f7ac2302d967c90089ae31ae1f7269f2347ef161fc764dade45f` | `27aa3aef8d04f7ac2302d967c90089ae31ae1f7269f2347ef161fc764dade45f`（不变） |
| `MORRISHK_DS_BIT_INTEGRATION_GAP.md` | `96fbcc0a9110047799fee5bad3967fd45856d0355fa29b8c822b807cd1040ff7` | `6bff19618dd8bd7a55e9e3e71a1a7b72d1578144abaf0cd7e1078b8ff0724465` |
| `REVIEW_NOTES.md` | `3205d22767bb346413a929eed5cfdb067dbb717d74b43eb00e99a26452c5b893` | `36a359fb08808c512b4eb9fd57778bb9e8eb7599ec5c64bb092acc77dd9ff42a` |

## 3. 建议 Reviewer 针对性核查点

1. 在工单、对接缺口、Review Notes 三份文档之间交叉搜索 `DsBitProductApiClient`、`TokenProvider`、`ClientCredentialsTokenProvider`、`fake-server`/`fake token server`、`PublicationPolicy`：剩余出现处是否全部属于“明确禁止本轮实现 / 仅后续独立授权工作包”的上下文？
2. WP-06、AC-12、AC-14 与 §8.1～8.4 是否互相一致？特别是 §8.4 的 fake Token 步骤已明确只存在于测试代码内，是否仍可能被误解为需要实现生产 TokenProvider？
3. 拓扑表述是否还存在“浏览器直连 Yii2”或把 `API_MODE=real` 解释为浏览器直连后端的歧义？`"use client"` 组件不 import `client.ts` 的静态检查是否与现有 `page.tsx`（RSC）+ `rfq/actions.ts`（Server Action）结构相容？
4. synthetic 发布策略、`active` 展示字段与 Ds Bit ACTIVE 的隔离是否清晰？是否还有把 synthetic 策略外推为真实 ACTIVE 规则的措辞？
5. `/api/v1` 前缀在 §6.4 表格（完整端点 vs OpenAPI 相对路径）、WP-01、AC-02 是否一致？
6. §8.4 与 AC-15 的预算数值和算术（500 + 200 + 2×2000 = 4900ms ≤ 5000ms）是否自洽，并覆盖 F-05 对真实 Token 嵌套预算的关切？
7. 除 F-01～F-05 及其直接一致性修订外，是否出现了不必要的新范围、新依赖或新授权？

请给出 `PASS`、`PASS_WITH_DISCLOSURE`、`CHANGES_REQUIRED` 或 `NOT_ACCEPTED`，并列出具体文件/行号、问题级别、依据和所需修订。Reviewer 结论不等于 Owner 接受或授权。

## 4. 版本与完整性核验

```bash
# 远端分支、本轮 tag 与旧 tag 核验
git ls-remote https://github.com/esanwu-bot/morrishk-site-upgrade-review.git \
  refs/heads/review/20261225-morrishk-site-foundation-plan \
  refs/tags/morrishk-site-foundation-v0.2-r1-review \
  refs/tags/morrishk-site-foundation-v0.2-r1-review^{} \
  refs/tags/morrishk-site-foundation-v0.1-review \
  refs/tags/morrishk-site-foundation-v0.1-review^{}

# 预期关系：
# - 新 tag（peeled commit）与远端分支 HEAD 相同，且不等于 0435cd3…；
# - 新 commit 的父提交为 0435cd34ec41caa72143cd602055a67bbbd8e1bf；
# - 旧 tag 仍指向 0435cd34ec41caa72143cd602055a67bbbd8e1bf。

# 在本地检出该固定 commit 后检查 diff 范围（应仅修改本目录下 5 个文件，CURRENT_STATE 不变）
git log --oneline -3
git diff --stat 0435cd34ec41caa72143cd602055a67bbbd8e1bf HEAD
git diff --exit-code 0435cd34ec41caa72143cd602055a67bbbd8e1bf HEAD -- \
  reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_PLAN/MORRISHK_SITE_CURRENT_STATE.md

# 清单校验（不包含清单自身）
cd reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_PLAN
sha256sum -c SHA256SUMS.txt
```

本轮四份正文的固定 SHA-256（与 §2 表中 R1 列一致）：

| 文件 | SHA-256 |
|---|---|
| `WO-MORRISHK-SITE-FOUNDATION-01.md` | `8f5a9421ff954ff64b2d73d570c4aa29a8a8898fb2d812a4bfb6ba566fb19eb3` |
| `MORRISHK_SITE_CURRENT_STATE.md` | `27aa3aef8d04f7ac2302d967c90089ae31ae1f7269f2347ef161fc764dade45f` |
| `MORRISHK_DS_BIT_INTEGRATION_GAP.md` | `6bff19618dd8bd7a55e9e3e71a1a7b72d1578144abaf0cd7e1078b8ff0724465` |
| `REVIEW_NOTES.md` | `36a359fb08808c512b4eb9fd57778bb9e8eb7599ec5c64bb092acc77dd9ff42a` |

## 5. 已披露限制

- 本轮未运行应用测试、构建或数据库迁移，不能把文档中的验收标准写成已通过。
- 本轮按 Reviewer“不需要重新调查全部仓库”的建议，未重新核查 `morrishk-site` 工作树或 Ds Bit 未提交测试修改；现状报告沿用 v0.1 核查证据。
- Ds Bit WP-04 交付包仍标注待独立复核，且有未提交测试修改；本送审不将其作为已验收上游基线。
- v4 文本存在历史“草案/DRAFT”措辞；本包按独立 Owner 冻结决定和固定 SHA-256 采用 v4，不修改原文。
- AS/token endpoint/issuer、凭证保管、ACTIVE 发布来源、Display Data、多文档选择和投影同步仍待 Owner 决策；真实 Client 与 Token Provider 实现本身也需另行授权。
- commit 与 tag 均未做 GPG 签名；本轮在独立 review worktree 操作，原审核仓库工作树（`review/20261127-f04-b5-v0-6`）既有未提交/未跟踪内容未被触碰。
- 本次送审仅更新审核仓库送审分支中的规划文档，不修改应用仓库、不触发任何实际开发或外部联调。

## 6. 回执建议

请 Reviewer 将原始回复交由 Owner 或 Handler 原样保存，并至少包含：

- 复核的仓库、分支、本轮固定 commit 和新旧 tag 核验结果；
- 实际读取的文件及 SHA-256 核验范围（是否独立复算 `SHA256SUMS.txt` 中五份文件）；
- F-01～F-05 逐项关闭/未关闭结论，以及新发现的问题、严重级别、文件/行号；
- 未检查范围和证据限制；
- 明确“Reviewer 结论不构成 Owner 验收、实施授权或真实联调授权”。

```text
REVIEW_STATUS: SUBMITTED_FOR_INDEPENDENT_REVIEW
REVIEW_ROUND: R1_TARGETED_REREVIEW
PRIOR_REVIEW_COMMIT: 0435cd34ec41caa72143cd602055a67bbbd8e1bf
PRIOR_REVIEWER_DECISION: CHANGES_REQUIRED
REVIEWER_DECISION: PENDING
OWNER_ACCEPTANCE: PENDING
IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
DEVELOPMENT_STARTED: NO
DSBIT_LIVE_INTEGRATION: NOT_AUTHORIZED
PRODUCTION_DEPLOYMENT: NOT_AUTHORIZED
```
