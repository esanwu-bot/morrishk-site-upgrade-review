# 独立复核请求：WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01

- 请求日期：2026-12-28（UTC+8）
- 被盘点/复核对象：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`
- 工单原文状态：`PROPOSED_NOT_APPROVED`。本审核包是 Owner 会话明确指示下完成的**只读跨项目盘点交付**，不改写工单状态，不构成后续代码实施、数据写入、批量导入、正式发布、OAuth/ACL/Scope 变更或部署授权。
- 审核方式：对审核仓库本审核包及其引用的固定基线进行**只读独立复核**。Reviewer 不得修改本审核包、源码仓库、数据库、配置、存储或审核仓库其他文件；不得执行远程推送、生产/预发操作或任何数据写入。
- 审核包路径：`reviewer_packets/20261228_WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01/`

## 1. 固定基线与盘点前工作区状态

| 项目 | 仓库 / 目录 | 分支 | Commit | 盘点时状态 |
|---|---|---|---|---|
| Morrishk 最新 worktree | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | `feat/wo-web-product-query-local-01-rev1` | `0146cee49adb88cf6cff203b5e8629358ea079a5` | clean；基线 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| Morrishk 旧主仓库 | `E:\workspace\独立站\morrishk-site` | `phase2/runtime-api-readiness-20261125` | `ca9a5615fe24c5882eae6e8286b0073e8afe4524` | 有 4 个既有未跟踪 `docs/` 文件；非最新基线 |
| Ds Bit Admin | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/wo-admin-parser-run-review-01` | `a97fda181a38a502976a3ec544e56c78bbaff1d2` | clean；R1 基线 `89259ba9388998f1360ad30240694439966dfea4`；未 push |
| Parser | `E:\workspace\icpdf-extractor-stage-b1` | `feat/wo-stage-b1-single-pdf-e2e-20261227` | `55852f126d50971c67c42f0c2613ae585217adfd` | clean；Stage B-1 固定基线 |
| 审核仓库（本包所在仓库） | `E:\workspace\独立站\morrishk-site-upgrade-review` | 新分支 `review/20261228-wo-morrishk-dsbit-end-to-end-integration-assessment-01`，从 `c3b6935e9cdc6008326e132580a7df536711217d` 切出 | 盘点时原 HEAD `c3b6935e9cdc6008326e132580a7df536711217d` | 有既有无关修改/未跟踪项；本包提交仅新增本审核包，不纳入其他变更 |

说明：本审核包未修改源码仓库、数据库、配置或任何其他审核仓库文件。

## 2. 审核包结构

```text
20261228_WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01/
├── REVIEW_REQUEST.md                 # 本审核请求
├── SHA256SUMS.txt                    # 审核包逐文件 SHA-256（不含本清单与校验结果）
├── SHA256SUMS_VERIFICATION.txt       # 清单本地校验结果
└── DELIVERY/
    ├── MORRISHK_FRONTEND_PRODUCT_AUDIT.md
    ├── MORRISHK_ADMIN_PRODUCT_AUDIT.md
    ├── DSBIT_API_INTEGRATION_AUDIT.md
    ├── DSBIT_PDF_PIPELINE_AUDIT.md
    ├── CROSS_SYSTEM_DATA_MAPPING.md
    ├── END_TO_END_SEQUENCE.md
    ├── API_GAP_AND_PERMISSION_MATRIX.md
    ├── IMPLEMENTATION_WORK_ORDER_PLAN.md
    ├── RISKS_AND_OWNER_DECISIONS.md
    └── SHA256SUMS.txt               # 9 份盘点文档 SHA-256 清单
```

本包不含源码 Git Bundle 或 patch：本工单为只读盘点，没有代码变更；被引用源码事实以第 1 节固定 commit 为准，审核时可按对应 commit 只读核对。

## 3. 请 Reviewer 独立核查的重点

请基于固定提交、已归档证据与本审核包独立判断，不要默认接受报告自述结论；重点核查以下事项：

1. **只读与授权边界**
   - 盘点过程是否仅阅读代码/文档/既有证据，未修改源码、数据库、OAuth/ACL/Scope、Parser 固定基线或审核仓库其他内容；
   - 是否如实保留 `WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01` 原文状态 `PROPOSED_NOT_APPROVED` 与“Owner 会话指示下执行只读盘点”的区别；
   - 是否正确披露“技术建议”“Owner 决策”“Reviewer 核验”“实际实施”的分离，没有把建议/设计写成已批准或已冻结。

2. **Morrishk 前台与后台事实**
   - 前台旧页面/旧 Yii2 `/api/v1` 路由、`product-finder` 新闭环是否均为 Mock/合成数据；`MockProductQueryFixtures` 的 `SYNQ-*`/`SYNBRAND-*` 性质是否准确；
   - `DsBitProductProvider` 是否确实仅有 `DisabledDsBitProductProvider` 实现，真实配置或开关是否 fail-closed；
   - 旧后台 `AdminController`、`ProductController`、`SnSiiProduct`、`Pdf` 字段+CKFinder 的引用是否准确；是否未将旧 MySQL 线上状态当作已验证事实。

