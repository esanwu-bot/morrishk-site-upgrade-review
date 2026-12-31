# WO-MORRISHK-DSBIT-WO03-S1-A 剩余缺口与后续授权归属（R3）

## 1. 决策待确认项

| 项 | 现状 | 影响 | 后续归属 |
|---|---|---|---|
| `C-02` 非 CONFIRMED 身份状态映射 | 保持待确认；仅 CONFIRMED active 映射 `{"brand_status":"CONFIRMED","mpn_status":"CONFIRMED"}`；其他状态不输出、不合并、不猜测，按不可见策略 fail-closed | 若 Owner 后续决定其他映射，需单独更新合同/身份映射与测试 | Owner 决策后另行授权修订 |
| `C-01/C-03/C-04/C-05` | 已按 Owner 2026-12-30 决策实现（三闸门、data_version、指针 fail-closed/不自动修复、Admin 版本历史与 unlink 历史隔离） | 无 | 实施验收另属后续授权 |

## 2. 本阶段未执行/不得宣称通过的数据库事项

- 全部数据库连接、PostgreSQL DDL/DML、PBK 回填、ARCHIVED 恢复、指针修复、触发器/约束/复合 FK/ACL 实际执行测试均 `NOT_EXECUTED`。
- 三个 forward 迁移脚本与三个回滚脚本仅完成编制和静态检查，**未在 PostgreSQL 解析、执行或回滚**；R3 已将 `0004A`/`0005` 回滚重写为无条件 fail-closed，但仍未在真实 PostgreSQL 解析/执行；真实表/约束/索引/审计列是否与脚本假设一致需在 `S1-B1` 授权后于隔离库验证。
- `postgres_store.py` 的角色/存储适配仅完成代码编制与编译/静态/假 DB 测试；真实 PG 持久化、并发锁顺序、事务原子性、data_version 持久化递增、真实嵌套事务/savepoint 回滚、旧 identity PBK 隔离、软 unlink SQL 均 `NOT_EXECUTED`，归 `S1-B1`/`S1-B2`。
- `tests/test_parser_run_review_postgres.py`、`test_postgres_store_integration.py`、`test_r1_postgres_integration.py` 共 11 项数据库测试未执行，归 `S1-B1`。
- `dsbit_business_read` 只读角色、schema/五表 SELECT ACL、负向写/DDL/越权验证未创建、未配置、未执行，归 `S1-C`（S2 前门禁）；`DSBIT_V1_READ_DATABASE_URL` 未设置/验证。
- 隔离测试库生命周期（`S1-OPS-02`）与只读角色验收记录（`S1-OPS-03`）未执行。

## 3. 代码层面的已知限制/后续实现点

