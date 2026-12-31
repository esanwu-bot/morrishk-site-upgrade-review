# 审核请求：WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 工单 | `WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01` v1.0（Owner 已批准） |
| Owner 追加输入 | 测试 PDF 目录 `E:\workspace\IcPdfParser\data\pdfs` |
| 审核包类型 | 本地生产试点实施与验证交付审核包 |
| 审核包路径 | `reviewer_packets/20261231_WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01/` |
| 审核分支 | `review/20261231-wo-dsbit-production-local-deployment-pilot-01` |
| 审核分支基线 | `3616333`（`review/20261231-wo-morrishk-dsbit-wo04-stage-b-delivery-01-rev1` 审核提交） |
| 审核仓库 | `git@github.com:esanwu-bot/morrishk-site-upgrade-review.git` |
| 业务源提交（仅本地） | `f9bce6c441eca15ff4f361c5c4df682691fe320b`（分支 `feat/wo-dsbit-production-local-deployment-pilot-01`；基线 `fb95a1a1e0b1846f8a9911855812146ce4d6fafe`） |
| 业务源远端 | 未 Push、未 Merge、未部署 |
| 试点数据库 | `dsbit_production_pilot_local`（本地 PostgreSQL 16.10；owner `dsbit_admin_owner`） |
| 最终建议结论 | `LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE`（待 Owner/独立复核确认） |
| 包状态 | `PACKAGE_PUSHED_FOR_OWNER_REVIEW` |

## 审核目的与范围

本审核包用于提交本地真实生产试点的实施与验证证据，供 Owner/独立复核方核对：

1. 是否在独立本地试点库 `dsbit_production_pilot_local` 完成迁移、结构校验与最小角色授权，且未修改 `dsbit_admin_local`、`dsbit_wo03_s1b1_test` 等历史库及任何生产环境；
2. Business API v1（API-01～API-06 + Parser Run History）是否以真实 PostgreSQL 只读身份接入并保持 R03 / WO-04 冻结契约、权限、错误、分页、可见性及 fail-closed 语义；本地认证是否如实标注 `LOCAL_SYNTHETIC_AUTH_ONLY`；
3. Admin 是否接入试点库并完成产品/文档/版本历史/Parser Run/Artifact/权限/刷新/过滤/分页与 UI 自动化验证；
4. PDF Parser 是否仅使用 Owner 指定本地测试 PDF 完成单任务串行真实解析，六类 Artifact 元数据/文件存在性/大小/哈希/追溯关系是否一致，失败/篡改路径是否不污染当前版本；
5. 端到端链路、服务重启持久化、真实服务两轮启动/HTTP/Playwright/干净停止是否通过；
6. 自动化测试结果、性能观察、本地与生产差异、关键问题及未完成事项是否如实披露，最终状态 `LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE` 是否成立。

## 交付材料索引

- `DELIVERY/WORK_ORDER.md`：工单正文与 Owner 批准/测试 PDF 目录输入；
- `DELIVERY/WO_PILOT_CHANGE_SUMMARY.md`：实现提交、16 个变更文件与实现摘要；
- `DELIVERY/WO_PILOT_TEST_REPORT.md`：自动化测试、真实 PostgreSQL、Parser/Artifact、Admin UI 与资源结果；
- `DELIVERY/WO_PILOT_DISCLOSURES_AND_OPEN_ITEMS.md`：披露项、未完成事项与生产前待办；
- `DELIVERY/REPORTS/`：7 份 `LOCAL_PILOT_*.md` 正式报告与 `LOCAL_PILOT_SHA256SUMS.txt`（24 文件 SHA-256 清单）；
- `DELIVERY/EVIDENCE/`：12 份关键 JSON 证据与 3 张 Admin UI 截图（不含本地合成 token 文件与原始审计日志）；
- `DELIVERY/SOURCE/`：实现提交中 16 个新增/修改源码副本；
- `DELIVERY/DIFF/WO_DSBIT_LOCAL_PILOT.patch`：`fb95a1a..f9bce6c` 完整补丁；
- `DELIVERY/DIFF/NAME_STATUS_FROM_BASE.txt`：相对基线 14 A + 2 M；
- `DELIVERY/RAW_LOGS/`：`pytest_full.log`（178 passed / 10 skipped / 0 failed）、`pytest_targeted_rerun.log`（2 passed）；
- `DELIVERY/COMMANDS_AND_EXIT_CODES.txt`、`DELIVERY/GIT_STATE.txt`、`DELIVERY/00_FILE_MANIFEST.md`；
- `DELIVERY/SHA256SUMS.txt`、`DELIVERY/SHA256SUMS_VERIFICATION.txt`：`DELIVERY/` 内文件校验清单与复算记录；
- 包根 `SHA256SUMS.txt`、`SHA256SUMS_VERIFICATION.txt`：覆盖 `REVIEW_REQUEST.md` 与 `DELIVERY/` 全部文件（不覆盖包根自身）。

