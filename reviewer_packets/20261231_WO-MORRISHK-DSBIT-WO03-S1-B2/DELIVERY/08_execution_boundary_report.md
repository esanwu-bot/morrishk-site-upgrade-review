# WO-MORRISHK-DSBIT-WO03-S1-B2 执行边界报告

- 执行日期：2026-12-31（Asia/Shanghai）
- 执行结论：`COMPLETED_PENDING_OWNER_REVIEW`（不自行登记 Owner 接受）
- 授权状态：`S1-B2 = GRANTED`（Owner 2026-12-31 确认选项 A 后授予）
- 授权范围：仅在隔离测试库 `dsbit_wo03_s1b1_test` 执行 `0004B_s1_pbk_enforce.sql`、执行前检查、迁移后验证及证据整理。

## 1. 目标与身份边界

| 项目 | 实测值 | 结论 |
|---|---|---|
| 目标数据库 | `dsbit_wo03_s1b1_test` | 符合，非 `dsbit_admin_local` / 生产 / 预发 |
| 执行角色 | `dsbit_wo03_s1b1_owner` | 符合，隔离专用角色 |
| 服务器地址/端口 | `127.0.0.1` / `5432` | 本地隔离实例 |
| PostgreSQL 版本 | `16.10` | 符合既有 S1-B1 隔离环境 |
| `dsbit_business_read` 角色 | 不存在（查询计数 0） | 未创建、未配置、未测试 |
| `DSBIT_V1_READ_DATABASE_URL` | 未设置（`False`） | 未设置、未验证 |
| `schema_migrations` | 0 行（执行前后均为 0） | 未执行任何 INSERT/UPDATE/DELETE |
| 源码基线 | `35a8e8c6fe96869fb3b886d0abaa67945f903160`，工作区干净 | 未修改已验收源码/SQL |

## 2. 已执行与已核对事项

1. 固定 SQL 哈希核对：`0004B_s1_pbk_enforce.sql` 工作树与交付副本均为 `582cb4f0f800164ac1e83b88b880ce82c5f465a5276e9d3944ba5f643103c665`，与申请稿固定基线一致。
2. 只读 preflight：`ok=true`，`failed_checks=[]`；PBK `NULL=0`、重复组 `0`、非法格式 `0`；触发器与关键约束/索引存在且有效；`schema_migrations=0`。
3. 迁移门禁：`allowed=true`，`applied_phases=["0004-A","DATA-01"]`，`requested_phase="0004-B"`，`reasons=[]`。
4. 执行 `0004B_s1_pbk_enforce.sql`：`psql` 输出 `BEGIN` / `DO` / `ALTER TABLE` / `COMMENT` / `COMMIT`，退出码 0，单事务提交。
5. 迁移后验证：
   - `products.product_business_key` 元数据：`is_nullable=NO`、类型 `text`、注释包含 `NOT NULL after 0004-B; never reverted to nullable`。
   - PBK 业务检查：3 个合成产品 `0 NULL / 0 duplicate / 0 invalid`，既有 PBK 值与迁移前逐项一致；旧 identity PBK 保持未变、未复制。
   - 结构检查：`products_pbk_immutable_trg`、`products_pbk_required_on_insert_trg`、`product_documents_unlink_immutable_trg` 均启用；PBK 格式 CHECK、部分唯一索引、`products.data_version`、`document_versions` 五值 CHECK / `is_archived`、软 unlink 字段与 active 部分唯一索引、`documents_current_version_fk` 与 `product_documents` RESTRICT 外键均保留。
   - 真实 PostgreSQL 适配专项验证：**48/48 通过**（涵盖 NOT NULL 迁移后 catalog 预期、旧路径拒绝、触发器/约束、嵌套 savepoint、并发 `data_version` 等）；测试结束后的行计数与迁移前一致（products 3 / product_identities 2 / documents 5 / document_versions 7 / product_documents 3 / audit_events 8 / schema_migrations 0）。
   - 指纹对比：catalog 哈希由 `2efcbbb5…` 变为 `ae05f1f7…`（符合 `NOT NULL` 与注释变更）；data 哈希前后均为 `7864917f…`，数据未改动。
   - S1 六个无数据库回归测试重跑：**31 passed，1 个第三方 Starlette/httpx 弃用 warning**。

## 3. 明确未执行 / 未改变事项

| 边界 | 事实 |
|---|---|
| `schema_migrations` 写入 | **未执行任何写入**；执行前后均为 0 行；未重跑 `0004A` / `0005` |
| `dsbit_admin_local` | 仅进行只读元数据查询；`s1_columns_present=0`，基线 `schema_migrations` 仍为既有 2 行；未执行任何 DDL/DML |
| `dsbit_business_read` / ACL | 未创建、未配置、未授权、未测试；未执行 S1-C 负向测试 |
| OAuth / Keycloak / 配置 | 未修改；未设置 `DSBIT_V1_READ_DATABASE_URL` |
| 业务源码 / 已验收 SQL | 未修改；源码 HEAD 与工作树状态核对见 `09_git_head_and_status.txt` |
| 真实数据 / 指针修复 / Parser 数据 | 未执行；仅使用既有合成 fixture |
| rollback 脚本 | 未执行；`0004B` rollback 脚本保持无条件 `S1_ROLLBACK_REFUSED_IRREVERSIBLE` fail-closed，未做结构回退 |
| 后续阶段 | `S1-C`、`S1-D`、`S2～S5` 未启动，保持 `NOT_GRANTED` |
| 通用 Admin PostgreSQL 集成测试 | 未执行：既有 `validate_admin_database_url()` 硬编码只接受 `dsbit_admin_local`，在未修改已验收代码前提下无法指向隔离库；本阶段以 48 项真实 PostgreSQL 专项验证覆盖 S1 行为，作为披露保留 |

## 4. 结论

S1-B2 在授权范围内完成 `0004B` 迁移与验证，未发现失败或越界写入；可提交 Owner 复核。执行完成状态为 `COMPLETED_PENDING_OWNER_REVIEW`，Owner 接受状态保持 `PENDING`。
