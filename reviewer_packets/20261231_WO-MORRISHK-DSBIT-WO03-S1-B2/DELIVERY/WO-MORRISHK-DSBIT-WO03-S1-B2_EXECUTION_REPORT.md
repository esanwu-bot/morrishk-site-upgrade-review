# WO-MORRISHK-DSBIT-WO03-S1-B2 执行报告
## 隔离测试库 PBK NOT NULL 强制约束实施

- 工单编号：`WO-MORRISHK-DSBIT-WO03-S1-B2`
- 执行日期：2026-12-31（Asia/Shanghai）
- 执行依据：Owner 2026-12-31 正式确认选项 A 并授予 `S1-B2 = GRANTED`；Owner 授权记录见 `00_OWNER_AUTHORIZATION_RECORD.md`
- 当前执行结论：`COMPLETED_PENDING_OWNER_REVIEW`（不自行登记 Owner 接受）
- 当前授权状态：`S1-C`、`S1-D`、`S2～S5` 保持 `NOT_GRANTED`

## 1. 执行环境与边界

| 项目 | 记录 |
|---|---|
| 主机/实例 | 本机 PostgreSQL 16.10，`127.0.0.1:5432`（`postgresql-x64-16`） |
| 隔离测试库 | `dsbit_wo03_s1b1_test`（执行前检查确认目标严格匹配） |
| 执行角色 | `dsbit_wo03_s1b1_owner`（执行前检查确认角色严格匹配） |
| 固定 SQL | `0004B_s1_pbk_enforce.sql`，SHA-256 `582cb4f0f800164ac1e83b88b880ce82c5f465a5276e9d3944ba5f643103c665`（工作树与交付副本一致） |
| rollback 脚本 | `0004B_s1_pbk_enforce.rollback.sql`，SHA-256 `6d11723a06f9dfb8d55eb2f956fc2b50008ef4d22fcaa0ef5fd2bda4b85f5f7e`；保持无条件 fail-closed，本阶段未执行 |
| 源码基线 | 实现 worktree `E:\workspace\.scratch\dsbit-admin-wo03-s1a`，HEAD `35a8e8c6fe96869fb3b886d0abaa67945f903160`，工作区干净 |
| 基线库边界 | `dsbit_admin_local` 仅作只读元数据核对；`s1_columns_present=0`，基线 `schema_migrations` 仍为 2 行，未修改 |
| 迁移登记表边界 | `dsbit_admin.schema_migrations` 执行前后均为 0 行；未执行任何 INSERT/UPDATE/DELETE；迁移登记另立独立工单 |

## 2. 执行结果总览

| 顺序 | 步骤 | 结果 | 证据 |
|---|---|---|---|
| 1 | 目标数据库/角色核验 | `dsbit_wo03_s1b1_test` / `dsbit_wo03_s1b1_owner`；`is_nullable=YES`、PBK `3/0 null/3 distinct`、`schema_migrations=0`、`dsbit_business_read` 不存在 | `02_target_database_role_check.txt` |
| 2 | SQL 哈希核对 | 工作树与交付副本均匹配固定哈希 `582cb4f0…` | `03_0004B_sql_hash_check.txt` |
| 3 | 只读 preflight | `ok=true`；PBK `NULL=0 / duplicate=0 / invalid=0`；触发器/约束/索引有效；`schema_migrations=0`；无失败项 | `01_preflight_before_0004B.json` |
| 4 | 既有 preflight 工具复核 | `phase=pre_b`，`ok=true`，`violations=[]` | `00_preflight_tool_pre_0004B.json` |
| 5 | 迁移门禁 | `allowed=true`，`applied_phases=["0004-A","DATA-01"]`，`requested_phase="0004-B"`，`reasons=[]` | `00_gate_s1b2_result.json` |
| 6 | 执行 `0004B_s1_pbk_enforce.sql` | `psql` 返回 `BEGIN` / `DO` / `ALTER TABLE` / `COMMENT` / `COMMIT`，退出码 0 | `03_0004B_execute_log.txt` |
| 7 | PBK NOT NULL 终检 | `is_nullable=NO`；3 个产品 PBK `0 NULL / 0 duplicate / 0 invalid`，与迁移前逐项一致；旧 identity PBK 未变、未复制 | `04_pbk_not_null_verification.json`（9/9 检查通过） |
| 8 | 约束/索引/触发器核验 | PBK 格式 CHECK、部分唯一索引、不可变/INSERT 必填触发器、`data_version`、五值状态 CHECK / `is_archived`、软 unlink 结构、active 部分唯一索引、RESTRICT 外键均保留有效 | `05_constraint_index_trigger_verification.json`（19/19 检查通过） |
| 9 | 真实 PostgreSQL 专项验证（适配 0004B 后状态） | **48/48 通过**，`checks_failed=0`；含 NOT NULL 后旧路径拒绝、触发器/约束、嵌套 savepoint 与并发 `data_version` 验证 | `06_s1_post_b2_validation.json` |
| 10 | 密码学指纹对比 | catalog 哈希按预期改变：`2efcbbb5654ed4e264cc42adabc89465913dd00b57c2744cc15e30e3275901eb` → `ae05f1f73c2e3ad8df531bca8eadba5b3177a42c182368676b4b17c9025a062a`；data 哈希前后一致：`7864917f58436fff20ccfdd2e11032b3fb86670046fcbc2579e0114296464000` | `07_catalog_data_fingerprint.txt` |
| 11 | 迁移后快照与状态 | `FINAL_SNAPSHOT_after_S1B2.sql`（SHA-256 `f8a6c68af4d81758b2ce65a6942ccc1193f544cc07b1fe729e80cafd71860f09`）；`FINAL_SCHEMA_ONLY_after_S1B2.sql`（SHA-256 `11fa3fa3eead2ec7dd770ac08882ec5134cbaea788a529e396455c5598f57fb1`）；最终 `schema_migrations=0`、`dsbit_business_read=0` | `07_final_dump_hashes.txt`、`10_final_isolated_readonly_state.txt` |
| 12 | S1 非数据库回归复跑 | 六个 `test_wo03_s1_*.py` 文件重跑：**31 passed**，1 个第三方 Starlette/httpx 弃用 warning | `13_pytest_s1_suite.txt` |

