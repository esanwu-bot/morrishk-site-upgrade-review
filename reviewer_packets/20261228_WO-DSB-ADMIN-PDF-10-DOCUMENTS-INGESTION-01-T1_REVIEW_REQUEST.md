# Reviewer Request — WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 T1

- 提交日期：2026-12-28
- 工作日：T1 只读审计与 PostgreSQL 16 数据库设计
- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 整体工单状态：`PROPOSED_NOT_APPROVED`（T1 不构成整个 10 PDF 工单签发）
- 审核目标：本分支固定提交 HEAD（提交信息：`docs(review): submit WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 T1 read-only audit packet`）
- 审核仓库分支：`review/20261228-wo-dsb-admin-pdf-10-documents-ingestion-01-t1`

## 1. 固定审核材料

交付包目录：

`reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-T1/`

必读交付物：

1. `T1_READ_ONLY_AUDIT_REPORT.md`
2. `POSTGRESQL_16_SCHEMA_DESIGN.md`
3. `POSTGRESQL_16_DDL_DRAFT.sql`（**仅设计草案，不得执行**）
4. `MIGRATION_AND_ROLLBACK_PLAN.md`
5. `T1_ACCEPTANCE_REPORT.md`

机器可读与只读证据：

- `SHA256SUMS.txt`：覆盖 9 个内容文件（上述 5 个文档 + 4 个 `evidence/*.txt`）；不含 `SHA256SUMS.txt` 自身、`SHA256SUMS_VERIFICATION.txt` 及审核仓库专用的 `.gitattributes`。
- `SHA256SUMS_VERIFICATION.txt`：记录生成时校验 `entries=9`、`mismatches=0`。
- `evidence/01_admin_repo_baseline.txt`
- `evidence/02_postgresql_instance_readonly.txt`
- `evidence/03_stage_b1_freeze_check.txt`
- `evidence/04_scope_compliance.txt`

审核仓库专用 `.gitattributes` 内容为 `* -text`，用于防止 Git 对交付物做行尾转换；请以包内 `SHA256SUMS.txt` 所列文件为准。

## 2. Owner 决策与授权边界

| 项目 | 状态 |
|---|---|
| 整体 10 PDF 工单 | `PROPOSED_NOT_APPROVED` |
| PostgreSQL 16 技术选型 | `OWNER_DECIDED` |
| T1 只读审计 | `AUTHORIZED` |
| T1 数据库设计 | `AUTHORIZED` |
| T1 之后实施任务 | `NOT_AUTHORIZED` |
| 数据库创建 / 角色创建 | `NOT_AUTHORIZED` |
| DDL 执行 | `NOT_AUTHORIZED` |
| 数据迁移 / 备份恢复演练 | `NOT_AUTHORIZED` |
| Admin 代码修改、依赖安装或服务重启 | `NOT_AUTHORIZED` |
| 10 份 PDF 生成及解析 | `NOT_AUTHORIZED` |
| 本地 Admin 数据写入 | `NOT_AUTHORIZED` |

冻结基线：

- Admin 仓库：`E:\workspace\.scratch\dsbit-admin-03-dev`，HEAD `2b4ae719bfc96aedb02633b51cf39a9570971331`，工作区干净。
- Stage B-1 接受基线：`55852f126d50971c67c42f0c2613ae585217adfd`，工作区干净，未修改 Parser 或 Stage B-1。
- 未连接生产数据库或 S3，未远程推送源码仓库，未启动 Stage B-2。
- 未创建 `dsbit_admin_local` 数据库或 `dsbit_admin_*` 角色，未执行任何 DDL。

## 3. 请 Reviewer 复核的重点

1. **只读边界**：核对审计证据与 T1 验收报告，确认未建库、未执行 DDL、未改 Admin 代码、未生成 PDF 或启动解析。
2. **现状事实**：核对 Admin 纯内存存储、文档/版本模型、API/页面数据流及 PostgreSQL 16 本地实例只读检查结论。
3. **数据模型兼容性**：评审 `documents`、`document_versions`、`parser_runs`、`evidence_manifests` 等增量设计是否满足 T1 目标字段与可追溯关系，且不伪造版本历史、不破坏既有模型边界。
4. **DDL 草案质量**：仅做文本/设计审查，核查约束、外键、索引、权限与注释；**不得在审核过程中执行该 SQL**。
5. **迁移与回滚安全性**：评审 `MIGRATION_AND_ROLLBACK_PLAN.md` 的授权门槛、备份恢复、回滚策略和风险清单。
6. **披露事项**：确认对 DDL 未执行、本地 loopback `trust` 与 `ssl=off`、无历史库可迁移、未来实施需另行授权等限制的披露是否充分。

## 4. 复核期望

请给出独立复核结论（`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` 或等效结论）、发现项（如有）及是否建议 Owner 进一步授权数据库创建、DDL 实施、Admin PostgreSQL 持久化改造与 T2–T6。该复核请求不改变当前授权边界。