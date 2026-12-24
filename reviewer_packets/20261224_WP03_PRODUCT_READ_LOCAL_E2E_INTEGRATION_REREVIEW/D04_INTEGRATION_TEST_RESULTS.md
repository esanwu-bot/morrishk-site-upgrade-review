# D04 集成测试结果（HTTP / JWT / JWKS / PostgreSQL / 审计）

| 字段 | 内容 |
|---|---|
| 任务 | WP-03 PRODUCT_READ_LOCAL_E2E_INTEGRATION（D-15 请求参数元数据修正复跑） |
| 执行提交 | `27e7227ac61a5beb0c6adf73d9284690f4235766` |
| 父提交（上一 WP-03 提交） | `f85ec7a54a294a6de08e8af6c23a0665c579aaaf` |
| 授权基线 | `1bdefc67e72ce52889e7fdfc13b8022228887620` |
| 执行范围 | 仅本机 loopback 合成环境 |
| 运行时间（UTC） | 2026-12-24T07:16:14.457088Z |
| 总判定（执行侧） | **ALL_PASS** |

原始结果：`runtime_evidence/wp03_e2e_results.json`；运行摘要：`runtime_evidence/wp03_e2e_summary.txt`；运行输出：`WP03_E2E_RUNNER_STDOUT_STDERR.txt`。

## 1. 真实 HTTP 服务场景

| 编号 | 场景 | 请求条件 | HTTP | 响应体/契约 | Repository 访问 | 预期审计（含固定参数名称） | 实际审计（脱敏） | 敏感泄露 | 结果 |
|---|---|---|---|---|---|---|---|---|---|
| WP03-03-01 | 正常产品读取（confirmed） | 有效 RS256 Token + product.read scope + synthetic confirmed document | 200 | product_confirmed | ACCESSED (real PostgreSQL read returned synthetic record) | success/read_succeeded/200 | success/read_succeeded/200; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-02 | 正常产品读取（pending） | 有效 RS256 Token + product.read scope + synthetic pending document | 200 | product_pending | ACCESSED (real PostgreSQL read returned synthetic pending record) | success/read_succeeded/200 | success/read_succeeded/200; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-03 | 缺少 Authorization | 请求不带 Authorization 头 | 401 | contract_error_MISSING_CREDENTIALS | NOT_ACCESSED (L1/L2 before repository; verified with DB probe) | rejected/missing_credentials/401 | rejected/missing_credentials/401; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-04 | 认证请求格式错误（Bearer 无凭证） | Authorization: Bearer（无 token） | 400 | contract_error_INVALID_REQUEST | NOT_ACCESSED (classifier before repository) | rejected/invalid_request/400 | rejected/invalid_request/400; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-05 | Token 格式错误（无法解析 JWT） | Authorization: Bearer not-a-jwt（语法为 Bearer，JWT 不可解析） | 401 | contract_error_INVALID_TOKEN | NOT_ACCESSED (L1 verification before repository) | rejected/malformed_token/401 | rejected/malformed_token/401; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-06 | 签名不正确 | Token 由另一把合成 RSA 私钥签发，kid 正常匹配 | 401 | contract_error_INVALID_TOKEN | NOT_ACCESSED (L1 verification before repository) | rejected/signature_verification_failed/401 | rejected/signature_verification_failed/401; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-07 | Token 已过期 | exp 已过期且 exp-iat<=300s，签名与 issuer/audience 均有效 | 401 | contract_error_INVALID_TOKEN | NOT_ACCESSED (L1 verification before repository) | rejected/token_expired/401 | rejected/token_expired/401; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-08 | issuer 不匹配 | Token iss 与配置 issuer 不同，签名与其余声明有效 | 401 | contract_error_INVALID_TOKEN | NOT_ACCESSED (L1 verification before repository) | rejected/issuer_mismatch/401 | rejected/issuer_mismatch/401; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-09 | audience 不匹配 | Token aud 非 dsbit-business-api，签名与其余声明有效 | 401 | contract_error_INVALID_TOKEN | NOT_ACCESSED (L1 verification before repository) | rejected/audience_mismatch/401 | rejected/audience_mismatch/401; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-10 | 缺少 product.read scope | Token 有效但 scope=openid | 403 | contract_error_FORBIDDEN | NOT_ACCESSED (L2 scope check before repository) | rejected/insufficient_scope/403 | rejected/insufficient_scope/403; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-11 | kid 不存在 | Token kid 不在合成 JWKS 中，签名使用有效私钥 | 401 | contract_error_INVALID_TOKEN | NOT_ACCESSED (L1 JWKS lookup before repository) | rejected/unknown_kid/401 | rejected/unknown_kid/401; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-12 | 产品记录不存在 | 有效 Token + product.read scope + 未播种 document_id | 403 | contract_error_FORBIDDEN | ACCESSED (real PostgreSQL query returned no row) | rejected/resource_not_found/403 | rejected/resource_not_found/403; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-13 | 非法请求路径（缺少 document_id 路径段） | GET /product/read/，未匹配路由 | 404 | framework_404 | NOT_ACCESSED (route not matched; handler not invoked) | none (route unmatched, handler not invoked) | NONE | NO | PASS |
| WP03-03-14 | 非法请求路径（多余路径段） | GET /product/read/{id}/extra，未匹配路由 | 404 | framework_404 | NOT_ACCESSED (route not matched; handler not invoked) | none (route unmatched, handler not invoked) | NONE | NO | PASS |
| WP03-03-15 | 数据库连接失败 | 有效 Token + 127.0.0.1 上仅接受 TCP 后立即关闭的探测端口作为本地 DB URL | 500 | internal_500_empty | ACCESSED (TCP probe observed connection attempt; PostgreSQL connection failed) | server_error/internal_error/500 | server_error/internal_error/500; request_parameter_names=['document_id'] | NO | PASS |
| WP03-03-16 | JWKS 服务不可用 | 服务 issuer 指向本机未监听端口 127.0.0.1:52162，首个请求触发 JWKS 获取失败 | 500 | internal_500_empty | NOT_ACCESSED (JWKS verification failed before repository) | server_error/internal_error/500 | server_error/internal_error/500; request_parameter_names=['document_id'] | NO | PASS |

