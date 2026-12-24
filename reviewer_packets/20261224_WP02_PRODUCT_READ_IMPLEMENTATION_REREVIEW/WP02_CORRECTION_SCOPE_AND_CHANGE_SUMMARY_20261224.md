# WP-02 修正说明（针对 dc50a74 复核的 CHANGES_REQUIRED）

- 修正提交：`1bdefc67e72ce52889e7fdfc13b8022228887620`
- 原审查提交：`fae096862f8e0a9a7fa10eafff41de5ece72e31e`
- 本地分支：`feat/product-read-wp02-20261224`（未推送应用远端）
- 修正范围：9 个文件，+297 / -24；既有未提交 `tests/integration/test_product_read_request_validation.py`、未跟踪文件均未纳入提交。

## 1. 阻塞项修正：数据库连接强制本机回环与隔离测试库

文件：`src/icpdf/api/postgres_repository.py`

`validate_database_url()` 现在通过 `psycopg.conninfo.conninfo_to_dict()` 解析 PostgreSQL 实际连接参数，而不再只检查 URL scheme 前缀：

- `host` 若存在，逗号分隔的每个值都必须属于 `127.0.0.1`、`localhost`、`::1`；
- `hostaddr` 若存在，每个值都必须属于 `127.0.0.1`、`::1`；
- `host` 与 `hostaddr` 至少存在一个，避免无主机的默认连接路径；
- 明确拒绝 `service` 连接参数，避免通过 service 文件注入非回环主机；
- 解析后的 `dbname` 必须精确等于隔离合成测试库 `icpdf_wp02_test`（包括 URL 路径和 `dbname` 查询参数覆盖两种情况）；
- 非法连接 URI、错误 scheme、非回环主机/`hostaddr`、错误库名均抛出固定文案 `ValueError`，不回显 URL 或凭据；`load_config_from_env()` 转为 `ServerConfigError`，独立服务启动前直接非零退出。

**测试覆盖**

- `tests/integration/test_product_read_postgres_repository.py`：拒绝远程 `host`、`?host=` 覆盖、远程 `hostaddr`、混合主机列表、`service` 参数、缺失主机、错误库名、`?dbname=` 覆盖；接受 `127.0.0.1`、`localhost`、`[::1]` 及 `localhost`+`hostaddr=127.0.0.1`。
- `tests/unit/test_product_read_config.py`：上述非回环/错误库名 URL 在配置加载阶段被拒绝。
- `tests/integration/test_product_read_postgres_e2e.py`：真实 `python -m icpdf.api.server` 子进程使用远程数据库 URL 时启动失败，输出 configuration error 与 loopback 拒绝原因。

**未改变披露：** 本地合成测试角色 `icpdf_wp02_test_role` 仍是测试库/表 owner，具备写权限；只读事务约束与角色最小权限问题未被本次修正伪装为已解决，生产最小权限角色仍未建立且未授权。

## 2. 阻塞项修正：成功读取审计写入失败时 fail-closed

文件：`src/icpdf/api/handlers.py`、`src/icpdf/api/audit.py`、`tests/integration/test_product_read_audit.py`

- 成功读取路径改用 `_emit_required_audit()`：配置的审计 Sink 必须先成功写入 `outcome=success, reason=read_succeeded, status_code=200` 事件，之后才返回 200 产品数据。
- 审计写入失败时不返回产品数据，直接返回既有内部错误路径（HTTP 500、空体、无 traceback/JSON/产品字段）。
- 同时通过 `icpdf.api.audit` logger 输出固定字段的运维错误记录：`product.read audit_write_failed correlation_id=... attempted_outcome=success attempted_reason=read_succeeded attempted_status_code=200`；不记录异常文本、Token、文档 ID、uid、pbk1 或响应正文。
- `JsonLineAuditSink.record()` 在 `flush()` 后增加 `os.fsync()`，记录落盘后才向成功路径返回。
- 测试已修改并新增负向覆盖：
  - `ExplodingSink` 抛异常时断言 HTTP 500、空体，且运维日志不包含 Token、文档 ID、uid、pbk1 或 Sink 异常文本；
  - 使用真实 `JsonLineAuditSink` 指向无法追加写入的目录路径时同样断言 HTTP 500、空体与脱敏运维日志。

**保留并披露的边界：**

- 非成功响应路径（400/401/403 等）若已配置的审计 Sink 写入失败，仍保留其既有契约响应，同时输出同类固定字段运维错误日志；本次按复核要求只把成功读取路径改为 fail-closed。
- `create_app()` 的测试默认 `audit_sink=None` 仍不产生审计；真实本地服务入口始终注入 `JsonLineAuditSink`。

## 3. 测试结果（`1bdefc6` 干净 detached worktree）

| 测试运行 | 结果 |
|---|---|
| WP-02 新增测试 | **80 passed**，exit 0 |
| 全部 product.read 相关测试 | **307 passed**，exit 0 |
| 完整测试套件 | **1099 passed, 21 skipped, 2 xfailed, 1 failed**，exit 1 |

完整套件唯一失败仍为既有的 `test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`；`pipeline.py` 在 `818bcad`、`fae0968`、`1bdefc6` 间未修改，失败仍由 Windows 工作树 CRLF 检出转换导致，详见 `WP02_PIPELINE_HASH_PROVENANCE.txt`。