## 关键事实

- 实现提交 `f9bce6c...` 相对基线 `fb95a1a...` 仅 16 个文件（14 A / 2 M），全部在 Ds Bit Admin 工作区；`0001_dsbit_admin_schema.sql` 为已接受 Layer1 文件原样复制，SHA-256 `4ef9f76d9bd67d9c630e139723e9362426bf8022b7d82a091b3fe434dcbeb126`，按已接受设计不写 ledger；ledger 记录 `0002`/`0003`/`0004A`/`0004B`/`0005` 共 5 行。
- 试点库结构校验 `passed=true`，与已接受基线 `dsbit_wo03_s1b1_test` 对比 columns 290 / constraints 127 / indexes 61 / triggers 3 / views 3，差异 `{}`。
- `dsbit_business_read` 仅列级 SELECT、无表级授权；`dsbit_parser_local` 仅本地 Parser 必要权限（含 `users` 列级 UPDATE 最小补充，报告已披露，不构成生产 ACL 设计）；试点库撤销 PUBLIC CONNECT；历史库无新增 schema USAGE。
- Business API：API-01～API-06 + Parser Run History 在真实试点 PG 通过；隐藏/不存在统一 403、缺 scope 403 challenge、无/错误/过期 token 401、DB 不可达 503 不回退 Mock、版本指针异常 503 fail-closed、伪造 Admin claims 拒绝；认证明确 `LOCAL_SYNTHETIC_AUTH_ONLY`。
- Parser：Owner 指定目录 `74FCT16244CTPVCTG4__cy74fct16244t.pdf`（63,694 bytes，SHA-256 `718c5ef091ce8b60c83da6cbf13bb3ebaea1d41af0a891f831aa553f3924c4bc`）真实 Run `ar-20261231T095042-fb9cf4ce` COMPLETED，8 页/14 表/426 candidates/426 evidence/28 quarantined/0 formal，QC `PASS_WITH_WARNINGS`（2 warnings，9 partial tables），22 条 Artifact 行（21 REGISTERED 文件合计 2,609,600 bytes 全部存在/大小/SHA/Admin verify 通过；1 条 DERIVED_PDF `NOT_PRODUCED`）；篡改 SOURCE_PDF 失败路径返回 409 `SOURCE_PDF_INTEGRITY_ERROR`，当前指针保持 null/NOT_RUN。
- 自动化测试最终 `178 passed / 10 skipped / 0 failed`（1 既有 StarletteDeprecationWarning）；测试证据中 3 个新增真实 PG 测试在 `DS_PILOT_E2E=1` 下运行。
- 三个本地服务（Admin 8092 / Business API 8091 / Parser Worker 8093）完成两轮真实启动、HTTP 冒烟、Playwright UI、停止，最终端口清零。

## 请求核对事项

1. 核对包根与 `DELIVERY/` SHA-256 清单及复算记录一致，源码副本与业务源提交 `f9bce6c...` 一致，补丁为 `fb95a1a..f9bce6c`；
2. 核对变更范围仅限 16 个 Ds Bit 工作区文件，无冻结合同/Morrishk 源码/云服务器部署文件修改，无本地 token/密钥/真实文件提交；
3. 核对试点库迁移、结构对比、PBK/Artifact/版本关系/`data_version` 与角色最小权限报告和证据（`pilot_bootstrap_summary.json`、`pilot_database_verification.json`）一致；
4. 核对 Business API 真实 PostgreSQL 接入、合同语义、可见性/fail-closed/无 Mock 回退与 `LOCAL_SYNTHETIC_AUTH_ONLY` 披露；
5. 核对 Parser/Artifact 文件存在性/大小/哈希/六类结构/`DERIVED_PDF NOT_PRODUCED`/`record_count` 空值与失败路径证据；
6. 核对 Admin 复用原生 SPA（非工单文字 React+Vite）、UI 自动化范围、`/results` 延迟与 Windows `icacls` 解码告警等披露是否充分；
7. 确认最终建议状态 `LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE` 是否成立；本审核包不自动登记 Owner 验收，也不授权生产部署、云服务器操作、真实 OAuth/Keycloak、业务源仓库 Push/Merge/部署。

## 结论边界

本审核包仅交付本地试点实施与验证材料。业务源仓库仅本地提交、未 Push/Merge/部署；未访问云服务器或生产环境。Owner 可决定接受、附披露接受或要求进一步修订；审核仓库分支推送仅属审核材料交付，不构成后续生产或业务源仓库操作授权。
