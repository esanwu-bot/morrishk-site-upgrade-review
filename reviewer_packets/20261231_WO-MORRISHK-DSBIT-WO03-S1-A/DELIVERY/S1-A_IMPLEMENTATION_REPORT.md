# WO-MORRISHK-DSBIT-WO03-S1-A 实施报告（R2 小范围修正）

## 1. 工单与基线

| 字段 | 内容 |
|---|---|
| 工单编号 | `WO-MORRISHK-DSBIT-WO03-S1-A` |
| 所属工单 | `WO-MORRISHK-DSBIT-WO03`（关联 xgPmSys `WO-20261230-0003` / ID 43） |
| 授权状态 | `GRANTED`（Owner 授权日期 2026-12-30；仅 S1-A 限定范围） |
| 技术方案基线 | S1 R1，commit `316bd8ecaea396646564a29e55ce8932a39ef7e1` |
| 合同基线 | R03，commit `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`，`OWNER_FROZEN` |
| 实施基线 | Ds Bit Admin commit `a97fda181a38a502976a3ec544e56c78bbaff1d2`，分支 `feat/wo-admin-parser-run-review-01` |
| 实施 worktree | `E:\workspace\.scratch\dsbit-admin-wo03-s1a`（独立 worktree） |
| 实施分支 | `feat/wo-morrishk-dsbit-wo03-s1a` |
| R1 本地提交 | `a9ed788c1ea46af8f203140715a7cb58eb2de5a9` |
| R2 本地提交（当前） | `69237f892211a1ed3936ebff4049fc19244018b3` |
| 工作区状态 | 干净（见 `S1-A_GIT_STATUS.txt` 为空） |
| 本工单交付状态 | `COMPLETED_PENDING_OWNER_REVIEW`（未自行标记 Owner 已接受） |
| S1-B1/S1-B2/S1-C/S1-D/S2～S5 | 全部保持 `NOT_GRANTED` |
| C-02 | 保持待确认，不映射非 CONFIRMED 身份状态 |

## 1.1 R2 修正范围与 Owner 复核意见响应

R2 只处理 Owner 指出的两项实现问题，不重开 S1-A 范围，不改合同、技术方案、迁移 SQL 或基线文件：

| Owner 复核意见 | R2 处理 | 证据 |
|---|---|---|
| 写响应 DTO 事务时序：在 flush 前构造响应 DTO 会返回旧 `data_version/updated_at` | `AggregateVersionTracker` 增加 pending/flushed 状态，flush 幂等且同产品已 flush 后不重复记录；`InMemoryAdminStore` 与 `PostgresAdminStore` 新增事务内 `flush_data_versions()`（对活跃 tracker 栈取 pending 并集，按 `product_id` 排序各 bump 一次并标记已 flush）；最外层退出复用该逻辑，已 flush 不再二次递增，回滚仍恢复快照。`AdminService` 增加 `_flush_pending_data_versions()`，在 `product_detail()` 开头以及文档/任务写响应投影前调用，使响应 DTO 从事务内最终状态构造 | `data_version.py`、`store.py`、`postgres_store.py`、`service.py`；`test_wo03_s1_data_version.py` 新增内存事务 flush/回滚测试和 HTTP 写响应与紧随 GET 的 `data_version/updated_at` 一致性测试（PATCH、身份提交/确认、关联、解除、重链、生命周期动作） |
| `S1-SRC-07` 只读仓储部分实现，需明确代码边界 | 补写实际 PostgreSQL 只读适配器 `business_read/postgres_reader.py`：`PostgresCatalogReader` 通过注入的 `ReadOnlyConnectionProvider` 获取连接，每条读取先执行 `SET TRANSACTION READ ONLY`，按显式列白名单 SELECT（产品、身份、关联、文档、版本），文档与版本共享同一 READ ONLY 事务；身份查询不读取旧 `product_identities.product_business_key`。同时 `repository.py` 静态边界声明增加 `postgres_reader_code_compiled=true / postgres_reader_db_verified=false` | `business_read/postgres_reader.py`、`business_read/repository.py`；`business_read/test_readonly_catalog_reader.py` 用假 provider/connection 验证 READ ONLY 首语句、显式列白名单、参数化条件、文档/版本同一连接及模型校验；真实 PostgreSQL 只读查询仍 `NOT_EXECUTED` |

