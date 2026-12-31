# WO-MORRISHK-DSBIT-WO03-S1-A 实施报告（R3 小范围修正）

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
| R2 本地提交 | `69237f892211a1ed3936ebff4049fc19244018b3` |
| R3 本地提交（当前） | `d2602650246c0455ad6004159d7d78b5a7b511e4` |
| 工作区状态 | 干净（`S1-A_GIT_STATUS.txt` 为空） |
| 本工单交付状态 | `COMPLETED_PENDING_OWNER_REVIEW`（未自行标记 Owner 已接受） |
| S1-B1/S1-B2/S1-C/S1-D/S2～S5 | 全部保持 `NOT_GRANTED` |
| C-02 | 保持待确认，不映射非 CONFIRMED 身份状态 |

## 1.1 R3 修正范围与复核意见响应

R2 审核包提交 `3935eb23ddd4a2844283f6ac516c38ccbf6db2e4` 经复核给出 `NEEDS_REVISION`，指出 F-01、F-02 两项实质问题及两处文档不一致。R3 只处理这些事项，不重开 S1-A 范围、不重开技术方案审核、不修改 R03 合同或 forward 迁移主体设计，也不执行任何数据库操作：

| 复核意见 | R3 处理 | 证据 |
|---|---|---|
| **F-01 回滚脚本违反 v1.1 不可逆边界**：旧 `0004A`/`0005` 回滚脚本条件性删除 PBK 不可变/必填触发器、CHECK/唯一索引、unlink 历史触发器、active 唯一索引、`is_archived` 等 | 将 `admin/migrations/0004A_s1_pbk_expand.rollback.sql` 与 `0005_s1_version_link_foundation.rollback.sql` 重写为无条件 fail-closed：事务内直接 `RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE: ...'`，脚本不含任何 `DROP TRIGGER`/`DROP INDEX`/`DROP COLUMN`/`ALTER TABLE`/`DELETE FROM`；保留全部 PBK/审计/unlink/归档保护结构。同步更新 `test_wo03_s1_migration.py`、`test_wo03_s1_product_key.py`、`test_wo03_s1_product_documents.py` 静态断言 | 两个 rollback SQL；`test_wo03_s1_migration.py`（静态断言 3 个 rollback 均拒绝且无破坏性 DDL）；`test_wo03_s1_product_key.py`、`test_wo03_s1_product_documents.py` |
| **F-01 配套文档**：`S1-A_ROLLBACK_BOUNDARY_REVIEW.md` 仍将旧脚本判定为符合授权边界 | 重写 `S1-A_ROLLBACK_BOUNDARY_REVIEW.md`：撤回 R1/R2 旧结论，逐脚本记录 R3 无条件 fail-closed 行为、无 DDL/DML、保留对象清单及真实执行仍 `NOT_EXECUTED` | `S1-A_ROLLBACK_BOUNDARY_REVIEW.md` |
| **F-02 嵌套事务回滚导致外层 `data_version` 漏增**：内层 flush 后回滚会撤销数据库/内存快照递增，但外层 tracker 的 `flushed` 标记未恢复，外层提交跳过该产品 | `AggregateVersionTracker` 增加 `export_state()`/`restore_state()`；`InMemoryAdminStore.transaction()` 与 `PostgresAdminStore.transaction()` 在进入每一层事务时对全部外层 tracker 保存 `(pending, flushed)` 快照，嵌套事务异常回滚时恢复所有外层 tracker 状态；内层独有产品只存在内层 tracker，内层回滚后不会泄漏到外层。提交成功路径仍合并内层 tracker | `data_version.py`、`store.py`、`postgres_store.py`；`test_wo03_s1_data_version.py` 新增 2 项专项测试（InMemory + 假 PG DB/connection），覆盖“外层记录 A → 内层记录 B 并显式 flush（同时 flush 活跃栈的 A）→ 内层抛异常回滚 → 外层捕获并提交”：最终 A 恰好递增一次、内层独有 B 不变；并覆盖嵌套成功路径只递增一次 |
| **同步文档不一致**：`admin/docs/WO03_S1_RUNBOOK.md` §8 仍写 R1 旧披露“写响应 DTO 在事务退出 flush 前构造” | 更新 §8：说明 R2 事务内 `flush_data_versions()` 与响应投影前调用、写响应与紧随 GET 一致；R3 修复嵌套回滚 tracker 恢复；同时注明真实 PostgreSQL 端到端仍待 S1-B1。补充三个回滚脚本 fail-closed 说明 | `admin/docs/WO03_S1_RUNBOOK.md` §8 |

