# WO-MORRISHK-DSBIT-WO03-S1-A 测试报告（R3）

## 1. 测试环境与基线

| 项 | 内容 |
|---|---|
| 测试日期 | 2026-12-31（Asia/Shanghai） |
| 平台 | Windows / PowerShell 7.6.4，本地完全访问模式；未连接数据库 |
| Python | `D:\Program Files (x86)\python\python.exe`（Python 3.13.15） |
| pytest | `D:\Program Files (x86)\python\Scripts\pytest.exe` |
| 当前代码提交 | `d2602650246c0455ad6004159d7d78b5a7b511e4`（R3；分支 `feat/wo-morrishk-dsbit-wo03-s1a`，R1 `a9ed788c1ea46af8f203140715a7cb58eb2de5a9`，R2 `69237f892211a1ed3936ebff4049fc19244018b3`，基线 `a97fda181a38a502976a3ec544e56c78bbaff1d2`） |
| 工作区 | 干净（`S1-A_GIT_STATUS.txt` 为空） |

## 2. 已执行的检查与结果（无数据库）

### 2.1 Python 语法编译

对 `admin/src`、`admin/tests` 执行 `python -m compileall -q admin\src admin\tests`，退出码 0（通过）；覆盖 R3 修改的 `data_version.py`、`store.py`、`postgres_store.py` 及更新/新增测试。

### 2.2 全量非 PostgreSQL 测试（R3 提交后复跑）

命令：

```powershell
Set-Location E:\workspace\.scratch\dsbit-admin-wo03-s1a\admin
& "D:\Program Files (x86)\python\Scripts\pytest.exe" -o addopts="" tests -q -k "not postgres" --disable-warnings
```

结果：**146 passed，0 failed，11 deselected，退出码 0**（原始日志：`S1-A_TEST_RAW_PYTEST_NON_DB.txt`；收集清单：`S1-A_TEST_COLLECTION_NON_DB.txt`）。较 R2 的 144 项增加 2 项 F-02 嵌套事务回滚专项测试；被排除的 11 项为既有数据库集成测试（见 §3），全部 `NOT_EXECUTED`。

按文件分布（R3 复跑统计）：

| 文件 | 用例数 | 结果 |
|---|---:|---|
| `tests/test_wo03_s1_product_key.py` | 6 | 通过（无 DB；R3 更新回滚静态断言） |
| `tests/test_wo03_s1_version_model.py` | 5 | 通过（无 DB） |
| `tests/test_wo03_s1_product_documents.py` | 3 | 通过（无 DB；R3 更新回滚静态断言） |
| `tests/test_wo03_s1_migration.py` | 5 | 通过（静态/模拟，无 DB；R3 更新全体回滚 fail-closed 断言） |
| `tests/test_wo03_s1_data_version.py` | 8 | 通过（无 DB；R2 新增 2 项，R3 新增 2 项嵌套回滚专项） |
| `tests/test_wo03_s1_regression_boundary.py` | 4 | 通过（静态，无 DB） |
| `tests/business_read/test_auth_policy.py` | 5 | 通过（无 DB） |
| `tests/business_read/test_errors_audit.py` | 5 | 通过（无 DB） |
| `tests/business_read/test_service.py` | 4 | 通过（无 DB） |
| `tests/business_read/test_visibility.py` | 3 | 通过（无 DB） |
| `tests/business_read/test_readonly_catalog_reader.py`（R2 新增） | 4 | 通过（假 provider/connection，无 DB） |
| 既有 Admin 非 DB 测试（`test_parser_run_review.py`、`test_r1_pdf_artifacts.py`、`test_r1_review_fixes.py`、`test_w1`～`test_w8`） | 94 | 通过（回归） |

### 2.3 S1-A 测试专项（R3 提交后复跑）

```powershell
$files = (Get-ChildItem tests -Filter 'test_wo03_s1_*.py').FullName
& "D:\Program Files (x86)\python\Scripts\pytest.exe" -o addopts="" @files tests\business_read -q --disable-warnings
```

结果：**52 passed，0 failed，退出码 0**（R2 为 50 项 + R3 新增 2 项；原始日志：`S1-A_TEST_RAW_PYTEST_NEW_TESTS.txt`）。

### 2.4 R3 定向测试（R3 修改相关）

```powershell
& "D:\Program Files (x86)\python\Scripts\pytest.exe" -o addopts="" tests\test_wo03_s1_data_version.py tests\test_wo03_s1_migration.py tests\test_wo03_s1_product_key.py tests\test_wo03_s1_product_documents.py -q --disable-warnings
```