3. **Ds Bit Business API 与权限/Scope**
   - 当前实际对外 API 是否确为单个本地 `GET /product/read/{document_id}`（隔离合成库、RS256 JWT、`product.read`、audience/realm `dsbit-business-api`、8 字段响应、400/401/403、D-28 未找到 403）；
   - 是否准确确认无 `evidence.read` 实现、无 search/list/pagination/version/status/category/Token 端点；
   - 候选 v1 是否准确保持 `CANDIDATE_NOT_FROZEN` 语义，Session B 75 个组合是否 `CONFIRMED_AUTHORIZATION=0/75`、正式可执行 `0/75`；
   - Admin 内部 `/api/*` 与 `/api/business-api/*` 是否被正确区分为内部接口/本地适配/预览，而不是外部 Business API；
   - Admin 本地模拟 OIDC（无 Keycloak 连接/client secret）与 R1–R5 权限、R3/R4 分离规则引用是否准确。

4. **PDF 流水线、人工审核与 Formal 参数**
   - Stage B-1 是否确为单 PDF、本地、七阶段（raw/parse/domain/evidence/eval/parquet/duckdb），不具备多 PDF 批量/生产存储/独立 formal audit layer；
   - T3 真实 Run 事实是否一致：`ar-20261228T065201-18149555`、`DOC-PR-REAL-20261228065200`、16 candidates/16 evidence/3 quarantined/0 formal、22 产物（21 REGISTERED + `DERIVED_PDF NOT_PRODUCED_BY_STAGE_B1`）、`PASS_WITH_WARNINGS`、`SYNTHETIC_TEST_DATA`、V101 `TEST_FIXTURE_UNVERIFIED_PROVENANCE`；
   - `ArtifactReviewRecord` 是否确为只追加记录、`auto_published=false`、`formal_parameter_count_unchanged`；Ds Bit 是否确无 Formal Parameter 表/模型/审批发布 API；产品发布门是否不校验审核/正式参数；
   - 十份 PDF 批量导入是否确未实施/未授权，T1/Layer1 证据与缺失能力 B-01–B-10 是否准确，未把 T1/Layer 1 或单 PDF T3 外推为十份批量完成。

5. **映射、时序、差距与后续实施规划**
   - `CROSS_SYSTEM_DATA_MAPPING.md` 是否避免把名称相似或 Mock `pbk` 当作已成立映射，是否明确无共享业务键/品牌注册表/正式参数；
   - `END_TO_END_SEQUENCE.md` 的 AS-IS 与 TO-BE 是否清晰区分，TO-BE 是否全部标注 `PROPOSED/未冻结`，没有把提案写成冻结设计；
   - `API_GAP_AND_PERMISSION_MATRIX.md` 的已实现/缺失/候选/阻断状态和 scope 名称是否准确（`product.evidence.read` vs 工单所称 `evidence.read`）；
   - `IMPLEMENTATION_WORK_ORDER_PLAN.md` 的 WO-INT-01 至 WO-INT-10 是否全部为 `PROPOSED_NOT_APPROVED`，依赖与验收条件是否体现“先契约冻结/Formal 模型设计，后实施，再验收”；
   - `RISKS_AND_OWNER_DECISIONS.md` 的 D-01 至 D-12 是否覆盖契约/Token/OAuth/权限/Formal/10 份 PDF 来源与批量授权/真实数据责任/迁移/生产边界等关键独立 Owner 决策，且未替 Owner 作决定。

6. **证据、哈希与限制披露**
   - 核对 `DELIVERY/SHA256SUMS.txt` 与根 `SHA256SUMS.txt` 的哈希及 `SHA256SUMS_VERIFICATION.txt`；
   - 核查报告是否诚实披露本轮未重新启动服务、未查询实际数据库、未运行 Parser、未验证 Keycloak 实际部署状态、未连接旧 MySQL；相关运行事实是否明确引用上一工单已验证交付与 T3 审核包；
   - 报告是否保留了“本盘点不构成批准/验收”的边界，未使用 Mock、合成数据或候选审核记录证明真实端到端链路。

## 4. 请求的审核产出

- 请独立给出结论：`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`（若 FAIL，请列明阻断项及具体文件/依据）。
- 请逐项区分：**已验证事实、披露限制、未验证事项、建议 Owner 决策事项**；不要把审核请求、实施报告或 Owner 会话指示视为已通过复核。
- 请明确指出：本盘点报告的事实引用是否存在错误、越界声明、未授权操作证据、遗漏关键差距或把提案写成冻结契约的情况。
- 本审核请求不构成任何实施、数据写入、批量导入、正式发布、OAuth/ACL/Scope 变更、远程推送（本包推送除外）或生产部署授权；后续授权由 Owner 在独立决策中给出。