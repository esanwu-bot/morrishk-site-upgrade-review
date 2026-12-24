# WP-02 复核重点披露（执行侧，供独立 Reviewer 判断）

> 对象：应用提交 `fae096862f8e0a9a7fa10eafff41de5ece72e31e`。本文件只是执行侧对当前实现行为的披露，不是 Reviewer 结论，也不构成 `PASS`。

## 1. JWKS 刷新边界

- 实现：`src/icpdf/api/jwt_verifier.py`
  - 常量：`JWKS_CACHE_TTL_SECONDS = 60.0`，`JWKS_REFRESH_COOLDOWN_SECONDS = 30.0`，`JWKS_TOTAL_DEADLINE_SECONDS = 3.0`，连接/读取各 2 秒。
  - `_get_public_key` 使用 `threading.Condition` 串行化刷新：同一进程只有一个在途刷新，其他请求等待并共享结果；`_last_refresh_attempt` 在发起刷新时设置，成功/失败均计入冷却。
  - 冷却期内：缓存新鲜且无匹配 `kid` → `TokenInvalidError("unknown_kid")`；缓存过期或不存在 → `JwksUnavailableError`；刷新成功仍无匹配 → `TokenInvalidError("unknown_kid")`。
  - `HttpJwksFetcher` 使用独立工作线程加总 deadline 等待；超时调用 `client.close()` 并抛出 `JwksFetchError`；不跟随重定向，不重试。
  - `JwksUnavailableError` 不是 `TokenInvalidError`；当前 `handlers.py` 的兜底将其映射为既有内部错误路径（空体 HTTP 500），未在代码/测试中把该外部形态声明为 v4 契约或最终 500 空体契约。
- 测试：`tests/unit/test_product_read_jwt_verifier.py` 覆盖算法/`kid`/JWKS 策略、缓存 TTL、冷却、并发单次刷新、超时、异常 fail-closed；`tests/integration/test_product_read_audit.py` 另有不锁定外部 HTTP 形态的 JWKS 不可用 fail-closed 用例。

## 2. D-15 审计可靠性

- 实现：`src/icpdf/api/audit.py`、`src/icpdf/api/handlers.py`
  - 覆盖事件：`invalid_request`、`missing_credentials`、`invalid_token`、`insufficient_scope`、`resource_not_found`、`read_succeeded`、`verifier_not_configured`、`output_boundary_failure`、`internal_error`。
  - 记录字段：`operation`、`correlation_id`、`outcome`、`reason`、`status_code`、`timestamp`，以及已认证时的 `caller_client_id`；不记录 Token、Secret、请求头、文档 ID、uid/pbk1 或响应正文。
  - **已知边界（需 Reviewer 重点判断）：** `handlers._emit_audit` 捕获审计写入异常并继续返回原响应；`JsonLineAuditSink.record` 每次追加写并 `flush()`，不 `fsync`。因此当前实现下，审计写入失败时接口仍可能返回 200 成功且没有对应审计记录，也没有单独的“审计写入失败”事件。该行为是执行侧为不改变合约响应而作的选择，未宣称满足更强审计可靠性要求。

## 3. PostgreSQL 只读边界与角色权限

- 实现：`src/icpdf/api/postgres_repository.py`
  - 查询使用 psycopg 参数化 `%s`，无字符串拼接。
  - 每次读取在事务内先执行 `SET TRANSACTION READ ONLY` 再执行单条只读 `SELECT`。
- 实际测试库证据：`WP02_DATABASE_ROLE_AND_READONLY_EVIDENCE.txt`
  - 本机 PostgreSQL 16.10，测试库 `icpdf_wp02_test`，当前角色 `icpdf_wp02_test_role`。
  - 角色非 superuser、无 `rolcreatedb` / `rolcreaterole`，可登录；但它是该隔离合成测试库及 `product_read` 表的 owner，因此**拥有 INSERT/UPDATE/DELETE/TRUNCATE 等写权限，不是生产最小权限只读角色**。
  - 以该 owner 角色在 `SET TRANSACTION READ ONLY` 事务内尝试 INSERT 被 PostgreSQL 以 SQLSTATE `25006` 拒绝；事务前后行数一致。
  - 未创建或部署生产/预发数据库角色；生产最小权限方案属于后续环境授权范围。

## 4. 其他交付边界

- `server.py` 仅允许 `127.0.0.1` 绑定；非回环 host 配置在启动时失败。
- 应用仓库仅本地提交 `fae0968`，未推送到远端。
- 未部署 Keycloak，未生成真实密钥/`client_secret`，未连接生产/预发或真实数据。
- `product.read` 仍为 `NOT_READY`；不由测试通过直接推导 `READY`。