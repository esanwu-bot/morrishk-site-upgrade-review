# D03 业务场景测试矩阵

固定提交：`96ec641547880910ec3989c3f797d666291e0067`；runner：`tools/wp04_business_integration.py`；原始结果：`runtime_evidence/wp04_runner_output/wp04_results.json`（`business_cases`、`boundary_info`、`client_checks`）。

## 真实 HTTP 业务与错误场景（15/15 PASS）

| 编号 | 场景 | 请求条件 | 期望状态 | 实际状态 / 形态 | 审计期望 | 判定 |
|---|---|---|---:|---|---|---|
| WP04-02-01 | 已确认产品读取（文档 A） | 有效合成 Token + product.read scope；已确认品牌与 MPN 合成记录 A | 200 | 200 / product_v3_success | success/read_succeeded/200 | PASS |
| WP04-02-02 | 同一产品身份的第二条文档读取（文档 B） | 有效合成 Token；同一 product_uid 关联文档 B，验证按 document_id 精确返回 | 200 | 200 / product_v3_success | success/read_succeeded/200 | PASS |
| WP04-02-03 | 已确认记录但 document_version 缺失 | 有效合成 Token；document_version 为数据库 NULL | 200 | 200 / product_v3_success | success/read_succeeded/200 | PASS |
| WP04-02-04 | 品牌待确认、MPN 已确认 | 有效合成 Token；brand_status=PENDING_BRAND, mpn_status=CONFIRMED | 200 | 200 / product_v3_success | success/read_succeeded/200 | PASS |
| WP04-02-05 | MPN 低置信度待人工复核 | 有效合成 Token；brand_status=CONFIRMED, mpn_status=PENDING，pending_reasons 含低置信度与人工复核 | 200 | 200 / product_v3_success | success/read_succeeded/200 | PASS |
| WP04-02-06 | 品牌与 MPN 双待确认、可选字段缺失 | 有效合成 Token；双待确认、可选字段与 document_version 均为 NULL | 200 | 200 / product_v3_success | success/read_succeeded/200 | PASS |
| WP04-02-07 | 产品记录不存在 | 有效 Token + 不存在的合成 document_id | 403 | 403 / contract_error | rejected/resource_not_found/403 | PASS |
| WP04-02-08 | 同一 document_id 存在确认与待确认冲突记录 | 有效 Token；同一 document_id 同时存在于 product_documents 与 pending_product_records | 500 | 500 / empty_body_500 | server_error/internal_error/500 | PASS |
| WP04-02-09 | 缺少认证凭据 | 无 Authorization 请求头 | 401 | 401 / contract_error | rejected/missing_credentials/401 | PASS |
| WP04-02-10 | JWT 签名无效 | 合成 Token 由不同 RSA 私钥签发，签名校验失败 | 401 | 401 / contract_error | rejected/signature_verification_failed/401 | PASS |
| WP04-02-11 | JWT 已过期 | 合成 Token exp 已过期且 exp-iat<=300s | 401 | 401 / contract_error | rejected/token_expired/401 | PASS |
| WP04-02-12 | Scope 不足 | 有效签名 Token 仅含 openid，不含 product.read | 403 | 403 / contract_error | rejected/insufficient_scope/403 | PASS |
| WP04-02-13 | 数据库不可用 | 有效合成 Token；数据库 URL 指向本机接受后立即关闭的 TCP 探测端口 | 500 | 500 / empty_body_500 | server_error/internal_error/500 | PASS |
| WP04-02-14 | JWKS 不可用 | 服务 issuer 指向本机未监听端口；数据库 URL 指向 TCP 探测端口 | 500 | 500 / empty_body_500 | server_error/internal_error/500 | PASS |
| WP04-02-15 | 审计写入失败（成功读取路径） | 服务启动后把审计文件路径替换为目录，使 JSONL 追加失败；其余配置有效 | 500 | 500 / empty_body_500 | required success audit write fails -> no product data | PASS |

## 边界补充探针（PASS）

- 认证失败不触达仓储：缺少凭据（401）与错误签名（401）前后 TCP 探测计数均为 0；有效 Token 在数据库不可用探针下探测计数为 1，响应为空体 500；
- JWKS 不可用：服务 issuer 指向本机未监听端口，数据库 URL 指向 TCP 探测端口；响应为空体 500，探测计数为 0（未触达仓储）；
- 审计写入失败（成功读取路径）：服务启动后将审计文件路径替换为目录；响应为空体 500、无产品数据；退出后检查服务 stderr，包含固定脱敏运维日志 `product.read audit_write_failed` / `attempted_outcome=success` / `attempted_reason=read_succeeded`，不含 Token、文档 ID、`uid`/`pbk1` 或数据库 URL。

## 场景覆盖核对

- 合法产品读取：WP04-02-01 至 06（含同身份多文档、`document_version=null`、品牌/MPN 待确认、低置信度待人工复核、可选字段缺失）；
- 产品不存在：WP04-02-07（403 `FORBIDDEN`，无 `WWW-Authenticate`）；
- 状态错误转换/空值混淆：D02 映射测试与 WP04-02-03/04/05/06 同时覆盖；
- 缺少认证凭据：WP04-02-09（401 `MISSING_CREDENTIALS`）；
- JWT 无效或过期：WP04-02-10（签名无效）、WP04-02-11（过期），均为 401 `INVALID_TOKEN`；
- Scope 不足：WP04-02-12（403 `FORBIDDEN` + `insufficient_scope` Challenge）；
- 数据库不可用：WP04-02-13（空体 500）；
- JWKS 不可用：WP04-02-14（空体 500）；
- 审计写入失败：WP04-02-15（空体 500）；
- 客户端 404/超时/连接失败处理：D04 的 `WP04-03-C01` 至 `C06`；
- 泄露检查：全部业务用例 `sensitive_leak=false`；审计记录仅允许字段集合，`request_parameter_names` 固定为 `["document_id"]`，不记录参数值。

## 说明

- 401/403 响应体均核对 `error.code`、`error.message`、`error.correlation_id` 固定结构；`correlation_id` 与审计记录一致（500 空体无响应 Correlation ID，审计仍生成独立 `correlation_id`）；
- 跨表冲突场景（WP04-02-08）按既有通用内部错误路径返回空体 500，其对外契约形态未在冻结契约中定义，列入 D09；
- 未为通过测试而修改任何既有契约。
