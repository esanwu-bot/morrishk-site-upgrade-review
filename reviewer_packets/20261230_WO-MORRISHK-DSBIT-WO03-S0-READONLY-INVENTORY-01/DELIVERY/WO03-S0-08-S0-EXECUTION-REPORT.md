# WO03-S0-08 — S0 只读盘点执行报告

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO03-S0-08-S0-EXECUTION-REPORT.md` |
| 执行工单 | `WO-MORRISHK-DSBIT-WO03-S0` |
| 所属实施工单 | `WO-MORRISHK-DSBIT-WO03`（整体仍 `PROPOSED_NOT_APPROVED`） |
| 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（S0 只读技术盘点） |
| 冻结合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`，审核 `PASS`，生效 2026-12-30） |
| 执行日期 | 2026-12-30（Asia/Shanghai） |
| 执行环境 | Windows 本地 PC；PowerShell 7；PostgreSQL 本地 127.0.0.1:5432；只读角色 `dsbit_admin_ro` |
| 交付状态 | `S0_DELIVERY_READY_FOR_OWNER_REVIEW`（S0 完成不等于 S1 通过，不产生后续实施授权） |

## 1. 执行摘要

S0 在 `OWNER_AUTHORIZED_LIMITED_SCOPE` 范围内完成只读技术盘点，未修改任何业务源码、数据库、OAuth/Keycloak 配置、环境变量或部署状态。已完成：

- Ds Bit Admin 数据模型源码 + 本地隔离测试库只读结构/约束/合成数据盘点；
- Business API v4 路由、认证、错误处理与 R03 API-01～04 差距分析；
- OAuth/Keycloak 静态配置盘点、F-03 可实现性分析；运行态 Keycloak 因本地 8081 不可达标记 `BLOCKED/NOT_TESTED`；
- Morrishk foundation BFF/Provider/前台调用链盘点，以及 rev1 增量对照；
- D-03 三种内部只读查询方案对比与推荐（推荐 C 服务层受控查询，备选 A，不推荐首期 B）、D-15 两分支只读差异比较（推荐 foundation 为规范基线、rev1 为参考）；
- R03 API-01～API-04 字段与数据源逐项映射。

## 2. 只读基线与工作区状态

执行/收尾时只读复核结果：

