# 审核仓库 PATCH 变更清单 — WO-XGPMSYS-SYNC-001 修正（2026-12-29）

- **授权状态**：**待 Owner 授权**。本清单描述的修改已在本地 worktree 就绪，**未提交、未推送**；基线 `29e217b` 未动；xgPmSys 未写入。
- **工作现场**：独立 worktree `E:/workspace/.scratch/morrishk-xgpmsys-sync-001-review`，分支 `review/20261229-wo-xgpmsys-sync-001`。
- **依据**：Owner 第二轮复核决定（D-1～D-5，见 `CORRECTION_PREVIEW_20261229.md` §6 与 `OWNER_DECISION_CONFIRMATION_20261229.md`）。

## 1. 变更文件总表

| 文件 | 类型 | 修正项 | SHA256（before @ 29e217b） | SHA256（after，本地） |
| --- | --- | --- | --- | --- |
| `dataset.json` | 修改 | C-01/02/03/04/05 | `1e66810621c315b4e5afa630727b1fb70a1f3b36726adce390edcde720f35d75` | `9ec0cb2d2eccc6834423cd9174d4946626dbf9851abf5ca6053976e96ecfe94e` |
| `README_GEMINI_REVIEW_REQUEST.md` | 修改 | C-04、Gemini 省略 | `91424d4ff0fc966fd56a74fe0abe9cc764dc53c33a2c2617dcb8c0e9a01d8df1` | `d3f3d07c3c51ce2956d1390cf1772304eba25527b81ffb0476bd4cdd4e49b6ea` |
| `verification/QUOTE_VERIFICATION_FINDINGS.md` | 修改 | C-04、基线标注更正、§5 闭合 | `f9cb88385b38dd7f66b27ec4437d0f3ed6c16a12b55f54a01a442a2b67c1b7b3` | `9397bb7a1afa31d370dfbe207e1356455df9cde1a6a48b37350aa8f31829f2eb` |
| `verification/CORRECTION_PREVIEW_20261229.md` | 新增 | 修正预览 v2 | — | `a1b6c1a19f2619acc9a107e95c88e8d4e9161380139112b54c290d5d7616cddf` |
| `verification/correction_preview_20261229.json` | 新增 | 修正预览 v2（结构化） | — | `f20ce21bc16e04d0ca09a20598cdb464a72bd3a694c868cce914412f49bdfd8c` |
| `verification/OWNER_DECISION_CONFIRMATION_20261229.md` | 新增 | Owner 决定确认记录（事后补档，带标注） | — | `d2b7cecb9aba266ae8ca1706d3d0762b7b21e30385740c23f2f16780aeffef90` |
| `verification/correction_patch_paths.json` | 新增 | dataset 变更路径级明细（93 条） | — | `c29bfeb300be70ec8f16eff824fa97264a2c889527ba5a31cfb3fd0861649760` |
| `verification/REVIEW_REPO_PATCH_DIFF_20261229.diff` | 新增 | 三个被修改文件的完整 git diff（608 行） | — | `1bd97e706d0f4cfce1f6f86cd6e106de1854f4050a0b076f7da323de9bde9fc6` |
| `verification/REVIEW_REPO_PATCH_CHANGELIST_20261229.md` | 新增 | 本清单 | — | （提交前随 SHA256SUMS 一并重算） |
| `SHA256SUMS.txt` | 提交时重算 | 全包哈希清单 | — | 提交前统一重算（LF 归一化后） |

所有文件已按仓库约定归一化为 LF 行尾。

## 2. dataset.json 变更明细（93 个 JSON 路径）

全部修改由一次性脚本逐处断言命中（每处预期恰好 1 次，不符即中止）、幂等可复跑，脚本执行日志与 93 条路径明细见 `correction_patch_paths.json`。

### C-01 Stage B-1（`work_orders[7]`，WO-20261229-0008）
- `status`：待验收 → **已完成**（Owner A-2 / D-1）
- `owner_acceptance_status`：PENDING → **OWNER_ACCEPTED_WITH_DISCLOSURE**
- `owner_acceptance_note`：重写（接受 + 原件未归档 + Run QC 警告保留 + 生产目标未达成）
- `description`：内嵌 Owner 行、摘要句、争议与披露段共 4 处定点替换
- `evidence.owner.decision`：NOT_FOUND_IN_SEARCHED_SCOPE → OWNER_ACCEPTED_WITH_DISCLOSURE
- `evidence.owner.scope`：重写
- `evidence.flags[0]`、`flags[2]`：更新；`flags` 新增 1 条（“已完成”≠生产流水线已通过，看板口径）

