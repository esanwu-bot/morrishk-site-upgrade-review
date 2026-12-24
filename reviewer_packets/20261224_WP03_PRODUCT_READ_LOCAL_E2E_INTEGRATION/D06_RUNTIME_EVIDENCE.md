# D06 运行证据（脱敏）

## 1. 运行摘要

来源：`WP03_E2E_RUNNER_STDOUT_STDERR.txt`（干净 worktree，`f85ec7a`）：

```text
exit_code: 0
all_pass=True
http_scenarios=14/14
boundary_scenarios=2/2
jwks_policy_checks=11/11
primary_jwks_fetch_count=1
primary_audit_records=12
```

原始结构化结果：`runtime_evidence/wp03_e2e_results.json`；摘要：`runtime_evidence/wp03_e2e_summary.txt`。

## 2. 审计样例（脱敏 JSONL）

`runtime_evidence/wp03_primary_audit.jsonl` 共 12 条，均为可独立解析 JSON；主服务字段仅包含 `operation`、`correlation_id`、`outcome`、`reason`、`status_code`、`timestamp`、`client_ip`，认证通过后另含 `caller_client_id`。样例（节选）：
- 成功读取：`outcome=success, reason=read_succeeded, status_code=200, caller_client_id=synthetic-client-01, client_ip=127.0.0.1`，含 UUID `correlation_id` 与 UTC `timestamp`。
- 未认证拒绝：`outcome=rejected, reason=missing_credentials, status_code=401, client_ip=127.0.0.1`，无 `caller_client_id`。
- 未知 kid：`outcome=rejected, reason=unknown_kid, status_code=401, client_ip=127.0.0.1`，无 `caller_client_id`。
- 记录不存在：`outcome=rejected, reason=resource_not_found, status_code=403, caller_client_id=synthetic-client-01, client_ip=127.0.0.1`。

其他边界服务审计：
- `runtime_evidence/wp03_db_failure_audit.jsonl`：missing_credentials / signature_verification_failed / internal_error（有效请求数据库连接失败，空体 500）。
- `runtime_evidence/wp03_jwks_unavailable_audit.jsonl`：internal_error（JWKS 获取失败，空体 500，未认证通过）。

## 3. 秘密与敏感信息检查

- 脚本进程内临时生成合成 RSA 私钥与 Token；交付包不包含任何私钥、`client_secret`、生产 Token 或真实凭据。
- 对主服务 12 条审计文本、各 HTTP 响应（错误路径）及运维错误日志进行了 Token、数据库 URL、文档 ID、uid、pbk1、Sink 异常文本检查，结果为无泄露（`sensitive_leak=false`；测试断言通过）。
- 成功 200 响应按冻结 v3 契约返回合成产品字段（`document_id`、`uid`、`pbk1` 等仅为合成数据），这是接口正常输出，不属于错误响应泄露。
- 脚本输出不写回任何请求 Token；运行结果 JSON 中只有场景条件与脱敏审计快照。

## 4. 关键运行结果文件

| 文件 | 内容 |
|---|---|
| `runtime_evidence/wp03_e2e_results.json` | 16 个 HTTP/边界场景的完整字段、11 个 JWKS 检查、数据库角色/只读/URL 拒绝结果 |
| `runtime_evidence/wp03_e2e_summary.txt` | 运行摘要 |
| `runtime_evidence/wp03_primary_audit.jsonl` | 主服务完整脱敏审计样例（12 条） |
| `runtime_evidence/wp03_db_failure_audit.jsonl` | DB 连接失败边界服务审计样例（3 条） |
| `runtime_evidence/wp03_jwks_unavailable_audit.jsonl` | JWKS 不可用服务审计样例（1 条） |
| `WP03_E2E_RUNNER_STDOUT_STDERR.txt` | E2E runner 运行输出及退出码 |
| `WP03_TEST_*_OUTPUT.txt` | 三组回归测试原始输出 |