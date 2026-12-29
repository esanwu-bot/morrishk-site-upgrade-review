# Gemini 独立只读复核请求 — WO-XGPMSYS-SYNC-001

| 项 | 值 |
|---|---|
| 复核对象 | ZCode Handler 执行的现状同步结果（xgPmSys 本地实例 `127.0.0.1:8010`） |
| 复核人 | Gemini（独立只读） |
| 状态 | `GEMINI_INDEPENDENT_REVIEW: PENDING` |
| 说明 | 本请求由 ZCode Handler 准备；ZCode 没有代写、也不会代写 Gemini 结论 |

## 1. 复核目的

独立核对“盘点结果、状态、证据”三者是否一致，重点找出**把证据不足写成已实现/已验收**、**把执行方自述写成独立复核结论**、**把工单批准写成 Owner 验收**这三类错误。

## 2. 复核包内容

| 文件 | 用途 |
|---|---|
| `SYNC_POLICY.md` | 同步口径：纳入/排除规则、字段映射、功能点状态规则、幂等与保护规则 |
| `dataset.json` | 实际写入 xgPmSys 的完整数据集（工单、功能点更新、排除项、待决事项） |
| `export/before_20261229/` | 写入前经 API 导出的快照（128 功能点、0 工单） |
| `export/after_20261229/` | 写入后经 API 导出的快照 |
| `sync_result.json` | 逐条写入结果（新建/更新/未变更、被保护而未改写的字段） |
| `verify_report.json` | 回读校验：同步键唯一、字段一致、关联一致、`source_status` 128/128 未变（`ok: true`，0 个问题） |
| `XGPMSYS_SYNC_REPORT.md` | 七项完成报告 |
| `inventory/agent_D.json`、`agent_I.json`、`agent_M.json` | 三组只读盘点的原始结果（证据出处、原文引用） |
| `dataset.json` 内每条工单的 `evidence.commits[].verified` | 提交 SHA 核验结果（`git cat-file` 核验存在的记为 `true`） |
| `verification/sha_check_D.json`、`sha_check_I.json`、`sha_check_M.json` | 提交 SHA 与分支头核验明细（`tools/verify_inventory.py` 对三组盘点的只读核验输出，`git cat-file --batch-check` / `rev-parse`）：Ds Bit 72/72、对接 41/41、Morrishk 40/40 全部存在，`missing` 均为空。`branch_mismatch` 列表多为工具不识别带“（仅远端）”注记或带前缀的分支名所致的假警报；但 `WP-06-01` 一条声称分支头 `e884f22964`、同分支实际解析为 `e6d33a5e03`，请人工复核 |
| `verification/quote_check_D_I.json` | Reviewer / Owner 结论原文引用的**自动匹配第一轮**结果：Ds Bit 组 22 条中 11 条自动定位并命中（`found_detail` 含出处与命中位置）、11 条未定位；对接组 35 条中 10 条自动命中、25 条未定位。未定位项的出处多为 7 位短 SHA、带“（仅远端）”注记的分支名或未跟踪路径，自动工具无法解析 |
| `verification/plan_preview_before_write.json` | 写入前的只读计划预演（应新建 38 条、更新 128 个功能点） |
| `verification/plan_recheck_after_sync.json` | 写入后再次只读预演：38 条工单与 128 个功能点全部 `unchanged`，证明重复执行不会产生重复数据 |
| `tools/` | 同步与校验脚本（`xgpm_sync.py` validate/plan/apply/verify、`xgpm_client.py`、`verify_inventory.py`、`verify_quotes.py`、`build_dataset.py`、`build_report.py`、`show_lines.py`），供独立复跑核对逻辑 |
| `SHA256SUMS.txt` | 本包文件哈希清单（LF 行尾，覆盖包内全部文件） |

### Gemini 复核请求中点名文件的对应关系

复核方要求提供的四个文件名与本包实际文件的对应如下（不另造结构，以免与写入数据分叉）：

