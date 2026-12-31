# API-01～04 与 R03 冻结契约映射

基准：R03 `OWNER_FROZEN` 提交 `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`，文件 `reviewer_packets/20261230_WO-MORRISHK-DSBIT-WO03-CONTRACT-CLARIFICATION-R03-01/DELIVERY/WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md`。实现复用已接受的 S1-A `ProductCatalogReadService`/DTO，S2 新增 `business_api_v1_local.py` 负责本地 HTTP 边界。

## 1. 逐 API 对账

| API | R03 冻结合同要求 | 本地实现与测试映射 | 状态 |
|---|---|---|---|
| API-01 `GET /products` | Scope `product.catalog.read`；query `mpn`/`brand`（可选，1–128，精确匹配，AND 组合）、`limit`（默认 20，1–50）、`cursor`；未知/重复 query 400；按 `product_business_key ASC`；items 白名单：`product_business_key`、`product_label`、`brand`、`mpn`、`normalizer_version`、`identity_status`（`brand_status`/`mpn_status`）、`document_count`、`current_primary_document_id`、`updated_at`、`data_version`；无 `total`；`Cache-Control: private, no-store`；隐藏产品不返回；`403(a)` 带 `insufficient_scope` challenge | `business_api_v1_local.py:list_products` 校验 query 并调用 `ProductCatalogReadService.list_products`；S1-A DTO `ProductReadDTO` 只输出白名单字段；`visibility.py` 三闸门（`L6` + `last_publication_sync=SYNCED` + active `CONFIRMED` identity）；`build_product_dto` 输出 `data_version=pv:<int>`；`test_s2_local_api.py::test_api01_*` 覆盖 DTO、排序、分页、过滤、隐藏、非法 query、403(a)、401、缓存头 | 已覆盖（本地合成数据） |
| API-02 `GET /products/{product_business_key}` | Scope `product.catalog.read`；PBK 严格匹配 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`，拒绝小写/别名/前导零/错误长度/首字符 8–9；malformed 400；合法但不存在或对象级不可见统一 403(b) 无 challenge；不得自动修正或大小写归一化；响应与 API-01 item 同白名单；无 query 参数 | `business_api_v1_local.py:get_product` 拒绝任何 query 后调用 `get_product`；S1-A `product_key.py` 执行严格正则；`service._find_visible_product` 对隐藏/不存在统一 `NotVisibleError`（403(b)）；`test_api02_*` 覆盖合法/11 类 malformed/未知/隐藏/非 CONFIRMED/403(b) 等价 envelope/无内部字段/403(a) | 已覆盖（本地合成数据） |
| API-03 `GET /products/{product_business_key}/documents` | Scope `product.document.read`；PBK 同上；query `role`（`PRIMARY`/`SUPPORTING`）、`limit`（默认 20，1–50）、`cursor`；排序 PRIMARY 优先 + `linked_at DESC` + `document_id ASC`；items 字段：`document_id`、`title`、`source_type`、`data_origin`、`synthetic_notice`、`relation_role`、`linked_at`、`current_version`（仅当前有效：`version_id`、`document_version`、`is_current=true`、`version_state="VALID"`、`is_archived=false`、`registered_at`、`updated_at`）；父不存在/不可见 403(b)；父存在无关联 200 `items=[]`；多个 active PRIMARY fail-closed 不得默默返回；历史解绑记录不对外 | `business_api_v1_local.py:list_documents` 校验 `role`/query 后调用 `list_documents`；`service._doc_metrics`/`list_documents` 排除 `unlinked_at != NULL`，多 active PRIMARY / 缺失文档 / 当前版本指针异常均 `DependencyUnavailableError` 503；`DocumentReadDTO`/`VersionSummaryDTO` 白名单；`test_api03_*` 覆盖排序、多 SUPPORTING、无关联空、role 过滤、分页与游标绑定、历史解绑不暴露、403(b)、403(a)、503、无禁止字段 | 已覆盖（本地合成数据） |
| API-04 `GET /documents/{document_id}/versions` | Scope `product.document.read`；document_id opaque，malformed/空 400；query `limit`（默认 20，1–50）、`cursor`、`include_history`（默认 `false`，仅 `true`/`false`）；默认只返回当前有效版本（0/1 项）；`include_history=true` 仅独立 Admin BFF 服务端 Client 身份 + 服务端 allowlist，基于签名验证后的 Token 身份，缺可验证 Client claim 401 `INVALID_TOKEN`，非 Admin 403(b) 无 challenge；Admin 历史返回所有保留版本含 `SUPERSEDED`/`WITHDRAWN`/`INVALIDATED`/归档；排序 `is_current DESC` + `registered_at DESC` + `version_id DESC`；字段：`version_id`、`document_version`、`is_current`、`version_state`（五值）、`is_archived`、`registered_at`、`updated_at`；不返回 `file_sha256`/Parser Run/QC/路径；cursor 绑定 `include_history` | `business_api_v1_local.py:list_versions` 严格解析 `include_history` 并调用 `list_versions`；`business_api_v1_local_auth.py` 要求经验证 `azp`，仅按 `admin_bff_client_ids` 推导 `ADMIN_BFF`，忽略自报 role/purpose；`service.list_versions` 再做 `_is_admin_bff`/Scope 检查、对象可见性校验（需 active link 至可见产品）、当前指针 fail-closed、历史排序与白名单 DTO；`test_api04_*` 覆盖默认当前、Admin 历史五状态、归档属性、403(b)、403(a)、401、游标绑定、隐藏/解绑文档不扩权、禁止字段 | 已覆盖（本地合成数据） |

## 2. 通用错误与分页对账

| 合同项 | 实现位置 | 验证 |
|---|---|---|
| 400 `INVALID_REQUEST`（非法/重复 query、坏 cursor、非法 enum/boolean、malformed PBK/document_id） | `business_api_v1_local.py` query 解析器 + S1-A `InvalidRequestError` | `test_api01/02/03/04_*` 多组非法参数断言 |
| 401 `MISSING_CREDENTIALS` / `INVALID_TOKEN` | `business_api_v1_local.py:_authenticate_caller` + `business_api_v1_local_auth.py` | `test_api01/02/04_*`、`test_auth_claim_mapping_*` |
| 403(a) `FORBIDDEN` + `WWW-Authenticate: Bearer error="insufficient_scope", scope="<required_scope>"` | S1-A `ForbiddenScopeError` + app error handler | `test_api01/02/03/04_*` 精确断言 challenge；v4 `product.read` 与通配 Scope 不匹配 |
| 403(b) `FORBIDDEN` 无 challenge，资源不存在/隐藏/跨对象不可区分 | S1-A `NotVisibleError` + app error handler | `test_api02/03/04_*` 同 `correlation_id` 下 envelope 完全一致，无 `WWW-Authenticate` |
| 404 `ROUTE_NOT_FOUND` 仅路由不存在 | app `StarletteHTTPException` handler（404/405） | `test_http_error_contract_*` |
| 500 `INTERNAL_ERROR` 非空安全 envelope 不泄露异常/SQL/路径 | app 通用异常 handler（固定文案） | `test_http_error_contract_*` 注入 `RuntimeError("SQL ... password.sql")` |
| 503 `DEPENDENCY_UNAVAILABLE` / 504 `UPSTREAM_TIMEOUT` | S1-A `DependencyUnavailableError`/`UpstreamTimeoutError` + app error handler | `test_api03_*` 多 PRIMARY 真实 503；`test_http_error_contract_*` 504 与注入 503 |
| 统一错误 envelope `{error:{code,message,correlation_id}}`；所有错误带 `correlation_id` | `BusinessReadError.to_error_dict` + app `_error_response` | `_assert_error` 对全部错误断言结构与 correlation_id |
| 列表 envelope `{items, page:{limit,has_more,next_cursor}}`，无 `total` | S1-A `list_envelope`/`PageMetaDTO` | `test_api01/03/04_*`、`test_readonly_boundary_*` |
| 时间 RFC 3339 UTC `Z` | S1-A `to_rfc3339_z` | DTO 精确断言 |
| `Cache-Control: private, no-store` | app middleware/响应头 | 每个成功/错误断言 |
| 合成来源语义不改写 | `DocumentReadDTO` 原样输出 `data_origin`/`synthetic_notice` | `test_api03_*` 断言 `SYNTHETIC_TEST_DATA` |
| 只读查询、无写接口 | 路由仅 GET；服务只调用 reader 只读方法；测试快照前后一致 | `test_readonly_boundary_and_dto_field_reconciliation` |

## 3. R03 验收矩阵关键项映射（本地可执行部分）

| R03 测试 ID | 本地测试证据 |
|---|---|
| T-KEY-01/02/03、T-F04-01/02/03/04/05 | `test_api02_*`、`test_api03_*`、S1-A `test_wo03_s1_product_key.py`（全量非 DB 回归通过） |
| T-C01-01、T-F01-01/02、T-F02-01、T-GEN-02 | `test_s2_local_api.py` DTO 字段精确集合与禁止字段断言 |
| T-SCOPE-01/02/03 | `test_api01/02/03/04_*` 403(a) challenge 与 v4/通配 scope 拒绝 |
| T-F03-01/02/03/04/05 | `test_api04_*`、`test_auth_claim_mapping_*`、`test_api01_*` missing-azp 401 |
| T-D13-03/04/05/06/07/08/09（只读 API 部分） | `test_api04_*` 当前/历史/归档/注销状态与不自动扩权；写入侧版本不可变/替换属于既有 S1 域测试与后续写合同，不在 S2 新实现范围 |
| T-D14-01～09、T-AUDIT-01 | `test_s2_local_api.py` 全部错误场景、审计原因断言；`test_errors_audit.py`（S1-A）回归 |
| T-GEN-01/03/04/05/06 | 分页/游标绑定/缓存头/合成来源/未改 v4 与 app.py/只读边界测试 |
| T-KEY-04、T-KEY-05、T-D13-01/02、T-D13-10 | 不属本 S2 只读实现新增范围；S1-A 相关非 DB 测试随全量回归通过，PBK 回填/真实数据与未来 pin 仍为未授权事项 |

## 4. 明确排除字段

本地响应只经 Pydantic `StrictDTO` 白名单投影；测试对完整响应字符串断言不包含：`description`、`product_id`、`PRD-...`、`file_sha256`、`parse_status`、`qc_status`、`current_parser_run_id`、`source_file`/路径、`evidence`、`link_id`、`reason`、`uid`/`pbk1`、`total`。未实现 API-05/06、PDF 上传/解析、Artifact/Evidence/Candidate/Review/Formal 接口。
