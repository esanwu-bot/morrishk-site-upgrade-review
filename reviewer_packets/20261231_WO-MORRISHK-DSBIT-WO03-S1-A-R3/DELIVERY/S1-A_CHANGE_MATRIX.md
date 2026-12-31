# WO-MORRISHK-DSBIT-WO03-S1-A 变更映射矩阵

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-A`（授权 `GRANTED`，仅本工单范围） |
| 实施基线 | `a97fda181a38a502976a3ec544e56c78bbaff1d2` |
| 本地提交 | R1 `a9ed788c1ea46af8f203140715a7cb58eb2de5a9`；R2 `69237f892211a1ed3936ebff4049fc19244018b3`；R3 `d2602650246c0455ad6004159d7d78b5a7b511e4`（分支 `feat/wo-morrishk-dsbit-wo03-s1a`） |
| 状态约定 | `IMPLEMENTED_NO_DB_VERIFIED`：代码已实现且通过无数据库测试/静态检查；`DRAFTED_STATIC_ONLY`：SQL/脚本已编制、仅静态检查；`NOT_EXECUTED`：依赖数据库未执行；`NOT_IN_S1A_SCOPE`：不属于 S1-A 授权范围；`PARTIAL`：部分实现 |
| 证据 | `S1-A_TEST_REPORT.md`、`S1-A_MIGRATION_SQL_REVIEW.md`、`S1-A_ROLLBACK_BOUNDARY_REVIEW.md`、`S1-A_REMAINING_GAPS.md` |

## 1. 数据库变更（R1 §2）

| 变更 ID | 对应文件/对象 | 实现状态 | 测试状态 | 依赖数据库 | 本阶段是否实际执行 | 未完成原因/后续归属 |
|---|---|---|---|---|---|---|
| `S1-DB-01A` | `admin/migrations/0004A_s1_pbk_expand.sql`：`products.product_business_key` nullable、格式 CHECK、部分唯一索引、`products_pbk_immutable_trg`、`products_pbk_required_on_insert_trg` | `DRAFTED_STATIC_ONLY` | 静态结构检查通过；真实 DDL/触发器 `NOT_EXECUTED` | 是（PostgreSQL 16） | 否（仅编制，未连接/执行） | 隔离库执行与触发器/共存窗口验证归 `S1-B1` |
| `S1-DB-01B` | `admin/migrations/0004B_s1_pbk_enforce.sql`：回填门禁 + `SET NOT NULL` | `DRAFTED_STATIC_ONLY` | 静态结构检查通过；真实 DDL `NOT_EXECUTED` | 是 | 否 | 必须在 S1-B1 完成 0004-A + DATA-01 + 验证后，由 Owner 单独授权 `S1-B2` 执行 |
| `S1-DB-02` | `0004A_s1_pbk_expand.sql`：`products.data_version bigint NOT NULL DEFAULT 1 CHECK >=1`；`models.py`/`store.py`/`postgres_store.py` 字段与 tracker | SQL `DRAFTED_STATIC_ONLY`；代码/内存模型 `IMPLEMENTED_NO_DB_VERIFIED` | 无 DB 单测通过；真实列 DDL/并发 `NOT_EXECUTED` | 是 | 否 | 持久化并发与真实 PG 映射验证归 `S1-B1`/`S1-B2` |
| `S1-DB-03` | `0005_s1_version_link_foundation.sql`：`is_archived`、五值 CHECK、复合 FK 保证、`ARCHIVED` 恢复；`enums.py`/`models.py`/`service.py` 五值与归档逻辑 | SQL `DRAFTED_STATIC_ONLY`；领域代码 `IMPLEMENTED_NO_DB_VERIFIED` | 纯逻辑/无 DB 状态测试通过；真实 DDL/复合 FK/归档恢复 `NOT_EXECUTED` | 是 | 否 | 复合 FK/迁移恢复/并发验证归 `S1-B1` |
| `S1-DB-04` | `0005...sql`：unlink 三字段/CHECK/不可变触发器、active 部分唯一索引、FK 非 RESTRICT 门禁；`models.py`/`store.py`/`service.py` 软 unlink | SQL `DRAFTED_STATIC_ONLY`；领域代码 `IMPLEMENTED_NO_DB_VERIFIED` | 内存语义/无 DB 约束测试通过；真实 CHECK/RESTRICT/并发 `NOT_EXECUTED` | 是 | 否 | PostgreSQL 约束/权限验证归 `S1-B1` |
| `S1-DB-05` | 只读角色 `dsbit_business_read` 与 ACL | `NOT_IN_S1A_SCOPE` | `NOT_EXECUTED` | 是 | 否 | S1-A 明确禁止创建/配置/测试该角色；归 `S1-C`（S2 前置门禁） |
| `S1-DB-06` | 6 个迁移/回滚脚本 `0004A`/`0005`/`0004B` 及 `.rollback.sql` | `DRAFTED_STATIC_ONLY`（R3 将 `0004A`/`0005` 回滚重写为无条件 fail-closed） | 静态检查通过（含禁 `CREATE ROLE`/`GRANT`/禁用触发器绕过、三个 rollback 均拒绝且无破坏性 DDL）；执行 `NOT_EXECUTED` | 是 | 否 | 执行与回滚演练归 `S1-B1`/`S1-B2`（回滚脚本 fail-closed，真实执行仍受不可逆边界限制） |

## 2. 数据回填/修复（R1 §3）

| 变更 ID | 对应文件/对象 | 实现状态 | 测试状态 | 依赖数据库 | 本阶段是否实际执行 | 未完成原因/后续归属 |
|---|---|---|---|---|---|---|
| `S1-DATA-01` | `admin/src/dsbit_admin/tools/wo03_s1_backfill_pbk.py`：仅 NULL→新 CSPRNG PBK，默认 dry-run，`allow_execute` 双重确认，事务内审计回调失败回滚 | `IMPLEMENTED_NO_DB_VERIFIED` | 纯逻辑/dry-run 模拟通过；真实回填 `NOT_EXECUTED` | 是（执行时） | 否 | 隔离库实际回填归 `S1-B1`（0004-A 后、0004-B 前） |
| `S1-DATA-02` | `admin/src/dsbit_admin/tools/wo03_s1_reconcile_versions.py`：`plan_current_pointer_repair` 仅输出 dry-run 计划，不自动提升、不执行修复 | `IMPLEMENTED_NO_DB_VERIFIED` | 无 DB 单测通过（`WOULD_CLEAR_POINTER` / `NO_ACTION`）；修复执行 `NOT_EXECUTED` | 是（真实修复时） | 否 | 真实指针修复须独立显式授权（S1-B1 及后续修复审批） |
| `S1-DATA-03` | `0005...sql` 内 `ARCHIVED` 确定性恢复 + `wo03_s1_reconcile_versions.py::decide_archive_restore`（P1：优先不可变 `version_id`；旧审计须标签唯一+候选唯一；否则 STOP） | SQL `DRAFTED_STATIC_ONLY`；工具逻辑 `IMPLEMENTED_NO_DB_VERIFIED` | P1 正向/冲突/重复版本 ID/重复标签/多候选/前态非法/混合事件无 DB 测试通过；真实迁移恢复 `NOT_EXECUTED` | 是 | 否 | 隔离库执行恢复归 `S1-B1` |
| `S1-DATA-04` | `wo03_s1_preflight.py`：多 active PRIMARY、重复 active 三元组、FK 非 RESTRICT、unlink 字段完整性检查；`0005` SQL 同类门禁 | `IMPLEMENTED_NO_DB_VERIFIED` / SQL `DRAFTED_STATIC_ONLY` | 内存快照/无 DB 检查通过；真实 PG 检查函数 `NOT_EXECUTED` | 是（真实库检查时） | 否 | `inspect_fk_rules` 仅保留供 S1-B1 授权后使用；本阶段未连接 |
| `S1-DATA-05` | `wo03_s1_preflight.py`：指针跨文档/缺失/非 VALID/归档冲突；`0005` SQL 前置门禁；ARCHIVED 行在 `pre_foundation/pre_expand` 要求确定性恢复 | `IMPLEMENTED_NO_DB_VERIFIED` / SQL `DRAFTED_STATIC_ONLY` | 无 DB 冲突样本测试通过；真实库扫描 `NOT_EXECUTED` | 是 | 否 | 归 `S1-B1` |

## 3. 源码变更（R1 §4.1/§4.2）

| 变更 ID | 对应代码文件 | 实现状态 | 测试状态 | 依赖数据库 | 本阶段是否实际执行 | 未完成原因/后续授权组 |
|---|---|---|---|---|---|---|
| `S1-SRC-01` | `admin/src/dsbit_admin/product_key.py` | `IMPLEMENTED_NO_DB_VERIFIED`：`prd_`+26 位 Crockford Base32，0/最大 128bit/非法/非规范校验，CSPRNG | 无 DB 单测通过 | 否 | 已执行（无 DB） | — |
| `S1-SRC-02` | `admin/src/dsbit_admin/business_read/__init__.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 导入/服务测试通过 | 否 | 已执行（无 DB） | — |
| `S1-SRC-03` | `business_read/models.py` | `IMPLEMENTED_NO_DB_VERIFIED`：CallerContext/CallerPurpose/RequestContext/ProductFilters/冻结 DTO、分页 shape | 无 DB 单测通过 | 否 | 已执行（无 DB） | C-02 非 CONFIRMED 映射仍待确认 |
| `S1-SRC-04` | `business_read/errors.py` | `IMPLEMENTED_NO_DB_VERIFIED`：错误映射/403(a)/403(b)/503/504 | 无 DB 单测通过 | 否 | 已执行（无 DB） | — |
| `S1-SRC-05` | `business_read/allowlist.py` | `IMPLEMENTED_NO_DB_VERIFIED`：allowlist 解析、重复/共享 Client fail-closed、Admin 历史隔离 | 无 DB 单测通过 | 否 | 已执行（无 DB） | 真实 allowlist 值待 S3 |
| `S1-SRC-06` | `business_read/cursor.py` | `IMPLEMENTED_NO_DB_VERIFIED`：HMAC 绑定 kind/filter/sort，篡改拒绝 | 无 DB 单测通过 | 否 | 已执行（无 DB） | — |
| `S1-SRC-07` | `business_read/repository.py`、`store_reader.py`、R2 新增 `business_read/postgres_reader.py` | `IMPLEMENTED_NO_DB_VERIFIED`：注入式只读适配器 + R2 已编制实际 PostgreSQL 显式列 SELECT / `SET TRANSACTION READ ONLY` 查询适配器（产品/身份/关联/文档/版本；身份不读取旧 `product_business_key`；文档与版本同一只读事务） | 无 DB 单测通过；R2 假 provider/connection 测试 4 项通过（`test_readonly_catalog_reader.py`）；真实 PostgreSQL 只读查询 `NOT_EXECUTED` | 是（真实查询时） | 否（仅假连接/内存） | 真实 PG 解析 SQL、只读连接/角色权限验证归 S1-B1/S1-C；角色创建与 ACL 归 S1-C |
| `S1-SRC-08` | `business_read/service.py` | `IMPLEMENTED_NO_DB_VERIFIED`：四接口、白名单 DTO、审计 fail-closed、403(b)、Admin 历史、unlink 历史隔离 | R3 52 个 S1 无 DB 测试中的 service/visibility/auth 等全部通过 | 否（内存/伪 reader） | 已执行（无 DB） | — |
| `S1-SRC-09` | `business_read/policy.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 无 DB 单测通过 | 否 | 已执行（无 DB） | C-02 待 Owner |
| `S1-SRC-10` | `business_read/audit.py` | `IMPLEMENTED_NO_DB_VERIFIED`：JSONL ACL/锁/append/fsync/哈希链/HMAC/轮转/fail-closed | 无 DB 单测通过（含 Windows icacls、并发、篡改、fsync 失败回滚） | 否 | 已执行（无 DB） | 生产 WORM/SIEM 另授权（S2/S3） |
| `S1-SRC-11` | `business_read/config.py` | `IMPLEMENTED_NO_DB_VERIFIED`：只读角色校验、密钥/allowlist/issuer/audit 目录 fail-closed | 无 DB 单测通过 | 否 | 已执行（无 DB） | 正式配置/角色归 S1-C/S3 |
| `S1-SRC-12` | `business_read/auth_context.py` | `IMPLEMENTED_NO_DB_VERIFIED`：认证适配接口/夹具，不接真实 OIDC | 无 DB 单测通过 | 否 | 已执行（无 DB） | 真实 OIDC/Keycloak 归 S3 |
| `S1-SRC-13` | `tools/wo03_s1_preflight.py` | `IMPLEMENTED_NO_DB_VERIFIED`（快照检查）/ `DRAFTED_STATIC_ONLY`（只读 PG inspector） | 快照检查无 DB 测试通过；真实库查询 `NOT_EXECUTED` | 是（真实库） | 否 | S1-B1 |
| `S1-SRC-14` | `tools/wo03_s1_backfill_pbk.py` | `IMPLEMENTED_NO_DB_VERIFIED` | dry-run/安全逻辑无 DB 测试通过；真实执行 `NOT_EXECUTED` | 是 | 否 | S1-B1 |
| `S1-SRC-15` | `tools/wo03_s1_reconcile_versions.py` | `IMPLEMENTED_NO_DB_VERIFIED` | P1/指针计划无 DB 测试通过；真实执行 `NOT_EXECUTED` | 是 | 否 | S1-B1 / 独立修复授权 |
| `S1-SRC-16` | `data_version.py` + `store.py`/`postgres_store.py`/`service.py` tracker 事务集成 | `IMPLEMENTED_NO_DB_VERIFIED`：R2 增加事务内显式 `flush_data_versions()`（pending/flushed 幂等、排序、每产品一次）与写响应投影前 flush；R3 增加 `export_state()/restore_state()`，嵌套事务进入时快照外层 tracker，回滚时恢复外层 pending/flushed 状态（修复嵌套 flush→回滚→外层提交漏增） | tracker 去重/排序/flush 幂等/回滚/多路径测试通过；R2 内存 flush 与写响应/GET 一致性测试；R3 新增 InMemory 与假 PG store 嵌套 flush/回滚专项 2 项通过 | 否（内存/假 DB）；真实 PG 未执行 | 已执行（无 DB/假连接） | PG 真实事务/savepoint 与持久化并发归 S1-B1 |
| `S1-SRC-17` | `tools/wo03_s1_audit_verify.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 哈希链/HMAC/缺口/轮转校验无 DB 测试通过 | 否 | 已执行（无 DB） | — |
| `S1-SRC-18` | `tools/wo03_s1_migration_gate.py` | `IMPLEMENTED_NO_DB_VERIFIED`（门禁纯逻辑） | 无 DB 单测通过；未对真实库执行门禁 | 是（真实门禁时） | 否 | S1-B1/S1-B2 |
| `S1-SRC-19` | `business_read/identity_status.py` | `IMPLEMENTED_NO_DB_VERIFIED`：仅 CONFIRMED active 映射双 CONFIRMED，其他 None | 无 DB 单测通过 | 否 | 已执行（无 DB） | C-02 保持待确认 |
| `S1-SRC-20` | `admin/src/dsbit_admin/models.py` | `IMPLEMENTED_NO_DB_VERIFIED`：Product PBK/data_version、DocumentVersion.is_archived、Link unlink 字段、旧 identity PBK 不作为规范字段 | 无 DB 单测/回归通过 | 否 | 已执行（无 DB） | 真实 PG 列映射需 S1-B1 验证 |
| `S1-SRC-21` | `admin/src/dsbit_admin/enums.py` | `IMPLEMENTED_NO_DB_VERIFIED`：DocumentVersionState 五值，IdentityState 六值不变 | 无 DB 单测通过 | 否 | 已执行（无 DB） | — |
| `S1-SRC-22` | `admin/src/dsbit_admin/service.py`（及配套 `store.py` 约束逻辑、`tests/test_r1_review_fixes.py` 旧断言适配） | `IMPLEMENTED_NO_DB_VERIFIED`：统一锁顺序、tracker、PBK、软 unlink、归档/状态/指针、三闸门、旧 identity 停用；R2 写响应投影前 flush pending data_version；R3 依赖 store 嵌套回滚 tracker 恢复 | 无 DB 单测/回归通过；R2 写响应与紧随 GET 的 `data_version/updated_at` 一致测试通过；R3 嵌套回滚专项通过；PG 行为 `NOT_EXECUTED` | 是（PG 落库时） | 否（仅内存/假连接） | 真实 PG 集成归 S1-B1 |
| `S1-SRC-23` | `admin/src/dsbit_admin/postgres_store.py` | `IMPLEMENTED_NO_DB_VERIFIED`（编译/静态）；R2 增加事务内 `flush_data_versions()` 与已 flush 跳过逻辑；R3 嵌套事务进入时快照外层 tracker，异常时恢复外层状态 | R3 以 `__new__` + 假 `_db`/假 connection 验证嵌套 flush→回滚→外层提交与嵌套成功路径（不连数据库）；真实 PG 存储测试 `NOT_EXECUTED` | 是 | 否 | S1-B1/S1-B2 隔离库验证；不得连接基线库 |
| `S1-SRC-24` | `admin/src/dsbit_admin/config.py` | `IMPLEMENTED_NO_DB_VERIFIED`：新增 4 个默认 `False` 的 S1 工具开关，不改变旧默认行为 | 导入/无 DB 回归通过 | 否 | 已执行（无 DB） | 配置真实开启需后续授权 |
| `S1-SRC-25` | `admin/docs/WO03_S1_RUNBOOK.md`、`admin/README.md` | `IMPLEMENTED`（文档）；R3 更新 `WO03_S1_RUNBOOK.md` §8 去除 R1 旧披露并说明 R2/R3 事务语义与回滚 fail-closed | 内容审阅；无运行时测试 | 否 | 已编制 | 不构成部署/执行授权 |
| `S1-SRC-26` | `admin/migrations/0004A...sql`、`0005...sql`、`0004B...sql` 及 `.rollback.sql` | `DRAFTED_STATIC_ONLY`；R3 将 `0004A`/`0005` rollback 重写为无条件 fail-closed，forward 未变 | SQL 静态结构测试通过（含 rollback 无破坏性 DDL）；真实解析/执行 `NOT_EXECUTED` | 是 | 否 | S1-B1/S1-B2 |

