# CURRENT_STATE_INVENTORY — WO-INT-01 当前实现只读事实清单

| 字段 | 内容 |
|---|---|
| 调查日期 | 2026-12-28（Asia/Shanghai） |
| 调查方式 | 固定提交源码只读检查 + 审核仓库历史提交 `git show` 只读查阅；**未启动服务、未连业务库、未执行测试、未调用外部 API** |
| 事实口径 | 源码事实可标 `VERIFIED`（限所指固定提交）；运行态、数据库实态、部署状态未重新核验，标 `UNKNOWN` 或 `REPORTED_NOT_INDEPENDENTLY_VERIFIED` |

## 1. 固定调查基线

| 对象 | 路径 | 分支 / 提交 | 状态 | 标签 |
|---|---|---|---|---|
| Ds Bit / API 源码 | `E:\workspace\.scratch\dsbit-admin-03-dev` | 分支 `feat/wo-admin-parser-run-review-01`；HEAD `a97fda181a38a502976a3ec544e56c78bbaff1d2` | 调查时工作区 clean（未做修改） | `VERIFIED` |
| Morrishk 产品查询 worktree | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | 分支 `feat/wo-web-product-query-local-01-rev1`；HEAD `0146cee49adb88cf6cff203b5e8629358ea079a5` | 调查时工作区 clean | `VERIFIED` |
| 审核仓库 | `E:\workspace\独立站\morrishk-site-upgrade-review` | 调查起点分支 `review/20261228-wo-morrishk-dsbit-end-to-end-integration-assessment-01`，HEAD `2fcb41cc8b2129d0243836f6333079bc12e72114`；已存在大量与本工单无关的未提交/未跟踪项 | 本交付包另建本地分支 `review/20261228-wo-int-01-contract-security-decision`（基于上述 HEAD），不混入既有改动 | `VERIFIED` |
| 历史决策与契约文件 | 审核仓库 Git 对象（`git show <commit>:<path>` 可读） | 见 `EVIDENCE_INDEX.md` | 部分历史提交不在当前检出分支树中，但对象可读；可复算 | `VERIFIED` |

## 2. 现有外部 Business API 路由事实

| 项目 | 当前实现 | 标签 / 证据 |
|---|---|---|
| 外部业务路由数量 | 仅 1 条：`GET /product/read/{document_id}`；未实现 `/product/read` 列表、搜索、分页、批量、写操作；未实现 `evidence.read` / `product.evidence.read` | `VERIFIED`：`src/icpdf/api/handlers.py` 路由定义及模块 docstring；`src/icpdf/api/repository.py` docstring |
| 请求方法 | `GET`，无业务请求体 | `VERIFIED`：`handlers.py` |
| 路径参数 | `document_id`（字符串） | `VERIFIED`：`handlers.py` 路由参数 |
| 认证传输 | 只接受 `Authorization: Bearer <token>`；支持/拒绝规则见 §4 | `VERIFIED`：`auth.py` |
| 当前实现对应的契约 | 200 字段按 v3（v4 未改 200）；400/401/403 按 v4 冻结文本 | `VERIFIED`：`models.py` 模块 docstring与模型定义 |
| 当前运行态服务是否存在并监听 | 未检查进程、端口、health 或外部调用 | `UNKNOWN`（本轮只读源码，不启动服务） |
| 是否连接真实/生产数据 | 代码边界只允许本机回环、专用隔离库 `icpdf_wp02_test`；实际连接状态未核验 | 代码约束 `VERIFIED`：`postgres_repository.py`；当前实态 `UNKNOWN` |

## 3. 200 响应字段逐项核对（8 项）

`ProductReadResponse` 使用 `ConfigDict(extra="forbid", frozen=True)`；`IdentityStatus` 同样 `extra="forbid", frozen=True`。字段缺失、多余字段或违反 `uid/pbk1` 约束会在模型/输出边界校验失败并进入内部错误边界（`VERIFIED`：`models.py`、`handlers.py`）。