## 3. 数据与结构不变量

- 合成 fixture 计数保持：products 3、product_identities 2、documents 5、document_versions 7、product_documents 3、audit_events 8、schema_migrations 0。
- 既有 3 个合成产品 PBK 保持原值：`prd_70CR45WRW9809AKBNXXH94VNJW`、`prd_54KHP3MFPDEEC3QX68GZDWC8ZK`、`prd_6MSW9G2H9TB124ZG65YRWJN3MB`。
- 两个旧 identity PBK 保持未变且未复制到 products 规范列；迁移后验证只读比对通过。
- 全部 48 项真实 PostgreSQL 专项验证在回滚探针事务内完成，验证结束后无测试临时行残留（`final_counts` 与 `10_final_isolated_readonly_state.txt` 一致）。

## 4. 边界与未执行事项

1. **未写入 `schema_migrations`**：按 Owner 选项 A 与最终授权，执行前后 `schema_migrations` 均为 0 行；未通过写迁移表或重跑 `0004A`/`0005` 补登记。
2. **未创建/配置/测试 `dsbit_business_read` 或 ACL**：隔离库角色查询仅存在 `dsbit_wo03_s1b1_owner`；未设置 `DSBIT_V1_READ_DATABASE_URL`（`False`）；S1-C 未启动。
3. **未修改基线/生产/预发**：`dsbit_admin_local` 只读查询确认无 S1 新列（`s1_columns_present=0`），基线迁移表仍为既有 2 行；未对基线执行任何 DDL/DML。
4. **未修改源码/SQL**：源码 HEAD 保持 `35a8e8c…`，工作区干净；未修改已验收 S1-A 代码或 SQL 基线。
5. **未执行 rollback 脚本**：本阶段无迁移失败，未调用任何 rollback；三个 rollback 继续无条件 fail-closed，未执行结构回退、未恢复快照、未删除/重置 PBK 或保护结构。
6. **未执行后续阶段**：`S1-C`、`S1-D`、`S2～S5` 未启动，保持 `NOT_GRANTED`。
7. **披露：通用 Admin PostgreSQL 集成测试未执行**。既有 `dsbit_admin/db.py` 的 `validate_admin_database_url()` 硬编码仅接受 `dsbit_admin_local`，在不修改已验收代码的前提下无法以隔离库运行；本阶段以 48 项真实 PostgreSQL 专项验证覆盖 S1 收紧后行为，不将专项验证表述为全部通用集成测试通过。

## 5. 交付物

必需交付物均位于本交付目录：

- `01_preflight_before_0004B.json`
- `02_target_database_role_check.txt`
- `03_0004B_execute_log.txt`
- `04_pbk_not_null_verification.json`
- `05_constraint_index_trigger_verification.json`
- `06_s1_post_b2_validation.json`
- `07_catalog_data_fingerprint.txt`
- `08_execution_boundary_report.md`
- `09_SHA256SUMS.txt`
- `REVIEW_REQUEST.md`

其余支持证据：`00_*` 迁移前快照、工具 preflight 与门禁；`07_*` 迁移后快照/指纹/最终 dump 哈希；`09_*` env/git 边界；`10_*` 基线只读与最终状态；`13_pytest_s1_suite.txt`；SQL 与辅助脚本；`FINAL_SNAPSHOT_after_S1B2.sql`、`FINAL_SCHEMA_ONLY_after_S1B2.sql`；`ref_s1b1_backfill_report.json`。

## 6. 结论

在 Owner 授权的 S1-B2 范围内，`0004B_s1_pbk_enforce.sql` 已成功执行，`products.product_business_key` 已由 nullable 收紧为 `NOT NULL`，既有 PBK、保护结构、数据内容与隔离环境边界均保持符合要求，迁移登记表未写入。提交 Owner 复核，执行完成状态为 `COMPLETED_PENDING_OWNER_REVIEW`，Owner 接受状态保持 `PENDING`。
