# REVIEW REQUEST — WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 请求类型 | 设计/决策材料独立复核（Contract / Data Model / Security Semantics Design） |
| 提交状态 | `DELIVERED_PENDING_OWNER_REVIEW` |
| 工单模板状态 | `PROPOSED_NOT_APPROVED`（本交付仅为设计成果，不构成实施授权） |
| 日期 | 2026-12-30（Asia/Shanghai） |
| 交付目录 | `E:\workspace\.scratch\wo-morrishk-dsbit-integration-contract-security-01-delivery\` |

## 1. 复核请求

请对以下 9 份设计与决策材料及本请求/校验包进行独立复核：

1. `01-data-ownership-and-authority.md`
2. `02-product-document-parser-data-model.md`
3. `03-business-api-contract-draft.md`
4. `04-oauth-scope-security-matrix.md`
5. `05-six-artifacts-access-contract.md`
6. `06-business-state-machine-and-formal-release.md`
7. `07-error-cache-consistency-model.md`
8. `08-morrishk-frontend-admin-contract.md`
9. `09-owner-decisions-and-followup-workorders.md`
10. `REVIEW_REQUEST.md`（本文件；纳入哈希清单）
11. `SHA256SUMS.txt` / `SHA256SUMS_VERIFICATION.txt`（校验记录，不纳入自身哈希清单）

复核重点：

- 是否严格区分 `VERIFIED_FACT` / `DOCUMENTED_FACT` / `DESIGN_PROPOSAL` / `OWNER_DECISION_REQUIRED` / `NOT_VERIFIED` / `BLOCKED`，是否把设计建议误写成已实现/已冻结合同。
- 是否保留并正确引用 Handoff-01 关键事实与披露：Business API 仅 v4 单文档读取、Admin/Business API 无桥接、真实 Provider 未实现、正式参数 0 且无模型、`PASS_WITH_WARNINGS` 保留、`DERIVED_PDF NOT_PRODUCED`。
- 数据所有权/模型/字段映射/ID 规则/多文档多版本重新解析规则是否完整、无矛盾，是否明确禁止 `pdfId/hasPdf/PartNumber` 直接映射。
- 拟议 API 是否每个均有 Method/Path、Scope、Path/Query 参数、Request/Response Schema、分页、过滤、资源不存在、无权访问、依赖不可用、数据版本/缓存、版本策略；是否正确区分现有 v4 与新增草案，未擅自扩展 v4 封闭错误集/字段/Scope 语义。
- OAuth/Scope/安全边界是否符合最小权限、数据域隔离、Q10d 约束、Artifact metadata/content 权限分离、Evidence 首期不授权、跨产品越权防护、日志脱敏。
- 六类产物是否逐类定义标识/关联/状态/MIME/大小/SHA-256/时间/存在性验证/读取方式/权限/缺失和校验失败语义；是否明确 `NOT_PRODUCED` 合法、元数据 ≠ 文件存在 ≠ 哈希通过、不暴露路径。
- Candidate/Evidence/QC/Review/Formal 状态边界是否清晰，是否明确 Review CONFIRMED ≠ FORMAL、`auto_published=false`、QC PASS ≠ 发布、正式发布须独立模型/权限/授权。
- 错误/缓存/一致性/幂等/版本策略是否覆盖工单要求，是否区分当前 v4 错误合同与 v1 草案。
- 前后台调用边界是否只读、是否考虑 foundation-wt 与 rev1 分叉但不自行合并；后续 WO-03～WO-07 依赖是否与 Owner 决策编号一致、未替 Owner 决策。
- 是否无未授权变更：源码、数据库、OAuth/Keycloak/Scope/ACL、Provider、PDF 上传/解析、Candidate/Evidence/QC/Review/Formal 数据、生产部署/Push 均未发生。

## 2. 固定输入基线

| 对象 | 基线 |
|---|---|
| Handoff-01 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-handoff-01`；审核提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；Owner `OWNER_ACCEPTED_WITH_DISCLOSURE`（2026-12-30）；审核结论 `PASS_WITH_DISCLOSURE`（基于摘要，未直接读取审核仓库/未重跑 Git/SHA） |
| Ds Bit | `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`（`feat/wo-admin-parser-run-review-01`，clean） |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1` @ `55852f126d50971c67c42f0c2613ae585217adfd`（`feat/wo-stage-b1-single-pdf-e2e-20261227`，clean） |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt` @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78`（工作区非干净，既有未提交/未跟踪项保留未动） |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` @ `0146cee49adb88cf6cff203b5e8629358ea0795`（clean；与 foundation 分叉于 `fd25ab5`） |
| 样本 Run | `ar-20261228T065201-18149555`：根 manifest SHA-256 `f1f31a030da12d31b49743cc175a8ed4c4982f65c53557cbdfe11ff30c98d02c`，23/23 文件哈希/大小匹配；`DERIVED_PDF=NOT_PRODUCED`；16 candidates / 16 evidence / 3 quarantined / 0 formal；QC `PASS_WITH_WARNINGS` 2 warnings |

## 3. 提交方声明与自检

- 本交付仅生成 9 份设计/决策 Markdown + `REVIEW_REQUEST.md` + SHA-256 清单与校验记录，位于 `.scratch` 独立交付目录；未提交 Git、未推送远程、未修改任何源码仓库/数据库/Keycloak/ACL/配置/生产环境。
- 未执行：源码修改、数据库修改、OAuth/Keycloak/Client/Secret/Scope/ACL 修改、合同冻结、真实 Provider 实现、PDF 上传/解析、Candidate/Evidence/QC/Review/Formal Parameter 创建或修改、Admin/Business API 同步流程修改、生产部署/环境切换/远程 Push、清理测试数据/历史证据。
- 本目录 SHA-256 清单生成后已独立复算校验；结果见 `SHA256SUMS_VERIFICATION.txt`。提交方自检不等于独立 Reviewer 通过，审核结论由 Owner/Reviewer 给出。
- 已知披露：真实数据库/Keycloak/生产运行态未连接核验（`NOT_VERIFIED`）；所有桥接/投影/合并/正式发布均为设计建议，依赖 Owner 决策与独立实施授权；正式参数当前真实为 0，未创建任何正式数据。

## 4. 建议审核输出

请按工单要求给出 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` 结论，并列出阻断/非阻断发现、需 Owner 决策项及是否同意将本交付登记为设计基线（登记不等于批准实施/冻结合同/启动 WO-03～WO-07）。