| # | 字段 | 类型 | 必填/存在性 | Null 语义 | 当前来源（`_READ_QUERY` / `_row_to_response`） | 标签 |
|---|---|---|---|---|---|---|
| 1 | `uid` | `string \| null` | 必须出现 | 当且仅当 `brand_status=CONFIRMED` 且 `mpn_status=CONFIRMED` 时允许非 null；否则必须为 null；pending 分支传 `NULL` | `product_identities.product_uid`（join `product_documents`）或 pending 分支 `NULL` | `VERIFIED` |
| 2 | `pbk1` | `string \| null` | 必须出现 | 同 `uid` 约束；pending 分支传 `NULL` | `product_identities.pbk1` 或 pending 分支 `NULL` | `VERIFIED` |
| 3 | `brand` | `string` | 必须出现 | 不适用 null | `product_identities.brand_norm` 或 `pending_product_records.brand` | `VERIFIED` |
| 4 | `mpn` | `string` | 必须出现 | 不适用 null | `product_identities.mpn_norm` 或 `pending_product_records.mpn` | `VERIFIED` |
| 5 | `identity_status` | object，含两个独立字段 | 必须出现 | 不适用 null | 见下 | `VERIFIED` |
| 5a | `identity_status.brand_status` | 枚举 `CONFIRMED` / `PENDING_BRAND` | 必须出现 | 不适用 null | `brand_status` | `VERIFIED` |
| 5b | `identity_status.mpn_status` | 枚举 `CONFIRMED` / `PENDING` | 必须出现 | 不适用 null | `mpn_status` | `VERIFIED` |
| 6 | `document_id` | `string` | 必须出现 | 不适用 null | `product_documents.document_id` 或 `pending_product_records.source_document_id` | `VERIFIED` |
| 7 | `document_version` | `string \| null` | **必须出现，不得省略** | `null` 表示没有可靠版本依据；不得用省略字段或自行编造版本替代 | `product_documents.document_version` 或 `pending_product_records.document_version` | `VERIFIED` |
| 8 | `normalizer_version` | `string` | 必须出现 | 不适用 null | `product_documents.normalizer_version` 或 `pending_product_records.normalizer_version` | `VERIFIED` |

### 3.1 明确不存在于当前响应契约的字段

| 排除项 | 当前状态 | 标签 |
|---|---|---|
| `lifecycle_status` | 不在 v4 200 响应中；模型 docstring 明确禁止擅自添加（待权威枚举依据） | `VERIFIED`（当前契约与实现）；后续如加入属契约变更 |
| Evidence / Candidate / Artifact ID 及内容 | 不在响应中 | `VERIFIED` |
| Formal Parameter / 参数值 / 单位 / 验证状态 | 不在响应中 | `VERIFIED` |
| 绝对存储路径、服务器路径、内部文件名 | 不在响应模型中 | `VERIFIED`（模型层）；不得新增 |
| 原始数据库主键、内部 SQL、异常堆栈 | 不在响应模型中 | `VERIFIED`（模型层）；错误路径见 §5 |
| Token、Secret、Authorization 头 | 不在响应模型中 | `VERIFIED` |

### 3.2 `identity_status` 语义

- 两个独立维度：`brand_status` 与 `mpn_status` 分别评价，绝不合并为单一枚举（`VERIFIED`：`models.py` 注释与类定义，依据 D-01/D-12/D-20）。
- `uid`/`pbk1` 是否为 null 是响应结构约束，由模型 `model_validator` 强制，不依赖调用方或仓储自觉（`VERIFIED`：`models.py`）。
- `document_version` 为 null 时仍必须保留字段（`VERIFIED`：`models.py` 字段声明与注释）。

## 4. 当前认证与 Scope 行为（v4 冻结契约 + 当前实现）

### 4.1 请求分类与 L1/L2/L3 顺序

当前 `handlers.read_product` 的顺序（`VERIFIED`：`handlers.py`、`auth.py`）：

