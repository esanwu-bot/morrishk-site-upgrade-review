# P3 DSBIT PRODUCT READ API TEST

## 1. 调用链路

所有真实业务调用均通过 Morrishk BFF：

`GET http://127.0.0.1:8082/api/v1/product/read/{document_id}`
→ Keycloak Client Credentials
→ `GET http://127.0.0.1:8000/product/read/{document_id}`
→ 返回 Morrishk BFF 响应。

Ds Bit API 使用本地隔离测试数据库 `icpdf_wp02_test` 的只读测试角色；未执行 SQL 写入。

## 2. 实测结果（真实服务与数据库）

| 用例 | BFF/API 状态 | 结果 |
| --- | --- | --- |
| `doc-wp04-confirmed-001` | `200` | 返回 v4 字段：`uid`、`pbk1`、`brand=texas instruments`、`mpn=lm358dr`、`identity_status.brand_status=CONFIRMED`、`mpn_status=CONFIRMED`、`document_id`、`document_version=rev-wp04-a`、`normalizer_version=wp04-normalizer-v1` |
| `doc-wp04-confirmed-002` | `200` | 返回 v4 字段；`document_version=rev-wp04-b`、`normalizer_version=wp04-normalizer-v2` |
| `doc-wp04-confirmed-nullver-001` | `200` | `document_version=null`，符合合同在版本不可用时的约定 |
| `doc-does-not-exist-001` | `403` | `{"error":{"code":"FORBIDDEN","message":"The caller is not authorized to access this resource.","correlation_id":"..."}}`，透传 Ds Bit 403 响应 |
| `doc-wp04-conflict-001` | `500` | Ds Bit 内部边界返回空 body 500（合同外内部错误）；BFF 原样透传，未返回产品数据 |

## 3. 审计日志确认

`dsbit_audit.jsonl` 记录：

- `caller_client_id=morrishk-product-read-local`
- `client_ip=127.0.0.1`
- 成功读取 `status_code=200` / `outcome=success`
- 不存在文档 `status_code=403` / `reason=resource_not_found`
- 冲突文档 `status_code=500` / `reason=internal_error`
- 审计日志不包含文档 ID、Token 或 Secret。

## 4. 合同字段核验

成功响应字段集合为：

`uid`、`pbk1`、`brand`、`mpn`、`identity_status`、`document_id`、`document_version`、`normalizer_version`

- 未出现自行增加的 `lifecycle_status`。
- `document_version` 缺失时返回 `null`，未虚构。
- 未虚构价格、库存或其他业务字段。
- 未实现或调用列表、搜索、分页、`evidence.read`。
