# P8 配置与调用链核对 — Keycloak / Ds Bit API / Morrishk BFF（REV2 修正）

> REV2 修正（2027-01-02，Owner 独立复核后）：
> - 撤回 REV1 中“`dsbit-business-api-local` 与 P4 基线一致 → 配置 PASS”的结论；该 Realm 与 Owner 冻结的本地 Issuer 基线 `http://127.0.0.1:8081/realms/dsbit-business-api` **不一致**，P8 整体 `BLOCKED`。
> - 本文中的调用链/代码核对保留为只读分析；任何实时验证均属未批准 Realm 配置，不作为批准基线验收证据。
> - 仅只读核对；未读取 Secret 值，未调用 Keycloak 管理接口，未修改任何配置/Realm。

## 1. 既有运行服务（P8 未停止、未重启、未替换）

| 服务 | 地址 | PID | 启动时间 | 状态 |
|---|---|---|---|---|
| Keycloak 26.8.4 | `127.0.0.1:8081` | `28728` | 2027-01-02 12:10:08 | 运行中，复用（使用既有 `-local` Realm） |
| Ds Bit Business API | `127.0.0.1:8000` | `78144` | 2027-01-02 14:30:35 | 运行中，复用，未触碰 |
| Morrishk Yii2 BFF（PHP 7.4.3） | `127.0.0.1:8082` | `101644` | 2027-01-02 14:31:29 | 运行中，复用 |
| PostgreSQL（隔离测试库） | `127.0.0.1:5432` | `5016` | — | 只读查询 |

来源：`P8_PROCESS_AND_GIT_STATE.txt`。

## 2. 配置基线（名称与取值，不含 Secret）

### 2.1 Morrishk BFF（环境变量，P3/P4 执行基线 + P8 代码核对）

- `MORRISHK_DSBIT_API_BASE_URL=http://127.0.0.1:8000`
- `MORRISHK_DSBIT_TOKEN_ENDPOINT=http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/token`（**未获 Owner 批准的 Realm 配置**）
- `MORRISHK_DSBIT_CLIENT_ID=morrishk-product-read-local`
- `MORRISHK_DSBIT_CLIENT_SECRET_FILE=<本机受 ACL 保护的凭据文件路径>`（P4 基线记录为 `C:\SecureStore\keycloak\morrishk-product-read-local.secret`；P8 未打开或读取该文件）
- `MORRISHK_DSBIT_SCOPE=product.read`

P8 live 调用通过 BFF 成功，仅说明上述既有运行配置可用；**不构成 Owner 批准基线的配置一致性证据**。

### 2.2 Ds Bit API（环境变量名，来自源码与 P3/P4 基线）

- `ICPDF_PRODUCT_READ_ISSUER`（issuer，JWKS URL 由 issuer 派生）
- `ICPDF_PRODUCT_READ_DATABASE_URL`
- `ICPDF_PRODUCT_READ_AUDIT_LOG`
- `ICPDF_PRODUCT_READ_HOST` / `ICPDF_PRODUCT_READ_PORT`
- Audience 固定为 `dsbit-business-api`（`jwt_verifier.py`）；仅允许 loopback 的 `http` issuer 或 `https`（`jwt_verifier.py` L73-L88）。

### 2.3 Keycloak（公开元数据只读核对）

#### 实际运行环境（P8 live 探测，未批准配置）

`GET http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration` → HTTP 200：

- `issuer = http://127.0.0.1:8081/realms/dsbit-business-api-local`（**与 Owner 基线不符**）
- `token_endpoint = http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/token`
- `jwks_uri = http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/certs`

#### Owner 冻结基线（唯一获准 Issuer）

- Expected Issuer：`http://127.0.0.1:8081/realms/dsbit-business-api`
- 实际 Discovery Issuer：`http://127.0.0.1:8081/realms/dsbit-business-api-local`
- 比对结果：**FAIL（逐字符不一致）**
- 获准 Issuer 只读探测：`GET http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration` → **HTTP 404**，`{"error":"Realm does not exist"}`（见 `P8_APPROVED_ISSUER_PROBE.txt`；仅探测 Owner 指定 Issuer，未枚举其他 Realm）
- JWKS 与获准 Issuer 一致性：**`NOT_VERIFIED`**