### 3.1 `service.py` 详细修改点核对（R1 §4.2）

| 修改点 | 状态 | 说明 |
|---|---|---|
| `create_product` 生成并写入 PBK、`data_version=1`；旧 identity PBK 不写非空；审计失败回滚 | `IMPLEMENTED_NO_DB_VERIFIED` | 无 DB 测试覆盖 PBK 格式、identity PBK 为 None、创建回滚语义依赖内存事务 |
| `update_product` 递增且 stale version 不递增 | `IMPLEMENTED_NO_DB_VERIFIED` | `test_wo03_s1_data_version.py` |
| 身份路径（submit/supplement/confirm/reject/conflict/adjudicate）不写旧 identity PBK、状态变化递增 | `IMPLEMENTED_NO_DB_VERIFIED` | submit/confirm 写入递增测试；全路径静态检查覆盖 |
| `execute_action`（reconfirm/lifecycle/发布同步/失败 MISMATCH）递增 | `IMPLEMENTED_NO_DB_VERIFIED` | submit_review/review_approve/publish 等递增测试；静态覆盖 |
| `register_document` 无 active link 不递增；`add_document_version` 锁 active 关联产品递增；terminal 摘要变化递增 | `IMPLEMENTED_NO_DB_VERIFIED` | 无 DB 测试覆盖 register/add version；parser terminal 真实路径未执行（PG） |
| `change_document_version_state` 清空指针不自动提升、递增 active 产品 | `IMPLEMENTED_NO_DB_VERIFIED` | 无 DB 测试覆盖 VALID/WITHDRAWN 与产品 dv |
| `archive_document_version` 独立归档、不改 `version_state`、递增 active 产品 | `IMPLEMENTED_NO_DB_VERIFIED` | 无 DB 测试覆盖 |
| `link_document`/`unlink_document` 锁顺序、active 预检、软 unlink 三字段、不物理删除、递增产品 | `IMPLEMENTED_NO_DB_VERIFIED` | 无 DB 测试覆盖重复冲突、空原因拒绝、历史保留、重链新 link_id |
| `_reevaluate_products_for_document` active 排序与 tracker 去重 | `IMPLEMENTED_NO_DB_VERIFIED` | 版本变更触发 active 产品单次递增测试 |
| 不在 `postgres_store.py` 隐式递增 | `IMPLEMENTED_NO_DB_VERIFIED`（静态） | 静态检查 `postgres_store` 仅提供 `bump_product_data_version` 由 tracker flush 调用 |