**边界说明**：R3 未连接数据库、未执行任何 SQL 迁移/回滚、未创建/配置/测试 `dsbit_business_read`、未设置 `DSBIT_V1_READ_DATABASE_URL`、未修改任何真实配置或环境；只做本地代码/测试/文档修改、无数据库测试、本地 Git commit 和重新生成 R3 交付包。R2 已完成的写响应 DTO 事务时序修正与 `PostgresCatalogReader` 代码实现保留不变；其真实 PostgreSQL 验证仍为 `NOT_EXECUTED`。

## 2. 实施摘要（R1 主体 + R2 修正 + R3 修正）

- **PBK**：`product_key.py`（`prd_` + 26 位大写 Crockford Base32，128-bit MSB-first 固定宽度；CSPRNG，不派生、不可变）；`create_product` 在创建事务生成 PBK；`store`/`postgres_store` 拒绝修改或清空已分配 PBK；旧 `product_identities.product_business_key` 不再写入/回退读取/输出。
- **data_version**：`AggregateVersionTracker` 按产品去重、排序、每事务原子 `+1` 一次；R2 增加事务内显式 flush 与响应投影前调用，使写响应 DTO 使用 flush 后最终状态；R3 增加外层 tracker 状态快照/回滚恢复，修复“嵌套层 flush → 嵌套层回滚 → 外层继续提交”时 `flushed` 标记残留导致漏增。单层显式 flush 幂等、外层退出不重复递增、失败回滚不产生已提交递增。
- **版本与归档**：`DocumentVersionState` 五值，独立 `is_archived`；`VALID` 显式选择当前指针，`WITHDRAWN/INVALIDATED` 清空指针且不自动提升旧版本；归档为独立属性；HTTP 旧值 `ARCHIVED` 路由到归档方法而不写入 `version_state`。
- **关联历史**：`product_documents` 软 unlink 三字段；解除后不可修改/恢复；重新关联插入新 `link_id`；active 三元组与单 active PRIMARY 约束；关联解除保留历史，不进入 WO-03 Business API。
- **内部只读服务层**：`dsbit_admin.business_read` 不挂 HTTP 路由、不对外暴露；三闸门可见性（L6 + SYNCED + CONFIRMED active）、隐藏对象统一 403(b)、Admin 版本历史仅独立 allowlist、unlink 关联历史不进入 Business API；JSONL 审计具备权限、锁、append+fsync、哈希链/HMAC、轮转与 fail-closed（非生产 WORM）。
- **S1-SRC-07 只读仓储**：保留注入式只读适配器；R2 新增 `PostgresCatalogReader` 实际 PostgreSQL 显式列 SELECT + `SET TRANSACTION READ ONLY` 代码（仅代码编制与假连接测试，未连接数据库执行）。
- **工具**：`tools/wo03_s1_preflight.py`、`wo03_s1_backfill_pbk.py`、`wo03_s1_reconcile_versions.py`、`wo03_s1_audit_verify.py`、`wo03_s1_migration_gate.py`；默认 dry-run，不连接数据库执行任何操作。
- **SQL 编制（R3 仅改回滚）**：forward `0004A_s1_pbk_expand.sql`、`0005_s1_version_link_foundation.sql`、`0004B_s1_pbk_enforce.sql` 保持 R1 设计；R3 将 `0004A`/`0005` rollback 重写为无条件 fail-closed（`0004B` rollback 已为 fail-closed）；未修改 `0002/0003`。
- **配置/文档**：`business_read/config.py` 强制只读角色/高熵密钥/allowlist fail-closed；`AdminSettings` S1 工具开关默认关闭；`admin/docs/WO03_S1_RUNBOOK.md` 更新 §8，`admin/README.md` 保留 S1-A 说明。
- **测试（R3 提交后复跑）**：全量非 PostgreSQL 测试 **146 passed / 0 failed / 11 deselected**（R2 为 144，新增 F-02 两项专项测试）；S1 专项 **52 passed / 0 failed**（R2 为 50）；R3 定向迁移/版本/PBK/文档静态测试 **22 passed / 0 failed**；`compileall` 通过。被排除的 11 项为既有数据库集成测试，全部 `NOT_EXECUTED`。详见 `S1-A_TEST_REPORT.md` 与原始日志。

