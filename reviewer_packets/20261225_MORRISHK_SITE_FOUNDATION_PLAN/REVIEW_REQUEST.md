# REVIEW_REQUEST — Morrishk 独立站第一阶段开发实施工单（R2 F-05 精确勘误复核请求）

| 项 | 值 |
|---|---|
| 文档状态 | `DRAFT_PENDING_OWNER_ACCEPTANCE` |
| 复核状态 | `SUBMITTED_FOR_INDEPENDENT_REVIEW`（R2 F-05 精确勘误针对性复核请求） |
| 复核轮次 | `R2_TARGETED_REREVIEW`（仅核验 F-05 算术与尝试次数勘误；F-01～F-04 已在上一轮关闭） |
| 任务编号 | `WO-MORRISHK-SITE-PLANNING-01` |
| 送审对象 | `WO-MORRISHK-SITE-FOUNDATION-01`（v0.2-r2-draft）及三份支撑文档 |
| 送审分支 | `review/20261225-morrishk-site-foundation-plan` |
| 本轮送审标签 | `morrishk-site-foundation-v0.2-r2-review`（新建 tag，不移动任何旧 tag） |
| 上一轮固定提交 | `bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6`（保留，不覆盖；本轮直接父提交） |
| 上一轮标签 | `morrishk-site-foundation-v0.2-r1-review`（保留，仍指向 `bf0cf95…`） |
| 更早历史提交/标签 | `0435cd34ec41caa72143cd602055a67bbbd8e1bf` / `morrishk-site-foundation-v0.1-review`（均保留不变） |
| 上一轮有效复核结论 | `CHANGES_REQUIRED`：`F-01～F-04: CLOSED`，`F-05: PARTIALLY_CLOSED` |
| 本轮固定提交 | 见送审回执（本分支 HEAD 即本包所在新 commit；hash 不自引用写入本文件） |
| 分支基线 | `main` / `acab0473d64dd5a4e9eac621625e04de16924584` |
| 应用代码基线 | `morrishk-site` / `phase2/runtime-api-readiness-20261125` / `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| Ds Bit 代码参考基线 | `icpdf-extractor` / `96ec641547880910ec3989c3f797d666291e0067`；仅作现状证据，不是联调基线 |
| 上游契约 | product.read v4 `CONTRACT_FROZEN`，文本 SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171` |
| Owner 接受 | `PENDING`（需针对本轮新固定 commit 确认；对历史 commit 的旧接受不作为本轮依据） |
| Reviewer 结论 | `PENDING`（待对本轮 R2 提交作 F-05 针对性复核） |
| 开发/实施授权 | `NOT_GRANTED` |
| 真实 Ds Bit 联调 | `NOT_AUTHORIZED` |
| 生产部署 | `NOT_AUTHORIZED` |

## 1. 本轮送审目的与范围

本轮只针对 `bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6` 复核中 **F-05 的两处精度问题**作勘误，未重新调查应用仓库，未重做或改动已关闭的 F-01～F-04 内容。请 Reviewer 核验：

1. **算术勘误**：旧误算值 4900ms 更正为正确的 **`4700ms`**，算式统一为 `500ms + 200ms + 2×2000ms = 4700ms ≤ 5000ms`。
   - 原三处误算位置已全部修正：工单 §8.4、本文件预算算式、`REVIEW_NOTES.md` F-05 行；同时补齐了工单 AC-15 中的算式。使用 §4 给出的旧算式正则全包检索实测为 0 命中（版本头“4900ms→4700ms”与历史说明中的旧值字样属修订记录，非有效算式）。
2. **总尝试次数定义统一**（工单 §8.4、AC-15、§12.1 与本文件完全一致）：
   - **fake Token 获取**：单独 **1 次**（500ms，不独立重试，仅测试代码内内存模拟），**不计入**业务读取尝试次数上限。
   - **fake 业务读取**：**最多 2 次尝试**（2000ms/次），仅在允许重试的瞬时故障下于**第 2 次尝试前退避 200ms**。
   - **共享 deadline**：Token 模拟步骤与业务读取共用同一个 **5000ms deadline**，不各自重置预算。
   - **预算不足即停止**：启动下一次操作（含第 2 次业务读取）前检查剩余预算与退避开销，**总预算不足时不启动下一次操作**。
   - 保留原有非重试条件：400/401/403、非法 JSON、身份校验失败、配置错误不重试（此时业务读取仅尝试 1 次）；POST `/inquiries` 不自动重试；未来真实 Token 请求同样受单一外层 deadline 约束（工单 §8.3）。

**本次不请求：**批准开发、签发实施授权、授权真实 Ds Bit 联调、签发凭证、运行测试/应用、连接数据库、创建 PR、合并 main 或生产部署。

## 2. 复核文件、变更范围与哈希对照

