# Stage 2-C Readiness 与测试报告

**工作单：** WO-MORRISHK-ADMIN-02-STAGE2C-READINESS-01  
**日期：** 2026-12-29  
**固定提交：** `12d82c7f595c5d9a7339bee1918703fbb210d496`  
**总体结论（自测）：** R01–R17 均已执行并取得通过日志；其中 R16 为 `PASS_WITH_DISCLOSURE`（使用本机既有 root 管理凭据写入隔离合成数据）。本结论为实施方自测结果，独立 Reviewer 尚未审查，不构成 Owner 接受或 Stage 2-C 实施授权。

## 1. 基线、环境与 Fixture

| 项目 | 实际值 |
| --- | --- |
| Step 2-B 依赖提交（父提交） | `88ca9ef2ab4295b59c7a369f80a71bea8b3b69dd`，OWNER_ACCEPTED_WITH_DISCLOSURE |
| 本轮分支 | `feat/20261229-wo-morrishk-admin-02-stage2c-readiness` |
| 本轮固定提交 | `12d82c7f595c5d9a7339bee1918703fbb210d496`（31 files changed, 3329 insertions） |
| PHP | PHP 7.4.3 NTS（CLI），`D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe`；`fsync()` 不存在 |
| MySQL | MySQL 5.7.26；`innodb_lock_wait_timeout=120`，`innodb_deadlock_detect=1` |
| 数据库 | 隔离库 `morrishk_admin_test`（未访问生产/共享 `morris`） |
| 测试数据 | 合成产品 10001–10005 及既有合成数据；所有表 InnoDB |
| 表数据量（实际 COUNT） | `snsii_manage`=5、`snsii_product`=5000、`snsii_product_search`=5000、`snsii_product_category`=3（`information_schema.TABLES.TABLE_ROWS` 对 `snsii_product` 的估计值 4872 为 InnoDB 近似行数，非实际计数） |
| 官方运行目录 | `E:\workspace\独立站\morrishk-site-foundation-wt\runtime\admin-api\readiness\official-20261229\{persistence,recovery,concurrency,permission}` |
| 应用只读凭据 | `morrishk_admin_test@127.0.0.1` 与 `@localhost`：USAGE + 四表 SELECT |
| 测试写入凭据（已披露） | 本机既有 root 管理凭据，仅通过临时环境变量提供，仅用于 `morrishk_admin_test` 合成行；密码未写入本包 |

历史基线保留：Stage 2-A 原包 `bda7870e...`、R1 `39441be1...`、R2 `b0c2383c...`、R3 `ddab4687...` 与 Stage 2-B 固定提交 `88ca9ef2...` 均未修改。

## 2. 实现说明与边界

### 2.1 Persistence Helper 与审计

- `components/admin/readiness/PersistenceHelper.php`：采用追加式 JSONL（`audit.jsonl`），每条记录包含 `schema=morrishk.admin.audit.v1`、`event`、`operation_id`、`product_id`、`record_id`、`recorded_at`、`record_sha256` 等字段；扫描时按行校验 JSON 完整性、`record_sha256` 与事件必填字段。
- 并发：append / readAll / rotate 统一在 `audit.lock` 上通过 `ProcessLock` 有界 `flock` 串行；连接、编码、校验和、格式错误或写入失败均抛 `PersistenceException`；写入后在同一锁内回读校验（read-back），不匹配则尽量截断到追加前长度并失败，不虚报成功。
- 持久化边界（披露）：PHP 7.4.3 无 `fsync()`，实际路径使用 `fflush()` + 回读校验；不承诺掉电级落盘，只保证进程正常运行下的写入顺序与读回一致。代码检测到 `fsync()` 存在时会调用，但本次运行环境未触发。
- 敏感字段：对记录键名执行禁用模式（`password`、`token`、`access_token`、`secret`、`evidence` 等）递归拒绝；这是键名拒绝而非对任意文本值的内容 DLP 扫描，因此调用方不得把敏感值放入普通字段。
- 轮转：`rotate()` 在空 active 文件时返回 null；非空时在同锁内生成递增 `audit-0000NN.jsonl` 并重建空 active；扫描按轮转编号升序再读 active，保持全局顺序。当前实现不自动清理历史轮转文件，保留全部轮转文件。

### 2.2 AuditGate 与恢复机制

