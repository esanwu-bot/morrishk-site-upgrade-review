# WO-MORRISHK-DSBIT-WO03-S1-B2-LEDGER-REGISTRATION-01
## S1-LR-A 只读前置核验报告

- 核验日期：2026-12-31（Asia/Shanghai）
- 工单 v1.1 SHA-256：`927efa6a8b77c80e9e6f66143242d2f611444f45b2f8b8c587e1d7be510c1458`
- 工单状态：`PROPOSED_NOT_APPROVED`
- 执行授权：`NOT_GRANTED`
- 执行状态：`NOT_STARTED`（仅完成 S1-LR-A 只读预检；S1-LR-B 登记写入未开始）
- S1-LR-A 结论：**`PASS`**
- 数据库写入：**未执行**
- 隔离库 `dsbit_admin.schema_migrations`：**仍为 0 行**
- 基线库 `dsbit_admin_local`：**未修改，仍为既有 2 行（0002、0003）**

---

## 1. S1-LR-A 检查项与结果

| 检查项 | 结果 | 证据 |
|---|---|---|
| 当前数据库名确认为 `dsbit_wo03_s1b1_test` | PASS | `01_target_database_role_check.txt` |
| 当前执行角色确认为 `dsbit_wo03_s1b1_owner` | PASS | `01_target_database_role_check.txt` |
| 目标 Schema `dsbit_admin` 存在 | PASS | `02_schema_migrations_before.json` |
| `schema_migrations` 表结构与预期一致（4 列） | PASS | `02_schema_migrations_before.json` |
| 预检前 `schema_migrations` 为 0 行 | PASS | `02_schema_migrations_before.json`、`01_target_database_role_check.txt` |
| 三个目标版本均不存在 | PASS | `02_schema_migrations_before.json` |
| S1-B1 原始交付文件逐项重新计算 SHA-256 | PASS（68/68 OK） | `03_migration_sql_hash_verification.json`、`04_applied_migration_evidence_check.md` |
| S1-B2 原始交付文件逐项重新计算 SHA-256 | PASS（50/50 OK） | `03_migration_sql_hash_verification.json`、`04_applied_migration_evidence_check.md` |
| 迁移 SQL 哈希与实际执行版本一致 | PASS（3/3） | `03_migration_sql_hash_verification.json` |
| 当前库结构符合 0004A/0005/0004B 最终结果 | PASS（22/22 检查） | `05_pre_registration_schema_verification.json` |
| PBK 数据 0 NULL / 0 duplicate / 0 invalid | PASS | `05_pre_registration_schema_verification.json` |
| 预检后状态未变化、无登记写入 | PASS | `07_post_precheck_state_unchanged.txt` |
| 基线库未修改（只读查询） | PASS | `06_baseline_untouched_readonly_check.txt` |

---

## 2. 目标数据库与迁移登记表状态

- 目标数据库：`dsbit_wo03_s1b1_test`
- 执行角色：`dsbit_wo03_s1b1_owner`
- 服务端：`127.0.0.1:5432`，PostgreSQL `16.10`
- `dsbit_admin` Schema：存在
- `dsbit_admin.schema_migrations` 列结构（4 列）：
  - `version text NOT NULL`
  - `description text NOT NULL`
  - `applied_at timestamptz NOT NULL DEFAULT now()`
  - `applied_by text NOT NULL DEFAULT CURRENT_USER`
- 当前行数：`0`
- 目标版本存在性：
  - `0004A_s1_pbk_expand`：不存在
  - `0005_s1_version_link_foundation`：不存在
  - `0004B_s1_pbk_enforce`：不存在

---

## 3. 原始交付证据与迁移 SQL 哈希（实际内容重新计算）

### 3.1 S1-B1 原始交付包

- 原始目录：`E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b1-delivery-01`
- `SHA256SUMS.txt` 自身 SHA-256：`1a49fb0dedf2b0025bd6c504713456963fd01ed8fb0f1452c37364ce005bfb9d`
- 清单逐文件重新计算：**68/68 OK**，缺失 0，不一致 0
- 执行报告 SHA-256：`56633697ac0cee73c5544108318eb8d9b4557cbd2813a0ad4b4fe2bd48a34edb`
- 说明：以上哈希均由原始交付文件实际字节重新计算，并与工单引用核对一致；未仅复制工单摘要。

### 3.2 S1-B2 原始交付包

- 原始目录：`E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b2-delivery-01`
- `09_SHA256SUMS.txt` 自身 SHA-256：`1eb03f6de72cd8cde2a8f4bf5c2fced5b171119265dcb1372fb1458421ec2370`
- 清单逐文件重新计算：**50/50 OK**，缺失 0，不一致 0
- 执行报告 SHA-256：`265ec40e1f6bc2908de645c11043621648f5ccf1f4a69575a4c94290b81e05d9`

### 3.3 三个迁移 SQL 的实际执行版本哈希

