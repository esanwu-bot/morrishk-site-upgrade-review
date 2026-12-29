# WO-MORRISHK-ADMIN-02-STAGE2C-READINESS-01 交付包

**交付日期：** 2026-12-29  
**工作单状态：** OWNER_APPROVED_FOR_EXECUTION / Readiness 执行 AUTHORIZED  
**交付定位：** Stage 2-C Readiness 技术验证（隔离 `morrishk_admin_test`、合成数据、测试专用代码）  
**独立 Reviewer 结论：** 尚未审查（本包不自行宣告 PASS）

## 1. 实现内容

本包仅包含产品新增/编辑功能实施前的持久化、审计、恢复、未知 COMMIT、Revision/行锁/事务并发及最小权限验证组件，**未实现产品新增/编辑 Controller、Service、HTTP 路由或前端写入入口**，未修改 `config/admin-api.php`。

核心源码（`source/components/admin/readiness/`）：

- `PersistenceHelper.php`：JSONL 审计追加、校验和、顺序扫描、敏感键拒绝、轮转；`audit.lock` 下 `flock` 串行化追加/扫描/轮转，写入后回读校验，失败时尽量截断并抛 `PersistenceException`。
- `AuditGate.php`：从全量审计记录推导 open operation 与阻塞产品；`pending_commit`/`recovery_unresolved` 阻断写入（业务码 40905），扫描失败/损坏/锁不可用 fail-closed（50302）。
- `AuditRecovery.php`：全局 recovery lock + 每产品锁；revision 等于 `before_revision` 判 `failed`，等于 `expected_after_revision` 判 `committed`，其余判 `recovery_unresolved`；已 unresolved 不自动清除；人工解除追加 `manual_resolution` 记录。
- `ProductWriteHarness.php`：测试专用 DB 执行路径（断言 `SELECT DATABASE()='morrishk_admin_test'` 且主表/搜索表为 InnoDB）；事务内 `SELECT ... FOR UPDATE`、Revision 校验、主表与 `snsii_product_search` 同步、pending 审计、故障提交、回滚与快照恢复。
- `CommitFaultInjector.php`：`success`、`confirmed_failure`、`lost_after_commit`、`lost_before_commit` 四种提交结果注入。
- `ProcessLock.php` 与异常类：有界 flock 与错误分类。

测试、Fixture 与 CLI（`source/tests/admin-api/readiness/`、`source/tools/admin-api/`）：`run_{persistence,recovery,concurrency,permission}_suite.php`、`lib.php`、workers、`audit_gate_check.php`、`audit_manual_resolve.php`、`audit_recover.php`、`readiness_bootstrap.php`。

## 2. 环境与依赖

| 项目 | 值 |
| --- | --- |
| PHP | `D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe`，PHP 7.4.3 NTS（`fsync()` 不存在） |
| MySQL | `D:\phpstudy_pro\Extensions\MySQL5.7.26\bin\mysql.exe`，MySQL 5.7.26 |
| InnoDB 配置 | `innodb_lock_wait_timeout=120`，`innodb_deadlock_detect=1` |
| 数据库 | 隔离库 `morrishk_admin_test` |
| Node（前端回归） | `C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe`；Vitest 从 `admin/` 运行 |
| 源码仓库 | `E:\workspace\独立站\morrishk-site-foundation-wt` |
| 分支 | `feat/20261229-wo-morrishk-admin-02-stage2c-readiness` |
| 固定提交 | `12d82c7f595c5d9a7339bee1918703fbb210d496`（父提交 `88ca9ef2ab4295b59c7a369f80a71bea8b3b69dd`） |

依赖：PHP 需 `pdo_mysql`、`json`；测试写入路径需要已授权且可写 `morrishk_admin_test` 合成行的本机既有管理凭据，通过环境变量 `MORRISHK_MYSQL_ROOT_USER`、`MORRISHK_MYSQL_ROOT_PASSWORD` 由执行环境临时提供；**交付包不保存任何密码、密钥或令牌**。应用账号配置位于源码仓库 `tools/admin-api/.env.local`（本包未复制该文件）。

