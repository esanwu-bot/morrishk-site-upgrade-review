# WO-XGPMSYS-SYNC-001 原文引用核验与补充查明（补充核验记录，已随 `29e217b` 归档推送）

| 项 | 值 |
|---|---|
| 基线 | 审核包 `review/20261229-wo-xgpmsys-sync-001`：本文件及配套核验文件（`quote_hits.json`、`verify_quotes2.py`）已随 `29e217b` 推送；`f59ec51` 为首轮提交 |
| 执行方 | GLM 5.4（只读核验 + 本地结构化整理，经 Zcode Handler 流程） |
| 范围 | 数据集 38 条工单的 Reviewer / Owner 引用 + 三组盘点（agent_D / agent_I / agent_M）的全部引用 |
| 工具 | `tools/verify_quotes2.py`（只读：git cat-file / rev-parse / ls-tree / show，读取本地未跟踪文件与 Doubao 聊天目录） |
| 输出 | `verification/quote_hits.json`（114 条，逐条含原文、出处、定位结果、命中片段、缺失片段、状态） |

## 1. 核验口径

| 状态 | 含义 |
|---|---|
| `VERBATIM_HIT` | 引用按「……」切成的全部片段，在同一出处文件中逐字命中（比对时去空白、去 `**` 与反引号、统一引号） |
| `PARTIAL_HIT` | 部分片段逐字命中；缺失片段列出（多为数据集把「Owner原话：」「补充确认原话：」等标签或另一文件的文字拼进了引用字段） |
| `CONTENT_PRESENT_NOT_VERBATIM` | 引用整体不逐字，但按标点切成子句后，有 ≥1 个 ≥6 字的子句在出处中逐字存在——引用属于缩写/转述，不是原文 |
| `NOT_FOUND` | 出处已定位，但没有任何片段或子句命中 |
| `SOURCE_UNRESOLVED` | 无法定位出处（不推定命中）。本轮为 0 |

工具自测：已知命中正例 → `VERBATIM_HIT`；同出处配编造引用 → `NOT_FOUND`（保留 false）；不存在的出处 → `SOURCE_UNRESOLVED`；拼接转述 → `CONTENT_PRESENT_NOT_VERBATIM`。

## 2. 结果

### 2.1 数据集（写入 xgPmSys 的 38 条工单；decision 为 NOT_FOUND 的不核验）

46 条有决定的引用：

| 角色 | 逐字命中 | 部分命中 | 内容存在但为转述 | 未命中 |
|---|---|---|---|---|
| Reviewer（18） | 9 | 4 | 5 | 0 |
| Owner（28） | 11 | 7 | 9 | 1 |
| 合计 | 20 | 11 | 14 | 1 |