**边界说明**：R2 未连接数据库、未执行任何 SQL 迁移/回滚、未创建/配置/测试 `dsbit_business_read`、未设置 `DSBIT_V1_READ_DATABASE_URL`、未修改任何真实配置或环境；只做本地代码修改、无数据库测试、本地 Git commit 和重新生成交付包。

## 2. 实施摘要（含 R1 主体与 R2 修正）

- **PBK**：`product_key.py`（`prd_` + 26 位大写 Crockford Base32，128-bit MSB-first 固定宽度，高位补 2 个零位；CSPRNG，不派生、不可变）；`create_product` 在创建事务生成 PBK；`store`/`postgres_store` 拒绝修改或清空已分配 PBK；旧 `product_identities.product_business_key` 不再写入/回退读取/输出。
- **data_version**：新增 `AggregateVersionTracker` 与 `products.data_version` 列/模型字段；每个事务按产品去重、排序、每产品原子 `+1` 一次；R2 新增事务内显式 flush，使写响应 DTO 使用 flush 后最终状态，同时保持外层退出不重复递增、失败回滚不产生已提交递增。
- **版本与归档**：`DocumentVersionState` 五值，新增独立 `is_archived`；`archive_document_version` 与状态变更/当前指针语义：`VALID` 显式选择当前指针，`WITHDRAWN/INVALIDATED` 清空指针且不自动提升旧版本；归档为独立属性；HTTP 旧值 `ARCHIVED` 路由到归档方法而不写入 `version_state`。
- **关联历史**：`product_documents` 软 unlink 三字段（`unlinked_at/unlinked_by/unlink_reason`），解除后不可修改/恢复；重新关联插入新 `link_id`；active 三元组与单 active PRIMARY 约束；关联解除保留历史，不进入 WO-03 Business API。
- **内部只读服务层**：`dsbit_admin.business_read` 保持不挂 HTTP 路由、不对外暴露；四接口（产品目录/详情/文档/版本）；三闸门可见性（L6 + SYNCED + CONFIRMED active）、不可见统一 403(b)、隐藏对象不泄露总数、Admin 版本历史仅独立 allowlist、unlink 关联历史不进入 Business API；JSONL 审计具备权限、锁、append+fsync、哈希链/HMAC、轮转与 fail-closed（非生产 WORM）。
- **S1-SRC-07 只读仓储**：`ReadOnlyCatalogRepository`/`StoreCatalogReader` 保留注入式只读适配器；R2 新增 `PostgresCatalogReader` 实际 PostgreSQL 显式列 SELECT + READ ONLY 实现（仅代码编制与假连接测试，未连接数据库执行）。
- **工具**：`tools/wo03_s1_preflight.py`、`wo03_s1_backfill_pbk.py`、`wo03_s1_reconcile_versions.py`（P1 精确定位规则）、`wo03_s1_audit_verify.py`、`wo03_s1_migration_gate.py`；默认 dry-run，不连接数据库执行任何操作。
- **SQL 编制（未执行，R2 未改）**：`0004A_s1_pbk_expand.sql`、`0005_s1_version_link_foundation.sql`、`0004B_s1_pbk_enforce.sql` 及各自 `.rollback.sql`；未修改 `0002/0003`。
- **配置/文档**：`business_read/config.py` 强制只读角色 `dsbit_business_read` 与高熵密钥/allowlist/重复/共享 Client fail-closed；`AdminSettings` 增加默认关闭的 S1 工具开关；`admin/docs/WO03_S1_RUNBOOK.md` 及 `admin/README.md` S1-A 说明。
- **测试（R2 提交后复跑）**：S1 无数据库测试 50 个通过（R1 44 个 + R2 新增 6 个：2 个 DTO/事务 flush 测试 + 4 个只读适配器假连接测试）；全量非 PostgreSQL 测试 144 个通过、0 failed、退出码 0（11 个名称含 postgres 的既有数据库集成测试被 `-k "not postgres"` 排除，全部标记 `NOT_EXECUTED`）。详见 `S1-A_TEST_REPORT.md`。

