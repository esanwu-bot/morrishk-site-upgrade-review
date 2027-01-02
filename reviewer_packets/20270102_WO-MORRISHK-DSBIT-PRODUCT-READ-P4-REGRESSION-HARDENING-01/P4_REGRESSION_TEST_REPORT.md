# P4 REGRESSION TEST REPORT

## 1. 单元测试

命令：

```powershell
$env:MORRISHK_COOKIE_VALIDATION_KEY="local-test-only"
& "D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe" "vendor\bin\codecept" run unit tests/unit/ProductReadBffTest.php --no-colors
```

结果：**OK (6 tests, 22 assertions)**，日志见 `P4_UNIT_TEST_LOG.txt`。

覆盖：

1. 非法 `document_id` → 400 `INVALID_REQUEST`；
2. 非 loopback 上游 → 503 `BFF_NON_LOCAL_UPSTREAM`；
3. Secret 文件缺失 → 503 `BFF_CREDENTIAL_UNAVAILABLE`；
4. Token Endpoint 不可达 → 502 `BFF_TOKEN_UNAVAILABLE`，无旧 MySQL/伪造数据回退；
5. JSON 顶层类型校验：接受对象，拒绝 `[]`、非空数组、字符串、数字、`null`、非法 JSON；
6. Scope 扩展 → 503 `BFF_SCOPE_NOT_ALLOWED`。

## 2. 真实端到端回归

对真实运行中的 Keycloak、Ds Bit API、隔离测试数据库和 Morrishk BFF 执行 8 个用例，结果见 `P4_E2E_RESULTS_REDACTED.json`：

| 用例 | 状态 | 错误码/字段 |
| --- | --- | --- |
| `doc-wp04-confirmed-001` | 200 | v4 字段正确 |
| `doc-wp04-confirmed-002` | 200 | v4 字段正确 |
| `doc-wp04-confirmed-nullver-001` | 200 | `document_version=null` |
| `doc-does-not-exist-001` | 403 | `FORBIDDEN`（透传） |
| `doc-wp04-conflict-001` | 502 | `BFF_UPSTREAM_INTERNAL_ERROR`（P4 安全映射） |
| `bad%5Cid` | 400 | `INVALID_REQUEST` |
| 空 ID | 400 | `INVALID_REQUEST` |
| POST | 405 | `METHOD_NOT_ALLOWED` |

审计日志 `P4_AUDIT_LOG.jsonl` 确认 Ds Bit 调用方为 `morrishk-product-read-local`，并记录成功/不存在/内部错误结果；日志不含文档 ID、Token 或 Secret。

## 3. 本地故障注入

`P4_FAULT_INJECTION_RESULTS_REDACTED.json` 记录 15/15 通过：

- 上游空 500 → 502 `BFF_UPSTREAM_INTERNAL_ERROR`
- 上游无效 JSON → 502 `BFF_UPSTREAM_INVALID_RESPONSE`
- 上游顶层空数组 `[]` / 非空数组 / JSON 字符串 / 数字 / `null` → 502 `BFF_UPSTREAM_INVALID_RESPONSE`
- 上游 JSON 503 → 503 `UPSTREAM_TEST` 透传
- 上游连接断开 → 502 `BFF_UPSTREAM_UNAVAILABLE`
- 上游超时 → 504 `BFF_UPSTREAM_TIMEOUT`
- Token 响应非法 JSON / 顶层数组 / 字符串 / 数字 / `null` → 502 `BFF_TOKEN_INVALID_RESPONSE`

说明：上述使用临时本地 fake upstream，仅验证 BFF 错误处理，不计入真实 Ds Bit E2E；真实 Ds Bit 停服中断未测试。

## 4. 未执行/未覆盖

- 未运行 Ds Bit 全量测试套件（未修改 Ds Bit 代码）；
- 未执行旧站 MySQL 回归（明确禁止作为回退数据源）；
- 未执行真实上游停服测试（不停止现有服务）；
- 列表、搜索、分页、`evidence.read` 不在范围。
