# 独立复核请求：WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01

- 请求日期：2026-12-30（Asia/Shanghai，UTC+8）
- 工单：`WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01`（Morrishk × Ds Bit 产品管理与 PDF 解析流水线集成合同及安全语义设计）
- 工单模板状态：`PROPOSED_NOT_APPROVED`；实施授权、API 合同冻结、源码修改、数据库修改、OAuth/Keycloak 修改、部署/远程 Push 均 `NOT_GRANTED`
- 本包性质：设计/决策材料独立复核；交付状态 `DELIVERED_PENDING_OWNER_REVIEW`
- 推送依据：用户本轮明确指令“推送审核”；仅将本审核包提交并推送到独立审核仓库的审核分支，不扩大为源码仓库提交/推送、合同冻结、实施授权或部署
- 审核方式：仅对审核仓库本审核包及其中引用的固定基线做**只读独立复核**；Reviewer 不得修改审核包、源码仓库、数据库、配置、存储、Keycloak、ACL 或审核仓库其他文件，不得执行写入、部署或推送
- 审核包路径：`reviewer_packets/20261230_WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01/`
- 审核分支：`review/20261230-wo-morrishk-dsbit-integration-contract-security-01`（基于 `origin/main` `acab0473d64dd5a4e9eac621625e04de16924584`，独立 worktree 生成，不触碰审核仓库主检出脏工作区）

## 1. 审核包结构

```text
20261230_WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01/
├── .gitattributes                    # ** -text（保持所有交付文件字节不变）
├── REVIEW_REQUEST.md                 # 本请求（审核包根）
├── SHA256SUMS.txt                    # 根哈希清单：本文件 + DELIVERY/ 全部 12 个文件
├── SHA256SUMS_VERIFICATION.txt       # 根哈希独立复算记录
└── DELIVERY/
    ├── 01-data-ownership-and-authority.md
    ├── 02-product-document-parser-data-model.md
    ├── 03-business-api-contract-draft.md
    ├── 04-oauth-scope-security-matrix.md
    ├── 05-six-artifacts-access-contract.md
    ├── 06-business-state-machine-and-formal-release.md
    ├── 07-error-cache-consistency-model.md
    ├── 08-morrishk-frontend-admin-contract.md
    ├── 09-owner-decisions-and-followup-workorders.md
    ├── REVIEW_REQUEST.md             # 交付目录原始请求（原样保留）
    ├── SHA256SUMS.txt                # 交付目录 10 项哈希（9 份设计 + 交付请求）
    └── SHA256SUMS_VERIFICATION.txt   # 交付目录 10/10 复算记录
```

- `DELIVERY/SHA256SUMS.txt` 使用相对 `DELIVERY/` 的文件名，可在 `DELIVERY/` 目录内直接校验 10 项。
- 根 `SHA256SUMS.txt` 使用相对审核包根路径，覆盖根 `REVIEW_REQUEST.md` 与 `DELIVERY/` 下 12 个文件，共 13 项；`SHA256SUMS_VERIFICATION.txt` 不在自身清单内。

## 2. 固定输入基线

| 对象 | 分支 / 提交 / 基线 | 状态与说明 |
|---|---|---|
| Handoff-01 审核基线 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-handoff-01`；审核提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；Owner `OWNER_ACCEPTED_WITH_DISCLOSURE`（2026-12-30） | 审核结论 `PASS_WITH_DISCLOSURE`（基于摘要，未直接读取审核仓库/未重跑 Git/SHA）；本包以其已接受事实为输入 |
| Ds Bit Admin / API | `E:\workspace\.scratch\dsbit-admin-03-dev`；`feat/wo-admin-parser-run-review-01`；`a97fda181a38a502976a3ec544e56c78bbaff1d2` | clean；未改动 |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1`；`feat/wo-stage-b1-single-pdf-e2e-20261227`；`55852f126d50971c67c42f0c2613ae585217adfd` | clean；未改动 |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt`；`feat/20261229-wo-morrishk-admin-02-stage2c-product-write`；`058d4c3111a7a7820ddec56d02197d5f1cdfab78` | 非干净：既有 `LoginPage.tsx`、`setup-test-db.php` 修改及 `docs/implementation/WO-MORRISHK-ADMIN-02/`、`tests/admin-ui/` 等未跟踪项全部保留未动 |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1`；`feat/wo-web-product-query-local-01-rev1`；`0146cee49adb88cf6cff203b5e8629358ea0795` | clean；与 foundation 在 `fd25ab5` 分叉；未改动/未合并 |
| 样本 Run | `ar-20261228T065201-18149555`：根 manifest SHA-256 `f1f31a030da12d31b49743cc175a8ed4c4982f65c53557cbdfe11ff30c98d02c`，23/23 文件哈希/大小匹配；`DERIVED_PDF=NOT_PRODUCED`；16 candidates / 16 evidence / 3 quarantined / 0 formal；QC `PASS_WITH_WARNINGS` 2 warnings | 固定样本证据，不代表所有历史/未来 Run 或生产数据 |

## 3. 复核内容与重点

复核 9 份设计与决策文件（`DELIVERY/01`～`09`）及校验记录，重点核查：