1. 服务依赖装配检查（verifier / repository 未注入时 fail-closed 空体 500）；
2. `classify_auth_request` 做 HTTP 请求形状分类；
3. 400/401 分支；
4. L1 认证：`TokenVerifier.verify` 验签并校验声明；
5. L2 授权：要求已验证 Token 的 `scope` 集合包含 `product.read`；
6. 之后才装配/调用 repository 进行 L3 资源查询；
7. 资源结果经输出边界 `ProductReadResponse.model_validate` 重新校验；
8. 如配置审计 sink，成功响应前必须成功写入审计，否则空体 500；
9. 成功 200 返回 8 字段。

400、401、403(a) 的响应不因目标资源是否存在而变化；认证与 Scope 检查在 repository 之前（`VERIFIED`：`handlers.py` 代码顺序）。

### 4.2 请求形状分类（`auth.py`）

| 输入情形 | 当前分类 | 标签 |
|---|---|---|
| 无 `Authorization` 头且未在 query/form 携带 token | 401 `MISSING_CREDENTIALS` | `VERIFIED` |
| 单个 `Authorization` 头但 scheme 不是 Bearer（如 `Basic ...`，或没有空格的 `BearerTOKEN`） | 401 `MISSING_CREDENTIALS` | `VERIFIED` |
| 重复 `Authorization` 头 | 400 `INVALID_REQUEST` | `VERIFIED` |
| Bearer 语法错误（如只有 `Bearer`、制表符作分隔、同一头内多个 token/凭证） | 400 `INVALID_REQUEST` | `VERIFIED` |
| query 参数携带 `access_token`，或表单 `application/x-www-form-urlencoded` 携带 token，或与 Authorization 混用 | 400 `INVALID_REQUEST` | `VERIFIED` |
| 表单体无法按 UTF-8 解码 | 400 `INVALID_REQUEST` | `VERIFIED` |
| 合法 Bearer 语法但 token 值不可用（过期/签名错/issuer 错/audience 错/缺 kid/未知 key/声明错误等） | 统一进入 401 `INVALID_TOKEN` 同一分支 | `VERIFIED`（实现与 `jwt_verifier.py` 异常路径） |
| `Authorization` 头外围空白 OWS | 先剥离头两端 SP/HTAB；内部空白不修复 | `VERIFIED`（`auth.py` docstring） |

### 4.3 固定常量与 400/401/403 输出

以下均为 `VERIFIED`：`auth.py` 常量与 `handlers.py` 构造。

| 状态/分支 | `error.code` | `error.message` | `WWW-Authenticate` |
|---|---|---|---|
| 400 | `INVALID_REQUEST` | `The authentication request is malformed.` | `Bearer realm="dsbit-business-api", error="invalid_request", error_description="The authentication request is malformed."` |
| 401 缺凭证 | `MISSING_CREDENTIALS` | `Authentication credentials are required.` | `Bearer realm="dsbit-business-api"` |
| 401 token 无效 | `INVALID_TOKEN` | `The access token is invalid.` | `Bearer realm="dsbit-business-api", error="invalid_token", error_description="The access token is invalid."` |
| 403(a) Scope 不足 | `FORBIDDEN` | `The caller is not authorized to access this resource.` | `Bearer realm="dsbit-business-api", error="insufficient_scope", error_description="The access token lacks the required scope.", scope="product.read"` |
| 403(b) D-28 资源层拒绝 | `FORBIDDEN` | `The caller is not authorized to access this resource.` | **无** `WWW-Authenticate` |

- 400/401/403 响应体结构：`{"error":{"code":..., "message":..., "correlation_id":...}}`；`correlation_id` 为服务端每请求 `uuid.uuid4()` 生成（`VERIFIED`：`handlers.py`）。
- 200 响应体不回传 `correlation_id`（D-15 A3，`VERIFIED`：实现）。
- 当前 500 为空体，不是 v4 契约定义响应；422 为 FastAPI 默认请求校验响应，不在 v4 契约；429 当前无实现（`VERIFIED`：`handlers.py` 注释与代码路径）。
- `realm` 固定 `dsbit-business-api`（Q10a）；`audience` 亦为 `dsbit-business-api`（Q10b），但两者是独立决策/概念（`VERIFIED`：`auth.py` 注释、`jwt_verifier.py`）。

