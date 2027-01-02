# Git 与 Worktree 状态摘要

- 资产总数：106；其中 Git 仓库/工作树：86 个（主仓库 3 + linked worktrees 83）。
- 完整逐资产状态见批次目录 `GIT_AND_WORKTREE_STATE.json`（909KB）与 `.txt`（32KB），以及 `DR_BACKUP_MANIFEST_SUMMARY.json`。

## 主仓库（源与备份 HEAD/分支一致）

| 资产 | 分支 | HEAD | 未提交工作（源 status 摘要） |
|---|---|---|---|
| `DsBit/repositories/icpdf-extractor` | `feat/product-read-wp04-functional-integration-20261224` | `96ec641547880910ec3989c3f797d666291e0067` | M `tests/integration/test_product_read_request_validation.py`；未跟踪 `aq_product_read_review.patch`、`reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/`、`tests/integration/test_product_read_p5_ambiguity_semantics.py`（均备份） |
| `Morrishk/repositories/morrishk-site` | `phase2/runtime-api-readiness-20261125` | `ca9a5615fe24c5882eae6e8286b0073e8afe4524` | M `config/params.php`；未跟踪 `controllers/ApiV1ProductController.php`、`tests/unit/ProductReadBffTest.php`、docs 4 个文件（均备份） |
| `Morrishk/repositories/morrishk-site-upgrade-review` | `review/20261229-wo-morrishk-admin-02-stage2c-readiness` | `ca9a777638f6f0826e1be419521ae0835cc92fa5` | D `17_morrishk_seo_solution_design/Morrishk_SEO_Elements_and_Page_Spec_V1.0.xlsx`；多个未跟踪文档/交付目录（均备份） |

- 3 个主仓库 `.git` 完整备份；备份副本 `HEAD` 与分支经只读命令核对与源一致。
- 主仓库未提交修改/未跟踪文件已按工作树原样备份；`.env.example` 模板 4 个已补录；初始因 `.env` 排除规则误排除，已在最终批次纳入。
- 校验期间在备份副本执行 `git status` 曾刷新 3 个主仓库 `.git/index` stat cache；已从源仓库恢复原始 index（与源/清单哈希一致），最终全量 SHA 校验 49,120 项通过。
- 备份 worktree 的 `.git` 指针文件保留原机器绝对 gitdir 路径；恢复时按 `RESTORE_GUIDE.md` 使用 `git worktree add`/`git worktree repair`，不得覆盖现有工作树。

## linked worktrees

- 83 个活跃工作树（非 prunable、位于 `E:\workspace` 下）已备份，覆盖：
  - DsBit 相关（admin、product-read、stage-b1、wo_iq_archive 等）；
  - Morrishk 站点相关（product-query、admin stage2c、xgpmsys 等）；
  - 审核仓库相关（P5–P8 审核工作树、product-query 审核工作树、admin review 等）。
- 每个工作树记录 branch/HEAD/status/未提交 diff 摘要（diff 字符数与 sha256 摘要）；未提交文件随工作树备份。
- 未纳入：F 盘/DsBit-Validation 路径工作树、prunable/不存在工作树、Temp 路径；本次交付创建的 `wo-dsb-morrishk-disaster-recovery-01-review` 工作树在灾备完成后创建，不在批次内。
