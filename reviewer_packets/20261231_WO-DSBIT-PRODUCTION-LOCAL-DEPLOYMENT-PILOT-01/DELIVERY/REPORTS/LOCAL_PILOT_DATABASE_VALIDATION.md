# LOCAL_PILOT_DATABASE_VALIDATION

- 工单：WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 v1.0
- 阶段：L1 数据库初始化与迁移验证
- 证据文件：`pilot_bootstrap_summary.json`、`pilot_database_verification.json`、`pilot_final_state` 查询记录（见执行日志）
- 结论：通过（试点库结构、迁移、约束、权限验证全部通过；与已接受 S1-B1 基线结构完全一致）

## 1. 实际数据库

| 项目 | 值 |
|---|---|
| 数据库名 | `dsbit_production_pilot_local` |
| 所有者 | `dsbit_admin_owner`（NOLOGIN） |
| PostgreSQL 版本 | 16.10 |
| 编码 / Collate / Ctype | UTF8 / C / C |
| 数据库大小（验证时） | 10,539,491 bytes（约 10 MB）；最终数据写入后 10,703,331 bytes |
| 用途标识 | 仅本地生产试点/本地合成测试数据，非生产业务数据 |

已确认未修改 `dsbit_admin_local`、`dsbit_wo03_s1b1_test` 及其他历史隔离库；未连接或写入任何生产库。

## 2. 迁移来源与 Ledger 状态

- 基础迁移 `0001` 来自已接受 Layer1 审核包原文件，复制后逐字节一致：
  - 源：`...\20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-DB-INFRASTRUCTURE\migration\0001_dsbit_admin_schema.sql`
  - 本分支：`admin/migrations/0001_dsbit_admin_schema.sql`
  - SHA-256：`4ef9f76d9bd67d9c630e139723e9362426bf8022b7d82a091b3fe434dcbeb126`
- 按已接受 Layer1 设计，`0001` 不写入 `schema_migrations` ledger 行。
- 迁移以 `dsbit_admin_owner` 身份在 `dsbit_production_pilot_local` 内执行；ledger 记录如下（`applied_by=dsbit_admin_owner`）：

| version | 描述（摘要） | applied_at |
|---|---|---|
| `0002_pdf_pipeline_artifacts` | document_artifacts、v_artifact_trace、TEST_FIXTURE_UNVERIFIED_PROVENANCE | 2026-12-31 17:38:25.09+08 |
| `0003_parser_run_review` | parser run lifecycle/run_metadata、多 Run artifact 来源唯一、append-only artifact_reviews | 2026-12-31 17:38:25.49+08 |
| `0004A_s1_pbk_expand` | S1 PBK expand migration | 2026-12-31 17:38:26.14+08 |
| `0004B_s1_pbk_enforce` | S1 PBK NOT NULL enforcement | 2026-12-31 17:38:26.58+08 |
| `0005_s1_version_link_foundation` | S1 version link foundation | 2026-12-31 17:38:26.42+08 |

### 实施过程披露（如实记录）

1. 首次运行 `bootstrap_local_pilot.py` 时，`_psql_file` 将含空格的 keyword conninfo 放在 psql 第一个位置参数而非 `-d`，导致后续 `-v ON_ERROR_STOP=1` 等选项未被 psql 按预期解析、`0001` 未执行，随后 `0004A` 登记 ledger 时因 `schema_migrations` 不存在而失败停止；数据库和两个试点角色已在该次尝试中创建。
2. 修正 `_psql_file` 为 `psql -w -d <conninfo> -v ON_ERROR_STOP=1 -X -q ...` 后，手动以 `SET ROLE dsbit_admin_owner` 在试点库内执行 `0001`，再以 `--allow-existing` 完成 `0002`、`0003`、`0004A`、`0005`、`0004B` 与 ledger 登记。
3. 因此 `pilot_bootstrap_summary.json` 中 `database_created=false`、`roles_reused` 反映第二次运行状态；实际数据库与角色是在首次失败尝试时创建的。所有操作均限定在 `dsbit_production_pilot_local`。

## 3. 结构与已接受基线对比

`verify_pilot_database.py` 连接本地 PostgreSQL，对比试点库与已接受 S1-B1 基线库 `dsbit_wo03_s1b1_test` 的结构快照：

| 结构对象 | 试点库 | 基线库 | 差异 |
|---|---:|---:|---|
| columns | 290 | 290 | 无 |
| constraints | 127 | 127 | 无 |
| indexes | 61 | 61 | 无 |
| triggers | 3 | 3 | 无 |
| views | 3 | 3 | 无 |

`baseline_schema_compare.equal = true`，`diffs = {}`。