| 复核方点名 | 本包对应文件 |
|---|---|
| `project_inventory.json` | `inventory/agent_D.json`（Ds Bit）、`inventory/agent_I.json`（对接与治理）、`inventory/agent_M.json`（Morrishk 独立站） |
| `feature_progress.json` | `export/after_20261229/function_points.json`（系统实际状态，128 条）；评估依据在每条 `remarks`，原始评估在 `dataset.json` 的 `functions` |
| `historical_work_orders.json` | `dataset.json` 的 `work_orders`（38 条，含 `function_codes` 映射与 `evidence`）；系统实际记录在 `export/after_20261229/work_order_details.json` |
| `evidence_index.json` | `dataset.json` 内每条工单的 `evidence`（commits / reviewer / owner / test_evidence / confidence）；原文命中明细在 `verification/quote_check_D_I.json` |
| SHA 核验明细、原文引用核验明细 | `verification/sha_check_{D,I,M}.json`（SHA 全部存在）、`verification/quote_check_D_I.json`（自动匹配第一轮，缺口见下） |
| 导入数据集与映射报告 | `dataset.json`、`XGPMSYS_SYNC_REPORT.md`（§3 为映射） |

**原文引用核验的已知缺口（请复核方知悉）**：

- Handler 在会话中人工定点核对了自动未定位项中的 20 处，并通报为“在声称的出处里逐字命中”；但该人工核对结果**没有写入任何结构化文件**，`quote_check_D_I.json` 中只有自动匹配结果。因此报告 §4 的 Reviewer / Owner 原文统计（18/38、28/38）依据的是数据集 `evidence.*.quote` 字段，复核时应直接打开出处核对，不能以本文件作为“已命中”的证据。
- Morrishk 独立站组（`agent_M.json`）的原文引用未做自动匹配，也未纳入上述 20 处人工抽核；仅对 `fd25ab5` 审计记录中的规划工单 R2 结论做过人工核对。
- 自动定位到的 21 条可在 `found_detail` 中看到出处与命中位置，可据此复核。

执行披露：`verify_report.json` 由修正后的校验脚本生成——校验脚本 `xgpm_sync.py` 的 `verify` 子命令在首次运行时因自身缺陷（功能点 id 映射写错）崩溃，未产出结果；修正后重跑得到本文件。写入本身由 `apply` 子命令完成，不经过该校验代码；`sync_result.json` 的 `summary.errors` 为 0。

## 3. 请重点核查

1. **Owner 验收字段**：每条写为 `OWNER_ACCEPTED` / `OWNER_ACCEPTED_WITH_DISCLOSURE` 的工单，是否都有 Owner 明确决定的原文出处；“工单批准/实施授权”有没有被误写成验收。
2. **标注“证据未归档”的条目**：T2-R1 验收决定、WO-INT-01 接受记录、WP-06-01/WP-06-02 决定、PARSER-RUN 审核包——它们的结论是否被如实标注，而没有当作已归档证据。
3. **功能点状态**：是否只凭正向证据上调；有没有把“契约/规则冻结”“本地合成数据”“Mock 闭环”写成“已实现”；有没有任何功能点被标为“已验收”。
4. **争议项**：Stage B-1 的 Owner 验收原文、WP-02/03 复审结论、Keycloak 整改后复测、`ab7acbc7…`（Stage 2-C R5）之后的接受范围——是否都保留为待 Owner 确认，而没有被自动裁定。
5. **排除项**：仅规划未启动的编号（WO-INT-02～10、WP-ADMIN-01～08、WP-06-03～06 等）是否确实没有被创建。
6. **`source_status`**：128 条原始状态是否逐条未变。

## 4. 回执建议

请给出 `PASS` / `PASS_WITH_DISCLOSURE` / `CHANGES_REQUIRED` / `NOT_ACCEPTED`，并列出：实际读取的文件、发现的每一处不一致（文件、字段、应为值）、未检查范围。

Gemini 结论是独立复核意见，**不构成 Owner 验收，也不构成任何实施、联调或部署授权**。