- `AuditGate::scan()` 从全量审计记录推导每个 operation 的开放状态与阻塞产品：存在 `pending_commit` 且无闭合事件（`committed`/`failed`/`recovery_unresolved`/`manual_resolution`）即为 open；存在 `recovery_unresolved` 且无 `manual_resolution` 即阻塞。扫描覆盖缺失 active 文件、空行、非法 JSON、校验和不符、无效 schema/event 等，任何异常均返回/抛出 fail-closed（`AuditGateUnavailableException`，业务码 50302）。
- `AuditGate::assertProductWritable()` 对阻塞产品抛 `PendingRecoveryException`（40905）；无关联 open operation 的产品不受影响。
- `AuditRecovery::recoverAll()`：先获取全局 `recovery.lock`，再逐产品获取 `product-<id>.lock`，在锁内重新扫描后按实际 revision 判定：
  - 当前 revision == `before_revision` → 追加 `failed`；
  - 当前 revision == `expected_after_revision` → 追加 `committed`；
  - 其他 revision → 追加 `recovery_unresolved`（不自动清除，后续扫描继续阻断，除非人工解除）。
  - 已 `recovery_unresolved` 的 operation 在自动恢复中跳过；不修改或删除既有记录，只追加。
  - 全局锁或产品锁超时抛 `AuditGateUnavailableException` 并保持 pending 不变（fail-closed），锁释放后可重试成功。
- `manualResolve()`：要求 `operation_id`、`product_id`、`operator`、`reason`、`resolved_as=committed|failed`，校验 operation 未关闭且产品一致后追加 `manual_resolution` 持久化记录；原 `pending_commit`/`recovery_unresolved` 保留，重启后门禁按追加记录解除。CLI 人工解除不内置身份认证，属于测试专用工具，正式使用前需另行设计授权与身份边界。

### 2.3 未知 COMMIT 处理

`CommitFaultInjector` 提供四类测试结果，`ProductWriteHarness` 在事务内更新主表与搜索表、追加 `pending_commit` 后调用：

| 模式 | 行为 | 审计终态 |
| --- | --- | --- |
| `success` | 真实 `PDO::commit()` 返回成功 | 仅明确成功才追加 `committed` |
| `confirmed_failure` | 真实 `PDO::rollBack()` 返回失败 | 仅明确未提交才追加 `failed` |
| `lost_after_commit` | 真实 `PDO::commit()` 后抛 `CommitResponseUnknownException` | 不写终态，仅保留 `pending_commit`；门禁持续阻断，恢复按 revision 核对为 `committed` |
| `lost_before_commit` | 真实 `PDO::rollBack()` 后抛 `CommitResponseUnknownException` | 不写终态，仅保留 `pending_commit`；门禁持续阻断，恢复按 revision 核对为 `failed` |

测试披露：未知结果是在同一 PHP 进程内通过故障注入器模拟（真实 commit/rollback 后抛出 `COMMIT_RESULT_UNKNOWN`），并非真实网络断连或 MySQL 驱动超时故障注入；已验证数据库状态、审计 pending、门禁阻断与后续恢复核对的完整语义。

### 2.4 Revision、行锁、事务与搜索索引

`ProductWriteHarness::updateProduct()` 为测试专用路径：先断言当前库为 `morrishk_admin_test` 且主表、搜索表均为 InnoDB；默认先过 `AuditGate`；事务内 `SELECT ... FOR UPDATE` 锁定 `snsii_product` 行，使用 `ProductRevision::fromRow()` 计算 revision 并与 `expectedRevision` 做 `hash_equals` 校验，过期即抛 `RevisionConflictException`（40903）；仅允许 `Description/Quantity/UnitPrice/Mid/SmallCat` 字段，拒绝无变化更新；同事务内锁定并同步 `snsii_product_search`（`PartNumber/BigCat/SmallCat/Mid`），随后追加 pending 并提交/回滚。异常映射：MySQL 1205 锁等待超时、1213 死锁统一转 `DatabaseLockException`，回滚并安全报告。未实现 Controller、Service 或 HTTP 路由。

## 3. R01–R17 测试结果

所有“本次结果”均来自 `logs/` 中官方日志，由固定提交 `12d82c7f...` 对应代码实际执行产生。