说明：400/401 与 403（缺少 scope）等认证/授权拒绝路径的“不访问 Repository”由独立 DB TCP 探测服务验证（未认证和错误签名请求的 TCP 连接计数保持 0；有效请求连接计数增加 1 后因连接失败返回空体 500）。404 非法路径未匹配路由，不进入 handler，因此不产生 handler 审计记录，也不带 `WWW-Authenticate`。

所有 handler 路径（主服务 12 条 + DB 连接失败 3 条 + JWKS 不可用 1 条）的审计记录均精确包含 `"request_parameter_names":["document_id"]`，且不含文档 ID 实际值、查询串、完整 URL、请求头或 Token。

## 2. JWT / JWKS 策略检查

| 编号 | 检查项 | 结果 | 细节 |
|---|---|---|---|
| WP03-04-01 | 有效 RS256 Token 通过验证且 JWKS 缓存命中（两次请求仅抓取一次） | PASS | client_id=synthetic-client-01, jwks_fetch_count=1 |
| WP03-04-02 | 不同私钥签发 Token 被拒绝 | PASS | rejected reason=signature_verification_failed |
| WP03-04-03 | 过期 Token 被拒绝（零 leeway） | PASS | rejected reason=token_expired |
| WP03-04-04 | issuer 不匹配被拒绝 | PASS | rejected reason=issuer_mismatch |
| WP03-04-05 | audience 不匹配被拒绝 | PASS | rejected reason=audience_mismatch |
| WP03-04-06 | kid 精确匹配；新鲜缓存期内未知 kid 不触发额外抓取 | PASS | rejected reason=unknown_kid, fetch_delta=0 |
| WP03-04-07 | RSA 公钥长度 <2048 被策略排除 | PASS | 1024-bit key skipped; rejected reason=unknown_kid |
| WP03-04-08 | JWKS 60s 缓存过期后按策略刷新并接受新 kid | PASS | jwks_fetch_count=2 |
| WP03-04-09 | 并发刷新由单次在途刷新合并（8 并发只抓取一次） | PASS | fetch_delta=1 |
| WP03-04-10 | JWKS 503 时 fail-closed | PASS | fail-closed JwksUnavailableError: JWKS refresh failed |
| WP03-04-11 | JWKS 慢响应触发 3s 总 deadline 并 fail-closed | PASS | fail-closed after 2.43s (configured total deadline 3s) |

主服务端到端运行中 JWKS 仅抓取 **1 次**（`primary_jwks_fetch_count=1`），覆盖多次有效读取与未知 kid 请求；缓存/过期刷新/并发刷新/503/慢响应在独立策略检查中验证。慢响应 fail-closed 实测约 2.42s（配置总 deadline 3s、连接/读取各 2s）。JWKS 503 与慢响应的外部 HTTP 形态仍保留为 Owner 未决项，本报告只记录本地实测的 500 空体。

## 3. PostgreSQL 只读与连接边界

