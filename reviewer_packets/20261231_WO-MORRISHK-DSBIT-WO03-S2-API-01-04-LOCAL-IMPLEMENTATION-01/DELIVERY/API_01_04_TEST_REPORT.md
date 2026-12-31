# API-01～04 本地测试报告

## 1. 测试环境与执行方式

| 项目 | 内容 |
|---|---|
| 平台 | Windows（本地工作树） |
| Python / pytest | Python 3.13.15；pytest 9.2.0（原始日志） |
| 执行工作树 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04\admin` |
| 源码分支/提交 | `feat/wo-morrishk-dsbit-wo03-s2-api01-04` @ `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117` |
| 数据来源 | 全部为本地 `InMemoryAdminStore` 合成数据；无真实数据库、无网络、无 Keycloak |

实际执行命令（原始输出见 `04`～`08` 文件）：

```powershell
& "D:\Program Files (x86)\python\Scripts\pytest.exe" -o addopts="" tests\business_read\test_s2_local_api.py -v --disable-warnings
& "D:\Program Files (x86)\python\Scripts\pytest.exe" -o addopts="" tests\business_read -q --disable-warnings
& "D:\Program Files (x86)\python\Scripts\pytest.exe" -o addopts="" tests -q -k "not postgres" --disable-warnings
& "D:\Program Files (x86)\python\Scripts\pytest.exe" -o addopts="" tests -q --collect-only -k "postgres" --disable-warnings
& "D:\Program Files (x86)\python\python.exe" -m compileall -q admin\src admin\tests
```

## 2. 实际结果汇总

| 测试范围 | 结果 | 退出码 | 原始日志 |
|---|---|---|---|
| S2 定向测试 `tests/business_read/test_s2_local_api.py` | **7 passed，0 failed，0 skipped**（1.60s，1 warning） | 0 | `04_S2_TEST_RAW_PYTEST_TARGETED.txt` |
| `tests/business_read`（S1-A 既有 21 + S2 新增 7） | **28 passed，0 failed，0 skipped**（3.03s，1 warning） | 0 | `05_S2_TEST_RAW_PYTEST_BUSINESS_READ.txt` |
| 全量非 PostgreSQL 回归 `tests -k "not postgres"` | **153 passed，0 failed，11 deselected**（51.01s，1 warning） | 0 | `06_S2_TEST_RAW_PYTEST_NON_DB.txt` |
| PostgreSQL 相关测试收集（仅确认未执行项） | 11 个测试被 `-k "not postgres"` 排除，**未执行** | 0 | `07_S2_TEST_COLLECT_POSTGRES_DESELECTED.txt` |
| 源码/测试编译 `compileall` | **exit_code=0** | 0 | `08_S2_TEST_RAW_COMPILEALL_EXIT.txt` |

说明：唯一 warning 为既有测试栈中 Starlette `TestClient` 与 `httpx` 使用方式的弃用提示（非失败、非本工单引入的失败）；没有失败或错误。S1-A 既有测试 21 个全部通过，无回归。

## 3. S2 新增测试覆盖清单

| 测试函数 | 覆盖内容 |
|---|---|
| `test_api01_list_products_http_contract_pagination_filters_and_scope` | API-01 白名单 DTO、`product_business_key ASC`、分页/游标绑定、AND 过滤、隐藏产品排除、无 `total`、`Cache-Control`、`correlation_id`、未知/重复/非法 query、403(a)（缺 Scope、v4 `product.read`、通配 Scope）、401（缺凭证/坏 header/未知 token/缺 `azp`/过期 token） |
| `test_api02_detail_contract_malformed_unknown_hidden_and_no_leak` | API-02 详情 DTO、11 类 malformed PBK 400、不存在/隐藏/非 CONFIRMED 统一 403(b) 等价 envelope、无 challenge、无 query 参数、无内部字段/`PRD-...` 泄露、403(a) |
| `test_api03_documents_http_contract_order_paging_visibility_and_fail_closed` | API-03 PRIMARY 优先 + `linked_at DESC` + `document_id ASC`、多 SUPPORTING、当前有效版本摘要、无当前版本 `null`、历史解绑不返回、role 过滤、分页/游标绑定、无关联 200 空、父隐藏/不存在 403(b)、多个 active PRIMARY fail-closed 503、禁止字段、403(a) |
| `test_api04_versions_default_history_admin_allowlist_and_cursor` | API-04 前台默认仅当前有效、Admin allowlist 历史视图、`SUPERSEDED`/`WITHDRAWN`/`INVALIDATED`/`REGISTERED`/`VALID` 五状态与归档、排序与游标绑定 `include_history`、伪造 admin claims 无效、非 allowlist Admin 403(b)、缺 `azp`/过期 401、无 `file_sha256`/Parser/QC 字段、隐藏/解绑文档不扩权、malformed/空 document_id 400 |
| `test_http_error_contract_404_500_503_504_and_correlation` | 未定义路由/方法 404 `ROUTE_NOT_FOUND`、异常 500 安全 envelope、504 `UPSTREAM_TIMEOUT`、真实服务 fail-closed 503、注入 503、`X-Correlation-ID` 绑定、无敏感异常信息 |
| `test_auth_claim_mapping_fail_closed_and_config_shared_client` | 自报 role/purpose/isolation 不生效；Admin 由 `azp` + 服务端 allowlist 推导；缺 `azp`/未验证 claims 失败；合成 verifier 未知/过期 token；共享 Client 配置拒绝 |
| `test_readonly_boundary_and_dto_field_reconciliation` | 四个 API 调用前后内存 store 快照一致、仅 GET 路由、无写服务方法、API DTO 与 R03 字段精确对账、禁止字段不出现、无 `total`、无 `PRD-...` |

另：全量非 DB 回归同时执行了 S1-A 原有 `tests/business_read` 的 21 个测试（权限、可见性、错误/审计、只读 catalog reader、边界回归）及其他既有非 DB 测试，全部通过。

## 4. 未执行项（明确列出）

以下项目**未执行**，不得视为通过：

1. **真实 PostgreSQL 集成测试（11 个被排除，仅收集未执行）**：
   - `tests/test_parser_run_review_postgres.py::test_postgres_real_parser_http_e2e_review_persistence_and_download_verify`
   - `tests/test_postgres_store_integration.py::test_database_url_boundary_is_fail_closed`
   - `tests/test_postgres_store_integration.py::test_postgres_transaction_rollback_leaves_no_rows`
   - `tests/test_postgres_store_integration.py::test_admin_postgres_e2e_flow_persists_and_uses_existing_views`
   - `tests/test_postgres_store_integration.py::test_postgres_nested_transaction_savepoint_and_audit_rollback`
   - `tests/test_postgres_store_integration.py::test_postgres_concurrent_product_update_one_wins_one_stale`
   - `tests/test_postgres_store_integration.py::test_postgres_concurrent_identity_submit_serializes_on_product_row`
   - `tests/test_postgres_store_integration.py::test_postgres_business_and_success_audit_commit_or_rollback_together`
   - `tests/test_postgres_store_integration.py::test_postgres_document_trace_allowlist_boundary_for_roles`
   - `tests/test_postgres_store_integration.py::test_postgres_audit_acl_is_select_insert_only_and_dml_is_rejected`
   - `tests/test_r1_postgres_integration.py::test_r1_postgres_http_e2e_import_constraints_and_cleanup`
2. **真实认证与 Keycloak**：未连接 Keycloak/OIDC，未执行真实 JWT 签名、issuer/audience、JWKS、TTL 或真实 Client/Scope/allowlist 配置测试；仅使用本地合成 `TokenVerifier` 与合成 claims；
3. **真实 Business API / Morrishk 集成**：未连接真实 Ds Bit 服务或 Morrishk，未访问真实 Business API，未启动外部网络服务或部署；
4. **数据库身份/ACL/配置**：未创建 `dsbit_business_read`，未配置 `DSBIT_V1_READ_DATABASE_URL`，未修改任何数据库角色、ACL、`pg_hba.conf`、迁移或生产配置；
5. **后续阶段**：未执行 S1-C-B、S1-C-C、S1-C-D、S3–S5；未实现 API-05/06、PDF 上传/解析/Artifact/Evidence/Candidate/Review/Formal；
6. **真实持久化审计**：S2 测试使用 `MemoryReadAuditSink`；JSONL 审计链仅在既有 S1-A 测试中验证，未在真实共享日志目录/生产环境验证。
