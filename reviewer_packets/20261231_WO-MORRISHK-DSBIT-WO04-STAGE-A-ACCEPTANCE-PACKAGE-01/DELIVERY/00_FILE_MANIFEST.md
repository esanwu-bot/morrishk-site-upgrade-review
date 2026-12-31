# WO-04 阶段 A 验收包审核材料文件清单

审核包：`reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO04-STAGE-A-ACCEPTANCE-PACKAGE-01/`

| 文件（相对包根） | 类型 | 说明 |
|---|---|---|
| `REVIEW_REQUEST.md` | 审核请求 | 本审核包目的、范围、基线、材料索引、保留披露与结论边界 |
| `DELIVERY/STAGE_A_ACCEPTANCE_PACKAGE.md` | 验收包说明 | 阶段 A 验收依据、原合同阻塞项解除情况、保留披露与提交 Owner 的验收决定事项；状态 `PACKAGE_PREPARED_PENDING_OWNER_ACCEPTANCE` |
| `DELIVERY/STAGE_A_READONLY_PREPARATION_CHECK.md` | 阶段 A 原报告 | 阶段 A 只读准备检查报告原文，不改写；原结论 `COMPLETED_PENDING_OWNER_REVIEW`，原阶段 B 可执行性 `BLOCKED_CONTRACT_GAP` 为历史时点结论 |
| `DELIVERY/WO04_CONTRACT_SUPPLEMENT_v1.0-rc2-REV1_OWNER_QC_WARNING_DECIDED.md` | 冻结合同 | `OWNER_FROZEN`，版本 `v1.0-rc2-REV1`，冻结日期 2026-12-31；覆盖 API-05、API-06、Parser Run 历史列表、R-01～R-10 全部决策及 QC Warning 方案 A |
| `DELIVERY/WO04_CONTRACT_v1.0-rc2-REV1_CONSISTENCY_REVIEW.md` | 一致性复核报告 | 结论 `COMPLETED_WITH_QC_WARNING_GAP_RESOLVED_BY_OWNER_DECISION` |
| `DELIVERY/SHA256SUMS.txt` | 验收包原始哈希清单 | 阶段 A 验收包原样文件，覆盖上述四个验收材料文件（不含自身）；哈希值与源验收包一致 |
| `DELIVERY/00_FILE_MANIFEST.md` | 文件清单（本文件） | 包内文件角色说明；哈希见两处 `SHA256SUMS.txt` |
| `SHA256SUMS.txt`（包根） | 包根哈希清单 | 覆盖 `REVIEW_REQUEST.md` 及 `DELIVERY/` 下 6 个文件（含 `DELIVERY/SHA256SUMS.txt` 与 `DELIVERY/00_FILE_MANIFEST.md`），共 7 项 |
| `SHA256SUMS_VERIFICATION.txt`（包根） | 校验记录 | 包根 7/7 与 `DELIVERY/SHA256SUMS.txt` 4/4 执行侧复算记录 |
| `.gitattributes`（包根） | Git 属性 | `* -text`，与既有审核包一致 |

说明：`SHA256SUMS.txt` 不覆盖自身；包根 `SHA256SUMS.txt` 不覆盖 `SHA256SUMS_VERIFICATION.txt`、自身及 `.gitattributes`。本审核包不覆盖或改写既有提交与历史审核包。