## 3. 授权边界遵守情况

**已遵守的限制（R1、R2、R3 均遵守）**：

- 未连接任何数据库；未执行 psql、PostgreSQL DDL/DML、PBK 回填、迁移/回滚脚本、ACL 或角色创建。
- 未创建、配置或调用 `dsbit_business_read`；未设置或验证 `DSBIT_V1_READ_DATABASE_URL`。
- 未访问或修改 `dsbit_admin_local`、生产/预发或基线数据库。
- 未修改 `src/icpdf/api/`、Morrishk foundation/rev1、`0002/0003` 迁移、R03 冻结合同。
- 未配置真实 Keycloak/OAuth/Realm/Client/Scope/Token/密钥/正式 allowlist；未启动对外服务、部署、外部网络暴露、源码仓库远程 Push/Merge/Deploy。
- 仅本地分支提交（R1 `a9ed788...`、R2 `69237f8...`、R3 `d260265...`）；工作区干净；R3 测试均为本地无数据库测试（PostgreSQL store 使用假 `_db`/假连接，不建立真实连接）。
- R3 交付包仅作为审核材料交付；按 Owner 指示后续另行推送到独立审核仓库的 R3 审核分支供 ChatGPT 复核（审核仓库不属于业务源码仓库，不改变业务源码远程 Push 限制）。

## 4. 逐项变更映射

逐项映射、实现状态、测试状态、数据库依赖与本阶段是否实际执行见 `S1-A_CHANGE_MATRIX.md`。摘要：

- R1 变更清单中源码/配置/工具/文档类（S1-SRC-01..26 适用项）均已编制并通过无数据库验证或静态验证；`S1-SRC-07` 在 R2 已补齐实际 PostgreSQL 显式列 SELECT/READ ONLY 代码（假连接测试通过，真实 DB 验证 `NOT_EXECUTED`）。
- R1 数据库类（S1-DB-01A/01B/02/03/04/06）forward SQL 仅编制并通过静态结构测试；R3 将 `0004A`/`0005` 回滚脚本改为 fail-closed，`S1-DB-06` 测试更新；`S1-DB-05`（只读角色/ACL）不在 S1-A，保持未实施（S1-C）。
- R1 数据类（S1-DATA-01..05）仅编制工具/规则并做内存/dry-run 模拟；任何真实数据库操作 `NOT_EXECUTED`。
- R1 测试类中纯单元/内存/静态测试已执行并通过；S1-TEST-09 在 R2 扩充事务 flush 与响应/GET 一致性验证，R3 新增 2 项嵌套 flush/回滚专项测试；数据库依赖部分统一标记 `NOT_EXECUTED`。

## 5. 验收标准对照