结果：**22 passed，0 failed，退出码 0**（原始日志：`S1-A_TEST_RAW_PYTEST_R3_TARGETED.txt`）。

### 2.5 关键覆盖点（含 R2/R3 新增）

- **PBK**：`0` 编码为 `prd_` + 26 个 `0`；`2^128-1` 编码为 `prd_7` + 25 个 `Z`；非法长度/字符/小写/下划线/非 `prd_` 前缀/高位越界拒绝；CSPRNG 生成、唯一性与格式；存储层拒绝修改/清空已分配 PBK。
- **版本/归档/指针**：五值枚举严格性、`ARCHIVED` 非枚举值；独立 `is_archived`；P1 `version_id` 精确匹配优先、旧审计唯一标签+唯一候选、缺失/多候选/版本不匹配/重复版本 ID/重复标签/错误前态/混合事件均 STOP；当前指针非法 dry-run 仅 `WOULD_CLEAR_POINTER` 不自动提升；`WITHDRAWN` 清空指针且无自动提升；归档当前/历史版本递增 active 产品一次。
- **关联**：active PRIMARY 唯一/多 PRIMARY 预检、三字段 CHECK 组合校验/空白拒绝、已解除行不可修改/清空/恢复、重链插入新 `link_id`、历史保留、父级 RESTRICT 静态门禁。
- **data_version（R2/R3 扩充）**：tracker 去重/排序/flush 一次、重复 flush 幂等不重复递增、已 flush 产品不再记录、嵌套合并、失败回滚不产生已提交递增；store 事务内显式 `flush_data_versions()` 后外层退出不二次递增、显式 flush 后回滚仍撤销；HTTP 写响应（PATCH 产品、身份提交/确认、关联、解除、重链、生命周期动作）的 `data_version` 与 `updated_at` 与紧随 GET 完全一致；create/update/身份/生命周期/关联/unlink/文档版本/状态/归档每个写操作每产品恰好 +1 一次；stale version/冲突/空原因失败不递增；读操作不递增。
- **R3 F-02 嵌套事务专项（InMemory 与假 PG store）**：
  - 外层事务记录产品 A；内层事务记录内层独有产品 B 并调用显式 `flush_data_versions()`（活跃栈 flush 同时递增外层待提交的 A 与内层 B）；内层抛异常回滚；外层捕获异常并正常提交。断言内层回滚后 A/B 数据版本恢复至内层开始前，外层提交后 A **恰好递增一次**、B 保持原值不泄漏；嵌套成功路径只递增一次。
  - `PostgresAdminStore` 使用 `PostgresAdminStore.__new__` + 假 `_db`/假 `transaction()` 快照回滚/假 `connection().execute()` 返回 `data_version`，验证同一嵌套 flush→回滚→外层提交语义及嵌套成功路径；不建立真实数据库连接。
- **R3 F-01 回滚脚本静态断言**：`test_wo03_s1_migration.py` 对 `0005`/`0004A`/`0004B` 三个 rollback 脚本断言包含 `S1_ROLLBACK_REFUSED_IRREVERSIBLE`、`RAISE EXCEPTION`，且不包含 `DROP TRIGGER`/`DROP INDEX`/`DROP COLUMN`/`ALTER TABLE`/`DELETE FROM`；`test_wo03_s1_product_key.py`、`test_wo03_s1_product_documents.py` 同步断言旧 DROP 期望不再存在。
- **Business Read 内部服务层**：四接口分页/排序/cursor 篡改 400/DTO 字段白名单/UTC Z/null/data_version；三闸门可见性与隐藏对象统一 403(b) 无 challenge、不泄露总数；Admin 历史 allowlist、隐藏对象不因历史扩大可见；unlink 关联历史不进入 Business API；仅 CONFIRMED active 映射双 CONFIRMED，其他身份状态拒绝不可见；Scope 403(a) challenge；配置只读角色 `dsbit_business_read` 强校验、弱/占位符密钥拒绝、重复/共享 Client fail-closed；JSONL 审计权限、并发不交错、轮转链完整、篡改/缺口/HMAC/错密钥/fsync 失败 fail-closed。
- **S1-SRC-07 只读适配器假连接测试（R2 新增）**：`PostgresCatalogReader` 每条读取首语句为 `SET TRANSACTION READ ONLY`；产品/身份/关联/文档/版本 SQL 显式列白名单且无通配符；身份查询 SQL 不包含旧 `product_business_key` 且模型值为 `None`；关联查询参数化 `product_id`/`document_id`；文档与版本在同一连接同一只读事务查询并验证模型；缺失文档在版本查询前返回 `None`；模块不含连接调用或写 SQL。
- **迁移 SQL**：静态检查 0004-A/0005/0004-B forward 顺序/对象/约束/不可变/门禁；三个 rollback 均 fail-closed 且无破坏性 DDL；无 `CREATE ROLE`/`GRANT`/`session_replication_role`/绕过触发器；仅静态结构检查，未执行 SQL。
- **回归边界**：相对基线 `a97fda...` 无 v4 `src/icpdf/api/`、无 Morrishk、无 `app.py` 路由修改、无 `0002/0003` 修改；新增源码/测试无数据库连接/写 SQL/真实密钥。

