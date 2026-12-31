# WO-MORRISHK-DSBIT-WO03-S1-B2-LEDGER-REGISTRATION-01
## S1-LR-B 受限登记执行与 S1-LR-C 只读复验

- 执行日期：2026-12-31（Asia/Shanghai）
- 工单版本：v1.1
- 工单 SHA-256：`927efa6a8b77c80e9e6f66143242d2f611444f45b2f8b8c587e1d7be510c1458`
- Owner 授权：`S1-B2-LEDGER-REGISTRATION：GRANTED`（见 `00_OWNER_AUTHORIZATION_RECORD.md`）
- S1-LR-A：Owner 复核状态 `PASS_WITH_DISCLOSURE`；本次执行前重新运行只读预检并全部通过
- S1-LR-B：**已执行并 COMMITTED**
- S1-LR-C：**只读复验通过**
- 执行状态：`COMPLETED_PENDING_OWNER_REVIEW`
- Owner 接受/最终验收状态：`PENDING`（Agent 不自行登记接受）
- 后续阶段：`S1-C`、`S1-D`、`S2～S5` 仍为 `NOT_GRANTED`

---

## 1. 执行前只读核验（执行前重跑）

| 项目 | 结果 | 证据 |
|---|---|---|
| 目标数据库 / 角色 | `dsbit_wo03_s1b1_test` / `dsbit_wo03_s1b1_owner`，PostgreSQL 16.10，`127.0.0.1:5432` | `01_target_database_role_check.txt` |
| `schema_migrations` 列结构与行数 | 4 列符合预期；0 行；三个版本均不存在 | `01_target_database_role_check.txt`、`02_schema_migrations_before.json` |
| S1-B1 原始交付清单 / 报告 | 逐文件重新计算 **68/68 OK**；报告与清单哈希一致 | `03_migration_sql_hash_verification.json`、`04_applied_migration_evidence_check.md` |
| S1-B2 原始交付清单 / 报告 | 逐文件重新计算 **50/50 OK**；报告与清单哈希一致 | 同上 |
| 三个迁移 SQL 哈希 | 0004A、0005、0004B 均匹配历史实际执行证据，3/3 PASS | `03_migration_sql_hash_verification.json` |
| 结构与数据不变量 | **22/22 通过**；PBK 0 NULL / 0 duplicate / 0 invalid | `05_pre_registration_schema_verification.json` |
| 执行前结构/数据指纹 | catalog `ae05f1f7…`；data `7864917f…`（与 S1-B2 已接受最终状态一致） | `pre_fingerprint.json` |
| 基线库（只读） | `dsbit_admin_local` 未修改：S1 列存在数 0，迁移表仍为既有 0002、0003 两行 | `pre_baseline_untouched_readonly_check.txt` |

## 2. S1-LR-B 单事务登记执行

- 执行脚本：`s1_lr_b_register.py`（使用 psycopg 参数化 INSERT，未使用字符串拼接构造 SQL）
- 事务开始/`now()` 时间：`2026-12-31 08:57:55.228903+08`
- 事务内执行 `LOCK TABLE dsbit_admin.schema_migrations IN ACCESS EXCLUSIVE MODE`
- 事务内重新确认：
  - `current_database() = dsbit_wo03_s1b1_test`
  - `current_user = dsbit_wo03_s1b1_owner`
  - `schema_migrations` 表结构 4 列匹配
  - 行数为 0
  - 三个目标版本均不存在
- 仅执行一条参数化 `INSERT`，写入恰好三行，`applied_at = now()`、`applied_by = CURRENT_USER`。
- 提交前验证：总数 3、版本集合精确、无重复、description 匹配、`applied_by` 正确、`applied_at` 为事务内单一实际登记时间、无其他行。
- `COMMIT` 成功；脚本退出码 0；事务日志与结构化结果见 `06_ledger_insert_transaction_log.txt`、`06_ledger_insert_result.json`。

### 最终登记记录（查询结果）

| version | description | applied_at | applied_by |
|---|---|---|---|
| `0004A_s1_pbk_expand` | S1 PBK expand migration | `2026-12-31 08:57:55.228903+08` | `dsbit_wo03_s1b1_owner` |
| `0005_s1_version_link_foundation` | S1 version and link foundation migration | `2026-12-31 08:57:55.228903+08` | `dsbit_wo03_s1b1_owner` |
| `0004B_s1_pbk_enforce` | S1 PBK NOT NULL enforcement migration | `2026-12-31 08:57:55.228903+08` | `dsbit_wo03_s1b1_owner` |

- `schema_migrations` 行数：`0 → 3`
- 登记时间为实际补登记事务时间，未倒填。

## 3. S1-LR-C 提交后只读复验

