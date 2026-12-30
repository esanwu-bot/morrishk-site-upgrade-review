# 独立复核请求：WO-MORRISHK-DSBIT-INTEGRATION-HANDOFF-01

- 请求日期：2026-12-30（Asia/Shanghai，UTC+8）
- 工单：`WO-MORRISHK-DSBIT-INTEGRATION-HANDOFF-01`（Morrishk 产品管理 ↔ Ds Bit PDF 解析生产流水线集成衔接准备）
- 工单原文状态：`PROPOSED_NOT_APPROVED`；实施授权 `NOT_GRANTED`；生产数据访问 `NOT_GRANTED`；代码修改、数据库修改、API 合同冻结、部署、远程 Push 均 `NOT_GRANTED`
- 本包性质：按用户“启动新工单”指令执行的**只读技术核查与实施计划编制**交付；本包推送审核仓库依据用户本轮明确指令“推送审核仓库”执行，不扩大为源码仓库 Push/部署/实施授权
- 审核方式：对审核仓库本审核包及引用的固定基线进行**只读独立复核**。Reviewer 不得修改审核包、源码仓库、数据库、配置、存储或审核仓库其他文件；不得执行任何写入、部署或推送
- 审核包路径：`reviewer_packets/20261230_WO-MORRISHK-DSBIT-INTEGRATION-HANDOFF-01/`

## 1. 固定基线与调查前状态

| 对象 | 路径 | 分支 / 提交 | 状态 / 说明 |
|---|---|---|---|
| Morrishk 主工作树（管理后台 Stage 2-C） | `E:\workspace\独立站\morrishk-site-foundation-wt` | `feat/20261229-wo-morrishk-admin-02-stage2c-product-write`；HEAD `058d4c3111a7a7820ddec56d02197d5f1cdfab78` | 非干净：`LoginPage.tsx`、`tools/admin-api/setup-test-db.php` 修改；`docs/implementation/WO-MORRISHK-ADMIN-02/`、`tests/admin-ui/` 等未跟踪。既有 Stage 2-C UI 验收状态保持不变，本轮未重跑/修改 |
| Morrishk 产品查询前端 worktree | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | `feat/wo-web-product-query-local-01-rev1`；HEAD `0146cee49adb88cf6cff203b5e8629358ea079a5` | clean；与主工作树在 `fd25ab5` 分叉，含合成 `product-finder` 及本地 `/api/v1/products/query`、`/api/v1/products/detail/<key>`，尚未合并 |
| Ds Bit Admin / API 工作树 | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/wo-admin-parser-run-review-01`；HEAD `a97fda181a38a502976a3ec544e56c78bbaff1d2` | clean；含 admin 0002/0003 迁移、真实单 PDF Parser Run/审核链路、`product.read` v4 本地实现与测试 |
| Parser 固定基线 | `E:\workspace\icpdf-extractor-stage-b1` | `feat/wo-stage-b1-single-pdf-e2e-20261227`；HEAD `55852f126d50971c67c42f0c2613ae585217adfd` | clean；与当前样本 `run_manifest.json` 的 `implementation_commit` 一致 |
| 审核仓库（本包） | `E:\workspace\独立站\morrishk-site-upgrade-review` | 新分支 `review/20261230-wo-morrishk-dsbit-integration-handoff-01`；基于 `origin/main` `acab0473d64dd5a4e9eac621625e04de16924584` | 主检出工作区原有多项无关未提交/未跟踪项；本包在独立 worktree 生成，提交仅新增本审核包，不纳入其他变更 |
| 历史参考包 | 审核仓库历史分支/审核包（`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`、`WO-INT-01`、`WO-INT-01_POST_REVIEW`） | 历史固定提交见各包；`WO-INT-01` 固定提交 `66af832453322776ae1002ac3cce59980a175c6a` | 仅作历史只读参考：`WO-INT-01` 为 `OWNER_ACCEPTED_WITH_DISCLOSURE`，D-INT-01～12 `NOT_DECIDED`，契约 `CONTRACT_PROPOSED`；不构成合同冻结或实施授权 |

## 2. 审核包结构

```text
20261230_WO-MORRISHK-DSBIT-INTEGRATION-HANDOFF-01/
├── .gitattributes                    # ** -text（保持交付文件字节不变）
├── REVIEW_REQUEST.md                 # 本审核请求
├── SHA256SUMS.txt                    # 审核包逐文件 SHA-256（不含本清单、校验结果和 .gitattributes）
├── SHA256SUMS_VERIFICATION.txt       # 本地校验结果
└── DELIVERY/
    ├── 01-current-baseline-inventory.md
    ├── 02-product-document-data-model.md
    ├── 03-six-artifacts-traceability-matrix.md
    ├── 04-candidate-evidence-review-flow.md
    ├── 05-morrishk-frontend-admin-integration.md
    ├── 06-business-api-gap-matrix.md
    ├── 07-e2e-acceptance-plan.md
    ├── 08-follow-up-work-orders.md
    └── 09-evidence-sha256.txt        # 01～08 报告的 SHA-256 清单