## 3. 明确 NOT_EXECUTED 的数据库依赖测试

以下测试/验证**未执行**，不得记为 PASS：

| 测试/验证范围 | 原因 | 归属后续授权组 |
|---|---|---|
| `tests/test_parser_run_review_postgres.py`（1 项） | `-k "not postgres"` 排除；禁止连接任何数据库 | S1-B1 |
| `tests/test_postgres_store_integration.py`（9 项） | 同上；需要真实 PostgreSQL/角色/DDL/DML | S1-B1 |
| `tests/test_r1_postgres_integration.py`（1 项） | 同上 | S1-B1 |
| 0004-A / 0005 / 0004-B forward 迁移及各自 rollback 实际执行 | 禁止 DDL/DML 与数据库连接 | S1-B1（0004-A+0005）/ S1-B2（0004-B）；rollback 已改为无条件 fail-closed，实际执行仍 `NOT_EXECUTED` |
| PBK 格式 CHECK/部分唯一索引/不可变 UPDATE 触发器/INSERT 必填触发器真实行为 | 需要真实 PostgreSQL | S1-B1 |
| 回填工具真实执行（含事务回滚、审计同事务、不绕过触发器） | 禁止连接数据库 | S1-B1 |
| 复合外键/归档恢复/软 unlink CHECK/不可变触发器/RESTRICT 父删除/并发唯一索引 | 需要真实 PostgreSQL | S1-B1 |
| `PostgresCatalogReader` 真实连接、SQL 解析/类型、READ ONLY 事务、显式列与实际 schema 匹配 | 仅完成代码编制和假连接测试；禁止连接或设置只读 URL | S1-B1 / S1-C |
| `PostgresAdminStore` 真实事务内 `flush_data_versions()`、嵌套事务/savepoint 回滚恢复、锁、写响应/GET 持久化一致性 | 仅完成代码编制与内存/假 DB 验证（含 R3 嵌套回滚）；禁止连接数据库 | S1-B1 |
| `dsbit_business_read` 角色创建、五表 SELECT、负向写/DDL/越权 ACL 验证 | 禁止创建/配置/测试该角色 | S1-C（S2 前门禁） |
| `DSBIT_V1_READ_DATABASE_URL` 真实连接与只读查询验证 | 禁止设置/验证真实环境 URL | S1-C / S1-B1 |
| 真实 Keycloak/OIDC/JWKS/Token/Scope 验证 | 禁止真实认证配置；S1 仅接口/夹具 | S3 |
| 生产 WORM/SIEM 审计验证 | 超出 S1/S2 本地 JSONL 范围 | S2/S3 独立授权 |

## 4. 测试限制与说明

- Windows ACL 断言通过本机 `icacls` 输出验证当前用户被授予权限且不含 `BUILTIN\Users`/`Everyone`/`Authenticated Users` 宽泛授权；未在 Linux/POSIX 600/700 路径实测。
- `test_wo03_s1_migration.py` 的迁移门禁/回滚验证为静态文本与纯内存模拟，不等价于 PostgreSQL 解析/执行验证；测试只证明脚本文本为 fail-closed，不证明真实执行过 SQL。
- `test_readonly_catalog_reader.py` 使用假 provider/connection 检查 SQL 文本/执行顺序/模型投影，不等价于真实 PostgreSQL 查询或权限验证；文件中不含任何数据库连接调用。
- R3 的 PostgreSQL store 嵌套回滚测试明确使用假 `_db` 与假 connection，仅验证 Python 层 tracker 状态恢复和调用语义，不等价于真实 PostgreSQL savepoint/嵌套事务或 psycopg 行为验证。
- 测试原始日志保存在交付包；未修改任何审核文件、业务基线、数据库或认证配置。

## 5. 结论

R3 提交后无数据库测试 **146/146 通过**（其中 S1 专项 52/52 通过，R3 定向 22/22 通过，既有非 DB 回归 94/94 通过），`compileall` 通过；数据库依赖测试统一 `NOT_EXECUTED`，待后续独立授权。R2 的 144/50 测试结果作为历史记录保留，本报告采用 R3 重跑结果 146/52。