## 5. 当前内部错误与上游故障映射

| 情形 | 当前实现行为 | 标签 / 证据 |
|---|---|---|
| verifier 或 repository 未注入（装配缺失） | fail-closed 空体 500 | `VERIFIED`：`app.py`、`handlers.py` |
| 请求分类器自身异常 | 空体 500 | `VERIFIED`：`auth.py`、`handlers.py` |
| JWT 验签/声明校验失败（含过期、issuer/aud 不匹配、算法/kid/JWKS key 失败等） | 401 `INVALID_TOKEN`（若 JWKS 密钥获取故障见下） | `VERIFIED`：`jwt_verifier.py`、`handlers.py` |
| JWKS 不可用/刷新失败/缓存冷却期无有效缓存 | `JwksUnavailableError` 未被当作 `TokenInvalidError`，进入内部异常边界 → 空体 500；不降级为 401，不回退过期缓存（源码注释明确） | `VERIFIED`：`jwt_verifier.py`、`handlers.py` |
| 数据库连接失败、SQL 异常、超时（连接超时 `connect_timeout=5`） | 异常传播至内部错误边界 → 空体 500（无 503/504 映射） | `VERIFIED`：`postgres_repository.py`、`handlers.py` |
| 目标 `document_id` 无记录 | `ProductNotFoundError` → 403(b) 最小体、无挑战头（D-28） | `VERIFIED`：`repository.py`、`postgres_repository.py`、`handlers.py` |
| `document_id` 同时命中多条记录（`product_documents` 与 `pending_product_records` 或重复） | `ProductReadAmbiguityError` → 空体 500，不做任意选行、不泄露身份 | `VERIFIED`：`postgres_repository.py`、`handlers.py` |
| 输出边界重新校验失败 | 空体 500，不返回半成品或内部信息 | `VERIFIED`：`handlers.py`、`models.py` |
| 审计写入失败（已配置 sink 时） | 非成功响应：保持原 400/401/403 响应并记录固定字段告警；成功响应：`_emit_required_audit` 失败则转空体 500、不返回产品载荷 | `VERIFIED`：`handlers.py` |
| 429 限流 | 未实现 | `VERIFIED`（当前代码）；后续如需属新契约 |
| 404 资源不存在 | 当前 `product.read` 业务路径不返回 404（按 Q1=B + D-28 走 403(b)）；框架级未匹配路由不属本契约 | `VERIFIED`（当前实现） |

## 6. JWT 验证实现细节（`jwt_verifier.py`，WP-02 2026-12-24 授权实现）