### 3.1 `schema_migrations` 状态

`07_schema_migrations_after.json` 共 **15 项检查全部通过**：

- 三个版本恰好各一条，无重复，无其他版本。
- description 与授权固定值一致。
- `applied_by` 全部为 `dsbit_wo03_s1b1_owner`。
- 三行 `applied_at` 相同且等于事务 `now()` 时间 `2026-12-31 08:57:55.228903+08`。
- 总计 3 行，自预检前 0 行新增恰好 3 行。

### 3.2 结构与业务数据未变化证明

`08_database_structure_unchanged_verification.json` 共 **11 项检查全部通过**：

- catalog SHA-256 前后一致：`ae05f1f73c2e3ad8df531bca8eadba5b3177a42c182368676b4b17c9025a062a`（且与 S1-B2 已接受最终 catalog 哈希一致）。
- 全表数据指纹：执行前 `7864917f58436fff20ccfdd2e11032b3fb86670046fcbc2579e0114296464000`（与 S1-B2 已接受最终 data 哈希一致）；执行后 `a079307c7429a00351ae8fe37409a289e1b6f6c6575b8e08f13db0acbcf8ebc0`，唯一变化为 `schema_migrations` 由 0 行变为 3 行。
- 除 `schema_migrations` 外所有表的行数与 digest 完全一致；业务数据（排除 `schema_migrations`）SHA-256 前后均为 `e554be21f9e3a0a2f76978f2e09852a028c3c436959ed1c556f1a6db7f811869`。
- PBK 数据仍为 3 个，0 NULL / 0 duplicate / 0 invalid；业务表计数保持 `products=3`、`product_identities=2`、`documents=5`、`document_versions=7`、`product_documents=3`、`audit_events=8`。
- `dsbit_business_read` 仍不存在。

### 3.3 基线库未修改（执行后只读复核）

`post_baseline_untouched_readonly_check.txt` 显示：`dsbit_admin_local` 的 S1 列存在数仍为 0，`schema_migrations` 仍为既有 `0002_pdf_pipeline_artifacts`、`0003_parser_run_review` 两行，与执行前 `pre_baseline_untouched_readonly_check.txt` 一致。

## 4. 明确边界声明

本次仅完成 `dsbit_admin.schema_migrations` 三条补登记记录的单事务写入，未执行：

- 未重跑 `0004A`、`0005`、`0004B` 或任何迁移 SQL；未执行任何业务 DDL。
- 未修改 `products`、`product_identities`、`documents`、`document_versions`、`product_documents`、`audit_events` 等业务数据或结构。
- 未修改基线库 `dsbit_admin_local`、生产库或预发库。
- 未创建/配置 `dsbit_business_read`，未调整 ACL、数据库角色或连接配置，未设置或验证 `DSBIT_V1_READ_DATABASE_URL`。
- 未修改 Ds Bit 或 Morrishk 业务源码，未修改 OAuth/Keycloak/JWKS/Client/Scope/Secret。
- 未上传 PDF、触发解析或修改 Parser Run、Artifact、Evidence、Review、Formal。
- 未部署、外部暴露或远程 Push/Merge 业务源码仓库。
- 未执行 `S1-C`、`S1-D` 或 `S2～S5`。

## 5. 交付物

- `00_OWNER_AUTHORIZATION_RECORD.md`
- `01_target_database_role_check.txt`
- `02_schema_migrations_before.json`
- `03_migration_sql_hash_verification.json`
- `04_applied_migration_evidence_check.md`
- `05_pre_registration_schema_verification.json`
- `06_ledger_insert_transaction_log.txt`
- `06_ledger_insert_result.json`
- `07_schema_migrations_after.json`
- `08_database_structure_unchanged_verification.json`
- `09_execution_boundary_report.md`
- `10_SHA256SUMS.txt`
- `REVIEW_REQUEST.md`
- 支持脚本与只读指纹/基线证据：`s1_lr_a_db_precheck.py`、`s1_lr_a_evidence_check.py`、`s1b2_fingerprint.py`、`s1_lr_b_register.py`、`s1_lr_b_after_check.py`、`s1_lr_b_verify_unchanged.py`、`pre_fingerprint.json`、`post_fingerprint.json`、`pre_baseline_untouched_readonly_check.txt`、`post_baseline_untouched_readonly_check.txt`

## 6. 结论

- S1-LR-B 单事务登记执行成功：恰好插入三条授权记录并已 `COMMIT`。
- S1-LR-C 只读复验通过：登记状态正确，结构与业务数据未变化，基线库未修改。
- 执行状态：**`COMPLETED_PENDING_OWNER_REVIEW`**。
- Owner 接受状态：**`PENDING`**；等待 Owner/独立复核。