### C-02 Morrishk Admin-02（`work_orders[33]`，WO-20261229-0034）
- `owner_acceptance_note`：重写（工单整体维持进行中/PENDING；阶段接受：2-B 88ca9ef、R5 ab7acbc + 四条产品创建规则；原件未归档；R5 不扩大到 058d4c3 及部署；UI 现场验收待核实）
- `description`：内嵌 Owner 行 + 争议与披露 1) 段共 2 处替换
- `evidence.owner.scope`：重写
- `evidence.flags[5]`：1) 段更新
- `functions` M-302/M-303/M-304 `remarks` 尾段：重写（状态维持「已实现」，不得简写“已验收”）
- `owner_decisions[0]`（Stage 2-C R5）：更新为已确认，遗留补档与现场验收安排

### C-03 WP-06-02（`work_orders[12]`，WO-20261229-0013）
- `owner_acceptance_note`、`test_result`、`description`、`evidence.test_evidence`：统一追加口径句（交付已接受 / 验证整体 NOT_FULL_PASS / CF-02、VG-2 遗留未闭合）
- `functions` D-308 `remarks`：追加同一口径句
- `owner_decisions[1]`（Stage B-1）：更新为已确认

### C-04 角色后缀（38 条工单）
- `owner_acceptance_note`：36 条替换（`由 ZCode Handler 依据证据转录` → `由 GLM 5.4（Zcode Handler 流程）依据证据转录`）
- `description` 内嵌：36 条替换
- C-01/C-02 两条 note 重写直接携带新后缀（4 处）；替换前全文旧后缀共 76 处，替换后残留检查 **0**
- 各历史工单 `executor_agent` 字段**未改动**

### C-05 WP-06-01 分支行（`work_orders[11]`、`work_orders[13]`，WO-20261229-0011/0012）
- 两条 `description` 中 `- origin/review/20261224-wp-06-01-owner-approval @ e884f22…` → `@ e6d33a5e03a7ec1586d00eb132ecf1e2b53b76fb`（各 1 处）
- `inventory/agent_D.json` 原件**不改写**（保留错误发生方式的证据，错误已在 FINDINGS §3 披露）
- `commit_sha` 字段（d5347d3 / a250c59）不受影响

## 3. README / FINDINGS 变更明细

**README_GEMINI_REVIEW_REQUEST.md**（5 处）：
1. L5 复核对象：ZCode Handler → GLM 5.4（经 Zcode Handler 流程）
2. L7 状态：`GEMINI_INDEPENDENT_REVIEW: PENDING` → `OMITTED_BY_OWNER_20261229`（附说明）
3. L8 准备方：ZCode Handler → GLM 5.4（Zcode Handler 流程）
4. 新增“角色分工（Owner 2026-12-29 确认）”表
5. §2 文件表补 4 行（预览 v2、决定确认记录、变更清单/diff）；§2 sha_check 行 WP-06-01 注明已查明；§3 争议项第 4 条注明 Stage B-1/R5 已确认、其余仍待定

**QUOTE_VERIFICATION_FINDINGS.md**（3 处）：
1. L5 基线：更正过时标注（本文件及配套已随 29e217b 推送；f59ec51 为首轮提交）
2. L6 执行方：豆包角色 → GLM 5.4（经 Zcode Handler 流程）
3. §5 第 1 条标记已闭合（划线保留原文）、第 2 条指向修正预览 C-05

## 4. 授权后执行步骤（预览，未执行）

1. LF 归一化复核 → 重算全包 `SHA256SUMS.txt`
2. `git add` 仅本清单 §1 所列文件 → 逐个核对 blob 哈希与清单一致、无密钥
3. 按仓库惯例提交信息风格 commit → 仅推送 `review/20261229-wo-xgpmsys-sync-001` 分支（不动 main）
4. 回执：推送前后分支头、`git status -sb`、commit 列表

## 5. 明确不触碰

- `inventory/agent_D.json / agent_I.json / agent_M.json`（盘点历史原件）
- `export/`、`sync_result.json`、`verify_report.json`、`XGPMSYS_SYNC_REPORT.md`、`SYNC_POLICY.md`、`tools/`（除新增外不改）
- `main` 分支、主工作树中他人未提交内容
- xgPmSys 数据库（另一授权层，未授权）