- 测试库：`postgresql://icpdf_wp02_test_role@127.0.0.1:5432/icpdf_wp02_test`（仅本机合成测试库）
- confirmed 读取正确：`True`
- pending 读取正确（uid/pbk1/document_version 为 null）：`True`
- 不存在记录抛出 `ProductNotFoundError` 且无其他产品信息：`True`
- 测试前后行数（identities, documents, pending）：`[1, 1, 1]` → `[1, 1, 1]`，未改变：`True`
- 只读事务探针：`transaction_read_only=on`，写入被阻止=`True`，SQLSTATE=`25006`，探针前后 pending 行数 `1` → `1`
- 远程/非法数据库 URL 拒绝（8 类）：`{'remote_host': True, 'host_query_override': True, 'remote_hostaddr': True, 'mixed_host_list': True, 'service_parameter': True, 'missing_host': True, 'wrong_database_name': True, 'dbname_query_override': True}`

角色与权限实查（完整原值见 JSON）：

| 项目 | 值 |
|---|---|
| 当前角色 / 当前库 / 来源 | `icpdf_wp02_test_role` / `icpdf_wp02_test` / `127.0.0.1:5432` |
| 角色属性（rolname, rolsuper, rolcreaterole, rolcreatedb, rolcanlogin） | `[icpdf_wp02_test_role, false, false, false, true]` |
| 数据库 owner | `icpdf_wp02_test_role` |
| 三张表 owner | `product_read.pending_product_records` / `product_documents` / `product_identities` 均为 `icpdf_wp02_test_role` |
| 表级有效权限 | `SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER`（由 owner 身份获得） |

保留披露：测试角色是测试库/表 owner，具有 owner 写权限；只读事务能阻止当前 Repository 事务中的写操作，但不等于数据库角色级最小权限。未建立或声称已建立生产最小权限角色。Repository 源代码仅执行参数化 `SELECT`，事务开始先执行 `SET TRANSACTION READ ONLY`；行数未变且写入探针被 SQLSTATE `25006` 拒绝。

## 4. D-15 审计检查

| D-15 检查字段 | 实际审计字段 | 本任务实测 |
|---|---|---|
| caller | `caller_client_id`（仅认证通过后写入） | 已验证：成功 200 / 403 resource_not_found / DB 失败含 `synthetic-client-01`；未认证失败不含该字段 |
| time | `timestamp` | ISO-8601 UTC，16 条审计记录均存在 |
| interface | `operation` | 固定 `product.read` |
| request parameters（仅允许的最小字段） | `request_parameter_names` | 固定白名单元数据 `["document_id"]`；不记录 `document_id` 实际值、查询串、完整 URL 或请求头 |
| result | `outcome` + `reason` + `status_code` | 成功 `success/read_succeeded/200`；拒绝与内部错误按场景记录 |
| client IP | `client_ip` | 主服务、DB 探测与 JWKS 故障服务均为 `127.0.0.1` |
| Correlation ID | `correlation_id` | 16 条审计记录均有；400/401/403 契约错误响应 `error.correlation_id` 与审计记录匹配 |

- 主服务审计记录数：**12**，JSONL 全部可独立解析；字段仅为允许集合；无 Token、文档 ID 值、uid、pbk1、数据库 URL、查询串、完整 URL 或异常堆栈。
- 所有 12 条主服务审计均含 `request_parameter_names: ["document_id"]`；`primary_audit_schema_and_secret_check.request_parameter_names_fixed_on_all_records=true`。
- 成功读取先审计后返回；审计 Sink 写入失败时 500 空体且不返回产品数据（WP-02 既有测试及本轮回归）。
- `AuditEvent.__post_init__` 校验参数名称固定白名单；白名单之外名称（测试使用 `authorization`）被 `ValueError` 拒绝。
- `JsonLineAuditSink.record` 在 `flush()` 后执行 `fsync()`（WP-02 既有单测断言每次 record 调用一次 `os.fsync`）。
- 非成功响应路径的审计写入失败保留契约响应并输出脱敏运维日志（WP-02 既有测试验证 401 保留与日志脱敏）。
- 审计样例：`runtime_evidence/wp03_primary_audit.jsonl`、`wp03_db_failure_audit.jsonl`、`wp03_jwks_unavailable_audit.jsonl`。

## 5. 结论

执行侧判定所有 WP-03 本地合成 E2E 检查通过；上一 Reviewer 阻塞项（D-15 请求参数元数据缺项）已修正并验证。未观察到认证绕过、无效 Token 被接受、远程 DB 连接生效、未审计成功返回、未批准参数名称进入审计或敏感信息泄露。本判定等待独立 Reviewer 复核，不代表 `WP03_APPROVED` 或 `PRODUCT_READ_READY`。