- 唯一的 `NOT_FOUND` 是 `WO-WPA-EC-PRIORITY3-REPAIR-01` 的 owner 字段（decision=PENDING，引用为「仅供Owner审阅与逐份决定是否批准发送」），属于描述性文字，不是 Owner 决定。
- **17 条 decision 为 `OWNER_ACCEPTED*` 的 owner 引用**：逐字命中 4、部分命中 7、内容存在但为转述 6、未命中 0。即：全部 17 条的结论都能在声称的出处找到对应内容，但**只有 4 条是逐字原文**，其余 13 条的 `quote` 字段是缩写、带标签或跨行拼接。按出处所在位置：Git 提交 11 条、Doubao 聊天目录（非 Git）3 条、审核仓库工作区未跟踪文件 2 条、其他 1 条（`xgPmSys/docs/seed/Morrishk独立站功能清单.md` 等）。
- 3 条非 Git 出处：`WP-06-01`、`WO-WP-06-01-IMPLEMENTATION-01`（`OWNER_DECISION_WO-WP-06-01-DOC-ACCEPTANCE_20261224.md`）、`WP-06-02`（`WP-06-02_OWNER_DELIVERY_ACCEPTANCE_20261225.md`），均在 `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\`。另有 `WO-WP-04` 的 owner 授权记录也在该目录下。
- `WO-MORRISHK-ADMIN-02` 的 owner 引用文本含字面 `\n`（转义换行），缺失片段均带 `\n`，需人工对照 `WORK_ORDER_v1.1_精简版.md §10 @ ca9a777`。

### 2.2 三组盘点（agent_*.json）

| 文件 | 有决定的引用 | 逐字命中 | 部分命中 | 内容存在但为转述 | 未命中 | 出处无法定位 |
|---|---|---|---|---|---|---|
| agent_D.json（Ds Bit） | 22 | 12 | 7 | 3 | 0 | 0 |
| agent_I.json（对接与治理） | 35 | 11 | 5 | 8 | 11 | 0 |
| agent_M.json（Morrishk 独立站） | 11 | 2 | 2 | 7 | 0 | 0 |

agent_I 的 11 条 `NOT_FOUND`：9 条是 `WO-INT-02`～`WO-INT-10` 的 owner 字段（decision=PENDING，引用为「状态列：PROPOSED」，这些编号本来就被排除、未导入）；1 条是 `WP03` 的 reviewer 字段（引用为「文件名即证据……」的说明文字）；1 条是 `WO-WPA-EC-PRIORITY3-REPAIR-01`（同 2.1）。没有一条是「声称有 Owner/Reviewer 结论却找不到出处」的情形。

### 2.3 对报告 §4 的影响

报告 §4 的「Reviewer 原文 18/38、Owner 原文 28/38」统计口径是「`quote` 非空且 decision 不是 NOT_FOUND」，**不等于逐字命中**。按本轮核验，更准确的说法是：Reviewer 18 条中 9 条逐字、13 条内容可在出处找到；Owner 28 条中 11 条逐字、27 条内容可在出处找到。

## 3. WP-06-01 分支头差异：查明结果

- 盘点 `agent_D.json` 的 `WP-06-01.review_repo.branches` 同时列了 `review/20261224-wp-06-01-formal-approval-decision-prep` 与 `review/20261224-wp-06-01-owner-approval`，两条的 `head_sha` 都填成了 `e884f22964a2…`。
- 实际：`e884f22` 是 `…-formal-approval-decision-prep` 的头；`…-owner-approval` 的头是 `e6d33a5e03a7…`（该分支在 main 之上只有两个提交：`8d93be2` 17:36、`e6d33a5` 17:51，均为 2026-12-24）。两者互不为祖先，不是分支被改写；本地对该远端分支的 reflog 只有一次 fetch、从未指向 `e884f22`。
- **结论：盘点记录的抄录错误（把上一行分支的头复制到了下一行），不是分支变更，也不是工具假警报。**
- 影响范围：`commit_sha` 字段未受影响（WP-06-01 固定提交为 `d5347d3…`，即 `review/20261223-wp-06-01-audit-storage-plan` 分支头，已核验）。但错配的「`origin/review/20261224-wp-06-01-owner-approval @ e884f22964…`」作为分支清单行写入了 **WP-06-01** 与 **WO-WP-06-01-IMPLEMENTATION-01** 两条工单的 `description`。修正需要对 xgPmSys 写入（更正数据集后经同步引擎 `update` 路径 PATCH），**本轮未执行，待授权**。（2026-12-29 更新：审核仓库数据集已随 `8094a57` 修正；xgPmSys 写入仍待单独授权。）

## 4. 38 条与 31 条的口径

- 31 条：Ds Bit + 对接两组盘点返回后、Morrishk 组尚未返回时的试生成草稿（`inventory/_dataset_draft_DI.json`）。
- 38 条：终稿 `inventory/sync_dataset.json`。差集核对：终稿 = 草稿 31 条**原样保留** + 新增 7 条，无删除：
  - Morrishk 独立站 6 条：`WO-MORRISHK-ADMIN-01`、`WO-MORRISHK-ADMIN-02`、`WO-MORRISHK-SITE-FOUNDATION-01`、`WO-MORRISHK-SITE-PLANNING-01`、`WO-WEB-PRODUCT-QUERY-LOCAL-01`、`WP-SEC-01A`
  - 跨模块 1 条：`WO_OD_Q3A_04`
- 终稿按模块：Ds Bit 21、Morrishk 独立站 9（其中 3 条已在 31 条内）、对接 7、跨模块 1。

## 5. 仍未闭合

1. ~~本文件、`quote_hits.json`、`verify_quotes2.py` 均未进入审核仓库；是否追加提交推送待决定。~~ 已闭合：三者已随 `29e217b` 进入审核仓库。
2. WP-06-01 / WO-WP-06-01-IMPLEMENTATION-01 描述中的分支头错配：审核仓库数据集已修正（`8094a57`，修正值 `owner-approval @ e6d33a5e…`）；xgPmSys 数据库写入仍**未授权、未执行**，需单独授权。
3. 13 条非逐字的 Owner 引用若要作为验收依据，建议 Owner 直接打开出处确认，不以数据集 `quote` 字段为原文。
4. 引用字段含字面 `\n`、标签文字的问题属数据集转录格式，是否回修由 Owner 决定。
