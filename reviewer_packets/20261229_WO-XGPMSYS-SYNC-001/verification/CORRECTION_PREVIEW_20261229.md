# WO-XGPMSYS-SYNC-001 修正预览与证据补充（v2，2026-12-29）

- **版本**：v2。v1 基于第一轮交叉核实（F-01～F-04）编制；本版纳入 Owner 第二轮复核决定。
- **第二轮复核结论**：修正预览层面 `PASS_WITH_DISCLOSURE`（Owner 2026-12-29）；A-2 采纳、授权拆分采纳、Gemini 复核省略、补档须标注事后确认性质。
- **性质**：审核仓库 PATCH **已提交并推送**：`29e217b` → `8094a573199854073ff0d2b7ab0fc526c714b96a`（2026-12-29，仅 review 分支，main 未动，远端头与本地一致）；本文件随后续“文档状态补正”提交更新。xgPmSys PATCH **未授权、未执行、不写库**。
- **结构化版本**：同目录 `correction_preview_20261229.json`（v2）
- **变更材料**：`REVIEW_REPO_PATCH_CHANGELIST_20261229.md`、`REVIEW_REPO_PATCH_DIFF_20261229.diff`（**提交前差异快照**：基线 `29e217b` → 工作树，对应提交结果 `8094a57`；作为历史材料保留原样，不随状态补正更新）

## 0. 角色记录（Owner 2026-12-29 确认口径）

| 角色 | 职责 | 状态 |
| --- | --- | --- |
| GLM 5.4 | WO-XGPMSYS-SYNC-001 盘点及审核包整理（Zcode Handler 流程） | 盘点与两轮推送完成（f59ec51 → 29e217b）；本轮产出修正预览 v2 + 审核仓库 PATCH 材料 |
| 豆包 | xgPmSys MCP 评估与开发 | 独立工作线，与本次同步盘点不混线 |
| Gemini | 独立只读复核方 | **本轮省略**（Owner 2026-12-29 决定：不为增加审核流程而增加审核）；后续以 Owner 对修订包、差异和证据的核实作为本轮复核依据 |
| Owner（吴晓贤） | 决策与验收 | 第一轮交叉核实（F-01～F-04）+ 第二轮复核（PASS_WITH_DISCLOSURE）+ 采纳决定（D-1～D-5）+ 第三轮复核（数据修正通过；文档状态补正 CHANGES_REQUIRED，已补正） |
| xgPmSys | 项目管理系统 | 本轮不执行修正 PATCH |

历史工单的 `executor_agent` 字段（如 Doubao）为历史实施事实，与同步任务执行角色是两个概念，**不改动**。

## 1. C-01（F-01）Stage B-1：接受修正 + A-2 已定

**对象**：xgPmSys `WO-20261229-0008`（待授权 PATCH）/ dataset `WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01`（**已在本地修改**）

**dataset 已应用的修改**：
- `status`：待验收 → **已完成**（Owner A-2 决定）
- `owner_acceptance_status`：PENDING → **OWNER_ACCEPTED_WITH_DISCLOSURE**
- note 重写：Owner 已以 PASS_WITH_DISCLOSURE 接受固定提交 `55852f126d50971c67c42f0c2613ae585217adfd`（2026-12-29 Owner 交叉核实确认）；**独立验收决定原件未归档（补档待办）**；Run QC 保持 PASS_WITH_WARNINGS（8 partial tables、4 deferred/skipped groups、87 隔离参数、0 正式参数）不得改写为无警告通过；本接受不代表正式生产流水线目标达成。
- `evidence.owner.decision/scope` 更新；`evidence.flags` 更新并**新增一条**：『工单状态"已完成"指交付验收完成，不表示 PDF 生产流水线整体达到生产目标（看板不得显示为生产流水线已通过）。』
- description 内嵌 Owner 行、摘要句、争议与披露段同步更新（共 6 处定点替换，逐处断言命中）。

**证据**：Owner 2026-12-29 第一轮确认 + 第二轮 A-2 决定（归档为 `OWNER_DECISION_CONFIRMATION_20261229.md`）；T2-R1 Owner 决定（UNTRACKED）佐证；commit `55852f1…` verified=true。