## 3. 安装、启动及测试命令

本交付无独立服务或启动进程；所有工具均是 CLI 测试入口。以下命令在源码仓库根目录执行，`--work-dir` 指向专用测试目录（正式运行使用 `runtime\admin-api\readiness\official-20261229\...`）：

```powershell
$php = 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe'
& $php tests/admin-api/readiness/run_persistence_suite.php --work-dir=<专用测试目录>\persistence
& $php tests/admin-api/readiness/run_recovery_suite.php    --work-dir=<专用测试目录>\recovery
& $php tests/admin-api/readiness/run_concurrency_suite.php --work-dir=<专用测试目录>\concurrency
& $php tests/admin-api/readiness/run_permission_suite.php  --work-dir=<专用测试目录>\permission
& $php tests/admin-api/stage1_integration.php --env-file=tools/admin-api/.env.local
& $php tests/admin-api/stage2b_readonly_integration.php --env-file=tools/admin-api/.env.local
```

前端回归（在 `E:\workspace\独立站\morrishk-site-foundation-wt\admin` 目录）：

```powershell
& 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe' node_modules\vitest\vitest.mjs run
```

CLI 工具（仅测试目录使用）：

```powershell
& $php tools/admin-api/audit_gate_check.php --audit-dir=<测试审计目录>
& $php tools/admin-api/audit_recover.php --audit-dir=<测试审计目录> --lock-dir=<锁目录>
& $php tools/admin-api/audit_manual_resolve.php --audit-dir=<测试审计目录> --lock-dir=<锁目录> --operation-id=<op> --product-id=<id> --operator=<操作者> --reason=<原因> --resolved-as=committed|failed
```

`run_*_suite.php` 需要临时环境变量 `MORRISHK_MYSQL_ROOT_USER` / `MORRISHK_MYSQL_ROOT_PASSWORD` 才能执行涉及合成的 DB 写入/恢复路径（R06、R11–R15、R16 中已披露的一次性测试写入）；密码值不在文档中记录。

## 4. 交付目录结构

| 路径 | 内容 |
| --- | --- |
| `README.md` | 本说明 |
| `READINESS_AND_TEST_REPORT.md` | 实现说明、R01–R17 结果、历史证据区分、已知限制与披露 |
| `DB_PERMISSION_REPORT.md` | 数据库环境、账号权限、禁止权限与未执行变更 |
| `GIT_METADATA.md` | 仓库、分支、固定 Commit、父 Commit、变更文件、Worktree 状态 |
| `SOURCE_CHANGES.patch` | 父提交到固定提交的完整补丁 |
| `source/` | 固定提交中 31 个新增源码/测试/CLI 文件的副本 |
| `logs/` | 官方测试日志、PHP 版本/语法检查、MySQL 环境日志 |
| `evidence/` | 脱敏审计样本、worker 结果、并发结果、轮转文件清单、数据库基线与状态对比 |
| `SHA256SUMS.txt` | 本包内文件 SHA-256 清单（不含清单自身） |

## 5. 使用限制与边界

- 仅用于隔离 `morrishk_admin_test` 与合成数据；禁止直接用于生产或共享 `morris`。
- 源码仅本地提交，**未远程推送、未部署、未上线**。
- 未创建/修改数据库账号，未执行 `CREATE USER`、`ALTER USER`、`GRANT`、`REVOKE`、密码重置或权限变更。
- `ProductWriteHarness` 是测试专用路径，不是产品业务 Service；不得将其接入正常业务路由。
- 审计持久化在 PHP 7.4.3 下无 `fsync()`，仅使用 `fflush` + 回读校验；崩溃后可能出现尾部半行 JSONL，设计上 fail-closed，需恢复/人工处理，详见测试报告披露。
- Stage 2-C 实际业务编码、生产环境访问、部署、远程推送及数据库账号/权限变更仍为 `NOT_GRANTED`。
- 本工作单完成仅取得技术 Readiness 证据；是否接受、是否关闭历史披露项及是否进入 Stage 2-C 实施，由独立 Reviewer 与 Owner 另行决定。