```

本包不含源码 Git Bundle 或 patch：本工单为只读技术核查与实施计划编制，没有业务源码/数据库/配置/合同变更。报告引用的源码事实以第 1 节固定 commit 为准，可按对应 commit 只读核对。

## 3. 本轮执行与限制披露

- 执行方式：只读源码/文档/既有证据检查；Git 元数据只读检查；样本文件 SHA-256/大小独立复算。
- 未执行：未启动服务、未连接任何数据库、未执行测试、未调用 API、未上传 PDF、未触发 Parser、未创建/修改 Candidate/Evidence/QC/Review/Formal Parameter、未修改任何源码/配置/OAuth/Keycloak/Scope/ACL/API 合同、未部署、未提交/推送源码仓库。
- 已执行：将本审核包写入审核仓库独立分支并推送到 `origin`（依据用户本轮“推送审核仓库”明确指令）；该推送不构成源码仓库 Push/部署/实施授权。
- 样本核验：Ds Bit 当前样本 `ar-20261228T065201-18149555` 根 manifest 列出的 23/23 文件 SHA-256 与大小匹配；根 manifest 自身 SHA-256 为 `f1f31a030da12d31b49743cc175a8ed4c4982f65c53557cbdfe11ff30c98d02c`。本轮未连接数据库核对登记行实际状态。
- 历史事实引用：Stage 2-C UI 自动化 16 passed 与验收状态、历史 Stage B-1 固定包披露等来自既有报告/上下文，本轮未重跑，已在报告中按“仅历史文档声明/已由代码证实”等证据等级区分。
- 证据限制：运行态、真实数据库内容、真实 Keycloak/凭证、生产环境均未验证；报告中以“尚未验证 / 权限或环境阻断”标注。

## 4. 请 Reviewer 独立核查的重点

请基于固定提交、样本文件与本审核包独立判断，不要默认接受报告自述结论；重点核查：

1. **只读与授权边界**
   - 报告是否如实声明本轮未修改源码/数据库/权限/OAuth/合同/部署，未上传/解析 PDF，未创建/修改审核或正式参数；
   - 是否正确区分用户“启动新工单”授权只读核查/计划编制与“推送审核仓库”授权，未追认任何源码仓库 Push 或后续实施；
   - 是否保持工单模板 `PROPOSED_NOT_APPROVED` / `NOT_GRANTED` 状态，以及 `WO-02`～`WO-07` 仅为规划编号、不代表批准。

2. **基线清单与前后台事实（01/05）**
   - Morrishk `foundation-wt` 058d4c3 dirty 状态、`product-query-rev1` 0146cee 与 `fd25ab5` 分叉/未合并事实是否准确；
   - Morrishk 真实 Provider 是否确实只有 `DisabledDsBitProductProvider`，`PRODUCT_DATA_PROVIDER=mock`、`DSBIT_PRODUCT_READ_ENABLED=false` 与 fail-closed 行为引用是否准确；
   - 管理后台 `pdfId/hasPdf` 是否被正确限定为本地媒体标记，未与 Ds Bit Document/Artifact 混同；
   - 是否未把历史 Stage 2-C UI 自动化/人工验收/local write credential `OPEN` 状态改写或扩大。

3. **数据模型与六类产物（02/03）**
   - `dsbit_admin` 内部模型（Product/Identity/Document/Version/Run/Artifact/Review/EvidenceManifest）字段、关联、状态语义与引用是否准确；
   - `product.read` v4 是否确为独立 `product_read` Schema、隔离 `icpdf_wp02_test`、只读事务，与 Admin 无数据桥接；
   - 样本六类产物分类核算、23/23 哈希核验、排除文件（execution.log/PNG/重复 source.pdf）、`DERIVED_PDF=NOT_PRODUCED` 占位规则是否准确；
   - 是否避免把数据库登记行等同于物理文件存在，是否未为 `DERIVED_PDF` 伪造文件/哈希/定位。

4. **Candidate/Evidence/QC/Review/Formal 参数链路（04）**
   - 是否准确区分 `parse/candidates.json` 原始候选（16）与 Domain `quarantined_parameters` 候选参数（3）；Evidence/计数/跳过行组/QC warnings 是否与样本一致；
   - Review 是否确为 append-only、R3 专用、`expected_revision` 乐观锁、`auto_published=false`、`formal_parameter_count_unchanged` 返回当前计数 0；
   - 是否确认无正式参数表/模型/发布 API，未把 `CONFIRMED` 当 `FORMAL`，未把 `PASS_WITH_WARNINGS` 改写成无警告 PASS；
   - `evidence.read` 首期不授权、禁止 Morrishk 直连 DB/文件/底层存储的边界是否准确。

5. **Business API 差距与权限矩阵（06）**
   - 当前对外合同是否确仅为 `GET /product/read/{document_id}` + `product.read` + 8 字段 + 400/401/403 语义；无列表/搜索/文档/解析/产物/Evidence/Formal 接口；
   - 六种状态（`EXISTS_AND_VERIFIED`、`EXISTS_NOT_VERIFIED`、`NOT_IMPLEMENTED`、`NOT_AUTHORIZED`、`NOT_IN_CONTRACT`、`BLOCKED`）使用是否一致、无越界声称；
   - Admin 内部 `/api/*`、`/api/business-api/*` 预览接口是否被正确限定为内部/本地检查，不是对外合同；
   - `evidence.read` 与 `product.evidence.read` 命名/权限历史事实、候选 75 组合 0/75、D-INT 未决状态引用是否准确。

6. **验收方案与后续工单（07/08）**
   - 验收方案是否区分本轮未执行与后续隔离测试执行，是否禁止生产数据/十份 PDF 批量/Evidence 首期开放/成功正式参数发布；
   - 测试用例的 fail-closed、路径/token 泄漏扫描、`NOT_PRODUCED`、warnings、R3/R4 分离、formal 计数 0 负向断言是否充分且未把 Mock/Synthetic 当真实集成；
   - `WO-02`～`WO-07` 是否全部为规划/未批准，依赖顺序（WO-02 先冻结）与各单禁止边界是否清晰。

7. **证据与哈希**
   - 核对 `DELIVERY/09-evidence-sha256.txt` 对 01～08 的哈希，以及根 `SHA256SUMS.txt`、`SHA256SUMS_VERIFICATION.txt`；
   - 核查报告是否诚实区分“已由代码/文件证实、仅历史文档声明、Agent 推断或建议、尚未验证、权限或环境阻断”，无把推断/历史声明写成当前实测。

## 5. 请求的审核产出

- 请独立给出结论：`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`；若 `FAIL`，请列明阻断项、涉及文件/章节及具体依据。
- 请逐项区分：**已验证事实、披露限制、未验证事项、建议后续决策事项**；不要把本审核请求、用户启动指令或审核包推送视为合同冻结/实施授权/验收通过。
- 请指出是否存在事实引用错误、越界声明、遗漏关键差距、哈希不一致或把规划写成已实现/已批准的情况。
- 本审核请求不构成任何源码/数据库/OAuth/ACL/Scope/API 合同修改、PDF 上传/解析、正式参数发布、生产访问或部署授权；`WO-02`～`WO-07` 及所有源码仓库 Push 仍为 `NOT_GRANTED`，后续授权由 Owner 在独立决策中给出。