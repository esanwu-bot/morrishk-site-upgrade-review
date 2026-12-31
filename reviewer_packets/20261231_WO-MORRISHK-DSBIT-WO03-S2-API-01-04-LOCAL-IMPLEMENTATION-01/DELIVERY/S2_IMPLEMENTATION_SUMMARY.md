# WO-03 S2 本地 API-01～04 实现摘要

## 1. 工单、基线与范围

| 项目 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S2-API-01-04-LOCAL-IMPLEMENTATION-01` |
| 冻结合同 | R03 提交 `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`，分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-clarification-r03-01`，Owner 状态 `OWNER_FROZEN` |
| 业务源码基线 | `35a8e8c6fe96869fb3b886d0abaa67945f903160`（`feat/wo-morrishk-dsbit-wo03-s1a`，已接受 S1-A 最终提交） |
| 本工单业务源码提交 | `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`（父 `35a8e8c6fe96869fb3b886d0abaa67945f903160`） |
| 业务源码分支 | `feat/wo-morrishk-dsbit-wo03-s2-api01-04`（本地，未推送） |
| 实现目标 | API-01 产品目录列表、API-02 产品详情、API-03 产品文档关联、API-04 文档版本历史 |
| 当前状态 | `COMPLETED_PENDING_OWNER_REVIEW`；Agent 未登记 Owner 接受 |

本工单只实现本地服务层、DTO、查询逻辑、合成数据和自动化测试。**核心 API-01～04 业务投影与 DTO 已在已接受的 S1-A `admin/src/dsbit_admin/business_read/service.py`、`models.py`、`visibility.py` 中实现**；S2 按“优先复用现有已接受的 S1-A 服务层、DTO 和查询结构”的要求，不重写内部服务层，新增本地 HTTP 适配与合成认证边界，并补齐针对冻结契约的端到端本地测试。

## 2. 新增实现

### 2.1 `admin/src/dsbit_admin/business_api_v1_local.py`

独立本地 FastAPI 应用工厂 `create_business_read_app(service=..., settings=..., token_verifier=...)`，仅用于本地/测试，不挂载进 `dsbit_admin.app.create_admin_app`，不启动外部服务，不建立任何数据库连接：

- `GET /products`（API-01）：`mpn`、`brand`、`limit`、`cursor`；严格拒绝未知/重复 query、空/超长过滤值、非法 limit/cursor；调用 S1-A `list_products`。
- `GET /products/{product_business_key}/documents`（API-03）：`role`、`limit`、`cursor`；拒绝非法 role、未知/重复 query；调用 `list_documents`。
- `GET /products/{product_business_key}`（API-02）：无 query 参数，出现任何 query 即 400；调用 `get_product`；PBK 格式严格由 S1-A 校验，不做大小写/别名归一化。
- `GET /documents/{document_id}/versions`（API-04）：`limit`、`cursor`、`include_history`（仅接受小写 `true`/`false`，默认 `false`）；调用 `list_versions`；Admin 历史由认证边界与 S1-A 服务双重校验。

统一 HTTP 行为：

- 成功响应显式 DTO 投影，`Cache-Control: private, no-store`，响应头带 `X-Correlation-ID`；
- `correlation_id` 可从合法 `X-Correlation-ID` 复用，否则生成 `corr-<uuid>`；所有业务错误 envelope 带 `correlation_id`；
- D-14 错误映射：400 `INVALID_REQUEST`、401 `MISSING_CREDENTIALS`/`INVALID_TOKEN`、403 `FORBIDDEN`（403(a) 附 `WWW-Authenticate: Bearer error="insufficient_scope", scope="<required_scope>"`；403(b) 无 challenge）、404 `ROUTE_NOT_FOUND`（仅未定义路由/方法）、500 `INTERNAL_ERROR`（固定安全文案，不泄露异常/SQL/路径）、503 `DEPENDENCY_UNAVAILABLE`、504 `UPSTREAM_TIMEOUT`；
- 未定义路由由异常处理统一转为 `ROUTE_NOT_FOUND`，资源不存在/不可见仍由服务层返回 403(b)。

### 2.2 `admin/src/dsbit_admin/business_api_v1_local_auth.py`

本地合成认证边界，明确不是生产 JWT 验证器：

- `TokenVerifier` 协议与 `VerifiedTokenClaims` 值对象；
- `LocalSyntheticTokenVerifier` 仅用本地合成 token 到已验证 claims 的映射（不调用网络、不读取真实凭据），支持未知/过期合成 token 失败关闭；
- `caller_from_verified_claims`：
  - 必须有经验证的 Client 身份 claim `azp`；缺失或为空返回 401 `INVALID_TOKEN`；
  - Scope 仅从已定义 claim 提取（空白分隔 `scope` 或 `scopes` 列表），精确匹配，不做通配匹配；
  - Admin BFF 用途只依据 `azp` 是否在服务端 `admin_bff_client_ids` allowlist 推导，不读取请求参数、浏览器角色、`purpose`/`isolation`/`is_admin_client_verified` 等自报 claim；
  - Admin/frontend 共享 Client 配置在 `BusinessReadSettings` 校验与映射阶段均 fail-closed；
  - 生成 `CallerContext` 时显式设置已验证标记；非 Admin 调用方默认 `BFF`。

### 2.3 合成数据与测试

- `admin/tests/wo03_s2_helpers.py`：确定性合成数据集（全为 `SYNTHETIC_TEST_DATA`/`SYNTHETIC_TEST_DATA` notice；无真实数据）与本地 app/token 构造；
- `admin/tests/business_read/test_s2_local_api.py`：7 个端到端本地 HTTP 测试函数，覆盖 API-01～04、错误合同、认证映射、只读边界与 DTO 字段对账；
- 未修改 `admin/src/dsbit_admin/business_read/` 任何既有源码，未修改既有 S1-A 测试文件。

## 3. 变更文件与基线关系

本工单业务源码提交相对 S1-A 基线 `35a8e8c` 仅新增 4 个文件，0 个既有文件修改/删除：

| 状态 | 文件 |
|---|---|
| A | `admin/src/dsbit_admin/business_api_v1_local.py` |
| A | `admin/src/dsbit_admin/business_api_v1_local_auth.py` |
| A | `admin/tests/business_read/test_s2_local_api.py` |
| A | `admin/tests/wo03_s2_helpers.py` |

完整源码 diff 见 `01_S2_SOURCE_DIFF.patch`，机器可读变更列表见 `03_SOURCE_CHANGED_FILES.txt`。

## 4. 结论与边界

- 本地 API-01～04 契约行为、权限/可见性、只读边界和错误语义均有自动化测试证据；
- 未执行真实数据库、真实认证/Keycloak、真实 Morrishk/Ds Bit 集成、部署或 S3–S5；
- 执行侧建议结论为 `PASS_WITH_DISCLOSURE`，最终由独立复核与 Owner 决定；S2 与后续阶段状态不因本交付自动变更。