1. **证据分级**：是否严格区分 `VERIFIED_FACT` / `DOCUMENTED_FACT` / `DESIGN_PROPOSAL` / `OWNER_DECISION_REQUIRED` / `NOT_VERIFIED` / `BLOCKED`，所有引用现有契约/代码的结论是否附具体路径、提交号或测试/样本证据；是否把设计建议误写成已实现或已冻结合同。
2. **既有事实保留**：v4 `GET /product/read/{document_id}` 仅 8 字段、`product.read`、无列表/内容/Evidence 接口；`dsbit_admin` 与 `product_read` 无桥接；Morrishk 真实 Provider 未实现/默认关闭；Formal Parameter 无模型/表/API 且当前 0；`PASS_WITH_WARNINGS` 与 `DERIVED_PDF NOT_PRODUCED` 原样保留。
3. **数据所有权与模型**：WP-01/WP-02 是否覆盖 Product、Document、Document Version、Parser Run、Artifact、Candidate、Evidence、QC、Review、Formal Parameter；是否明确字段所有权矩阵、数据流、ER 模型、ID 规则、多 PDF/多版本/多 Run/替换撤回规则；是否明确禁止 `pdfId/hasPdf/PartNumber` 直接映射。
4. **Business API 合同草案**：WP-03 是否逐资源评估；每个拟议 API 是否包含 Method/Path、Scope、Path/Query 参数、Request/Response Schema、分页、过滤、不存在/无权/依赖不可用、数据版本/缓存、版本兼容性；是否严格区分现有 v4 与新增 v1 草案，未扩展 v4 字段/错误码/Scope 语义。
5. **OAuth / Scope / 安全**：WP-04 是否给出完整资源×Scope 矩阵、最小权限、自持 token/BFF、不直连 DB/文件、Q10d 校验约束、Artifact metadata/content 分离、Evidence 首期不授权、跨产品越权防护、日志审计脱敏；是否声明未修改 Keycloak/OAuth/ACL。
6. **六类产物**：WP-05 是否逐类定义类型/ID/关联/状态/MIME/大小/SHA-256/创建时间/存在性验证/读取方式/权限/缺失或校验失败语义；是否明确 `NOT_PRODUCED` 合法、元数据 ≠ 文件存在 ≠ 哈希通过、不暴露内部路径、`PASS_WITH_WARNINGS` warnings 保留。
7. **状态边界**：WP-06 是否明确 Candidate ≠ Formal、Evidence 关联 ≠ 参数确认、QC PASS ≠ 发布、`CONFIRMED` ≠ `FORMAL`、`auto_published=false`、`formal_parameter_count_unchanged` 语义、正式发布需独立模型/权限/审计/授权且不自动发布。
8. **错误/缓存/一致性**：WP-07 是否覆盖资源不存在、参数格式、无权限、跨产品越权、依赖不可用、Parser Run 失败、Artifact 未生成/缺失/哈希不匹配、QC 失败或警告、版本冲突、上游超时；是否定义 Mode R/短缓存、失效、一致性、重试/幂等、历史不可变；是否保留 v4 错误合同独立不改。
9. **Morrishk 边界与后续拆分**：WP-08 是否仅只读调用、BFF 代持 token、不实现上传/解析/审核/发布 UI、保留 foundation-wt 与 rev1 分叉并给策略不自行合并；WP-09 是否列全未决 Owner 决策（D-01～D-16）、每项含问题/选项/推荐/理由/成本风险/影响/阻断性，并更新 WO-03～WO-07 范围与依赖、未替 Owner 决策。
10. **授权与变更检查**：确认本包未修改源码、数据库、OAuth/Keycloak/Client/Secret/Scope/ACL、配置、数据同步、Provider；未上传/解析 PDF；未创建/修改 Candidate/Evidence/QC/Review/Formal 数据；未部署/切换/远程 Push 源码仓库；未清理测试数据/历史证据。

## 4. 提交方声明与披露

- 本次仅生成设计/决策文档；未执行任何源码、数据库、配置、权限、PDF 解析、正式参数或生产变更。
- 审核仓库推送仅新增本审核包到独立分支，不纳入主检出工作区其他未提交/未跟踪项；基于 `origin/main` `acab0473d64dd5a4e9eac621625e04de16924584`。
- 真实数据库/Keycloak/生产运行态未连接核验（`NOT_VERIFIED`）；所有桥接/投影/合并/正式发布均为设计建议，依赖 Owner 决策与独立实施授权。
- 提交方自检哈希通过不等于独立复核通过；请 Reviewer 独立验证 `DELIVERY/SHA256SUMS.txt`（10 项）与根 `SHA256SUMS.txt`（13 项），并给出 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` 结论及阻断/非阻断发现。

## 5. 请求的审核结论

请按工单验收标准给出最终建议：

- 审核结论：`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`
- 设计基线与可批准事项：逐项说明是否接受本设计交付为基线（不自动构成 API 合同冻结、实施授权或 WO-03～WO-07 启动）
- 未决 Owner 决策：指出需 Owner 裁定项、是否同意推荐选项、对阻断项的影响
- 明确披露：本次审核范围、未复核事项、运行态未验证项