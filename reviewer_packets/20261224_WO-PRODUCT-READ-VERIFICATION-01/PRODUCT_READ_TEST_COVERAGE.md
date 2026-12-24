# PRODUCT_READ_TEST_COVERAGE

- **工单：** `WO-PRODUCT-READ-VERIFICATION-01`
- **测试基线：** 应用仓库 `E:\workspace\icpdf-extractor`，HEAD `818bcadfbf056337df2c2c598c24ac6689415c46`
- **测试范围：** `product.read` 9 个测试文件（3 个 unit + 6 个 integration）与 1 个测试替身文件
- **执行方式：** 本地非生产工作树，Python 3.13.15，pytest 9.2.0，全部使用合成数据与测试替身；无数据库、无真实 OAuth AS、无真实凭据、无网络调用
- **采集/执行结果：** 采集 227 个用例，实际执行 227 个，`227 passed`（详见 `PRODUCT_READ_EXECUTION_RESULTS.md`）

## 1. 工单要求场景覆盖矩阵

| # | 测试场景 | 是否存在测试 | 是否实际执行 | 执行结果 | 覆盖测试与断言要点 | 状态 |
|---|---|---|---|---|---|---|
| 1 | 合法调用，返回符合 v3 契约的数据 | 是 | 是 | PASS | `test_normal_read_returns_200_with_full_contract_shape`、`test_authenticated_and_scoped_request_still_returns_the_contract_200`；HTTP 200、8 个字段、无 `lifecycle_status`、合成 Repository 调用次数为 1 | `PASS` |
| 2 | 未认证调用，认证失败且不泄漏业务数据 | 是 | 是 | PASS | `test_ac1_no_credentials_returns_401_missing_credentials`、`test_ac2_invalid_token_returns_401_invalid_token`、`test_ac9_absent_or_non_bearer_scheme_is_401_missing_credentials`、`test_ac6_*`；401 `MISSING_CREDENTIALS`/`INVALID_TOKEN`、固定 challenge、Repository `call_count == 0`、错误面不回显 token/client_id | `PASS` |
| 3 | 缺少 scope，返回约定 403 | 是 | 是 | PASS | `test_ac3_missing_scope_returns_403_with_insufficient_scope_challenge`、`test_ac3_insufficient_scope_challenge_params`；HTTP 403、`error.code == FORBIDDEN`、`WWW-Authenticate` 含 `error="insufficient_scope"` 与 `scope="product.read"`、Repository `call_count == 0` | `PASS` |
| 4 | 无权调用与 Repository 查询结果独立执行权限检查 | 是 | 是 | PASS | `test_ac5i_scope_failure_does_not_depend_on_resource_existence`、`test_ac5ii_resource_denial_and_not_found_are_identical`、`test_ac4_not_found_and_resource_denial_are_indistinguishable`；scope 失败在 Repository 之前返回且不依赖 document_id 是否存在；资源层拒绝与不存在不可区分 | `PASS` |
| 5 | 产品不存在，按契约约定处理 | 是 | 是 | PASS | `test_unknown_document_id_returns_403_fixed_minimal_body`、`test_error_response_does_not_leak_resource_existence_hint`、`test_e3_not_found_still_returns_403_with_the_fixed_body`；按 D-28/403(b) 返回 403 `FORBIDDEN` 固定错误体、无 challenge、无 `exists`/`not_found`/`404` 泄漏；不是 404 | `PASS` |
| 6 | 品牌或 MPN 待确认，状态字段符合 v3 | 是 | 是 | PASS | `test_identity_status_has_two_independent_fields`、`test_t6_status_and_identity_matrix`（16 组合）、`test_response_model_rejects_uid_when_brand_status_not_confirmed`、`test_response_model_rejects_pbk1_when_mpn_status_not_confirmed`；`identity_status` 双字段独立；任一未 `CONFIRMED` 时 `uid/pbk1` 为 `null` | `PASS` |
| 7 | `document_version` 不可用时返回 `null` | 是 | 是 | PASS | `test_document_version_present_as_null_when_unavailable`、`test_document_version_can_be_null`；键存在且值为 `null`，不省略 | `PASS` |
| 8 | Repository 异常，不泄漏内部异常或敏感信息 | 是 | 是 | PASS | `test_e4_non_not_found_repository_exception_returns_empty_500`、`test_e5b_repository_exception_is_empty_500_under_debug_true`、`test_f7_unwired_repository_returns_empty_500`；HTTP 500 空响应体、debug 开/关均不返回 traceback/异常类名/uid/pbk1；仅测试替身异常，不代表真实 Repository 已实现 | `PASS` |
| 9 | `correlation_id` 错误响应字段正确 | 是 | 是 | PASS | `test_correlation_id_is_present_and_well_formed_on_error`、`test_ac7_correlation_id_is_present_on_every_contract_error`、`test_ac7_consecutive_requests_do_not_reuse_a_correlation_id`；400/401/403 均存在非空字符串且不重复；不泄漏调用方身份 | `PASS` |
| 10 | 非法参数，返回预期参数错误 | 是 | 是 | `PARTIAL / DISCLOSED` | `test_product_read_request_validation.py::test_missing_document_id_path_segment_does_not_match_route` 仅断言缺少 document_id 路径段的响应不为 200；实测框架返回 `404 {"detail":"Not Found"}`，不是契约定义的错误体。认证请求形态错误由 400 `INVALID_REQUEST` 测试覆盖。缺少 `document_id` 的契约错误语义未定义 | `PARTIAL`（无契约定义） |