| 项目 | 当前实现 | 标签 |
|---|---|---|
| Token 形态 | JWT（Owner Q4 `OWNER_DECIDED`） | `VERIFIED`（实现） / 决定来源见 `OWNER_DECISION_P1-2_Q3_Q4_20261212.md` |
| 算法白名单 | 仅 `RS256`；调用方不能指定算法；拒绝算法降级 | `VERIFIED` |
| Issuer | 来自环境变量 `ICPDF_PRODUCT_READ_ISSUER`；精确字符串相等；要求非空、无外围空白、不以 `/` 结尾、不得含凭据/query/fragment、必须有 host、必须 HTTPS（仅 loopback 允许 HTTP）；不提供默认 issuer | `VERIFIED` |
| Audience | 固定常量 `dsbit-business-api`；`aud` 可为精确字符串，或全为字符串且包含该值的 list | `VERIFIED` |
| JWKS URL | 仅由 issuer 派生：`issuer + /protocol/openid-connect/certs`；不信任 token 内 `jku/x5u/x5c` | `VERIFIED` |
| 密钥约束 | RSA 公钥 ≥ 2048 位，`kty=RSA`，`use=sig`；`kid` 必需精确匹配；未知 key 触发受控刷新，不信任任意 URL | `VERIFIED`（关键常量/路径在 `jwt_verifier.py`；本清单不逐行复述全部解析细节） |
| JWKS 缓存 | TTL 60s 懒缓存；强制刷新冷却 30s（进程级）；单 in-flight 刷新；总 3s deadline（连接/读取预算不叠加）；不跟随重定向 | `VERIFIED` |
| 时间声明 | `exp`、`iat` 必填且必须为有限数值；`clock skew = 0`；要求 `now < exp`；`iat <= now`；`exp - iat <= 300s`；`nbf` 可选但出现时必须有限且 `nbf <= now` | `VERIFIED` |
| 调用方标识 | `azp` 必需且为非空/非纯空白字符串，作为 `VerifiedCaller.client_id` | `VERIFIED` |
| Scope claim | 可选字符串，按空格拆分为集合；缺失视为空集合；非字符串视为 token 无效（`invalid_scope_claim`） | `VERIFIED` |
| 撤销/禁用 | 无撤销名单；按 Q2c 依赖 300s 自然过期；禁用客户端后已签发 token 最长 300s 有效 | 实现 `VERIFIED`（无撤销名单）；Q2c 决定见 `OWNER_DECISION_P1-2_Q2c_Q5_20261212.md` |
| Token 有效期上限 | 300s（Q2a） | `VERIFIED`：`MAX_TOKEN_LIFETIME_SECONDS = 300.0` |
| 是否记录/输出 token | 不记录、不回显 token/secret；失败原因仅内部异常标签，不进入对外响应 | `VERIFIED`（对外映射与审计实现） |

> 说明：当前配置的 issuer 实际值未从运行环境读取（`.env.example` 中的 `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api` 仅为示例，非已生效值）；实际值 `UNKNOWN`。Q10c 技术建议值生效仍依赖 IQ-10、IQ-22 的运维/安全书面确认。

## 7. 当前数据访问与存储边界（Repository）

| 项目 | 当前实现 | 标签 |
|---|---|---|
| 唯一读操作 | `ProductReadRepository.get_by_document_id(document_id)` | `VERIFIED`：`repository.py` |
| PostgreSQL 连接约束 | URL 必须 `postgresql://` 或 `postgres://`；拒绝 `service` 参数；`host`/`hostaddr` 仅允许回环（`127.0.0.1`/`localhost`/`::1`，hostaddr 为 `127.0.0.1`/`::1`）；`dbname` 必须为隔离库 `icpdf_wp02_test`；错误消息不包含 URL | `VERIFIED`：`postgres_repository.py` |
| 事务模式 | 每次请求新连接；`SET TRANSACTION READ ONLY`；只读查询 | `VERIFIED` |
| 查询表 | `product_read.product_documents`、`product_read.product_identities` 及 `product_read.pending_product_records`；使用 `UNION ALL ... LIMIT 2`；多行即歧义错误 | `VERIFIED`：`postgres_repository.py` |
| 与 Admin 库关系 | 当前 API 代码限定 `icpdf_wp02_test`，不是 `dsbit_admin_local`，不是生产库，不接 Morrishk 数据 | `VERIFIED`（源码约束）；实际库内容未查 `UNKNOWN` |
| 合成/测试仓储 | `SyntheticProductReadRepository` 仅用于测试，不是运行时真实实现 | `VERIFIED`：`repository.py` docstring |
| Migration 文件 | `src/icpdf/api/migrations/001_product_read_schema.sql` 存在（本轮未执行/未改） | `VERIFIED`（文件存在）；Schema 实际应用状态 `UNKNOWN` |

## 8. 当前审计实现（最小 D-15 实现）与设计差异

### 8.1 当前实现