| 仓库 | 路径 | HEAD | 分支 | `git status --porcelain` |
|---|---|---|---|---|
| Ds Bit 源码 | `E:\workspace\.scratch\dsbit-admin-03-dev` | `a97fda181a38a502976a3ec544e56c78bbaff1d2` | `feat/wo-admin-parser-run-review-01` | 无输出（clean） |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt` | `058d4c3111a7a7820ddec56d02197d5f1cdfab78` | `feat/20261229-wo-morrishk-admin-02-stage2c-product-write` | 既有脏项，未触碰：`M admin/src/pages/LoginPage.tsx`、`M tools/admin-api/setup-test-db.php`、`?? $c[`、`?? docs/implementation/WO-MORRISHK-ADMIN-02/`、`?? start_all.ps1`、`?? tests/admin-api/stage1_hardening.php`、`?? tests/admin-ui/` |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | `0146cee49adb88cf6cff203b5e8629358ea079a5` | `feat/wo-web-product-query-local-01-rev1` | 无输出（clean） |
| R03 合同审核 worktree | `E:\workspace\.scratch\morrishk-dsbit-wo03-contract-clarification-r03-01-review` | `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39` | `review/20261230-wo-morrishk-dsbit-wo03-contract-clarification-r03-01` | 无输出（clean） |

- 未创建分支或 Worktree；未执行 commit/push/merge/rebase/cherry-pick。
- 未修改、格式化、自动修复或删除任何业务源码；未改动 foundation 既有脏项。
- 仅在本 S0 交付目录新建报告/清单/审核请求文件。

## 3. 实际执行的只读检查与数据来源

### 3.1 Git 只读检查

命令依据（对四个仓库分别执行）：

- `git -C <repo> rev-parse HEAD`
- `git -C <repo> branch --show-current`
- `git -C <repo> status --porcelain`
- `git -C <repo> log --oneline -8/-12`
- `git -C <repo> diff --stat fd25ab5 058d4c3111a7a7820ddec56d02197d5f1cdfab78`
- `git -C <repo> diff --shortstat` / `--name-only` 同上范围
- `git -C <repo> rev-parse fd25ab5`（共同祖先 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`）
- `git -C <r03-review> show --stat --oneline HEAD`

### 3.2 源码/配置只读检查

- Ds Bit：`admin/src/dsbit_admin/{models.py,enums.py,service.py,postgres_store.py,config.py,auth.py}`；`admin/migrations/*.sql`；`src/icpdf/api/{app.py,handlers.py,jwt_verifier.py,models.py,config.py,auth.py}`；`.env.example`。
- Morrishk foundation：`config/api.php`、`config/admin-api.php`、`tools/admin-api/admin-api.env.example`、`service/dsbit/*`、`service/products/*`、`controllers/api/v1/*`、`frontend/src/lib/api/client.ts` 等。
- Morrishk rev1：对应 `ProductQueryController.php`、`service/products/query/*`、`frontend/src/app/[locale]/product-finder/actions.ts`、`frontend/src/lib/api/client.ts`、`config/api.php`。
- 未读取或输出任何 Client Secret、密码、私钥、Token、Cookie；`.env.example` 无真实密钥。

### 3.3 本地隔离测试数据库只读查询

环境：`psql -h 127.0.0.1 -p 5432 -U dsbit_admin_ro`，`PGCONNECT_TIMEOUT=3`，`-X -v ON_ERROR_STOP=1`，所有查询在 `BEGIN READ ONLY; ... COMMIT;` 中执行，仅 `SELECT`。

**`dsbit_admin_local`（实际数据来源：本地隔离测试库，2026-12-30 18:32–18:40 Asia/Shanghai）**：

- 角色核验：`dsbit_admin_ro|dsbit_admin_local`；`has_schema_privilege(dsbit_admin,'USAGE')=true`；`products SELECT=true / INSERT=false`；`documents SELECT=true / UPDATE=false`。
- 表/约束/索引查询：`information_schema.tables`、`information_schema.columns`、`pg_constraint`、`pg_indexes`。
- 实测：`products=0`、`product_identities=0`、`documents=2`、`document_versions=2`、`product_documents=0`、`audit_events=693`；`pbk_nonnull=0`；`version_state`：`REGISTERED=1`、`VALID=1`；`current_version_id` 指向 `REGISTERED` 的文档 `DOC-V101-STAGEB1`（`VER-618082A0719B`）；另一文档 `DOC-PR-REAL-20261228065200`（`VER-13A972C01EC6`，`VALID`）。`documents.data_origin`：`SYNTHETIC_TEST_DATA=1`、`TEST_FIXTURE_UNVERIFIED_PROVENANCE=1`。
- 关键约束发现：`product_identities_business_key_uq` 部分唯一索引存在；`product_documents_unique(product_id,document_id,relation_role)` 存在，但无每产品单 PRIMARY 约束；`document_versions` 无 `is_archived` 列且 `version_state` CHECK 含 `ARCHIVED`；`schema_migrations` 仅 `0002_pdf_pipeline_artifacts`、`0003_parser_run_review`。

**`icpdf_wp02_test`（v4 隔离测试库）**：

- 只读连接成功（`dsbit_admin_ro|icpdf_wp02_test`）。
- `pg_namespace` 确认存在 `product_read` schema；`has_schema_privilege(current_user,'product_read','USAGE')=false`，因此 `information_schema.tables` 返回 0 行，数据表内容**未读取**（受权限阻断，标记 `BLOCKED/NOT_VERIFIED`）；未尝试提权或修改权限。

**未执行**：未做任何 DDL/DML/迁移/回填/建表/建视图/建索引/角色权限修改；未写测试数据；未读取真实业务数据；未执行 Parser Run、未上传/解析 PDF、未写 Artifact/Evidence/Candidate/Review/Formal。

### 3.4 网络/端口只读检查

- `Get-NetTCPConnection -State Listen` 检查 5432、8081、8080、8090、8000：仅 5432（PostgreSQL）与 8000（既有进程）监听；8081 无监听。
- `Invoke-WebRequest http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration`（3s、不跟随重定向）：连接被拒绝。
- 检查 `D:\keycloak`、`C:\keycloak`、`E:\keycloak`、`C:\Users\Administrator\keycloak`：均不存在。
- 未探测生产/预发域名，未修改任何服务/进程/容器/基础设施。

## 4. 交付物清单

| 序号 | 文件 | 内容 |
|---|---|---|
| 1 | `WO03-S0-01-DSBIT-ADMIN-DATA-MODEL.md` | Ds Bit Admin 数据模型、约束/索引、合成数据质量与 R03 字段映射 |
| 2 | `WO03-S0-02-BUSINESS-API-GAP-ANALYSIS.md` | Business API v4 路由/认证/错误与 API-01～04 差距矩阵 |
| 3 | `WO03-S0-03-OAUTH-KEYCLOAK-INVENTORY.md` | OAuth/Keycloak 静态配置、Client/Scope/Audience/Issuer 映射、F-03 可实现性、运行态阻塞披露 |
| 4 | `WO03-S0-04-MORRISHK-BFF-FRONTEND-INVENTORY.md` | Morrishk BFF 路由/Provider/前台调用链/字段冲突/缓存与 Mode R 现状 |
| 5 | `WO03-S0-05-D03-READ-QUERY-OPTIONS.md` | D-03 方案 A/B/C 全维度比较、推荐 C + 备选 A |
| 6 | `WO03-S0-06-D15-BRANCH-BASELINE-COMPARISON.md` | D-15 foundation vs rev1 提交/文件差异与兼容性/推荐基线/风险 |
| 7 | `WO03-S0-07-R03-IMPLEMENTATION-MAPPING.md` | R03 API-01～04 全字段与数据源映射、跨端点差距 |
| 8 | `WO03-S0-08-S0-EXECUTION-REPORT.md` | 本执行报告 |
| 9 | `SHA256SUMS` | 上述 8 份报告 + `REVIEW_REQUEST.md` 的 SHA-256 清单 |
| 10 | `REVIEW_REQUEST.md` | 独立复核/ Owner 审阅请求、范围边界、未验证事项 |

## 5. 核心发现摘要

| 编号 | 发现 | 状态/影响 |
|---|---|---|
| F-01 | Ds Bit 当前仅有 v4 `GET /product/read/{document_id}`；API-01～API-04 全部未实现 | `NOT_IMPLEMENTED`；S2 前置 |
| F-02 | `product_business_key` 列/部分唯一索引存在，但无 D-02 生成器/校验器/回填，实库全空；PBK 挂在 identity 而非产品主档 | `MISSING`；S1/S2 领域前置 |
| F-03 | 实库 `current_version_id` 存在指向 `REGISTERED` 版本的数据；版本状态六值含 `ARCHIVED`，无独立 `is_archived` | `CONFLICT`；读取需失败关闭+模型治理 |
| F-04 | `product_documents` 无每产品单 PRIMARY 约束，服务也未预检；`unlink` 物理删除关联行（审计保留） | `MISSING`；D-05 治理 |
| F-05 | v4 错误 500 为空 body；404 为默认；无 503/504；仅有 400/401/403(a)/403(b) 统一 envelope | `PARTIAL`；D-14 差距 |
| F-06 | Keycloak 127.0.0.1:8081 不可达、无本地部署目录；仅有 v4 JWT 静态校验配置与本地 `.invalid` Admin 模拟 OIDC；无真实 Client/Scope/allowlist | `BLOCKED/NOT_TESTED`；F-03 代码可扩展但运行配置缺失 |
| F-07 | Morrishk foundation 无真实 Ds Bit Provider/OAuth Client；`DisabledDsBitProductProvider` 零 I/O；非 mock 配置 fail-closed；无 ProductQueryController | `NOT_IMPLEMENTED`；S4 前置 |
| F-08 | rev1 新增本地产品查找器但使用旧 `pbk1_<64hex>` 与本地 DTO，和 R03 `prd_` Crockford/白名单冲突；两分支零文件重叠但语义整合成本明确 | `CONFLICT`；D-15 待 Owner 决策 |
| F-09 | 现有 BFF 缓存 Mock 60s、Next 600s 不适用于 R03 真实链路（Mode R/no-store 或 ≤30s 隔离缓存） | S4 需重设计 |
| F-10 | R03 冻结合同文件在固定提交内仍含历史 `NOT_FROZEN` 文字；外部 Owner 冻结记录/授权单声明 `OWNER_FROZEN/PASS` | 已披露，未改合同文本；以冻结决定为准 |

## 6. BLOCKED / NOT_TESTED / NOT_VERIFIED 汇总

| 项目 | 状态 | 原因 |
|---|---|---|
| 本地 Keycloak 运行态 Realm/Client/Scope/Token | `BLOCKED/NOT_TESTED` | 127.0.0.1:8081 无监听/连接拒绝；未发现常见部署目录；未探测生产/预发 |
| `product_read` schema 表内容（v4 数据域） | `BLOCKED/NOT_VERIFIED` | 存在 schema，但 `dsbit_admin_ro` 无 `USAGE` 权限；未提权、未修改 ACL；仅可得 v4 源码/迁移证据 |
| 生产/预发数据库实际 schema/数据/约束 | `NOT_VERIFIED` | S0 只检查本地隔离测试库；生产未连接 |
| 真实业务数据启用/质量 | `NOT_TESTED` | D-16 未决，S0 禁止真实数据；仅使用本地合成/固定样本 |
| 外部 OAuth Token 实际 claims | `NOT_TESTED` | 无可用 Keycloak/Client Token；未索取真实凭据 |
| Ds Bit `dsbit_admin` 基础建表 SQL 源码 | `NOT_FOUND_IN_REPO` | 仓库仅 0002/0003 增量迁移；以本地实库目录补充核对 |
| R03 实现验收测试矩阵 | `NOT_EXECUTED` | 尚无实现；S0 只盘点，未运行实现测试 |

## 7. 边界与未决事项声明

- 本 S0 未修改源码、数据库、OAuth/Keycloak、Scope/ACL/allowlist、环境变量、服务/进程/容器/基础设施或部署；未执行 Commit/Push/Merge/Rebase/Cherry-pick；未创建分支/Worktree。
- 未执行 S1～S5；未上传/解析 PDF；未触发 Parser Run；未写入 Artifact/Evidence/Candidate/Review/Formal；未启用真实业务数据。
- D-03 内部查询方案仍 `OWNER_DECISION_REQUIRED`（本报告仅推荐 C、备选 A）；D-15 分支基线仍 `OWNER_DECISION_REQUIRED`（仅推荐 foundation）；D-16 真实数据启用仍 `OWNER_DECISION_REQUIRED`（首期继续合成数据，不作为 S0 阻塞项）。
- WO-03 整体仍 `PROPOSED_NOT_APPROVED`；S1、S2、S3、S4、S5 仍全部 `NOT_GRANTED`。
- 技术建议不构成 Owner 批准；本 S0 交付不自动改变任何授权状态。

## 8. 完成标准自检

| 完成标准 | 结果 | 依据 |
|---|---|---|
| Ds Bit Admin 数据模型盘点完成 | `DONE_WITH_DISCLOSURE` | S0-01，含源码+本地实库只读证据；基础建表 SQL 缺失/生产未验证已披露 |
| Business API v4 与 API-01～04 差距明确 | `DONE` | S0-02 |
| OAuth/Keycloak 现状及 F-03 可实现性明确 | `DONE_WITH_BLOCKED_DISCLOSURE` | S0-03；静态可分析，运行态 Keycloak `BLOCKED/NOT_TESTED` |
| Morrishk BFF/Provider/前台数据调用链明确 | `DONE` | S0-04 |
| D-03 三方案完成对比并提出建议 | `DONE`（仅建议） | S0-05；D-03 未决定 |
| D-15 两候选基线只读差异分析完成 | `DONE`（仅建议） | S0-06；D-15 未决定 |
| R03 API-01～04 字段及数据来源映射完整 | `DONE` | S0-07 |
| 每项结论有可复核证据或明确披露 | `DONE` | 各报告证据/行号/只读查询；未验证项已列第 6 节 |
| SHA256 校验通过 | `DONE`（生成后复算见附注/清单） | `SHA256SUMS`；生成后使用 `Get-FileHash -Algorithm SHA256` 与清单逐项比对，全部 `MATCH` |
| 明确声明未修改源码、数据库、认证配置或部署环境 | `DONE` | 本报告第 1、3、7 节 |

## 9. 后续建议（供 Owner 决策，不自动执行）

1. Owner 审阅本 S0 包并分别对 D-03、D-15 作决定；D-16 可继续保持未决，首期继续使用合成数据。
2. 若推进 S1，请先明确 D-03 方案并针对推荐方案 C 提交具体只读查询/领域治理授权请求（包括 PBK 生成/回填、版本模型、PRIMARY 唯一性等前置是否纳入 S1 或拆分）。
3. S3 前需准备真实 Keycloak 只读盘点环境（本地或测试 Realm）以补齐运行态 Client/Scope/Audience/Issuer/Token claims 证据；S0 未做任何配置修改。
4. S2/S4 实施前按 R03 错误、分页、缓存、F-03 allowlist 与测试矩阵提交独立源码/配置授权请求。
