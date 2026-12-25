# WP-06-02 VG-0 准入执行审核材料包（R1 文档勘误修订版）

- 工作包：`WP-06-02` 独立审计存储本地隔离非生产环境验证
- 环境：`ENV-WP-06-02-LOCAL-01`（`PC-20260409SKMJ`，`pc-20260409skmj\administrator`）
- 验证根目录：`F:\DsBit-Validation\WP-06-02`
- 独立恢复副本根目录：`H:\DsBit-Validation-Recovery\WP-06-02`
- 操作窗口：`2026-12-25 08:00:00`–`2026-12-25 12:00:00`（UTC+8）
- 原执行审核提交：`8d11ee3429896209c23210fd167cbd6371e7b2ff`（本修订提交的父提交）
- 原规划父提交：`3361198e42c150377f04cfb6ca3b755a0e545b02`（`review/20261224-wp-06-02-verification-plan`）
- 本次修订审核分支：`review/20261225-wp-06-02-vg0-execution-r1`
- 被验证源码固定提交：`a250c59662bf7880cd1c1b2444f0967557576a7a`（WP-06-01 FIX2）
- 修订范围：仅处理 Reviewer 指出的 A/B/C 三项文档一致性问题；不重新执行 VG-0，不修改产品代码，不启动 27 项验证用例。

## 1. 执行结论（未因本次文档勘误改变）

VG-0 核对在授权窗口内于 `08:00:24` 启动，`VG0-01`–`VG0-30` 全部为 `True`，`OD-4`–`OD-8` 已由 Owner 整体确认并纳入授权基线。

**关口结论：`PASS_WITH_DISCLOSURE`。**

**尚未开始 27 项验证用例**：27 个用例证据目录均为骨架，`case_result.json` 状态均为 `NOT_RUN`；`TRACEABILITY_MATRIX.csv` 中 `executed=FALSE`；未运行 pytest，未执行破坏性操作。进入 27 项用例阶段仍须 Owner 明确确认。

正式报告：`evidence/VG0/VG0_ADMISSION_REPORT.json`
（SHA-256 `e08fd75b244b80eab7b7b9b43fabf3e6eed2e540b856bd97a8d7d5b05b4e9412`，本次未修改）。

## 2. 唯一影响准入判定的文档路径披露

`VG0-07` 在已固定的 `WP-06-02_VG0_ADMISSION_CHECKLIST_DRAFT.md` 中文字路径为 `<VERIFY_ROOT>\baseline\src-a250c59`；已接受规划工单和准备清单要求、以及实际创建路径为 `<VERIFY_ROOT>\src-a250c59`。本次按已接受规划路径创建 detached worktree 并完成完整性校验，未修改任何固定文档。

**勘误 E-01 结论：`<VERIFY_ROOT>\src-a250c59` 是唯一权威路径；后续执行不得在 `baseline\src-a250c59` 与 `src-a250c59` 之间自行选择。** 已固定的 VG-0 清单保持原字节与 SHA-256 `2a21c9b6c5fbd542a1d7d1caff049347ebb6bf4b72a62c3aca338da8a6e4d017` 不变；本勘误不改变隔离源码副本与 `a250c59` 一致的实质结论，也不需要重新执行 VG-0。

`VG0_ADMISSION_REPORT.json` 的 `disclosures` 共 5 项：第 1 项为上述唯一影响准入判定的文档路径披露；其余 4 项为执行范围与证据说明（敏感前缀规则元数据与基线载荷零命中、27 项未执行、H 盘既有备份未触碰、短生命周期脚本未持久化 OS PID）。完整口径见 `WP-06-02_VG0_ERRATA_AND_REVIEW_RESPONSE_20261225.md` 的 E-02。

## 3. R1 修订内容（仅 A/B/C）

| 编号 | 文件 | 修订内容 | 对执行结果的影响 |
|---|---|---|---|
| E-01 / A | `documents/WP-06-02_VG0_ADMISSION_CHECKLIST_DRAFT.md`（未改）及勘误文档 | 冻结清单原文；勘误明确唯一权威路径为 `<VERIFY_ROOT>\src-a250c59`；实际路径原本正确 | 无；不重跑 VG-0 |
| E-02 / B | `README_WP06_02_VG0_EXECUTION.md` | 将“唯一披露”改为“唯一影响准入判定的文档路径披露”，并说明报告 JSON 的 5 项披露构成 | 无；报告 JSON 未改 |
| E-03 / C | `evidence/VG0/RESTORE_READ_VERIFY_REPORT.json`、`harness/vg0_restore_read_check.py` | 将回读报告 `purpose` 的 `VG0-19` 更正为 `VG0-15`，增加 `purpose_correction` 说明；脚本输出说明同步更正 | 无；未重新运行脚本，`read_verify` 结果字段未改 |

因 E-03 修改了证据文件，已按原规则重新生成 `evidence/VG0/EVIDENCE_SHA256SUMS.txt`（19 项）与 `evidence/EVIDENCE_SHA256SUMS.txt`（209 项），并重新生成包级 `SHA256SUMS.txt`。

## 4. 关键结果

