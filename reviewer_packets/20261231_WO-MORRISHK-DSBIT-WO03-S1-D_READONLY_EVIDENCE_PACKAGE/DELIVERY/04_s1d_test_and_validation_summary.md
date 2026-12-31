# S1-D 测试与验证结果汇总（引用既有证据）

> 本文件仅为既有报告摘要，S1-D 整理过程**未重新运行测试、未连接数据库、未执行任何 SQL**。原始日志与哈希以各阶段交付包及本包 `01_s1d_evidence_inventory_and_hash_verification.json` 为准。

## 1. S1-A（本地无数据库代码与测试）

| 检查项 | 结果 | 来源 |
|---|---|---|
| `compileall`（`admin/src`、`admin/tests`） | 通过（退出码 0） | `S1-A_TEST_REPORT.md` §2.1 |
| 全量非 PostgreSQL pytest（R3 提交后） | **146 passed / 0 failed / 11 deselected** | `S1-A_TEST_REPORT.md` §2.2 |
| S1 专项 pytest | **52 passed / 0 failed** | `S1-A_TEST_REPORT.md` §2.3 |
| R3 定向 pytest | **22 passed / 0 failed** | `S1-A_TEST_REPORT.md` §2.4 |
| 数据库依赖测试（11 项既有 PG 集成测试、真实迁移/回滚/触发器/ACL/角色） | S1-A 阶段全部 `NOT_EXECUTED` | `S1-A_TEST_REPORT.md` §3、`S1-A_REMAINING_GAPS.md` §2 |
| R3 修复 | F-01 回滚脚本无条件 fail-closed；F-02 嵌套事务回滚 tracker 恢复；运行手册 §8 同步；后续提交 `35a8e8c` 仅同步运行手册 §5（4 行增删） | `S1-A_IMPLEMENTATION_REPORT.md` §1.1、`S1-A_R3_FOLLOWUP_RUNBOOK_DIFF.patch`、`S1-A_R3_FOLLOWUP_REPORT.md` |
| 工作区状态 | 干净；最终接受提交 `35a8e8c6fe96869fb3b886d0abaa67945f903160` | `S1-A_GIT_STATUS.txt`、核验 JSON |

## 2. S1-B1（隔离库 `dsbit_wo03_s1b1_test` 迁移 0004A/0005 与 PBK 回填）

| 检查项 | 结果 | 来源 |
|---|---|---|
| 隔离库/角色 | PostgreSQL 16.10，`dsbit_wo03_s1b1_test`，`dsbit_wo03_s1b1_owner` | S1-B1 执行报告、S1-C-A 清点 |
| 迁移执行 | `0004A_s1_pbk_expand.sql` 与 `0005_s1_version_link_foundation.sql` 单事务执行成功 | S1-B1 执行报告 |
| 合成 fixture | products=3 / identities=2 / documents=5 / versions=7 / links=3 / audit_events=8 | S1-B1 执行报告、S1-C-A 行数快照 |
| PBK 回填工具 | 3 executed；0 NULL；0 duplicate；0 invalid | S1-B1 报告 |
| 真实 PostgreSQL 验证 | **48/48 通过** | S1-B1 执行报告 |
| S1 无库 pytest | **31 passed / 1 warning**（唯一 warning 为第三方弃用提示） | S1-B1 报告 |
| 回滚脚本实际调用 | 3 个 rollback 均 `exit=3`、`S1_ROLLBACK_REFUSED_IRREVERSIBLE`；调用前后 catalog/data 指纹一致 | S1-B1 报告 |
| 执行结束时状态 | `schema_migrations=0`；`dsbit_business_read` 不存在；基线库未改 | S1-B1 报告 |
| 披露 | 通用 Admin PostgreSQL 集成测试未在隔离库运行（`db.py` 硬编码仅允许 `dsbit_admin_local`）；冲突停止仅 dry-run；回填首次报告阶段触发本地 `AttributeError`（数据已提交，随后只读校验通过，未重跑写入）；`10_failed_checks_scene.txt` 保留真实 PostgreSQL 验证脚本首轮 5 项检查定义错误的原始记录（均在回滚探针事务中、无持久化影响），修正后复跑 48/48 通过 | S1-B1 执行报告 §5 |

## 3. S1-B2（0004B PBK NOT NULL 收紧）

| 检查项 | 结果 | 来源 |
|---|---|---|
| 0004B 脚本 SHA-256 | `582cb4f0f800164ac1e83b88b880ce82c5f465a5276e9d3944ba5f643103c665` | S1-B2 执行报告、审核包 |
| 执行后表结构 | `products.product_business_key` 为 `NOT NULL` | S1-B2 执行报告 |
| PBK 终检 | 9/9 | S1-B2 执行报告 |
| 约束/索引/触发器 | 19/19 | S1-B2 执行报告 |
| 真实 PostgreSQL 验证 | 48/48 | S1-B2 执行报告 |
| S1 无库 pytest | 31 passed / 1 warning（第三方弃用提示） | S1-B2 执行报告 |
| 指纹变化 | catalog `2efcbbb5...` → `ae05f1f7...`（符合 0004B 预期）；data 保持 `7864917f...` | S1-B2 执行报告 |
| 执行结束时状态 | `schema_migrations=0`；`dsbit_business_read` 不存在；未执行 rollback | S1-B2 执行报告 |
| 披露 | 通用 Admin PostgreSQL 集成测试未运行（同 S1-B1 硬编码限制） | S1-B2 执行报告 |