| 文件 | R2 相对 R1（`bf0cf95…`）的变更 | 用途 |
|---|---|---|
| `WO-MORRISHK-SITE-FOUNDATION-01.md` | **已修订**：仅版本头 R2 行、§8.4、AC-15 及 §12.1 禁用保护测试中的 F-05 预算措辞 | 正式开发实施工单草案 |
| `MORRISHK_SITE_CURRENT_STATE.md` | **未修改**（自 v0.1 起字节未变） | 应用仓库现状、复用点和代码/配置依据 |
| `MORRISHK_DS_BIT_INTEGRATION_GAP.md` | **R2 未修改**（与 R1 字节完全一致） | 对接缺口、F-01～F-04 边界（已关闭） |
| `REVIEW_NOTES.md` | **已修订**：版本头、§2.2 中 F-05 行及 R1/R2 复核历史记录 | OD 决策边界与修订历史 |
| `REVIEW_REQUEST.md` | **已修订**（本文件） | R2 F-05 勘误复核请求与哈希对照 |
| `SHA256SUMS.txt` | **重新生成** | 覆盖除自身之外的全部五份文件 |

四份正文 SHA-256 对照（v0.1 / R1 / R2）：

| 文件 | v0.1（`0435cd3…`） | R1（`bf0cf95…`） | R2（本轮） |
|---|---|---|---|
| `WO-MORRISHK-SITE-FOUNDATION-01.md` | `cf20989d2daed499a66d1fcbfd39a5329547b14aea69c11af41bdde16620967c` | `8f5a9421ff954ff64b2d73d570c4aa29a8a8898fb2d812a4bfb6ba566fb19eb3` | `d8ed4c4cddcdb43defdcf46d3b53fa3237f74a7eb8fab4c075cc30d38dba18ef` |
| `MORRISHK_SITE_CURRENT_STATE.md` | `27aa3aef8d04f7ac2302d967c90089ae31ae1f7269f2347ef161fc764dade45f` | `27aa3aef8d04f7ac2302d967c90089ae31ae1f7269f2347ef161fc764dade45f` | `27aa3aef8d04f7ac2302d967c90089ae31ae1f7269f2347ef161fc764dade45f` |
| `MORRISHK_DS_BIT_INTEGRATION_GAP.md` | `96fbcc0a9110047799fee5bad3967fd45856d0355fa29b8c822b807cd1040ff7` | `6bff19618dd8bd7a55e9e3e71a1a7b72d1578144abaf0cd7e1078b8ff0724465` | `6bff19618dd8bd7a55e9e3e71a1a7b72d1578144abaf0cd7e1078b8ff0724465` |
| `REVIEW_NOTES.md` | `3205d22767bb346413a929eed5cfdb067dbb717d74b43eb00e99a26452c5b893` | `36a359fb08808c512b4eb9fd57778bb9e8eb7599ec5c64bb092acc77dd9ff42a` | `f4ef0a7b82c48d6b1ed8fcc764953b36b10de3779cdf4852570d1a997dd3d943` |

## 3. 建议 Reviewer 最终针对性核查点

1. `500ms + 200ms + 2×2000ms = 4700ms ≤ 5000ms` 是否已同步更正到工单 §8.4、AC-15、Review Notes F-05 行与本文件，且有效算式位置无旧值残留？
2. AC-15 是否已消除“总尝试最多 2 次”的歧义，明确为“fake Token 单独 1 次（不计入业务读取次数）+ fake 业务读取最多 2 次”？
3. 工单 §8.4、AC-15、§12.1、WP-06 与 Review Notes F-05 行在“共享 5000ms deadline、第二次前退避 200ms、预算不足不启动下一次操作、非重试错误码只尝试 1 次”上是否一致？
4. `git diff bf0cf95… HEAD` 是否确认：对接缺口文档未变，`MORRISHK_SITE_CURRENT_STATE.md` 未变，工单改动仅限 F-05 与版本头，F-01～F-04 保持已关闭状态？

请给出 `PASS`、`PASS_WITH_DISCLOSURE`、`CHANGES_REQUIRED` 或 `NOT_ACCEPTED`。Reviewer 结论不等于 Owner 接受或授权。

## 4. 版本与完整性核验