## 3. 授权边界遵守情况

**已遵守的限制（R1 与 R2 均遵守）**：

- 未连接任何数据库；未执行 psql、PostgreSQL DDL/DML、PBK 回填、迁移/回滚脚本、ACL 或角色创建。
- 未创建、配置或调用 `dsbit_business_read`；未设置或验证 `DSBIT_V1_READ_DATABASE_URL`。
- 未访问或修改 `dsbit_admin_local`、生产/预发或基线数据库。
- 未修改 `src/icpdf/api/`、Morrishk foundation/rev1、`0002/0003` 迁移、R03 冻结合同。
- 未配置真实 Keycloak/OAuth/Realm/Client/Scope/Token/密钥/正式 allowlist；未启动对外服务、部署、外部网络暴露、远程 Git Push/Merge/Deploy。
- 仅本地分支提交（R1 `a9ed788...`、R2 `69237f8...`）；工作区干净；R2 未新增数据库依赖测试执行。

## 4. 逐项变更映射

逐项映射、实现状态、测试状态、数据库依赖与本阶段是否实际执行见 `S1-A_CHANGE_MATRIX.md`。摘要：

- R1 变更清单中源码/配置/工具/文档类（S1-SRC-01..26 适用项）均已编制并通过无数据库验证或静态验证；`S1-SRC-07` 在 R2 已补齐实际 PostgreSQL 显式列 SELECT/READ ONLY 代码（假连接测试通过，真实 DB 验证 `NOT_EXECUTED`）。
- R1 数据库类（S1-DB-01A/01B/02/03/04/06）仅编制 SQL 并通过静态结构测试；R2 未改 SQL；`S1-DB-05`（只读角色/ACL）不在 S1-A，保持未实施（S1-C）。
- R1 数据类（S1-DATA-01..05）仅编制工具/规则并做内存/dry-run 模拟；任何真实数据库操作 `NOT_EXECUTED`。
- R1 测试类中纯单元/内存/静态测试已执行并通过；S1-TEST-09 在 R2 扩充事务 flush 与响应/GET 一致性验证；数据库依赖部分统一标记 `NOT_EXECUTED`。

## 5. 验收标准对照