| 迁移版本 | 执行阶段 | 历史执行依据哈希 | 实际文件哈希核对 | 结论 |
|---|---|---|---|---|
| `0004A_s1_pbk_expand` | S1-B1 | `2c632719c5700a870a4a6b5e584d54805a5fca95613f06e8a8f3d701eafe45fa` | 与 S1-B1 原始 `MIGRATION_SQL_SHA256SUMS.txt`、S1-B1 执行报告及固定 worktree 文件一致 | PASS |
| `0005_s1_version_link_foundation` | S1-B1 | `56872d8fdb3e2f475f374ee48470715074e29c5b32e39d461ef2857594ffd076` | 与 S1-B1 原始 `MIGRATION_SQL_SHA256SUMS.txt`、S1-B1 执行报告及固定 worktree 文件一致 | PASS |
| `0004B_s1_pbk_enforce` | S1-B2 | `582cb4f0f800164ac1e83b88b880ce82c5f465a5276e9d3944ba5f643103c665` | 与 S1-B2 执行前 `03_0004B_sql_hash_check.txt`、实际执行交付副本及固定 worktree 文件一致 | PASS |

- 未用当前分支同名文件哈希替代历史执行文件哈希。
- `0004B` 交付副本 `0004B_s1_pbk_enforce.sql` 的实际 SHA-256 已重新计算，与执行前哈希记录一致。

### 3.4 提交关系澄清

- S1-A R3 实施提交：`d2602650246c0455ad6004159d7d78b5a7b511e4`（`fix(wo03-s1a): R3 fail-closed rollbacks and nested flush rollback state`）
- S1-A 最终已接受提交：`35a8e8c6fe96869fb3b886d0abaa67945f903160`（`docs(wo03-s1a): sync runbook rollback boundary with fail-closed scripts`）
- `35a8e8c…` 的直接父提交是 `d260265…`；该提交仅修改 `admin/docs/WO03_S1_RUNBOOK.md`（4 insertions / 4 deletions）。
- 结论：`35a8e8c…` 是 runbook 同步提交，**不是独立迁移执行提交**；`0004A`/`0005` 的实际执行证据以 S1-B1 执行日志、对象检查、指纹及交付清单为准；`0004B` 以 S1-B2 执行日志与对象检查为准。

---

## 4. 当前隔离库结构与数据核验（只读）

`05_pre_registration_schema_verification.json` 中共 22 项检查，全部通过：

- **0004A 结构**：`products.product_business_key` 为 `text NOT NULL`；`products.data_version` 为 `bigint NOT NULL DEFAULT 1`；`products_pbk_format_chk`、`products_data_version_positive_chk` 已校验有效；`products_product_business_key_uq` 部分唯一索引存在；`products_pbk_immutable_trg`、`products_pbk_required_on_insert_trg` 存在且启用。
- **0005 结构**：`document_versions.is_archived` 为 `boolean NOT NULL DEFAULT false`；`version_state` 为单一 5 值 CHECK 且不含 `ARCHIVED`；`documents_current_version_fk` 为已验证的 `ON DELETE RESTRICT`；`product_documents` 三个软 unlink 列存在且可空；`product_documents_unlink_fields_chk` 已验证；`product_documents_unlink_immutable_trg` 存在且启用；三个 active 部分索引存在；原 `product_documents` 全量唯一约束已移除；两条外键均为 `RESTRICT`。
- **0004B 强制约束**：`product_business_key` 已由 PostgreSQL 元数据确认 `is_nullable=NO`。
- **数据不变量**：products=3、product_identities=2、documents=5、document_versions=7、product_documents=3、audit_events=8；PBK：NULL=0、重复组=0、非法格式=0；`ARCHIVED` 行数=0；`dsbit_business_read` 不存在。

---

## 5. 只读边界与未执行事项

- 本次仅执行只读数据库查询、目录文件读取、SHA-256 重新计算及 git 只读元数据检查。
- **未执行**任何 `INSERT`、`UPDATE`、`DELETE`、DDL、迁移 SQL 重跑、回滚脚本、角色/ACL 修改。
- 未创建或填写 `06_ledger_insert_transaction_log.txt`；该文件仅在获得 `S1-B2-LEDGER-REGISTRATION：GRANTED` 且 S1-LR-B 实际执行后产生。
- 预检完成后复核 `schema_migrations` 仍为 0 行，PBK 数据及表计数未变（`07_post_precheck_state_unchanged.txt`）。
- 基线库 `dsbit_admin_local` 只读查询显示 S1 列存在数 0，`schema_migrations` 仍为 `0002_pdf_pipeline_artifacts`、`0003_parser_run_review` 两行。

---

## 6. 结论与下一步

- **S1-LR-A 只读前置核验：PASS**，不存在前置停止条件触发项。
- 当前工单仍为 `PROPOSED_NOT_APPROVED` / `NOT_GRANTED` / `NOT_STARTED`；本次预检不构成 S1-LR-B 写入授权。
- 下一步需 Owner 复核本预检证据并明确决定是否授予 `S1-B2-LEDGER-REGISTRATION：GRANTED`。未获明确授权前，`schema_migrations` 保持 0 行，不执行任何登记写入。
- `S1-C`、`S1-D`、`S2～S5` 仍为 `NOT_GRANTED`。