> 历史说明：P3 `ENVIRONMENT_BASELINE.md`/`PREFLIGHT_REPORT.md` 已记录既有本地 Realm 为 `dsbit-business-api-local`，P4 基线沿用；P8 继承既有运行配置。该执行期基线不等于 Owner 批准基线；P8 REV1 将其误记为配置一致，现予撤回。详见 `P8_ISSUER_BASELINE_CONFLICT_ANALYSIS.md`。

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
  │    （当前运行配置指向未获批准的 -local Realm）
  │ 6) 校验 Token 响应：HTTP 200 + 顶层 JSON 对象 + 非空字符串 access_token（否则 502 BFF_TOKEN_*）
  │ 7) GET {apiBase}/product/read/{rawurlencode(document_id)}，Authorization: Bearer <token>
  │    （不跟随重定向，超时 3s/10s）
  │ 8) 按状态映射：2xx 必须为 JSON 对象；5xx 空体→502 BFF_UPSTREAM_INTERNAL_ERROR；
  │    非空但非 JSON 对象→502 BFF_UPSTREAM_INVALID_RESPONSE；3xx/4xx 必须为 JSON 对象；
  │    连接失败→502 BFF_UPSTREAM_UNAVAILABLE；超时→504 BFF_UPSTREAM_TIMEOUT
  │ 9) 所有响应设置 Cache-Control: no-store；错误统一 {error:{code,message,correlation_id}}
  ▼
Keycloak (127.0.0.1:8081)
  │  实际运行：Realm dsbit-business-api-local（未获 Owner 批准）
  │  获准基线：Realm dsbit-business-api（当前 Discovery 404，不存在）
  ▼
Ds Bit Business API (127.0.0.1:8000, app.py / handlers.py / auth.py / jwt_verifier.py)
  │ 1) L1 认证（无凭据 401 MISSING_CREDENTIALS；无效 401 INVALID_TOKEN）
  │ 2) L2 scope 校验（无 product.read → 403(a) FORBIDDEN + insufficient_scope 挑战头）
  │ 3) JWT 校验：issuer 精确匹配（当前运行配置为 -local）、audience 必须包含 dsbit-business-api、
  │    RS256、JWKS 由 issuer 派生
  │ 4) 资源读取：PostgresProductReadRepository.get_by_document_id
  │    - SET TRANSACTION READ ONLY；_READ_QUERY 两分支 UNION ALL LIMIT 2
  │    - 0 行 → ProductNotFoundError → 403(b) FORBIDDEN（无挑战头）
  │    - >1 行 → ProductReadAmbiguityError → 宽泛 except → 空 body 500（非 v4 契约响应）
  │    - 1 行 → 200（8 字段，输出边界重校验）
  │ 5) 审计：仅最小字段（operation/correlation_id/outcome/reason/status_code/timestamp/
  │    caller_client_id/client_ip/参数名），不记录 Token、secret、原始请求头、查询串、参数值或响应体
  ▼
PostgreSQL 127.0.0.1:5432 / icpdf_wp02_test（隔离测试库，只读）
```

## 4. 核对结论（REV2）

| 核对项 | 结论 |
|---|---|
| 三服务地址/端口/PID 与执行期记录一致 | **PASS**（PID `28728`/`78144`/`101644` 未停止/重启） |
| Keycloak Discovery HTTP 可达 | **PASS**（HTTP 200） |
| Discovery Issuer 与 Owner 基线匹配 | **FAIL**（`-local` vs `dsbit-business-api`） |
| 获准 Issuer 的 JWKS 一致性 | **`NOT_VERIFIED`**（获准 Realm Discovery 404） |
| BFF 配置强制项（scope/loopback/凭据文件/超时/禁重定向） | 代码核对通过；实时运行指向未批准 Realm，不作为批准基线验收证据 |
| BFF JSON 顶层对象与错误映射 | 代码/单测通过；live 结果仅属未批准配置验证 |
| Ds Bit JWT 校验（issuer/audience/RS256/JWKS/scope） | 代码/DB-free 单测通过；实时运行 issuer 配置与 Owner 基线不符 |
| 只读事务与冲突 fail-closed | 代码/只读快照通过 |
| 审计不落 Token/secret | 代码核对通过 |
| 未修改 Keycloak Client/配置/契约/代码/Schema | **PASS**（仅只读核对与本地 GET 验证） |
| 整体 | **BLOCKED（Issuer 基线不一致）** |
