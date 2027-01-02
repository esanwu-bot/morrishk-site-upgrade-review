# P3 REGRESSION TEST REPORT

## 1. Morrishk BFF 单元测试

命令（工作目录 `E:\workspace\独立站\morrishk-site`）：

```powershell
$env:MORRISHK_COOKIE_VALIDATION_KEY="local-test-only"
& "D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe" "vendor\bin\codecept" run unit tests/unit/ProductReadBffTest.php --no-colors
```

结果：**OK (5 tests, 15 assertions)**

覆盖：

1. 非法 `document_id` 返回 `400 INVALID_REQUEST`，不调用上游；
2. 非 loopback 上游地址返回 `503 BFF_NON_LOCAL_UPSTREAM`；
3. Secret 文件缺失返回 `503 BFF_CREDENTIAL_UNAVAILABLE`；
4. Token Endpoint 不可达返回 `502 BFF_TOKEN_ERROR`，无旧站 MySQL/伪造数据回退；
5. Scope 扩展到 `product.read evidence.read` 返回 `503 BFF_SCOPE_NOT_ALLOWED`。

完整日志：`MORRISHK_BFF_UNIT_TEST_LOG.txt`

## 2. 真实端到端回归

通过真实运行中的 Keycloak、Ds Bit API、隔离 PostgreSQL 测试数据库和 Morrishk BFF 执行 8 个请求，全部结果符合预期：

- 成功：3 个文档读取（含 `document_version=null`）；
- 不存在文档：403 透传；
- 冲突文档：500 空 body 透传（Ds Bit 内部错误边界）；
- 非法路径/空 ID：400；
- POST 方法：405。

结果文件：`BFF_E2E_RESULTS_REDACTED.json`、`dsbit_audit.jsonl`

## 3. 未执行项

- 未运行 Ds Bit 全量测试套件（本工单未修改 Ds Bit 代码；通过真实 API 调用验证）；
- 未执行旧站 MySQL 回归（本工单明确禁止使用旧站 MySQL）；
- 未执行列表、搜索、分页、`evidence.read`（不在本工单范围）。