| 项目 | 当前实现 | 标签 |
|---|---|---|
| 审计模块 | `src/icpdf/api/audit.py`，`JsonLineAuditSink` 追加写 JSONL | `VERIFIED` |
| 集成方式 | `create_app(..., audit_sink=None)` 默认无 sink（测试用 no-op）；本地服务入口 `server.py` 始终注入 `JsonLineAuditSink` | `VERIFIED` |
| 当前字段 | `operation`（固定 `product.read`）、`correlation_id`、`outcome`、`reason`、`status_code`、`timestamp`；可选 `caller_client_id`（仅来自已验证 Token）、`client_ip`（`request.client.host`）、`request_parameter_names`（allowlist 仅记录参数名 `document_id`，**不记录参数值**） | `VERIFIED`：`audit.py`、`handlers.py` |
| 禁止记录内容 | 不记录 token、secret、完整请求头、query、完整 URL、请求体、响应体、完整 Evidence；不接收业务载荷 | `VERIFIED`：`handlers.py` docstring/实现 |
| 写入失败行为 | 非成功响应：fail-open（保留原响应，记录固定字段错误日志）；成功响应：必须写成功才返回 200，否则空体 500 | `VERIFIED`：`handlers.py` |
| `client_ip` 来源 | 直接取 `request.client.host`（本地 loopback 直连场景）；不读取/不信任 `X-Forwarded-For`；生产代理拓扑未定（D-15 A4 仍待部署拓扑） | `VERIFIED`（实现）；A4 状态见 D-15 设计 |
| Correlation ID | 每个请求服务端 `uuid.uuid4()` 生成；400/401/403 响应体回传；200 不回传；不接受调用方指定 | `VERIFIED` |
| 保留期/访问名单/存储介质 | 当前仅本地追加 JSONL，未实现 12 个月自动到期、删除/归档、角色访问名单、检索接口 | `NOT_IMPLEMENTED`（当前代码）；D-15 设计 A6/A7/A8 仍 OPEN/另行申请 |
| 生产审计存储授权 | 未授权；D-15 设计说明审计存储另起申请 | `NOT_AUTHORIZED`（按设计记录）；当前运行态 `UNKNOWN` |

### 8.2 与 D-15 v1.1 设计的差异（不得把设计要求写成已实现）

D-15 方案设计 v1.1（审核仓库 commit `b944df3`，`P1-3_AUDIT_DESIGN_product_read_20261212.md`，v1.1 未再经 Reviewer 最终复核）包含更完整字段与规则，例如：`event_id`、`occurred_at` UTC、`caller_status`、`endpoint` 模板、`http_method`、`document_id` 值（含截断标记）、`http_status`、`result_code`、`internal_reason` 枚举、200 `result_summary`（`brand_status`/`mpn_status`/`document_version`）、`retention_until`；并裁定 A5 为 **fail-open + 独立告警**，A9 为 422 不纳入，等等。当前实现与设计存在以下差异（`VERIFIED` 差异对照）：

| 差异点 | 当前实现 | D-15 v1.1 设计 |
|---|---|---|
| 字段集合 | 最小字段集（见 §8.1），无 `event_id`、`caller_status`、`result_summary`、`document_id` 值等 | 完整字段清单（A1 已裁定） |
| 成功路径审计失败 | fail-closed：空体 500 | A5：fail-open + 独立告警（不改变业务响应） |
| 客户端 IP | 仅直连 `request.client.host` | 待部署拓扑 A4 后再定可信代理链来源 |
| 存储介质/到期/访问名单 | JSONL 本地文件；未实现自动到期/权限名单 | 存储介质待定（A6）；A7/A8 暂不决定，另起审计存储申请 |
| 授权边界 | WP-02 授权仅含“D-15 审计最小实现” | D-15 完整审计实现授权仍 `NOT_GRANTED` |

结论：当前代码证明存在可运行的最小审计写入；**不能据此宣称完整 D-15 审计决策已实现**。是否以当前最小实现作为后续基线、如何与 D-15 v1.1 对齐，列入 `OPEN_ISSUES_AND_DEPENDENCIES.md` 与 Owner 决策项。

## 9. 契约冻结与授权状态核对