## 2. C-02（F-02）Morrishk 阶段接受记录补正

**对象**：xgPmSys `WO-20261229-0034` + M-302/M-303/M-304（待授权 PATCH）/ dataset `WO-MORRISHK-ADMIN-02`（**已在本地修改**）

**dataset 已应用的修改**（工单整体**维持进行中 / PENDING**）：

| 项目 | 修正后口径 | 证据归档 |
| --- | --- | --- |
| Stage 2-B（88ca9ef） | Owner 已接受 | 独立决定原件待补档（执行方登记 + Owner 确认） |
| Stage 2-C R5（ab7acbc） | Owner 已确认接受，含四条产品创建规则：InStock=0、IsPut=0、PartUrl 服务端生成、Md5=md5(PartNumber) | 独立决定原件待补档（功能清单 §F + Owner 确认） |
| Stage 2-C UI 入口（058d4c3） | 代码已启用 | 现场启用验收仍待核实 |

**边界保留**：R5 接受范围不自动扩大到其后提交与任何部署；M-303/M-304 状态维持"已实现"（IMPLEMENTED_UNVERIFIED 口径保留），不得简写为"已验收"；R5 未送审、成文测试结果 NOT_FOUND_IN_SEARCHED_SCOPE 披露继续保留。`owner_decisions[0]` 更新为已确认（遗留补档与现场验收安排）。

## 3. C-03（F-03）WP-06-02 统一口径

**对象**：xgPmSys `WO-20261229-0013` + D-308（待授权 PATCH）/ dataset `WP-06-02`（**已在本地修改**）

状态不变（已完成 / OWNER_ACCEPTED），在 note、test_result、description、evidence.test_evidence、D-308 remarks 五处统一追加：

> 统一口径：工单交付已接受（OWNER_ACCEPTED），验证整体 NOT_FULL_PASS（CF-02 FAIL、VG-2 FAIL 遗留未闭合）。

## 4. C-04（F-04）执行角色统一

**dataset 已应用**：后缀 `由 ZCode Handler 依据证据转录` → `由 GLM 5.4（Zcode Handler 流程）依据证据转录`。**实际匹配计数**（按第二轮要求逐处断言，不按预期数盲替）：

| 位置 | 替换数 |
| --- | --- |
| owner_acceptance_note | 36 条 |
| description 内嵌 | 36 条 |
| C-01/C-02 note 重写中直接携带新后缀 | 2+2 处 |
| 全文旧后缀总出现（替换前） | 76 处 |
| 替换后残留检查 | **0** |

**README 已应用**：L5 复核对象、L8 准备方改为 GLM 5.4（经 Zcode Handler 流程）；状态行 `GEMINI_INDEPENDENT_REVIEW: OMITTED_BY_OWNER_20261229`；新增角色分工表；§2 WP-06-01 行、§3 争议项第 4 条、文件表同步更新。
**FINDINGS 已应用**：L6 执行方改为 GLM 5.4；L5 基线标注更正（本文件已随 29e217b 推送）；§5 第 1 条标记已闭合、第 2 条指向本预览。

## 5. C-05 WP-06-01 分支头修正（双概念分离）

**dataset 已应用**：`WP-06-01`、`WO-WP-06-01-IMPLEMENTATION-01` description 中
`- origin/review/20261224-wp-06-01-owner-approval @ e884f22964…` → `@ e6d33a5e03a7ec1586d00eb132ecf1e2b53b76fb`（各 1 处，断言命中）。

**双概念分离**（按第二轮要求）：
- **分支当前头**（修正值）：`e6d33a5e03a7ec1586d00eb132ecf1e2b53b76fb`，写入数据集与工单描述。
- **历史盘点原件**：`inventory/agent_D.json` **保持错误原样不改写**，错误发生方式（把上一行 formal-approval-decision-prep 的头 e884f22 复制到 owner-approval 行）保留在 FINDINGS §3 作为证据。
- `commit_sha` 字段（d5347d3 / a250c59）不受影响。

## 6. Owner 第二轮决定（D-1～D-5，2026-12-29）

