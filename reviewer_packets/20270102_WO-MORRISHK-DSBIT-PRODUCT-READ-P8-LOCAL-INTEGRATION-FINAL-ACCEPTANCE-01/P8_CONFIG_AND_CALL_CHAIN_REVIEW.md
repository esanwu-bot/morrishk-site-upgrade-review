# P8 配置与调用链核对 — Keycloak / Ds Bit API / Morrishk BFF

> 仅只读核对；未读取 Secret 值，未调用 Keycloak 管理接口，未修改任何配置。

## 1. 既有运行服务（P8 未停止、未重启、未替换）

| 服务 | 地址 | PID | 启动时间 | 状态 |
|---|---|---|---|---|
| Keycloak 26.8.4 | `127.0.0.1:8081` | `28728` | 2027-01-02 12:10:08 | 运行中，复用 |
| Ds Bit Business API | `127.0.0.1:8000` | `78144` | 2027-01-02 14:30:35 | 运行中，复用，未触碰 |
| Morrishk Yii2 BFF（PHP 7.4.3） | `127.0.0.1:8082` | `101644` | 2027-01-02 14:31:29 | 运行中，复用 |
| PostgreSQL（隔离测试库） | `127.0.0.1:5432` | `5016` | — | 只读查询 |

来源：`P8_PROCESS_AND_GIT_STATE.txt`。

## 2. 配置基线（名称与取值，不含 Secret）

### 2.1 Morrishk BFF（环境变量，P4 基线 + P8 代码核对）

- `MORRISHK_DSBIT_API_BASE_URL=http://127.0.0.1:8000`
- `MORRISHK_DSBIT_TOKEN_ENDPOINT=http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/token`
- `MORRISHK_DSBIT_CLIENT_ID=morrishk-product-read-local`
- `MORRISHK_DSBIT_CLIENT_SECRET_FILE=<本机受 ACL 保护的凭据文件路径>`（P4 基线记录为 `C:\SecureStore\keycloak\morrishk-product-read-local.secret`；P8 未打开或读取该文件）
- `MORRISHK_DSBIT_SCOPE=product.read`

P8 live 调用通过 BFF 全部成功（未返回 503 配置类错误），间接证明上述环境变量在当前 BFF 进程中已正确配置；未导出进程环境或读取 Secret 文件。

### 2.2 Ds Bit API（环境变量名，来自源码与 P4 基线）

- `ICPDF_PRODUCT_READ_ISSUER`（issuer，JWKS URL 由 issuer 派生）
- `ICPDF_PRODUCT_READ_DATABASE_URL`
- `ICPDF_PRODUCT_READ_AUDIT_LOG`
- `ICPDF_PRODUCT_READ_HOST` / `ICPDF_PRODUCT_READ_PORT`
- Audience 固定为 `dsbit-business-api`（`jwt_verifier.py`）；仅允许 loopback 的 `http` issuer 或 `https`（`jwt_verifier.py` L73-L88）。

### 2.3 Keycloak（公开元数据只读核对）

`GET http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration` → 200：

- `issuer = http://127.0.0.1:8081/realms/dsbit-business-api-local`
- `token_endpoint = http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/token`
- `jwks_uri = http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/certs`

与 P4 基线（Realm `dsbit-business-api-local`、Audience `dsbit-business-api`、Scope `product.read`、Client `morrishk-product-read-local`）一致。Client 级配置未通过管理 API 查询（需管理凭据/Secret，P8 禁止）；由 BFF 成功获取 Token 且 Ds Bit 接受该 Token 间接验证 Client 凭据、scope、audience mapper 与签名链有效。

## 3. 调用链核对（源码 + 实时行为）