1. **写响应 DTO 的 `data_version/updated_at` 时点与嵌套事务 tracker（R2 代码修正、R3 修复嵌套回滚，DB 未验证）**：R2 已增加 pending/flushed 幂等状态、事务内 `flush_data_versions()` 与响应投影前调用；R3 增加 `AggregateVersionTracker.export_state()/restore_state()`，InMemory/Postgres store 进入每层事务时保存外层 tracker 状态、嵌套异常回滚时恢复，修复“嵌套层 flush → 嵌套层回滚 → 外层提交”导致的外层 flushed 标记残留/`data_version` 漏增。已通过内存与假 PG DB/connection 测试验证写响应与紧随 GET 一致及嵌套回滚语义；真实 PostgreSQL 事务、savepoint/嵌套事务行为、锁与持久化写响应/GET 一致性仍 `NOT_EXECUTED`，归 `S1-B1` 隔离库验证。
2. **S1-SRC-07 只读仓储（R2 补齐代码编制，DB 未验证）**：R2 新增 `business_read/postgres_reader.py`，包含实际 PostgreSQL 显式列 SELECT 与 `SET TRANSACTION READ ONLY` 查询代码（产品/身份/关联/文档/版本；身份不读取旧 `product_business_key`；文档与版本同一只读事务），并通过假 provider/connection 测试验证 SQL 文本/顺序/白名单和模型投影。但未在真实 PostgreSQL 解析/执行 SQL，未验证只读角色权限、实际 schema 列兼容性、只读连接事务行为或指针异常时的数据库端到端 503；这些归 `S1-B1`/`S1-C`/`S2` 授权范围。`repository.py` 仍通过注入式 `StoreCatalogReader` 适配内存/只读 reader，业务服务层边界未改变。
3. **`auth_context.py` / OIDC**：仅接口/测试夹具，未接真实 JWT 验签/JWKS/Keycloak；真实认证链路归 `S3`。
4. **日志/审计**：`business_read/audit.py` 为本地 JSONL 审计（含权限/锁/fsync/哈希链/HMAC/轮转），明确不是生产 WORM/SIEM；生产审计保留/不可篡改存储归 `S2/S3` 独立授权。
5. **`admin/src/dsbit_admin/app.js` UI 文案**：未在 S1-A 范围内修改；旧界面可能仍显示 PBK 未冻结/旧六状态文案。S1-A 已更新 `admin/README.md` 与运行手册说明，UI 同步需后续前端/管理页授权。
6. **旧身份 PBK**：`product_identities.product_business_key` 列保留历史但不再写入/回退读取/输出；若真实历史数据含非空/不一致旧值，工具 preflight 仅输出差异统计，不修改旧列（符合 F-11），实际数据处置需 S1-B1 授权判断。
7. **回滚脚本（R3 已改为无条件 fail-closed，仍未执行）**：`0004A`、`0005`、`0004B` 三个回滚脚本均无条件 `RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE: ...'`，不含任何 DROP/ALTER/DELETE 结构操作；如被调用将拒绝并保留现场、记录 `FAILED_STOPPED`。任何实际回滚执行/恢复方案仍需 `S1-B1`/`S1-B2` 隔离库授权与 Owner 明确批准；本阶段未执行验证。
8. **平台验证**：JSONL 审计 POSIX 0700/0600 分支已实现但未在 POSIX 环境执行；本机仅验证 Windows `icacls`。S1-B1 若在 Linux 隔离库/服务运行需补 POSIX 权限测试。
9. **R2 新增只读适配器的未验证点**：`PostgresCatalogReader` 假定注入 provider 产出的连接处于新事务起点并支持首语句 `SET TRANSACTION READ ONLY`，且行对象可被 `dict(row)` 映射；未在真实 psycopg 连接上验证（需 S1-B1/S1-C 授权后验证，特别是 row factory、事务上下文和只读权限行为）。未读取旧 `product_identities.product_business_key` 列，需在真实 schema 上确认模型/列一致。
10. **R3 假 PG store 测试边界**：PostgreSQL store 嵌套回滚专项测试通过 `PostgresAdminStore.__new__` + 假 `_db`/假 connection 执行，仅验证 Python 层 tracker 状态恢复、事务上下文调用和版本值流向，不等价于真实 psycopg/PostgreSQL savepoint 或嵌套事务回滚语义；真实数据库验证仍归 `S1-B1`。

## 4. 授权边界状态

- `S1-A`：`COMPLETED_PENDING_OWNER_REVIEW`（R3 交付包已生成；等待 Owner/独立复核方复核，不自行标记接受）。
- `S1-B1`：`NOT_GRANTED`（等待 S1-A 复核：只允许迁移所必需的隔离测试基础设施，不得提前创建/配置 `dsbit_business_read` 或其 ACL；回滚脚本 fail-closed、不得删除/重置已分配 PBK、不破坏审计证据，无法安全回滚则保留隔离库并停止）。
- `S1-B2`：`NOT_GRANTED`（须先复核 B1 完整报告）。
- `S1-C`：`NOT_GRANTED`（独立批复；创建 `dsbit_business_read` 及 ACL 负向验证）。
- `S1-D`：`NOT_GRANTED`（仅整理已授权操作证据时由 Owner 单独批准）。
- `S2～S5`：`NOT_GRANTED`。
- `WO-03`：`PROPOSED_NOT_APPROVED`。
