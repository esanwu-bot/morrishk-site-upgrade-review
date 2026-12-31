# S1-D Owner 验收材料文件清单

| 文件（相对本目录/包根） | 类型 | 说明 |
|---|---|---|
| `REVIEW_REQUEST.md`（包根） | 审核请求 | 本次审核目的、范围、基准与结论请求 |
| `DELIVERY/00_FILE_MANIFEST.md`（本文件） | 文件清单 | 包内文件角色说明；SHA-256 见清单文件 |
| `DELIVERY/00_s1d_acceptance_verify.py` | 只读核验脚本 | 本地/审核仓库只读核对提交链、包清单、本地证据清单和 S1-C-A 接受记录；不连数据库 |
| `DELIVERY/01_s1d_acceptance_verification.json` | 结构化核验结果 | 脚本输出：提交链、路径对账、清单复算、状态记录检查 |
| `DELIVERY/S1_D_ACCEPTANCE_SUMMARY.md` | 验收摘要 | S1-D 阶段验收摘要及当前状态 |
| `DELIVERY/S1_D_EVIDENCE_RECONCILIATION.md` | 引用关系核对 | S1-D 包与前序阶段提交、证据、路径及状态对账 |
| `DELIVERY/S1_D_DISCLOSURES_AND_OPEN_ITEMS.md` | 披露与未关闭事项 | 全部披露、未关闭事项、影响与后续归属 |
| `DELIVERY/S1_D_ACCEPTANCE_AUDIT_REPORT.md` | 审核报告 | 完整性、一致性、披露完整性、阻断判断、建议决策；结论 `PASS_WITH_DISCLOSURE` |
| `DELIVERY/OWNER_DECISION_REQUEST.md` | Owner 决策请求 | 请求 Owner 决定是否接受 S1-D；不得由 Agent 自行登记接受 |
| `DELIVERY/SHA256SUMS.txt` | 交付清单 | 覆盖本目录内除自身外的 8 个文件；路径相对 `DELIVERY/` |
| `SHA256SUMS.txt`（包根） | 包根清单 | 覆盖 `REVIEW_REQUEST.md` 及 `DELIVERY/` 下 9 个文件，共 10 项 |
| `SHA256SUMS_VERIFICATION.txt`（包根） | 校验记录 | 记录包根 10/10 与 `DELIVERY/SHA256SUMS.txt` 8/8 复算结果 |
| `.gitattributes`（包根） | Git 属性 | `* -text`，与其他审核包一致 |

说明：`SHA256SUMS.txt` 不覆盖自身；包根 `SHA256SUMS.txt` 不覆盖 `SHA256SUMS_VERIFICATION.txt` 和 `.gitattributes`。本包不修改既有 S1-D 证据包。