| ID | 测试项目 | 实际结果摘要 | 状态 | 日志 |
| --- | --- | --- | --- | --- |
| R01 | PHP Persistence Helper | 实际 PHP 7.4.3 NTS 验证；`fsync` 缺失已记录；目录/active 初始化、追加后扫描、校验和字段与回读有效 | PASS | `logs/R01_R05_persistence.log` |
| R02 | JSONL 审计 | 两条追加顺序、必填字段、唯一 `record_id`、校验和完整；敏感键与 `evidence` 键被拒且未落盘；文件恰好两条换行终止行 | PASS | 同上 |
| R03 | 持久化失败 | 写入失败抛 `PersistenceException`，扫描失败/损坏 fail-closed，50302；失败操作未触碰有效审计文件（前后 SHA-256 一致） | PASS | 同上 |
| R04 | 并发审计追加 | 4 个真实 PHP 进程 × 25 条并发追加，共 100 条，无丢失、无重复 operation、无行交错且每进程顺序保持 | PASS | 同上 |
| R05 | 审计轮转 | 追加者与轮转者并发：30 次轮转、60 条记录，轮转发生在追加期间，无丢失，跨轮转文件与 active 全局顺序保持 | PASS | 同上 |
| R06 | 崩溃及重启 | 真实进程被 kill 造成半行 JSONL 后门禁 fail-closed；pending 跨进程阻断；恢复锁被占用时超时 fail-closed 后重试成功；重复恢复幂等；DB 已提交但缺终态审计时可恢复判定 committed | PASS | `logs/R06_R11_recovery.log` |
| R07 | 损坏记录 | 缺换行、空行、非法 JSON、错误校验和、缺失 active 均 fail-closed 50302 | PASS | 同上 |
| R08 | pending_commit | 阻断该产品写入（40905），无关产品不阻断；扫描报告 open operation；新实例重启后仍保持 | PASS | 同上 |
| R09 | recovery_unresolved | 阻断写入；自动恢复不解除 unresolved；拒绝非法 `resolved_as`；人工解除追加记录并在重启后清门禁；原始 pending/unresolved 保留 | PASS | 同上 |
| R10 | 人工解除 | CLI 退出 0，记录含 operator/reason/resolved_as/resolved_at 可追溯；全新进程重启后门禁仍解除且持久化记录存在 | PASS | 同上 |
| R11 | 未知 COMMIT | 四模式全部覆盖：明确成功→committed 且 DB/搜索一致；明确失败→failed 且 DB 不变；lost_after→未知且实际已提交，仅 pending、门禁阻断、恢复核对 committed；lost_before→未知且 DB 未提交，仅 pending、恢复核对 failed；未知未解决期间第二次写入被门禁阻断；合成产品 10001/10002 最终恢复快照 | PASS | 同上；`evidence/r11_*` |
| R12 | Revision 冲突 | 第一次更新提交；携带过期 revision 的竞争更新被拒（40903），DB 保留第一次更新未静默覆盖；仅成功更新被审计 | PASS | `logs/R12_R15_concurrency.log` |
| R13 | 行锁/死锁/超时 | 行锁竞争等待后按 revision 拒绝、无丢失更新；锁等待超时安全报告 1205 且 DB 不变；真实 InnoDB 死锁（交叉顺序加锁）被安全报告 1213，worker 退出 0 且未写数据 | PASS | 同上 |
| R14 | 事务回滚 | 注入失败后主表与搜索表均回滚；pending 之前失败不残留 pending 审计 | PASS | 同上 |
| R15 | 搜索索引 | 前置条件确认：`snsii_product_search` 存在、InnoDB、列匹配、应用只读凭据可读；主表/搜索表事前一致；提交更新后共享字段一致；事务失败回滚后保持一致；最终合成产品恢复 | PASS | 同上 |
| R16 | 最小权限 | 应用账号仅 USAGE + 四表 SELECT；无 INSERT/UPDATE/DELETE/CREATE/DROP/ALTER/ALL/GRANT OPTION、无 schema 级及 `morris` 权限；应用账号 UPDATE/INSERT 被拒且无数据变化；确认写入测试使用本机既有 root 管理凭据并披露 | PASS_WITH_DISCLOSURE | `logs/R16_permission.log` |
| R17 | 回归测试 | 见 3.1：三项均本次重新执行通过 | RE_EXECUTED_PASS | 见 3.1 |

汇总：R01–R05 = 35 passed / 0 failed；R06–R11 = 60 passed / 0 failed；R12–R15 = 27 passed / 0 failed；R16 = 22 passed / 0 failed；四套件合计 144 项断言全部通过，退出码均为 0。R17 回归合计 48 + 64 + 11 = 123 项通过，退出码均为 0。