```bash
# 远端分支、R2 新 tag 与两个历史 tag 核验
git ls-remote https://github.com/esanwu-bot/morrishk-site-upgrade-review.git \
  refs/heads/review/20261225-morrishk-site-foundation-plan \
  refs/tags/morrishk-site-foundation-v0.2-r2-review \
  refs/tags/morrishk-site-foundation-v0.2-r2-review^{} \
  refs/tags/morrishk-site-foundation-v0.2-r1-review \
  refs/tags/morrishk-site-foundation-v0.2-r1-review^{} \
  refs/tags/morrishk-site-foundation-v0.1-review \
  refs/tags/morrishk-site-foundation-v0.1-review^{}

# 预期关系：
# - R2 tag（peeled）与远端分支 HEAD 相同；R2 commit 的父提交为 bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6；
# - v0.2-r1-review tag 仍指向 bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6；
# - v0.1-review tag 仍指向 0435cd34ec41caa72143cd602055a67bbbd8e1bf。

# 在本地检出本轮固定 commit 后检查 diff 范围
git log --oneline -4
git diff --stat bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6 HEAD
git diff --exit-code bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6 HEAD -- \
  reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_PLAN/MORRISHK_SITE_CURRENT_STATE.md \
  reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_PLAN/MORRISHK_DS_BIT_INTEGRATION_GAP.md
grep -rn -E "= 490[0]ms|最坏 490[0]ms" reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_PLAN/ \
  || echo "no stale 4900 result"

# 清单校验（不包含清单自身）
cd reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_PLAN
sha256sum -c SHA256SUMS.txt
```

本轮四份正文的固定 SHA-256（与 §2 表中 R2 列一致）：

| 文件 | SHA-256 |
|---|---|
| `WO-MORRISHK-SITE-FOUNDATION-01.md` | `d8ed4c4cddcdb43defdcf46d3b53fa3237f74a7eb8fab4c075cc30d38dba18ef` |
| `MORRISHK_SITE_CURRENT_STATE.md` | `27aa3aef8d04f7ac2302d967c90089ae31ae1f7269f2347ef161fc764dade45f` |
| `MORRISHK_DS_BIT_INTEGRATION_GAP.md` | `6bff19618dd8bd7a55e9e3e71a1a7b72d1578144abaf0cd7e1078b8ff0724465` |
| `REVIEW_NOTES.md` | `f4ef0a7b82c48d6b1ed8fcc764953b36b10de3779cdf4852570d1a997dd3d943` |

## 5. 已披露限制

- 本轮未运行应用测试、构建或数据库迁移，不能把文档中的验收标准写成已通过。
- 沿用 R1 Reviewer 的披露：Reviewer 在 R1 读取了 `SHA256SUMS.txt` 与各文件，但未独立重新计算五份文件的 SHA-256；本方报告哈希校验不冒充 Reviewer 的独立复算。R2 的哈希同样请 Reviewer 按自身范围核验并在回执中披露。
- 本轮未重新核查 `morrishk-site` 工作树或 Ds Bit 未提交测试修改；现状报告沿用 v0.1 核查证据。
- Ds Bit WP-04 交付包仍标注待独立复核，且有未提交测试修改；本送审不将其作为已验收上游基线。
- v4 文本存在历史“草案/DRAFT”措辞；本包按独立 Owner 冻结决定和固定 SHA-256 采用 v4，不修改原文。
- AS/token endpoint/issuer、凭证保管、ACTIVE 发布来源、Display Data、多文档选择和投影同步仍待 Owner 决策；真实 Client 与 Token Provider 实现本身也需另行授权。
- commit 与 tag 均未做 GPG 签名；原审核仓库工作树（`review/20261127-f04-b5-v0-6`）既有未提交/未跟踪内容未被触碰；`zcode-handler` 下 v0.1 原始交付未改动。
- 本次送审仅更新审核仓库送审分支中的规划文档，不修改应用仓库、不触发任何实际开发或外部联调。

## 6. 回执建议

请 Reviewer 将原始回复交由 Owner 或 Handler 原样保存，并至少包含：

- 复核的仓库、分支、R2 固定 commit 及新旧 tag 核验结果；
- 实际读取的文件及 SHA-256 核验范围（是否独立复算 `SHA256SUMS.txt` 中五份文件）；
- F-05 是否 `CLOSED` 的结论，以及 F-01～F-04 维持 `CLOSED` 的确认（如有新发现请注明）；
- 未检查范围和证据限制；
- 明确“Reviewer 结论不构成 Owner 验收、实施授权或真实联调授权”。

```text
REVIEW_STATUS: SUBMITTED_FOR_INDEPENDENT_REVIEW
REVIEW_ROUND: R2_TARGETED_REREVIEW
PRIOR_REVIEW_COMMIT: bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6
F-01: CLOSED
F-02: CLOSED
F-03: CLOSED
F-04: CLOSED
F-05: PENDING_R2_REVIEW
PRIOR_REVIEWER_DECISION: CHANGES_REQUIRED
REVIEWER_DECISION: PENDING
OWNER_ACCEPTANCE: PENDING
IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
DEVELOPMENT_STARTED: NO
DSBIT_LIVE_INTEGRATION: NOT_AUTHORIZED
PRODUCTION_DEPLOYMENT: NOT_AUTHORIZED
```