| 验收项 | 状态 | 说明 |
|---|---|---|
| 基线/工作区状态记录 | 已完成 | 分支 `feat/wo-morrishk-dsbit-wo03-s1a`，R1 `a9ed788...` + R2 `69237f8...`，工作区干净 |
| R1 变更清单逐项映射 | 已完成 | 见 `S1-A_CHANGE_MATRIX.md`；`S1-SRC-07` 已注明代码完成边界 |
| PBK 0/最大值/非法/非规范输入测试 | 已完成（无 DB） | `test_wo03_s1_product_key.py` |
| PBK 创建/不可变单测 + 存储拒绝修改清空 | 已完成（内存） | `test_wo03_s1_product_key.py` / `test_wo03_s1_data_version.py` |
| data_version 事务语义测试 | 已完成（内存） | `test_wo03_s1_data_version.py`（tracker 去重/排序/flush 幂等/回滚/多写路径；R2 新增显式 flush 与响应 DTO/GET 一致） |
| 三闸门可见性与隐藏策略测试 | 已完成（无 DB） | `tests/business_read/test_visibility.py` / `test_service.py` |
| 非 CONFIRMED 不映射测试 | 已完成 | `test_auth_policy.py` |
| ARCHIVED 恢复 P1 正向/停止测试 | 已完成（无 DB） | `test_wo03_s1_version_model.py`（加 SQL 静态检查） |
| 版本历史与 unlink 历史 P2 边界测试 | 已完成 | `test_wo03_s1_version_model.py` / `test_service.py` / `test_visibility.py` |
| 当前指针异常 fail-closed 测试 | 已完成 | `test_wo03_s1_version_model.py` / `test_service.py` |
| 迁移/回滚 SQL 编制与静态检查 | 已完成（仅静态；未执行） | `test_wo03_s1_migration.py`；详见 SQL/回滚边界审查 |
| 不可逆 PBK / 审计证据保护规则 | 已落实在 SQL 门禁与文档；未执行验证 | 见 `S1-A_ROLLBACK_BOUNDARY_REVIEW.md` |
| 无数据库测试原始结果 | 已提供 | `S1-A_TEST_RAW_PYTEST_NON_DB.txt` 144 passed / 0 failed；`S1-A_TEST_RAW_PYTEST_NEW_TESTS.txt` 50 passed / 0 failed |
| 数据库集成/ACL/真实认证测试标记 NOT_EXECUTED | 已完成 | 见 `S1-A_TEST_REPORT.md` / `S1-A_CHANGE_MATRIX.md` |
| 无越权数据库连接/DDL/DML/ACL/真实环境变更 | 已遵守 | 无数据库命令、无角色 SQL、无真实配置写入 |
| 本地 Git 提交与 SHA-256 清单 | 已完成 | R1 `a9ed788...` + R2 `69237f8...`；`SHA256SUMS` 及 `S1-A_SHA256_RECOMPUTE.txt` 已按 R2 交付文件重新生成 |
| 工作区干净、交付包可复核 | 已完成 | 见 `S1-A_GIT_STATUS.txt`、`S1-A_SOURCE_DIFF.patch` 及交付包文件 |

## 6. 已知限制与后续归属

详见 `S1-A_REMAINING_GAPS.md`。主要未完成/未验证项：

- 全部真实 PostgreSQL、DDL、触发器、ACL、迁移/回滚执行测试：`NOT_EXECUTED`（归属 S1-B1/S1-B2/S1-C）。
- `PostgresCatalogReader` 与 `PostgresAdminStore.transaction()/flush_data_versions()` 已编制并完成假连接/内存/mock 验证，但未在真实 PostgreSQL 解析 SQL、验证角色权限、事务隔离、锁或只读连接行为；归 S1-B1/S1-C。
- R2 修正只覆盖业务层写响应 DTO 投影顺序和只读适配器代码；真实 HTTP/PostgreSQL 写路径端到端往返（写响应与后续 GET 的持久化值一致）仍须 S1-B1 隔离库验证。
- C-02 决策待 Owner 确认；当前仅实现 CONFIRMED→双 CONFIRMED。
- 生产 WORM/SIEM、真实 Keycloak/OAuth、正式角色/配置/部署、源仓库 Push/Merge 均未做，也不在 S1-A 授权内。
- `admin/src/dsbit_admin/app.js` 旧 UI 文案未在 S1-A 范围内调整；不影响本地 API/领域实现，建议前端/管理页工作在获授权后同步。

## 7. 结论

S1-A 授权范围内本地代码、脚本编制与无数据库测试已完成；R2 已按 Owner 复核意见修正写响应 DTO 事务时序，并补齐 `S1-SRC-07` PostgreSQL 显式列 SELECT/READ ONLY 查询代码（仅编制与假连接测试，未连接数据库执行）。当前状态保持 `COMPLETED_PENDING_OWNER_REVIEW`，等待 Owner 复核后决定是否授权 S1-B1；本报告不构成 Owner 接受或后续实施授权。
