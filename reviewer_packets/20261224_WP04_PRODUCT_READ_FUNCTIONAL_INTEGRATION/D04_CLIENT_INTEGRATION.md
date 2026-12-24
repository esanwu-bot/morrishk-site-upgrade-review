# D04 调用方 HTTP 客户端联调

固定提交：`96ec641547880910ec3989c3f797d666291e0067`；客户端源码快照：`source_snapshots/wp04_local_client.py`；单测：`tests/unit/test_wp04_local_client.py`；真实服务联调：`tools/wp04_business_integration.py`、`runtime_evidence/wp04_runner_output/wp04_results.json`。

## 客户端设计

- 类：`ProductReadClient(base_url, *, token=None, timeout=5.0)`；
- 配置边界：仅接受 `http`/`https`、显式端口、主机为 `127.0.0.1`/`localhost`/`::1`、无凭据、无路径/查询串/片段的 base URL；`token=None` 用于缺少认证凭据场景，空字符串报错；
- 请求方式：标准 HTTP GET `/product/read/{document_id}`（`document_id` 做 URL 编码）；提供 Token 时传递 `Authorization: Bearer <token>`；
- 响应处理：返回 `ProductReadClientResponse(status_code, body, error_code, error_message, correlation_id, www_authenticate, ok)`；
  - 200：校验冻结 v3 8 字段集合、`identity_status` 两字段、响应 `document_id` 与请求一致；
  - 400/401/403：校验固定 `error.code/message/correlation_id` 结构；缺少结构时抛 `ProductReadProtocolError`，不输出原始响应内容；
  - 404/500：按原状态返回，不虚构错误字段；
  - 超时/连接失败：抛固定文案 `ProductReadTransportError`（`product.read request timed out` / `product.read service unavailable`），不包含 URL、Token、文档参数或业务数据；
- 日志与对象表示：`__repr__` 将 Token 显示为 `<redacted>`；普通日志仅记录耗时类别、HTTP 状态与 Correlation ID，不记录 Token、文档 ID、产品数据或数据库连接信息；仅用于本地隔离合成环境，不接入真实凭据或生产服务。

## 客户端检查结果（6/6 PASS）

| 编号 | 检查项 | 详情 | 判定 |
|---|---|---|---|
| WP04-03-C01 | 客户端仅允许无凭据的 loopback base URL | ["rejected", "rejected", "rejected", "rejected"] | PASS |
| WP04-03-C02 | 客户端 repr 不包含 Token | redacted | PASS |
| WP04-03-C03 | 客户端处理 404 框架响应（不伪装为产品数据） | {"status_code": 404, "ok": false, "body_is_dict": true, "error_code": null} | PASS |
| WP04-03-C04 | 客户端超时返回安全失败且不泄露 Token/文档参数 | product.read request timed out | PASS |
| WP04-03-C05 | 客户端连接失败返回安全失败且不泄露 Token/文档参数 | product.read service unavailable | PASS |
| WP04-03-C06 | 客户端普通日志不含 Token、文档 ID、产品数据或数据库连接信息 | {"log_record_count": 20, "sensitive_value_found": false} | PASS |

## 单测结果

`tests/unit/test_wp04_local_client.py`：5 个测试通过，覆盖非 loopback/带凭据 URL 拒绝、Token repr 脱敏、200/403/404/空体 500 解析、非冻结成功字段与畸形错误结构拒绝、超时与连接失败安全失败且日志不含敏感值。