## 4. 业务约束与模型验证结果

验证脚本 `passed=true`，`failures=[]`，主要检查：

| 验证项 | 结果 |
|---|---|
| products 含 `product_business_key`、`data_version` | 通过（2 列检查） |
| PBK NOT NULL 约束 | 通过 |
| PBK 格式违规行数 | 0 |
| PBK 重复分组数 | 0 |
| `data_version` CHECK（>=1）及违规行数 | 通过，违规 0 |
| PBK 格式约束/触发器存在 | 通过（应用层 store 与约束共同保证） |
| `document_artifacts` 六类 Artifact 类型 CHECK | 通过 |
| `document_artifacts` 必需列（14 列） | 通过 |
| `parser_runs` 必需列（10 列） | 通过 |
| `document_versions` 的 `is_archived`、`current_parser_run_id` 等关系列 | 通过（2 列检查） |
| `products.data_version` 更新规则 | 无数据库触发器；由已接受 store 在事务内应用层原子递增；端到端中发布时实测 6→7，解析关联产品时 store 按事务递增 |
| `current_version_id` 复合外键 | 存在 `documents_current_version_fk`（document_id, current_version_id → document_versions），不允许跨文档伪造指针；业务不一致态由服务层 fail-closed |

### Artifact 六类与追溯关系

- 六类：`SOURCE_PDF`、`DERIVED_PDF`、`PARSE_JSON`、`PARSE_PARQUET`、`QC_REPORT`、`RUN_MANIFEST`；DB CHECK 与端到端实测一致。
- `DERIVED_PDF` 在已接受 Stage B-1 实现中固定为 `NOT_PRODUCED` 占位，不伪造文件；其 `source_artifact_id` 指向 `SOURCE_PDF` 的 artifact。
- `document_versions.current_parser_run_id` 与 `parser_runs.version_id` 在端到端中一一对应并可追溯；新增 v2 后，v1 进入 `SUPERSEDED`，历史关系保留。

## 5. 角色与最小权限

| 角色 | 属性 | 用途 | 试点库权限 |
|---|---|---|---|
| `dsbit_admin_owner` | 既有，NOLOGIN | 迁移/对象所有者 | 数据库 owner；迁移以 `SET ROLE` 执行 |
| `dsbit_admin_app` | 既有，LOGIN | Admin 本地应用 | 与已接受 Admin 权限保持一致；仅本试点库使用 |
| `dsbit_business_read` | 新建，LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT | Business API 只读 | 仅 CONNECT + schema USAGE + 显式列级 SELECT；**无表级授权**；仅对 7 张业务表列级 SELECT；READ ONLY 事务由连接/reader 发起 |
| `dsbit_parser_local` | 新建，LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT | Parser Worker | CONNECT + schema USAGE；对 `documents`、`document_versions`、`parser_runs`、`document_artifacts`、`evidence_manifests`、`artifact_reviews`、`audit_events` 必要 DML；`products` SELECT/UPDATE、`product_documents`/`product_identities` SELECT；`users` SELECT + 列级 UPDATE（本地测试登录 `save_user` 需要） |

- 试点库已撤销 PUBLIC CONNECT（`REVOKE CONNECT ON DATABASE ... FROM PUBLIC`），仅对上述角色及 owner 授权。
- 所有试点角色均非超级用户、无 CREATEDB/CREATEROLE，且仅限本地回环使用；未向长期运行的 Business API 或 Parser 配置超级用户。
- 角色隔离核查：
  - `dsbit_business_read`、`dsbit_parser_local` 在 `dsbit_admin_local` 与 `dsbit_wo03_s1b1_test` 上 `has_schema_privilege(...,'dsbit_admin','USAGE') = f`；未获得历史库对象权限。
  - 既有 `dsbit_admin_app` 对 `dsbit_admin_local` 原本有 USAGE，本轮未以它修改该历史库。
- 披露：`dsbit_parser_local` 对 `users` 的列级 UPDATE（含 `roles`, `active`, `display_name`, `failed_login_count`, `locked_until`, `created_at`, `username`）是已接受本地测试登录 `PostgresAdminStore.save_user()` 重写自身行所需，仅为本地试点最小补丁；这不构成生产 ACL 设计，生产不得复用此宽列级权限。

## 6. L1 结论

- `LOCAL_PILOT_DATABASE_VALIDATION` 通过：独立试点库、基础迁移来源、迁移 ledger、表/列/索引/约束/视图/触发器、PBK、data_version、六类 Artifact、版本与 Parser Run 关系均已验证，且与已接受 S1-B1 基线结构完全一致。
- 没有基础迁移缺失或需要修改冻结合同的情况；没有需要停止的数据库阻塞。