| 状态项 | 结论 | 标签 / 证据 |
|---|---|---|
| `product.read` v4 冻结日期与范围 | Owner 2026-12-12 11:11 冻结；冻结文本 SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`；冻结范围：200 响应 + 400/401/403 + `WWW-Authenticate` + 规范性约束 AC-1~AC-12；仅该单一契约 | `VERIFIED`：`OWNER_DECISION_PRODUCT_READ_CONTRACT_v4_FREEZE_20261212.md`（commit `7d23704`） |
| v4 冻结披露 | r4 两处文字修改未再经 Reviewer 最终确认，Owner 直接冻结；冻结不授权认证代码实现、AS、凭据或部署 | `VERIFIED` |
| v4 是否等同五道 Gate `CONTRACT_FROZEN` 总闸 | 否；冻结记录明确不构成总闸通过，仍需完整 75 矩阵评审 | `VERIFIED` |
| `product.read` 实现授权 | Owner 2026-12-24 `AUTHORIZED` WP-02 真实可运行实现范围（限定 `src/icpdf/api/**`、隔离测试库、本地 127.0.0.1；不授权 Keycloak/真实凭据/生产/evidence/契约修改） | `VERIFIED`：`OWNER_IMPLEMENTATION_AUTHORIZATION_WP02_PRODUCT_READ_20261224.md`（commit `dd2366f`） |
| 当前实现是否已完成生产验收/部署 | 未查见生产部署或生产验收证据；本轮未启动服务/未调用；生产状态 `UNKNOWN` / `NOT_AUTHORIZED`（按现行禁止事项） | `UNKNOWN` / `NOT_AUTHORIZED` |
| Q1 401/403 方向 | Owner 2026-12-12 决定 B：认证失败 401；授权与资源层按 D-28 返回 403；D-28 范围仅授权/资源层，不含认证失败 | `VERIFIED`：`OWNER_DECISION_P1-2_Q1_401_403_20261212.md`（commit `7d23704`） |
| Q2a/Q2c/Q3a/Q3b/Q4/Q5 | Q2a TTL=300s；Q2c 失效时限 ≤TTL（300s）、无需撤销名单；Q3a 暂不决定（2026-12-12）；Q3b RFC 6749 §5.2；Q4 JWT；Q5 认证存储单独申请 | `VERIFIED`：commit `b944df3` 决定记录 |
| Q3a/Q10c/Q10d（2026-12-24 更新） | Q3a 已决定自托管开源 Keycloak（各环境独立实例/认证数据库）；Q10c 技术建议值确认（生效仍待 IQ-10/IQ-22 运维安全书面确认）；Q10d 确认 JWT 验证与签名密钥治理参数（RS256、JWKS 缓存/刷新、3s deadline、0 skew、90 天轮换、fail-closed；JWKS 故障外部 HTTP 状态码/响应体另行决定） | `VERIFIED`：`OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md`（commit `8884202`） |
| Q2b refresh token / Q9 client_secret 生命周期 / Q11 / Q12 | 仍 OPEN（据 2026-12-12 决定记录与 Q3a/Q10 记录；未查见后续推翻） | `VERIFIED`（决定记录状态）；后续是否变化 `UNKNOWN` |
| 候选 Business API v1 状态 | `CANDIDATE_NOT_FROZEN`；16 操作（13 必需 + 3 可选）；5 个 scope：`product.read`、`product.publish.read`、`product.version.read`、`product.evidence.read`、`product.category.read`；候选 DTO/分页/20 错误码/opaque token 等均未冻结、与现行 v4 JWT/单接口存在差异 | `VERIFIED`：`12_dsbit_business_api_integration_design/API_CONTRACT_CANDIDATE_v1.md` |
| Session B 授权就绪 | 5 scope × 15 端点的 75 组合：候选授权 75/75；已确认授权 0/75；正式可执行授权 0/75；SA-1 未发生；R-OA-05 `PROPOSED` | `VERIFIED`：`27_sessionb_phase3_freeze_signoff_readiness/SCOPE_AUTHORIZATION_READINESS.md`（登记文件口径） |
| D-28 原始决定 | Owner 2026-12-01 决定 B：Morrishk 调用 `product.read`/`evidence.read` 时无权限、不存在、越权统一 403，不区分 404/403；属阶段性简化、不依赖 D-24/D-34；不代表 Business API 全局错误策略最终确定 | `VERIFIED`：`OWNER_DECISION_D28_20261201.md`（commit `6b531e5`） |
| D-15 原始决定 | 审计覆盖调用方/时间/Endpoint/受控请求参数/结果摘要/客户端 IP，Correlation ID；不得记录 secret/Token/完整 Evidence；保留 12 个月；Ds Bit 侧存储；只确认首期审计范围，不授权审计开发/部署等实施 | `REPORTED_NOT_INDEPENDENTLY_VERIFIED`（经 D-15 设计 v1.1 §1 引述；原决定文件本轮未直接打开；其中已实现字段/行为另以源码 `VERIFIED` 为准） |

## 10. Morrishk 侧当前事实（与本工单边界相关）

| 项目 | 当前事实 | 标签 / 证据 |
|---|---|---|
| 产品查询 Provider 默认配置 | `config/api.php` 中 `productQueryProvider` 固定构造 `MockProductQueryProvider`（读取 `mockScenario`） | `VERIFIED`：`config/api.php:94-96`（commit `0146cee`） |
| 真实 Provider 失败保护 | `ProductServiceFactory::create`：当 `provider` 非 `mock` 或 `dsbitReadEnabledFlag` 打开时，不构造 Mock 仓储替代，返回 `providerBlocked=true` 的 `ProductViewService`；唯一上游 Provider 端口实现固定为 `DisabledDsBitProductProvider` | `VERIFIED`：`service/products/ProductServiceFactory.php`（commit `0146cee`） |
| 禁用 Provider 行为 | `DisabledDsBitProductProvider::readByDocumentId` 不持有 HTTP 客户端、不读上游配置、零 I/O，直接抛 `ProviderConfigException` | `VERIFIED`：`service/dsbit/DisabledDsBitProductProvider.php`（commit `0146cee`） |
| 真实 Ds Bit Provider | 不存在；未实现真实 OAuth client credentials 获取/缓存 token；前端未见已批准 OAuth 配置 | `NOT_IMPLEMENTED`；本轮只读源码确认 Disabled 实现与工厂分支，前端配置未逐项重核 `UNKNOWN` |
| Evidence 外部接口 | 无 | `NOT_IMPLEMENTED` / `NOT_AUTHORIZED` |
| 旧后台 | 上一评估报告有旧后台事实记录；本轮未连接 Morrishk 主仓库旧后台运行态 | `REPORTED_NOT_INDEPENDENTLY_VERIFIED` |

## 11. 运行态与历史快照边界

以下事项本轮未重新验证，不得把历史记录描述为当前运行状态：

| 事项 | 状态 |
|---|---|
| 本地 `product.read` 服务是否在运行、绑定端口、实际配置、当前日志 | `UNKNOWN` |
| 隔离库 `icpdf_wp02_test` 当前数据、表行数、权限 | `UNKNOWN`（本轮按要求未连库） |
| 产品主档/业务数据当前数量（前序评估披露 `products=0` 为历史数据库检查结果） | `REPORTED_NOT_INDEPENDENTLY_VERIFIED`，不得当作实时状态 |
| Keycloak 实例当前是否运行、Realm/Client 配置 | `UNKNOWN`；真实 Keycloak Client、Secret、签名密钥、部署均 `NOT_AUTHORIZED` |
| Morrishk 主仓库与旧后台运行环境 | 本轮未重新连接，`UNKNOWN` |
| 十份 PDF 批量摄取、正式参数发布、Evidence 对外读取 | `NOT_IMPLEMENTED` / `NOT_AUTHORIZED` |
| 现有测试套件实际通过/失败数量 | `UNKNOWN`（本轮未执行测试；测试文件存在但结果需另行运行核验） |