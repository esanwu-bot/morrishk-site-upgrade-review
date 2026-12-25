# WP-06-02 VG-0 准入执行审核材料包

- 工作包：`WP-06-02` 独立审计存储本地隔离非生产环境验证
- 环境：`ENV-WP-06-02-LOCAL-01`（`PC-20260409SKMJ`，`pc-20260409skmj\administrator`）
- 验证根目录：`F:\DsBit-Validation\WP-06-02`
- 独立恢复副本根目录：`H:\DsBit-Validation-Recovery\WP-06-02`
- 操作窗口：`2026-12-25 08:00:00`–`2026-12-25 12:00:00`（UTC+8）
- 父审核提交：`3361198e42c150377f04cfb6ca3b755a0e545b02`（`review/20261224-wp-06-02-verification-plan`）
- 审核分支：`review/20261225-wp-06-02-vg0-execution`
- 被验证源码固定提交：`a250c59662bf7880cd1c1b2444f0967557576a7a`（WP-06-01 FIX2）

## 1. 执行结论

VG-0 核对在授权窗口内于 `08:00:24` 启动，`VG0-01`–`VG0-30` 全部为 `True`，`OD-4`–`OD-8` 已由 Owner 整体确认并纳入授权基线。

**关口结论：`PASS_WITH_DISCLOSURE`。**

**尚未开始 27 项验证用例**：27 个用例证据目录均为骨架，`case_result.json` 状态均为 `NOT_RUN`；`TRACEABILITY_MATRIX.csv` 中 `executed=FALSE`；未运行 pytest，未执行破坏性操作。进入 27 项用例阶段仍须 Owner 明确确认。

正式报告：`evidence/VG0/VG0_ADMISSION_REPORT.json`
（SHA-256 `e08fd75b244b80eab7b7b9b43fabf3e6eed2e540b856bd97a8d7d5b05b4e9412`）。

## 2. 唯一披露

`VG0-07` 在 `WP-06-02_VG0_ADMISSION_CHECKLIST_DRAFT.md` 中文字路径为 `<VERIFY_ROOT>\baseline\src-a250c59`；已接受规划工单和准备清单要求、以及实际创建路径为 `<VERIFY_ROOT>\src-a250c59`。本次按已接受规划路径创建 detached worktree 并完成完整性校验，未修改任何固定文档。该不一致属于清单文字路径披露，不改变隔离源码副本与 `a250c59` 一致的实质结论；报告已如实记录，建议 Owner 一并审阅接受或在进入 27 项用例前给出书面勘误。

## 3. 关键结果

| 项目 | 结果 |
|---|---|
| 授权基线完整性 | 完成；固定文档 SHA-256 重新计算一致 |
| 环境/账户/窗口 | 一致且在 `08:00–12:00`（UTC+8）内 |
| 源码隔离副本 | `src-a250c59`，HEAD/TREE 匹配，844 个跟踪文件，`git status` 为空 |
| 产品代码修改 | 0；未新增提交、未推送源码仓库 |
| 合成数据基线 | SQLite + 对象目录，`read_verify().ok=true`，`high_water_mark=2`，`event_count=2` |
| 本地与 H 盘快照 | 双份逐文件 SHA-256 校验通过；H 盘身份核对通过；临时回读 `read_verify().ok=true` |
| Defender/数据库/网络边界 | Defender 实时保护开启且无排除项；未连接 PostgreSQL/MySQL；未发起外部网络调用 |
| 既有进程 | 仅记录基线，未终止任何进程；`termination_actions=[]` |
| 证据哈希 | `evidence/VG0/EVIDENCE_SHA256SUMS.txt` 与 `evidence/EVIDENCE_SHA256SUMS.txt` 逐项校验通过 |

## 4. 材料包内容

| 路径 | 内容 |
|---|---|
| `evidence/VG0/VG0_ADMISSION_REPORT.json` | 正式 VG-0 准入核对报告（含 30 项逐项结果、披露与证据索引） |
| `evidence/VG0/EVIDENCE_SHA256SUMS.txt` | VG-0 证据清单（19 项，路径相对 `evidence/`） |
| `evidence/EVIDENCE_SHA256SUMS.txt` | 全部证据清单（209 项，路径相对 `evidence/`） |
| `evidence/VG0/` | 授权、环境、ACL、Git、Defender、进程、备份、扫描、追踪矩阵等证据 |
| `evidence/CR-01` … `evidence/FC-06` | 27 个用例证据骨架，全部 `NOT_RUN` |
| `documents/` | 本次 VG-0 依赖的 7 份固定文档快照（工单、准备清单、验收登记、授权登记、VG-0 清单、备份方案、Owner 决策记录） |
| `backup/baseline_snapshot/` | 合成基线快照、manifest 与 SHA-256 清单 |
| `data/synthetic/baseline_summary.json` | 合成基线创建摘要与 `read_verify()` 结果 |
| `harness/` | VG-0 使用的配置、脚本与运行上下文检查脚本 |
| `logs/` | 合成基线、快照创建/校验/复制日志 |
| `.gitattributes` | 本包目录强制 `-text`，防止 Git 换行符规范化破坏证据哈希 |

说明：材料包保留执行时原始文本与哈希；本地绝对路径（如 `F:\...`、`H:\...`）出现在证据中是对执行环境的记录，不要求复核方本机存在这些路径。源码工作树未整体复制进本包，源码完整性以 `evidence/VG0/SOURCE_WORKTREE_SHA256SUMS.txt`、`GIT_INTEGRITY_PROOF*.txt` 及固定提交 `a250c59` 记录为准。

## 5. 校验方法

在材料包根目录执行（`SHA256SUMS.txt` 覆盖包内全部文件，不含自身）：

```bash
sha256sum -c SHA256SUMS.txt
```

或在 PowerShell 中逐项重算；随后可在 `evidence/` 目录复核两份证据清单，在 `backup/baseline_snapshot/` 目录复核快照清单。包内文本文件使用 UTF-8/LF；`SHA256SUMS.txt` 使用相对路径与 ASCII 排序。

## 6. Reviewer 重点复核项

1. 核对 `VG0_ADMISSION_REPORT.json` 中 30 项是否均与 `evidence/VG0` 证据一致，特别是 `VG0-07` 路径披露、`VG0-15` H 盘独立副本、`VG0-20` 载荷零命中范围及 `VG0-24` 短生命周期脚本登记说明。
2. 核对固定文档快照与报告中 SHA-256，以及 `backup/baseline_snapshot` 的 manifest 校验结果。
3. 核对 27 个用例证据骨架均保持 `NOT_RUN`，确认未提前执行任何破坏性用例或 pytest。
4. 核对材料包未包含非授权推送内容：本包仅提交到审核仓库分支；未向源码仓库推送，未修改产品代码。