```
Client
  │  GET http://127.0.0.1:8082/api/v1/product/read/{document_id}
  ▼
Morrishk BFF (Yii2, controllers/ApiV1ProductController.php)
  │ 1) 仅允许 GET（否则 405）；校验 document_id：非空、长度 ≤512、拒绝控制字符与 / \（否则 400）
  │ 2) 读取配置环境变量；要求 scope 严格等于 product.read；要求 API base 与 token endpoint 均为 loopback
  │ 3) 确认凭据文件存在且可读（否则 503 BFF_CREDENTIAL_UNAVAILABLE）
  │ 4) 仅在进程内存读取 client secret（用后 unset），不写日志/响应
  │ 5) POST token endpoint：grant_type=client_credentials、scope=product.read，HTTP Basic（client_id:secret）
  │ 6) 校验 Token 响应：HTTP 200 + 顶层 JSON 对象 + 非空字符串 access_token（否则 502 BFF_TOKEN_*）
  │ 7) GET {apiBase}/product/read/{rawurlencode(document_id)}，Authorization: Bearer <token>（不跟随重定向，超时 3s/10s）
  │ 8) 按状态映射：2xx 必须为 JSON 对象；5xx 空体→502 BFF_UPSTREAM_INTERNAL_ERROR；
  │    非空但非 JSON 对象→502 BFF_UPSTREAM_INVALID_RESPONSE；3xx/4xx 必须为 JSON 对象；
  │    连接失败→502 BFF_UPSTREAM_UNAVAILABLE；超时→504 BFF_UPSTREAM_TIMEOUT
  │ 9) 所有响应设置 Cache-Control: no-store；错误统一 {error:{code,message,correlation_id}}
  ▼
Keycloak (127.0.0.1:8081, realm dsbit-business-api-local)
  │  Client Credentials 签发 RS256 JWT：iss=.../realms/dsbit-business-api-local，aud=dsbit-business-api，scope=product.read，azp=morrishk-product-read-local
  ▼
Ds Bit Business API (127.0.0.1:8000, app.py / handlers.py / auth.py / jwt_verifier.py)
  │ 1) L1 认证（无凭据 401 MISSING_CREDENTIALS；无效 401 INVALID_TOKEN）
  │ 2) L2 scope 校验（无 product.read → 403(a) FORBIDDEN + insufficient_scope 挑战头）
  │ 3) JWT 校验：issuer 精确匹配、audience 必须包含 dsbit-business-api、RS256、JWKS 由 issuer 派生
  │ 4) 资源读取：PostgresProductReadRepository.get_by_document_id
  │    - SET TRANSACTION READ ONLY；_READ_QUERY 两分支 UNION ALL LIMIT 2
  │    - 0 行 → ProductNotFoundError → 403(b) FORBIDDEN（无挑战头）
  │    - >1 行 → ProductReadAmbiguityError → 宽泛 except → 空 body 500（非 v4 契约响应）
  │    - 1 行 → 200（8 字段，输出边界重校验）
  │ 5) 审计：仅最小字段（operation/correlation_id/outcome/reason/status_code/timestamp/
  │    caller_client_id/client_ip/参数名），不记录 Token、secret、原始请求头、查询串、参数值或响应体（audit.py L1-L14）
  ▼
PostgreSQL 127.0.0.1:5432 / icpdf_wp02_test（隔离测试库，只读）
```

## 4. 核对结论

| 核对项 | 结论 |
|---|---|
| 三服务地址/端口/PID 与基线一致 | **PASS**（PID `28728`/`78144`/`101644` 未停止/重启） |
| Keycloak issuer/token/jwks 端点 | **PASS**（OIDC discovery 实时 200，与 BFF/Ds Bit 配置匹配） |
| BFF 配置强制项（scope/loopback/凭据文件/超时/禁重定向） | **PASS**（源码 + PHP 单测 + live 503 未触发） |
| BFF JSON 顶层对象与错误映射 | **PASS**（源码 + 单测 + live 400/403/405/502） |
| Ds Bit JWT 校验（issuer/audience/RS256/JWKS/scope） | **PASS**（源码 + DB-free 单测/契约测试 + live 401 与 BFF 200） |
| 只读事务与冲突 fail-closed | **PASS**（源码 + live 前后 DB 一致 + P5/P6 结论） |
| 审计不落 Token/secret | **PASS**（audit.py 字段白名单 + P4 审计核对） |
| 未修改 Keycloak Client/配置/契约/代码/Schema | **PASS**（仅只读核对与本地 GET 验证） |
