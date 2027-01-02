# P3 MORRISHK BFF E2E REPORT

## 1. 实现范围

新增/修改文件：

- `config/params.php`：新增无 `.html` 后缀路由规则：
  - `/api/v1/product/read` → `api-v1-product/read-empty`
  - `/api/v1/product/read/<document_id>` → `api-v1-product/read`（允许空参数匹配以返回安全 400）
- `controllers/ApiV1ProductController.php`：实现单文档 BFF 代理，仅 GET；
- `tests/unit/ProductReadBffTest.php`：5 个本地单元测试。

未修改路由/控制器之外的旧站 MySQL 数据逻辑，未新增列表、搜索、分页或 `evidence.read`。

## 2. BFF 行为

- 仅接受 `GET`；其他方法返回 `405 METHOD_NOT_ALLOWED`。
- 空 `document_id` 或包含路径分隔符/控制字符返回 `400 INVALID_REQUEST`，不调用上游。
- 从环境变量读取本地 Ds Bit API 与 Keycloak Token Endpoint；强制 loopback 地址与 `product.read` Scope。
- 获取 Client Credentials Token（HTTP Basic）后调用 Ds Bit `GET /product/read/{document_id}`。
- 上游 HTTP 响应状态与 JSON body 原样透传；成功时返回 v4 合同字段。
- Token/凭据/上游连接失败返回安全 JSON 错误（`502`/`503`/`504`），不返回上游细节、Secret、Token，不回退旧站 MySQL，不伪造产品数据。
- `Cache-Control: no-store`；Token 与 Secret 不落盘、不输出。

## 3. 实测响应

详见 `BFF_E2E_RESULTS_REDACTED.json`：

| 用例 | 状态 | 结果 |
| --- | --- | --- |
| `confirmed_001` | `200` | v4 产品 JSON |
| `confirmed_002` | `200` | v4 产品 JSON |
| `confirmed_nullver` | `200` | `document_version=null` |
| `not_found` | `403` | 透传 Ds Bit `FORBIDDEN` |
| `conflict_internal_500` | `500` | 空 body（Ds Bit 内部错误边界） |
| `invalid_backslash` | `400` | `INVALID_REQUEST` |
| `empty_id` | `400` | `INVALID_REQUEST` |
| `post_method` | `405` | `METHOD_NOT_ALLOWED` |

## 4. 披露

- 本 BFF 为本地 P3 集成实现，未提交 Git、未部署生产。
- 未对真实上游中断做停服测试（会违反不停止服务的边界）；Token Endpoint 失败路径通过本地不可达端口单元测试验证，返回 `502 BFF_TOKEN_ERROR`，无回退。
- Morrishk 既有全局错误处理（`site/error` → `SnSiiController`）在其他未匹配路由/未捕获异常时仍可能尝试访问 MySQL；本工单路由自身的正常/错误响应均已由控制器安全处理，未修改全局错误处理。
- 服务当前保持运行：Ds Bit PID `78144`、Morrishk PHP PID `101644`、Keycloak PID `28728`。