| 验收项 | 状态 | 说明 |
|---|---|---|
| 基线/工作区状态记录 | 已完成 | 分支 `feat/wo-morrishk-dsbit-wo03-s1a`，R1 `a9ed788...` + R2 `69237f8...` + R3 `d260265...`，工作区干净 |
| R1 变更清单逐项映射 | 已完成 | 见 `S1-A_CHANGE_MATRIX.md`；`S1-SRC-07` 已注明代码完成边界 |
| PBK 0/最大值/非法/非规范输入测试 | 已完成（无 DB） | `test_wo03_s1_product_key.py` |
| PBK 创建/不可变单测 + 存储拒绝修改清空 | 已完成（内存） | `test_wo03_s1_product_key.py` / `test_wo03_s1_data_version.py` |
| data_version 事务语义测试 | 已完成（内存/假 PG store） | `test_wo03_s1_data_version.py`（tracker 去重/排序/flush 幂等/回滚/多写路径；R2 显式 flush 与响应 DTO/GET 一致；R3 嵌套 flush→回滚→外层提交专项） |
| 三闸门可见性与隐藏策略测试 | 已完成（无 DB） | `tests/business_read/test_visibility.py` / `test_service.py` |
| 非 CONFIRMED 不映射测试 | 已完成 | `test_auth_policy.py` |
| ARCHIVED 恢复 P1 正向/停止测试 | 已完成（无 DB） | `test_wo03_s1_version_model.py`（加 SQL 静态检查） |
| 版本历史与 unlink 历史 P2 边界测试 | 已完成 | `test_wo03_s1_version_model.py` / `test_service.py` / `test_visibility.py` |
| 当前指针异常 fail-closed 测试 | 已完成 | `test_wo03_s1_version_model.py` / `test_service.py` |
| 迁移/回滚 SQL 编制与静态检查 | 已完成（仅静态；未执行） | `test_wo03_s1_migration.py`；回滚为 fail-closed，详见 SQL/回滚边界审查 |
| 不可逆 PBK / 审计证据保护规则 | 已落实在 SQL 门禁与文档；未执行验证 | 见 `S1-A_ROLLBACK_BOUNDARY_REVIEW.md` |
| 无数据库测试原始结果 | 已提供 | `S1-A_TEST_RAW_PYTEST_NON_DB.txt` **146 passed / 0 failed**；`S1-A_TEST_RAW_PYTEST_NEW_TESTS.txt` **52 passed / 0 failed**；`S1-A_TEST_RAW_PYTEST_R3_TARGETED.txt` **22 passed / 0 failed** |
| 数据库集成/ACL/真实认证测试标记 NOT_EXECUTED | 已完成 | 见 `S1-A_TEST_REPORT.md` / `S1-A_CHANGE_MATRIX.md` |
| 无越权数据库连接/DDL/DML/ACL/真实环境变更 | 已遵守 | 无数据库命令、无角色 SQL、无真实配置写入 |
| 本地 Git 提交与 SHA-256 清单 | 已完成 | R1 `a9ed788...` + R2 `69237f8...` + R3 `d260265...`；`SHA256SUMS` 与 `S1-A_SHA256_RECOMPUTE.txt` 按 R3 交付文件重新生成 |
| 工作区干净、交付包可复核 | 已完成 | 见 `S1-A_GIT_STATUS.txt`、`S1-A_SOURCE_DIFF.patch` 及交付包文件 |

## 6. 已知限制与后续归属

详见 `S1-A_REMAINING_GAPS.md`。主要未完成/未验证项：

- 全部真实 PostgreSQL、DDL、触发器、ACL、迁移/回滚执行测试：`NOT_EXECUTED`（归属 S1-B1/S1-B2/S1-C）；三个回滚脚本按 fail-closed 设计执行时必然拒绝并保留现场，仍属未执行验证。
- `PostgresCatalogReader` 与 `PostgresAdminStore.transaction()/flush_data_versions()` 已编制并完成假连接/内存/mock 验证，包括 R3 嵌套事务回滚 tracker 恢复的假 DB 测试，但未在真实 PostgreSQL 解析 SQL、验证角色权限、事务隔离、savepoint/嵌套事务行为、锁或只读连接行为；归 S1-B1/S1-C。
- R2/R3 修正覆盖业务层写响应 DTO 投影顺序、只读适配器代码与嵌套事务 tracker 状态恢复；真实 HTTP/PostgreSQL 写路径端到端往返（写响应与后续 GET 的持久化值一致）及真实嵌套事务/savepoint 回滚行为仍须 S1-B1 隔离库验证。
- C-02 决策待 Owner 确认；当前仅实现 CONFIRMED→双 CONFIRMED。
- 生产 WORM/SIEM、真实 Keycloak/OAuth、正式角色/配置/部署、业务源仓库 Push/Merge 均未做，也不在 S1-A 授权内。
- `admin/src/dsbit_admin/app.js` 旧 UI 文案未在 S1-A 范围内调整；不影响本地 API/领域实现，建议前端/管理页工作在获授权后同步。

## 7. 结论

S1-A 授权范围内本地代码、脚本编制与无数据库测试等前序交付已完成；R3 按复核意见完成 **F-01**（`0004A`/`0005` 回滚脚本无条件 fail-closed、保留所有 PBK/审计/unlink/归档保护结构并重写回滚边界审查报告）、**F-02**（嵌套事务回滚恢复外层 tracker 状态，内存与假 PG store 专项测试覆盖）及运行手册 §8 文档同步。当前状态保持 `COMPLETED_PENDING_OWNER_REVIEW`，Owner 接受 `PENDING`；等待 Owner/独立复核方审阅 R3 交付包后决定是否接受 S1-A 与是否准备后续授权；本报告不构成 Owner 接受或 `S1-B1`/`S1-B2`/`S1-C`/`S1-D`/`S2～S5` 授权。