1. **D-1（A-2 采纳）**：Stage B-1 工单 status 待验收 → 已完成；Owner 状态 OWNER_ACCEPTED_WITH_DISCLOSURE；Run QC=PASS_WITH_WARNINGS 保持；不得据此宣称 PDF 生产流水线整体已达生产目标。
2. **D-2（授权拆分采纳）**：审核仓库 PATCH 与 xgPmSys PATCH 为两项独立授权；本次确认不自动授权任何一项实际写入。
3. **D-3（Gemini 省略）**：当前非必要交付环节；后续以 Owner 对修订包、差异和证据的核实作为本轮复核依据。
4. **D-4（其余约束不变）**：C-01～C-05 按已讨论口径处理；原始决定记录未归档的事实保留，不补造、不倒签；剩余 11 项 PENDING。
5. **D-5（补档标注要求）**：归档文件必须注明文件性质=Owner 决定确认记录、确认日期=2026-12-29、原始决定文件=未归档、本记录=事后补充归档非原始签署文件、不回填签署日期。

## 7. 授权分层（v2 更新）

| 授权层 | 内容 | 状态 |
| --- | --- | --- |
| 决策内容确认 | C-01～C-05 事实与修正口径 | **已确认**（第二轮 PASS_WITH_DISCLOSURE + D-1～D-5） |
| 审核仓库 PATCH | dataset/README/FINDINGS 修改 + 新增本预览 v2/决定确认记录/变更清单；仅审核分支、不动 main | **已执行：COMMITTED_AND_PUSHED @ `8094a573199854073ff0d2b7ab0fc526c714b96a`**（2026-12-29；LF 归一化复核通过、SHA256SUMS 重算 49 行、密钥扫描无真实凭据、推送后远端头与本地一致） |
| xgPmSys PATCH | 5 个工单实质内容 + 4 个功能点 remarks + 38 条 note 后缀；追加式记录、source_status 不动 | **NOT_GRANTED——未授权、未执行**；需 live 只读核对（不可由审核仓库快照代替）+ 字段级 before/after 复核后单独授权 |

## 8. PATCH 政策要求（沿用）

1. 追加式记录：原始状态、本次评估状态、评估依据、证据核验状态、评估时间及来源分开保存，不覆盖历史。
2. source_status 原始值不动。
3. 只做定点更新：5 个工单 + 4 个功能点 + 38 条 note 后缀；不重新导入。
4. 13 项待决事项仅第 1、2 项更新，其余 11 项保持 PENDING。

## 9. dataset 变更路径摘要（实测）

- **93 个 JSON 路径变更**：38 note + 38 description（含 C-01/C-02/C-03/C-05 实质修改与 C-04 后缀）+ C-01 另 6 项 + C-02 另 2 项 + C-03 另 2 项 + 4 个功能点 remarks + 2 条 owner_decisions detail。
- 全部修改由 `apply_review_repo_patch.py` 逐处断言命中（每处预期 1 次、不符即中止）、幂等可复跑、末尾残留检查 0。
- 路径级明细：`correction_patch_paths.json`（随变更清单归档）。

## 10. 执行状态与待 Owner 决定

- **A-6a 审核仓库 PATCH：已执行**。提交 `8094a573199854073ff0d2b7ab0fc526c714b96a`（基线 `29e217b`，10 个文件：3 修改 + 6 新增 + SHA256SUMS 重算 49 行），已推送 `origin/review/20261229-wo-xgpmsys-sync-001`，main 未动。第三轮复核确认数据修正逐项通过（含 93 条路径与两版 dataset 差异吻合、旧后缀残留 0、agent_D.json 原件未改写）。
- 第三轮复核（CHANGES_REQUIRED）指出的提交后文档状态不一致，已由后续“仅文档状态补正”提交修复（见变更清单 §6），不触碰 dataset.json 的 93 条数据路径、不触碰 main、不触碰 xgPmSys。
- **A-6b xgPmSys PATCH：NOT_GRANTED，未授权、未执行**。授权后先做 live 只读核对（不可由审核仓库快照代替；需要账号口令时先停下询问），再按已批准 before/after 定点更新；无授权不写库。
