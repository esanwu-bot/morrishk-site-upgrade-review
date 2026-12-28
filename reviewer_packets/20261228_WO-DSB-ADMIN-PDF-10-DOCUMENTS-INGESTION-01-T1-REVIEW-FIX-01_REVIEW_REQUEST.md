# Reviewer Request — WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 T1-REVIEW-FIX-01

- 提交日期：2026-12-28
- 对应复审对象：T1 审核包定向修订
- 父提交（已复核的 T1 固定 Commit）：`797fc2a22f397457f42d7cfcefbfe825eba531cc`
- 审核仓库分支：`review/20261228-wo-dsb-admin-pdf-10-documents-ingestion-01-t1-review-fix-01`
- 本分支固定提交：HEAD（提交信息：`docs(review): fix T1 R9 owner role switch and default privileges`）
- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 整体工单状态：`PROPOSED_NOT_APPROVED`（不变）
- 授权边界：本次仅修订 T1 设计文档并更新哈希清单，未获数据库创建、DDL 执行、Admin 代码改造、PDF 生成/解析或 T2–T6 授权。

## 1. 修订范围

仅修正 Reviewer 在固定提交 `797fc2a22f397457f42d7cfcefbfe825eba531cc` 复核中指出的 R9 及随附权限一致性事项：

1. **NOLOGIN owner 不可直接登录**：`dsbit_admin_owner` 保持 `NOLOGIN`；未来 DDL 由受控本地 DBA 登录账户（本地开发环境为 `postgres`）连接 `dsbit_admin_local`，先执行 `SET ROLE dsbit_admin_owner;`，核对 `current_user=dsbit_admin_owner`、`session_user=<受控DBA登录>` 后执行 DDL，并验证对象 owner 为 `dsbit_admin_owner`。Admin 应用始终只使用 `dsbit_admin_app`，不使用 DBA 或 owner 账户。
2. **DDL 执行步骤和迁移方案一致性**：M2、迁移 §4 步骤、DDL 文件头预置条件统一为上述 `SET ROLE` 流程，移除直接 `-U dsbit_admin_owner` 登录示例。
3. **默认权限与审计表权限核对**：`ALTER DEFAULT PRIVILEGES` 对 `dsbit_admin_owner` 未来表仅默认授予 `dsbit_admin_app`/`dsbit_admin_ro` `SELECT`，不默认授予 `INSERT/UPDATE/DELETE`；初始 13 张普通业务表由 DDL 显式授予 app `INSERT/UPDATE/DELETE`，视图不授予写权限；`audit_events` 保持 app 仅 `SELECT/INSERT`，`schema_migrations` 保持 app 仅 `SELECT`；后续迁移必须显式补 DML 授权并保持审计/账本限制。
4. **更新哈希清单**：重新生成 T1 交付包内的 `SHA256SUMS.txt` 与 `SHA256SUMS_VERIFICATION.txt`（9 个内容对象，预期 `mismatches=0`）。

## 2. 变更文件

T1 交付包路径：

`reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-T1/`

- `POSTGRESQL_16_DDL_DRAFT.sql`（仍为设计草案，**未执行**）
- `POSTGRESQL_16_SCHEMA_DESIGN.md`
- `MIGRATION_AND_ROLLBACK_PLAN.md`
- `T1_ACCEPTANCE_REPORT.md`（新增 §8 修订记录）
- `SHA256SUMS.txt`
- `SHA256SUMS_VERIFICATION.txt`

未改动 `T1_READ_ONLY_AUDIT_REPORT.md` 及 `evidence/01`–`04`。

## 3. 请定向复核

1. 核对 `POSTGRESQL_16_DDL_DRAFT.sql`、`POSTGRESQL_16_SCHEMA_DESIGN.md`、`MIGRATION_AND_ROLLBACK_PLAN.md` 中 `dsbit_admin_owner` 的 `NOLOGIN` 定义与 `SET ROLE` 执行流程一致，无直接登录 owner 的残留指引。
2. 核对默认权限不再默认授予 app DML，初始表授权、`audit_events` 与 `schema_migrations` 权限符合设计，且迁移步骤包含 `pg_default_acl`/表权限/对象 owner 校验。
3. 重新计算 T1 包内 `SHA256SUMS.txt` 所列 9 个对象哈希并核对校验记录（请以本次独立复算为准，不将包内记录当作已独立复算）。
4. 确认本次仍为只读审计/设计修订：未创建数据库/角色、未执行 DDL、未修改 Admin 代码、未生成 PDF 或写入数据。

## 4. 与本次修订相关的后续核对项（未在本次实施）

以下为 Reviewer 建议在后续实施前进一步核对的事项，本次仅登记，不扩大授权：

- `parser_runs`、`evidence_manifests` 与现有 Admin 模型的完整字段映射测试；
- `PostgresAdminStore` 是否覆盖整个 `AdminStore` 接口，而非仅文档模块；
- 本地 `pg_hba.conf` loopback `trust`、`ssl=off` 继续作为本地安全风险披露项，不修改集群认证配置；
- 未来创建数据库/角色、执行 DDL、迁移与 `PostgresAdminStore` 实现均需单独授权。

## 5. 审核状态说明

本次修订不改变 Reviewer 对父提交的 `PASS_WITH_DISCLOSURE` 原始结论，也不代表 Owner 已接受 T1；请针对 R9 修复给出定向复核结论。数据库创建、DDL 执行、Admin 代码改造、T2–T6 与整体 10 PDF 工单仍为未授权/未签发状态。