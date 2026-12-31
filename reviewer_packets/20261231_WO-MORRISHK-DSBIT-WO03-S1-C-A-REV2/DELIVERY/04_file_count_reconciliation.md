# 审核包文件数量对账记录（18 个新增文件）

| 字段 | 内容 |
|---|---|
| 对账日期 | 2026-12-31（Asia/Shanghai） |
| 被核对提交 | `1138ca6a00d11b44ff602488207ef4c62ce348c2`（父提交 `8dd690f7d60d31149cd11a2281d612296d68b71d`） |
| 审核包 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A-REV1/` |
| 结论 | **Git 实际新增 18 个文件、修改 0 个文件；文件系统实际 18 个文件；19 为错误口径，不再使用。** |

## 1. Git 提交核对

- `git diff --name-status 8dd690f7d60d31149cd11a2281d612296d68b71d 1138ca6a00d11b44ff602488207ef4c62ce348c2`：18 条，全部为新增（`A`），无修改（`M`）、无删除（`D`）。
- `git show --stat --oneline 1138ca6a00d11b44ff602488207ef4c62ce348c2`：`18 files changed, 1725 insertions(+)`。
- 提交为直接子提交：`PARENT 8dd690f7d60d31149cd11a2281d612296d68b71d`。

## 2. 文件系统与清单拆分

| 分组 | 数量 | 文件 |
|---|---:|---|
| `DELIVERY/` 内容文件 | 13 | `00` 两份、`01`–`11` 共 11 份（与 `DELIVERY/12_SHA256SUMS.txt` 的 13 条对应） |
| `DELIVERY/` 清单自身 | 1 | `12_SHA256SUMS.txt`（不包含自身哈希） |
| 包根元文件 | 4 | `.gitattributes`、`REVIEW_REQUEST.md`、`SHA256SUMS.txt`、`SHA256SUMS_VERIFICATION.txt` |
| **合计** | **18** | 14 个 `DELIVERY` 文件 + 4 个包根文件 |

清单口径说明：
- 包根 `SHA256SUMS.txt` 有 15 条：`REVIEW_REQUEST.md` 1 条 + `DELIVERY/` 14 条；不覆盖 `.gitattributes`、`SHA256SUMS.txt`、`SHA256SUMS_VERIFICATION.txt`。
- `DELIVERY/12_SHA256SUMS.txt` 有 13 条：覆盖其余 13 个 `DELIVERY` 文件，不包含自身。
- 18 = 15（包根清单条目）+ `.gitattributes` + `SHA256SUMS.txt` + `SHA256SUMS_VERIFICATION.txt`。

## 3. 差异原因与修订

- 复核中提到的“19 个新文件”与 Git 提交实际统计及工作树文件数均不一致；按 Git 提交和文件系统核对，正确数量为 **18**。
- 该差异不涉及 SQL 方案、文件内容或 SHA-256；不重新生成审核包、不改写既有提交 `1138ca6`。
- 本后续补充包及最终授权申请统一使用 **18 个新增文件、0 个既有文件修改** 的表述。