## 2. 测试文件与用例统计

| 测试文件 | 采集数 | 执行结果 | 覆盖内容 |
|---|---:|---|---|
| `tests/unit/test_product_read_error_model.py` | 16 | 16 passed | 错误模型 `ErrorDetail`/`ErrorResponse` 冻结、`code` 闭集、403 固定结构 |
| `tests/unit/test_product_read_model_immutability.py` | 6 | 6 passed | `ProductReadResponse`/`IdentityStatus` 冻结与属性不可变 |
| `tests/unit/test_product_read_repository.py` | 7 | 7 passed | 合成 Repository、`ProductNotFoundError`、`document_version=null`、`identity_status` 双字段、拒绝 `lifecycle_status`、uid/pbk1 约束 |
| `tests/integration/test_product_read_api_contract.py` | 7 | 7 passed | 200 响应契约、字段集合、待确认身份、document_version、403 错误体、correlation_id |
| `tests/integration/test_product_read_auth_contract.py` | 132 | 132 passed | 400/401/403、Bearer 形态、scope 检查、挑战头、调用顺序、防枚举、防身份泄漏、错误构造失败回退、参数化边界 |
| `tests/integration/test_product_read_internal_error_path.py` | 14 | 14 passed | Repository 异常、输出边界异常、debug 开/关空 500、无异常/字段泄漏 |
| `tests/integration/test_product_read_output_boundary.py` | 23 | 23 passed | `model_construct`/`object.__setattr__` 绕过拦截、非法 dict、嵌套模型、16 种身份状态矩阵 |
| `tests/integration/test_product_read_r2_followup.py` | 20 | 20 passed | 嵌套非法模型、递归/深度保护、未接线 Repository、空 500、回归断言 |
| `tests/integration/test_product_read_request_validation.py` | 2 | 2 passed | 缺少 document_id 路径段非 200；空 Repository 403 |
| `tests/integration/_product_read_auth_doubles.py` | 0 | — | `SyntheticFixedTokenVerifier`、`SyntheticExplodingTokenVerifier`、计数/异常 Repository 测试替身 |
| **合计** | **227** | **227 passed** | — |

## 3. 覆盖边界与未测试项

### 3.1 已覆盖的补充边界

- 认证请求形态：缺失凭据、非法 Bearer 形态、重复 `Authorization` 头、query/form 携带 token、`BearerTOKEN`/非 Bearer、HTAB/OWS 边界、非 UTF-8 urlencoded body；均有 400/401/403 断言。
- 认证调用顺序：L1/L2 失败时 Repository `call_count == 0`；Repository 在 worker thread 中执行而非事件循环。
- 输出边界：Repository 返回被修改/绕过校验的模型或非法 dict 时，不能产出 200，不能泄漏 traceback/uid/pbk1；`app.debug=True` 仍返回空 500。
- 错误构造失败：400/401/403 错误体构造异常时回退为空 500。

### 3.2 尚未覆盖/无法覆盖的真实链路

| 未覆盖项 | 原因 |
|---|---|
| 真实 OAuth Client Credentials 换取/校验 token | 源码无 JWT 验签、无 issuer/JWKS/密钥加载、无 AS 连接；Q10c/Q10d 未决 |
| 真实数据库/身份注册表查询 | 真实 Repository 未实现，`STORAGE_AUTHORIZATION` 仅 stage-A 设计，无 DB 连接/DDL/迁移代码 |
| 真实数据库异常/超时/一致性 | 无真实 Repository/数据库；现有异常路径均为合成 Repository 抛异常 |
| D-15 审计落盘、查询与完整性 | D-15 未授权/未实现，代码无审计写入 |
| 真实网络/独立服务启动（uvicorn/反代/TLS） | 应用无启动入口，部署/外部暴露明确禁止 |
| 真实调用方身份/Token 生命周期（过期、吊销、签名、issuer/audience、时钟偏差） | 仅有 `TokenInvalidError` 到 401 的抽象映射测试，没有真实 verifier 的算法/密钥实现 |
| 缺少 document_id 的契约级错误响应 | 当前返回 FastAPI 默认 404，未定义契约错误 body |

## 4. 覆盖结论

- 工单要求的 10 类场景中，**9 类有实际执行且通过的自动化测试断言**；第 10 类“非法参数”中认证请求形态覆盖通过，但缺少 `document_id` 的响应是框架默认 404，未形成契约定义，按 `PARTIAL / DISCLOSED` 记录。
- 227 个用例全部通过，证明的是：**以合成 Repository + 合成 TokenVerifier 驱动的 HTTP Handler、响应模型、Scope 检查、错误处理与输出边界可靠**。
- 该测试覆盖**不能证明**真实 OAuth、真实 Repository、真实数据库、D-15 审计或真实服务部署可用；这些属于 `NOT_IMPLEMENTED` 或 `NOT_RUN` 的真实依赖链路。