### 3.1 R17 回归证据分类

| 回归项 | 命令 | 本次结果 | 证据分类 |
| --- | --- | --- | --- |
| Stage 1 后端集成 | `php tests/admin-api/stage1_integration.php --env-file=tools/admin-api/.env.local` | 48 passed / 0 failed；`EXIT_CODE=0` | `RE_EXECUTED_PASS` |
| Stage 2-B 只读后端集成 | `php tests/admin-api/stage2b_readonly_integration.php --env-file=tools/admin-api/.env.local` | 64 passed / 0 failed；`EXIT_CODE=0` | `RE_EXECUTED_PASS` |
| 前端 Vitest（admin） | `node node_modules\vitest\vitest.mjs run`（工作目录 `admin/`） | 3 test files passed；11 tests passed；`EXIT_CODE=0` | `RE_EXECUTED_PASS` |

历史报告中的 Stage 1 48/48、Stage 2-B 64/64 与前端 3 files / 11 tests 仅作为历史参考；本包未用历史数字冒充本次结果，上表三项均在提交 `12d82c7f...` 上重新执行并保存官方日志：`logs/R17_stage1_integration.log`、`logs/R17_stage2b_readonly_integration.log`、`logs/R17_frontend_vitest.log`。

## 4. 历史披露项处理状态（不静默关闭）

| ID | 原披露 | 本工作单证据 | 处理状态 |
| --- | --- | --- | --- |
| F-02 | 外部 Persistence Helper 尚未完成运行时验证 | R01–R05、R07、R10 真实 PHP 7.4.3 运行时验证 | **建议关闭，待独立 Reviewer 确认**；本包不自行标记 CLOSED |
| F-06 | 部分 Stage 1 修复仍在已接受固定提交之外 | 本工作单未触碰工作区中既有 dirty 文件，未修改 Stage 1 基线 | **保持未关闭/范围外** |
| F-07 | 历史 Hash 验证披露 | 本包提供 SHA256SUMS.txt 与固定提交源码副本，但不追溯重算历史包 Hash | **保持未关闭/未追溯关闭** |
| F-11 | 协调锁和并发验证要求 | R04、R05、R06 锁竞争、R12、R13、R14、R15 真实进程/DB 并发验证 | **建议部分解决，待独立 Reviewer 评估** |
| F-12 | Stage 2-B Fixture 脚本涉及的数据库账号及权限操作未获追溯性授权 | 本轮未执行任何账号或权限变更；R16 披露写入测试使用既有本机 root 凭据 | **保持未关闭；追溯授权问题仍未解决** |

## 5. 已知限制、缺陷与未完成事项

1. **PHP 7.4.3 无 `fsync()`**：审计持久化使用 `fflush()` + 回读校验，不具备掉电/内核崩溃级落盘保证；这是运行时能力限制，已在 R01/R02 日志记录并由代码 `fsyncUsed()` 暴露。
2. **未知 COMMIT 为进程内故障注入**：不是真实网络断连；已验证结果分类、门禁阻断、恢复核对语义，但未在真实网络故障或代理层验证。
3. **锁实现为单机本地 flock**：`audit.lock`、`recovery.lock`、`product-*.lock` 适用于同一主机本地文件系统；不声明适配 NFS/SMB 或多主机共享目录。
4. **门禁/恢复为测试专用组件**：未接入任何业务路由或后台任务；人工解除 CLI 无用户认证与权限模型，不应直接暴露为业务入口。
5. **审计敏感信息控制为键名拒绝**：不扫描普通字段值的秘密内容；调用方须遵守字段白名单。
6. **轮转无自动保留上限**：当前保留全部 `audit-0000NN.jsonl`，长期运行需另有归档/清理策略（本工作单未定义）。
7. **R16 披露**：应用账号仅为只读；测试写入依赖本机既有 root 管理凭据，未创建最小权限写账号，因数据库账号/权限变更未获授权。
8. **独立审查未完成**：本交付尚未经过独立 Reviewer 审查；按工作单第 7/8 节，完成条件包括 Reviewer 审查。Reviewer 结论可能为 PASS / PASS_WITH_DISCLOSURE / FAIL / INCOMPLETE，本包不预设结论。
9. **Stage 2-C 实际业务实现未开始**：未实现产品新增/编辑 Controller、Service、HTTP 接口、前端写入入口，`config/admin-api.php` 未改，未远程推送，未部署。