## 4. 配置/环境项（R1 §5，仅测试/接口定义，未写真实环境）

| 变更 ID | 对应实现 | 实现状态 | 测试状态 | 依赖数据库 | 本阶段是否实际执行 | 说明 |
|---|---|---|---|---|---|---|
| `S1-CFG-01` | `business_read/config.py::validate_read_database_url` | `IMPLEMENTED_NO_DB_VERIFIED` | 单测：仅 `dsbit_business_read` 接受，owner/app/postgres/product_read 拒绝 | 否 | 已执行（无 DB，未设置真实 env） | 正式角色/URL 归 S1-C |
| `S1-CFG-02` | `BusinessReadSettings.admin_bff_client_ids`/`bff_client_ids`、`load_settings_from_env`、`allowlist.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 单测：JSON 解析、重复/空/共享 Client fail-closed | 否 | 已执行（无 DB，仅测试 fixture） | 真实 allowlist 值归 S3 |
| `S1-CFG-03` | `cursor_secret` 校验（>=32 bytes，>=8 distinct chars，禁占位符） | `IMPLEMENTED_NO_DB_VERIFIED` | 单测通过 | 否 | 已执行（仅测试值） | 生产密钥管理另授权 |
| `S1-CFG-04` | `audit_log_dir` 配置 + `audit.py` JSONL sink | `IMPLEMENTED_NO_DB_VERIFIED` | 单测：权限/锁/fsync/哈希链/HMAC/轮转/失败关闭 | 否 | 已执行（临时测试目录） | 生产 WORM/SIEM 另行授权 |
| `S1-CFG-05` | `issuer`/`audience` 字段校验（issuer https） | `PARTIAL`：仅配置模型字段；JWKS/真实 OIDC 未实现（S1 仅接口/夹具） | 配置校验无 DB 测试；真实 JWKS/OIDC `NOT_EXECUTED` | 否 | 否（真实认证未接） | 真实 Keycloak/JWKS 归 S3 |
| `S1-CFG-06` | `query_timeout_ms` 配置字段（100..30000） | `IMPLEMENTED_NO_DB_VERIFIED`（配置）；真实超时映射未接 DB | 配置校验通过；真实 DB 超时 `NOT_EXECUTED` | 是（真实查询） | 否 | S1-B1/S2 |
| `S1-CFG-07` | `audit_hmac_key` 校验（>=32 bytes，高熵，禁占位符） | `IMPLEMENTED_NO_DB_VERIFIED` | 单测通过 | 否 | 已执行（仅测试值） | 生产密钥管理另授权 |

## 5. 测试与验收变更（R1 §6）

| 变更 ID | 对应文件/用例组 | 实现状态 | 无数据库部分执行结果 | 数据库依赖部分 | 说明 |
|---|---|---|---|---|---|
| `S1-TEST-01` | `admin/tests/test_wo03_s1_product_key.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 6 passed：0/最大 128bit/非法/非规范/随机/边界 | 触发器拒改/清空、INSERT 拒 NULL、回填/顺序 SQL 实际执行 `NOT_EXECUTED`（S1-B1/B2） | SQL 静态断言存在 |
| `S1-TEST-02` | `test_wo03_s1_version_model.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 5 passed：五值/is_archived、P1 正向与全部冲突停止、指针 dry-run/清空/不提升、fail-closed | 复合 FK/并发/真实 PG 状态测试 `NOT_EXECUTED` | 覆盖 P1/P2 核心逻辑 |
| `S1-TEST-03` | `test_wo03_s1_product_documents.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 3 passed：active PRIMARY/三元组/三字段/不可变/重链/计数 | 真实 CHECK/RESTRICT 删除拒绝 `NOT_EXECUTED`（S1-B1） | 含静态 SQL/FK 预检 |
| `S1-TEST-04` | `business_read/test_service.py`、`test_readonly_catalog_reader.py`（R2） | `IMPLEMENTED_NO_DB_VERIFIED` | 8 passed：四接口/分页/cursor/白名单/UTC/null/data_version/503/403b/CONFIRMED；R2 4 项假连接测试验证只读适配器显式列 SELECT/READ ONLY/旧 PBK 不读取 | 真实只读 DB 查询 `NOT_EXECUTED` | C-02 待确认 |
| `S1-TEST-05` | `business_read/test_auth_policy.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 5 passed：Scope/403a challenge/前台 403b/Admin allowlist/非 CONFIRMED 不映射 | 真实 OIDC/Keycloak `NOT_EXECUTED` | — |
| `S1-TEST-06` | `business_read/test_visibility.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 3 passed：三闸门/隐藏/跨产品/未知统一 403b/无 total/Admin 历史不扩展/unlink 历史隔离 | 真实数据库可见性 `NOT_EXECUTED` | — |
| `S1-TEST-07` | `business_read/test_errors_audit.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 5 passed：错误映射/审计 503/JSONL 权限/并发/轮转/篡改/缺口/HMAC/fsync 失败 | 生产 WORM/SIEM `NOT_EXECUTED`（S2/S3） | Windows icacls 已本机验证 |
| `S1-TEST-08` | `test_wo03_s1_migration.py` | `IMPLEMENTED_NO_DB_VERIFIED`（静态/模拟） | 5 passed：SQL 结构/静态门禁/dry-run 模拟/禁角色创建/三个 rollback 均含 `S1_ROLLBACK_REFUSED_IRREVERSIBLE` 且无 `DROP TRIGGER/INDEX/COLUMN/ALTER TABLE`（R3 更新） | 真实 forward/rollback、触发器、隔离库前后核对 `NOT_EXECUTED`（S1-B1/B2） | 不构成 SQL 已 DB 验证 |
| `S1-TEST-09` | `test_wo03_s1_data_version.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 8 passed：tracker 去重/排序/flush 幂等、回滚、显式事务内 flush 不二次递增、写响应 DTO 与紧随 GET 版本字段一致、全写路径每操作 +1、PBK 不可变、多原因一次、静态写路径扫描；R3 新增 InMemory 与假 PG store 嵌套 flush→回滚→外层提交专项 2 项 | 真实 PG 并发/持久化/嵌套 savepoint `NOT_EXECUTED` | R2 已修正写响应 DTO 时点；R3 修复嵌套回滚 tracker；PG 端到端待 S1-B1 |
| `S1-TEST-10` | `test_wo03_s1_regression_boundary.py` | `IMPLEMENTED_NO_DB_VERIFIED` | 4 passed：无 v4/Morrishk/旧迁移/路由修改、无写 SQL/直连 DB、无 S1 测试 DB 导入、SQL 无角色创建/绕过 | v4 全套既有测试未在本 worktree 单独复跑（不属于 S1-A 修改范围） | Admin 既有非 DB 回归 94 个通过；全量非 DB 146 passed（R3） |
| `S1-TEST-11` | 交付包证据文件 | `IMPLEMENTED` | R3 测试原始日志（全量 146、S1 52、定向 22）/收集清单/提交哈希/补丁/SHA-256 清单与 15/15 复算结果已生成；dry-run A-B 门禁为无 DB 模拟 | 真实迁移/回滚 dry-run、数据库 ACL、真实认证证据 `NOT_EXECUTED` | 详见 `S1-A_TEST_REPORT.md` |

## 6. 运维/证据项（R1 §6.1）

| 变更 ID | 状态 | 说明 |
|---|---|---|
| `S1-OPS-01` | `IMPLEMENTED`（手册编制） | `admin/docs/WO03_S1_RUNBOOK.md`：停写窗口/0004-A+0005→新版 Admin→DATA-01→0004-B 顺序、锁顺序、审计验证、回滚限制、失败停止；不构成部署授权 |
| `S1-OPS-02` | `NOT_IN_S1A_SCOPE` / `NOT_EXECUTED` | 隔离测试库/角色创建与清理归 S1-B1（并受 S1-C 独立角色边界约束） |
| `S1-OPS-03` | `NOT_IN_S1A_SCOPE` / `NOT_EXECUTED` | 只读角色验收记录归 S1-C；S1-A 未创建/测试 `dsbit_business_read` |