## 4. S1-B2-Ledger Registration（历史迁移补登记）

| 检查项 | 结果 | 来源 |
|---|---|---|
| LR-A 预检 | `PASS_WITH_DISCLOSURE`（独立复核） | `review/20261231-wo-morrishk-dsbit-wo03-s1-b2-lr-a` |
| LR-B 执行 | 单事务登记 3 条：`0004A_s1_pbk_expand`、`0005_s1_version_link_foundation`、`0004B_s1_pbk_enforce`；`applied_by=dsbit_wo03_s1b1_owner`；`applied_at=2026-12-31 08:57:55.228903+08` | `EXECUTION_01` 事务日志与 `07_schema_migrations_after.json` |
| 登记结果 | `schema_migrations` 0 → 3，恰好 3 行，无重复 | LR-C 报告 |
| 提交后结构复验 | `07_schema_migrations_after.json` 15/15；`08_database_structure_unchanged_verification.json` 11/11 | `EXECUTION_01` |
| 数据/结构一致性 | catalog `ae05f1f7...` 前后一致；业务数据（排除迁移表）SHA-256 `e554be21...` 前后一致 | LR-C 报告 |
| 基线库 | `dsbit_admin_local` 保持 `0002`、`0003` 两条，未修改 | LR-C 报告、独立复核记录 |
| 独立复核结论 | `PASS_WITH_DISCLOSURE`（披露：未直接连本机 PG 复核；catalog 指纹未覆盖全部 ACL/角色成员关系） | `INDEPENDENT_REVIEW_RECORD.md` |
| Owner 接受 | `OWNER_ACCEPTED_WITH_DISCLOSURE`，范围仅限 LR-B 三条登记与 LR-C 只读复验 | `OWNER_ACCEPTANCE_RECORD.md` |

## 5. S1-C-A 原始 + 补充 01/02（只读核查）

| 核查项 | 结果 | 来源 |
|---|---|---|
| 原始只读清点 | 目标库 `dsbit_wo03_s1b1_test`，`current_user=dsbit_wo03_s1b1_owner`，`transaction_read_only=on`；4 个 schema；`dsbit_admin` 下 17 表、3 视图、0 sequence、3 函数；`product_read` 不存在 | `04_instance_database_role_inventory_report.md`、`10_s1c_a_precheck_report.md` |
| 对象 ACL / PUBLIC | `dsbit_admin` schema 与表/视图/sequence 无 PUBLIC 授权；`pg_default_acl` 0 行；仅 `owner` 与 `postgres` 有效权限；`PUBLIC` 有数据库级 `CONNECT`、`TEMPORARY`，`public` schema 有 `PUBLIC USAGE` | `10_s1c_a_precheck_report.md` S1C-A-11/12/13/16 |
| 角色状态 | `dsbit_business_read` 不存在；`dsbit_wo03_s1b1_owner` 无 `CREATEROLE`/`SUPERUSER`；实例 21 个角色；无自定义角色成员关系 | `04_instance_database_role_inventory_report.md` §3、S1C-A-19 |
| 五张业务表行数 | products=3、product_identities=2、documents=5、document_versions=7、product_documents=3 | `10_s1c_a_precheck_report.md` S1C-A-07 |
| 列级授权白名单 | 五张表共 66 列；明确排除 `product_identities.product_business_key`；无表级 SELECT；不清理触发器函数 PUBLIC EXECUTE；不改默认 ACL；回滚不使用 `DROP OWNED`/`GRANT EXECUTE ON ALL FUNCTIONS` | 补充 01/02 方案与用户针对性复核 |
| 补充 01：实例 PUBLIC CONNECT | 实例 10 个数据库；9 个生效 PUBLIC CONNECT（8 个非模板 + `template1`）；8 个非模板均有 PUBLIC TEMPORARY；0 个 PUBLIC CREATE；`dsbit_admin_local` 额外显式 `dsbit_admin_app`/`dsbit_admin_ro` CONNECT，未修改 | `02_instance_database_connect_public_acl_report.md` |
| 补充 02：`pg_hba` 认证 | `pg_hba.conf` SHA-256 `26ea6ac3fda1f9c542b2858643a854a716d488fe7eab3c9969d96e0baf0a0658`；生效规则 117/119/121/124/125/126 全 `trust`；无密码来源成功连接目标库；`pg_hba_file_rules` 权限不足；无 `hba_file` 覆盖或 include | `02_pg_hba_auth_rule_readonly_report.md` |
| 文件数量对账 | S1-C-A 原始包 19 个新增；REV1 18 个新增（14 `DELIVERY/` + 4 包根），0 修改；REV2 14 个新增，未修改原提交 | `04_file_count_reconciliation.md`、核验 JSON |
| 针对性复核 | 原始/REV1/REV2 反馈均为 `PASS_WITH_DISCLOSURE`；披露 `PGPASSFILE` 未检查、未通过 `SHOW hba_file` 直接核对路径、`pg_hba_file_rules` 权限不足 | Owner 复核消息、补充 02 报告 |
| 当前边界 | 未创建/修改角色，未执行 GRANT/REVOKE/DDL/DML，未改 `pg_hba`/凭据/连接配置，未连接或修改 `dsbit_admin_local`；`S1-C-B` 维持 `NOT_GRANTED / HELD_AUTH_PRECONDITION` | 补充 01/02 报告、本包边界核验 |