| 项目 | 结果 |
|---|---|
| 授权基线完整性 | 完成；7 份固定文档 SHA-256 重新计算一致，本次未修改 |
| 环境/账户/窗口 | 一致且在 `08:00–12:00`（UTC+8）内 |
| 源码隔离副本 | `src-a250c59`，HEAD/TREE 匹配，844 个跟踪文件，`git status` 为空 |
| 产品代码修改 | 0；未新增提交、未推送源码仓库 |
| 合成数据基线 | SQLite + 对象目录，`read_verify().ok=true`，`high_water_mark=2`，`event_count=2` |
| 本地与 H 盘快照 | 双份逐文件 SHA-256 校验通过；H 盘身份核对通过；VG0-15 临时回读 `read_verify().ok=true` |
| Defender/数据库/网络边界 | Defender 实时保护开启且无排除项；未连接 PostgreSQL/MySQL；未发起外部网络调用 |
| 既有进程 | 仅记录基线，未终止任何进程；`termination_actions=[]` |
| 证据哈希 | `evidence/VG0/EVIDENCE_SHA256SUMS.txt` 与 `evidence/EVIDENCE_SHA256SUMS.txt` 已重新生成并逐项校验通过 |

## 5. 材料包内容

| 路径 | 内容 |
|---|---|
| `WP-06-02_VG0_ERRATA_AND_REVIEW_RESPONSE_20261225.md` | R1 勘误与 Reviewer 阶段性意见响应（E-01/E-02/E-03） |
| `evidence/VG0/VG0_ADMISSION_REPORT.json` | 正式 VG-0 准入核对报告（未修改；含 30 项逐项结果、5 项披露与证据索引） |
| `evidence/VG0/RESTORE_READ_VERIFY_REPORT.json` | VG0-15 的 H 盘恢复副本临时回读报告；`purpose` 已更正为 `VG0-15` |
| `evidence/VG0/EVIDENCE_SHA256SUMS.txt` | 修订后的 VG-0 证据清单（19 项，路径相对 `evidence/`） |
| `evidence/EVIDENCE_SHA256SUMS.txt` | 修订后的全部证据清单（209 项，路径相对 `evidence/`） |
| `evidence/VG0/` | 授权、环境、ACL、Git、Defender、进程、备份、扫描、追踪矩阵等证据 |
| `evidence/CR-01` … `evidence/FC-06` | 27 个用例证据骨架，全部 `NOT_RUN` |
| `documents/` | 本次 VG-0 依赖的 7 份固定文档快照（原字节未改，含 VG-0 清单与 Owner 决策记录） |
| `backup/baseline_snapshot/` | 合成基线快照、manifest 与 SHA-256 清单 |
| `data/synthetic/baseline_summary.json` | 合成基线创建摘要与 `read_verify()` 结果 |
| `harness/` | VG-0 使用的配置、脚本与运行上下文检查脚本（仅回读脚本的说明字符串更正） |
| `logs/` | 合成基线、快照创建/校验/复制日志 |
| `.gitattributes` | 本包目录强制 `-text`，防止 Git 换行符规范化破坏证据哈希 |

说明：R1 仅修改上述勘误涉及的说明与清单；报告中执行结果、证据内容（除回读报告说明字段）和 27 项 `NOT_RUN` 骨架均保持原样。本地绝对路径（如 `F:\...`、`H:\...`）出现在证据中是对执行环境的记录，不要求复核方本机存在这些路径。源码工作树未整体复制进本包，源码完整性以 `evidence/VG0/SOURCE_WORKTREE_SHA256SUMS.txt`、`GIT_INTEGRITY_PROOF*.txt` 及固定提交 `a250c59` 记录为准。

## 6. 校验方法

在材料包根目录执行（`SHA256SUMS.txt` 覆盖包内全部文件，不含自身）：

```bash
sha256sum -c SHA256SUMS.txt
```

或在 PowerShell 中逐项重算；随后可在 `evidence/` 目录复核两份证据清单，在 `backup/baseline_snapshot/` 目录复核快照清单。包内文本文件使用 UTF-8/LF；`SHA256SUMS.txt` 使用相对路径与 ASCII 排序。

## 7. Reviewer 重点复核项

1. 对比原提交 `8d11ee3429896209c23210fd167cbd6371e7b2ff` 与本 R1 提交：确认仅处理 A/B/C 三项、重新生成清单并加入本勘误文档；`VG0_ADMISSION_REPORT.json` 与 7 份固定文档未修改。
2. 核对 `RESTORE_READ_VERIFY_REPORT.json` 的 `purpose` 已由 `VG0-19` 更正为 `VG0-15`，`purpose_correction` 已记录，且 `ok`、`report`、`recorded_at_utc` 等结果字段未改变；确认未重新运行回读脚本。
3. 核对 `VG0_ADMISSION_REPORT.json` 的 `disclosures` 为 5 项，并确认本 README 已将“唯一披露”限定为“唯一影响准入判定的文档路径披露”。
4. 核对 27 个用例证据骨架均保持 `NOT_RUN`，确认未提前执行任何破坏性用例或 pytest；核对 `SHA256SUMS.txt` 及两级证据清单。