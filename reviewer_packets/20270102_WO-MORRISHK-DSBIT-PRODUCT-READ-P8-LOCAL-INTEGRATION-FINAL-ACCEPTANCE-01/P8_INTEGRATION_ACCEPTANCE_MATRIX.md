# P8 集成验收矩阵 — 认证 / 授权 / 成功读取 / 错误映射

> 验证对象仅限 `GET /api/v1/product/read/{document_id}`（Morrishk BFF）→ `GET /product/read/{document_id}`（Ds Bit API）。
> 实时结果来自 `P8_LIVE_HTTP_RESULTS_REDACTED.json`（执行时间 2027-01-02T15:23:29+08:00，12/12 状态符合预期）。

## 1. 实时 HTTP 验证矩阵（12/12 通过）

| # | 用例 | 目标 | 请求 | 预期 | 实际 | 关键断言 | 结果 |
|---|---|---|---|---|---|---|---|
| 1 | API 无凭据 | `127.0.0.1:8000` | `GET /product/read/doc-wp04-confirmed-001` | 401 | **401** | `error.code=MISSING_CREDENTIALS`；错误体 3 字段；`WWW-Authenticate: Bearer realm="dsbit-business-api"`；无 `error=` 参数 | PASS |
| 2 | API 无效 Token | `127.0.0.1:8000` | 同上 + `Authorization: Bearer invalid-synthetic-token` | 401 | **401** | `error.code=INVALID_TOKEN`；挑战头 `error="invalid_token"` + 固定描述；未回显所发 Token | PASS |
| 3 | BFF confirmed-001 | `127.0.0.1:8082` | `GET /api/v1/product/read/doc-wp04-confirmed-001` | 200 | **200** | 8 字段精确；`identity_status={CONFIRMED,CONFIRMED}`；`document_version=rev-wp04-a`；uid/pbk1 非空；`Cache-Control: no-store`；无内部字段 | PASS |
| 4 | BFF confirmed-002 | BFF | `.../doc-wp04-confirmed-002` | 200 | **200** | 8 字段；`document_version=rev-wp04-b`；`normalizer_version=wp04-normalizer-v2` | PASS |
| 5 | BFF confirmed 空版本 | BFF | `.../doc-wp04-confirmed-nullver-001` | 200 | **200** | 8 字段；`document_version=null`；`brand=analog devices`；`mpn=ad8226armz` | PASS |
| 6 | BFF pending（仅 brand 待确认） | BFF | `.../doc-wp04-pending-brand-001` | 200 | **200** | `identity_status={PENDING_BRAND,CONFIRMED}`；`uid=null`、`pbk1=null` | PASS |
| 7 | BFF pending（brand+mpn 待确认） | BFF | `.../doc-wp04-pending-both-001` | 200 | **200** | `identity_status={PENDING_BRAND,PENDING}`；`uid=null`、`pbk1=null`；`document_version=null` | PASS |
| 8 | BFF 不存在文档 | BFF | `.../doc-does-not-exist-001` | 403 | **403** | `error.code=FORBIDDEN`；错误体 3 字段；**无** `WWW-Authenticate`；`no-store` | PASS |
| 9 | BFF 冲突/重复文档 | BFF | `.../doc-wp04-conflict-001` | 502 | **502** | `error.code=BFF_UPSTREAM_INTERNAL_ERROR`；JSON 错误体 3 字段；`no-store`；无上游内部细节 | PASS（披露：上游为空 500，非契约响应） |
| 10 | BFF 非法 ID（反斜杠） | BFF | `.../bad%5Cid` | 400 | **400** | `error.code=INVALID_REQUEST`；`message="Invalid document_id"` | PASS |
| 11 | BFF 空 ID | BFF | `/api/v1/product/read/` | 400 | **400** | `error.code=INVALID_REQUEST` | PASS |
| 12 | BFF 非 GET 方法 | BFF | `POST /api/v1/product/read/doc-wp04-confirmed-001` | 405 | **405** | `error.code=METHOD_NOT_ALLOWED`；未调用上游 | PASS |

所有 200 响应字段集合严格为：`brand, document_id, document_version, identity_status, mpn, normalizer_version, pbk1, uid`；`forbidden_internal_fields_present=[]`（无 `pending_reasons/evidence_ref/source_run_id/requested_mpn_raw/brand_candidate_ref/variant_key_candidate/pending_id/normalized_mpn/brand_raw/lifecycle_status`）。
所有 BFF 响应（含 4xx/5xx）均带 `Cache-Control: no-store`，错误体均为 `{error:{code,message,correlation_id}}` 且 `correlation_id` 非空。

## 2. 认证 / 授权语义覆盖（live + DB-free 自动化）

| 契约项 | 语义 | 实时 | DB-free 自动化（Ds Bit 套件） |
|---|---|---|---|
| AC-1 无凭据 | 401 `MISSING_CREDENTIALS`，挑战头仅 `realm`，repository 不调用 | **PASS**（用例 1） | 覆盖（含 debug on/off） |
| AC-2 无效 Token（含各种内部原因） | 401 `INVALID_TOKEN`，固定 message/challenge，原因不泄漏 | **PASS**（用例 2，无效 Token 未回显） | 覆盖（7 种 reason 映射一致） |
| AC-3 已认证但无 scope | 403(a) `FORBIDDEN` + `insufficient_scope` 挑战头 | **NOT_EXECUTED**（需低 scope Token，涉及 Secret/Keycloak，禁止） | **PASS**（AC-3 用例覆盖；无 scope 时 repository 不调用） |
| AC-4 已认证有 scope、资源不存在 | 403(b) `FORBIDDEN`，无挑战头 | **PASS**（用例 8，经 BFF 全链路） | 覆盖 |
| AC-5 防枚举 | 认证/授权失败不随资源存在与否变化；403(b) 不存在与资源层拒绝一致 | 未单独对不存在/存在做时序对比（继承 P4/P5 结论） | 覆盖 |
| AC-6 不泄漏 Token/secret/client_id | 400/401/403 体与头不回显 | **PASS**（用例 1/2/8/10/11；响应扫描无泄漏） | 覆盖 |
| AC-7 correlation_id | 非空且每请求独立 | **PASS**（所有错误体 `correlation_id_present=true`） | 覆盖 |
| AC-8 200 响应与身份约束 | 8 字段、PENDING 时 uid/pbk1 为 null | **PASS**（用例 3～7） | 覆盖（含输出边界重校验） |
| AC-9/10/11 认证方案/表单/查询参数边界 | 无头/Basic→401；非法 Bearer→400；表单/查询 token 按契约处理 | 未实时覆盖（未发畸形 Authorization/表单请求） | 覆盖 |
| AC-12 | 见 v4 契约（与认证失败分类相关） | 未实时单独覆盖 | 覆盖 |

## 3. 成功读取覆盖的业务状态

| 状态类型 | 文档 | HTTP | 响应要点 |
|---|---|---|---|
| confirmed（多文档共享同一 `product_uid`，合法） | `doc-wp04-confirmed-001`、`doc-wp04-confirmed-002` | 200 | 同 uid/pbk1、不同 `document_id`/`document_version`/`normalizer_version` |
| confirmed + `document_version=null` | `doc-wp04-confirmed-nullver-001` | 200 | `document_version: null` |
| pending（仅 brand 待确认） | `doc-wp04-pending-brand-001` | 200 | uid/pbk1 为 null，`PENDING_BRAND/CONFIRMED` |
| pending（brand+mpn 待确认） | `doc-wp04-pending-both-001` | 200 | uid/pbk1 为 null，`PENDING_BRAND/PENDING` |
| 不存在 | `doc-does-not-exist-001` | 403 | `FORBIDDEN`（v4 要求，不改为 404） |
| 跨表冲突（WP04 合成夹具） | `doc-wp04-conflict-001` | 502（BFF） | 上游空 500 → BFF `BFF_UPSTREAM_INTERNAL_ERROR` |

## 4. 错误映射矩阵（BFF 层）

| 上游/本地情形 | BFF 状态 | BFF 错误码 | 实时/来源 |
|---|---|---|---|
| 非法/空 document_id | 400 | `INVALID_REQUEST` | 实时 PASS（用例 10/11） |
| 非 GET 方法 | 405 | `METHOD_NOT_ALLOWED` | 实时 PASS（用例 12） |
| 上游 403(b) 不存在 | 403 | `FORBIDDEN`（透传体） | 实时 PASS（用例 8） |
| 上游 500 空 body（冲突） | 502 | `BFF_UPSTREAM_INTERNAL_ERROR` | 实时 PASS（用例 9） |
| 上游 5xx 有效 JSON | 透传状态/体 | 透传 | P4 故障注入覆盖 |
| 上游 2xx 非 JSON 对象 / 5xx 非 JSON | 502 | `BFF_UPSTREAM_INVALID_RESPONSE` | P4 故障注入 + PHP 单测 |
| 上游连接失败 / 超时 | 502 / 504 | `BFF_UPSTREAM_UNAVAILABLE` / `BFF_UPSTREAM_TIMEOUT` | P4 故障注入覆盖 |
| Token Endpoint 无效 JSON / 失败 / 超时 | 502 / 504 | `BFF_TOKEN_INVALID_RESPONSE` / `BFF_TOKEN_ERROR` / `BFF_TOKEN_TIMEOUT` | P4 故障注入 + PHP 单测 |
| 配置缺失 / scope 非 `product.read` / 非 loopback / 凭据不可用 | 503 | `BFF_NOT_CONFIGURED` / `BFF_SCOPE_NOT_ALLOWED` / `BFF_NON_LOCAL_UPSTREAM` / `BFF_CREDENTIAL_UNAVAILABLE` | PHP 单测覆盖 |
| BFF 未捕获异常 | 500 | `BFF_INTERNAL_ERROR`（不泄漏细节） | 代码审查 + P4 |

## 5. 未实时执行项

- 实时 403(a) scope 不足：禁止读取 Secret/创建或修改 Keycloak Client，无法在不读取凭据的前提下获取低 scope Token；由 DB-free AC-3 覆盖。
- 实时 AC-9/10/11 畸形请求矩阵：未在 live 环境逐一注入；由 DB-free 自动化覆盖；实时仅覆盖无凭据/无效 Bearer/非法 ID/空 ID/非 GET。
- 真实停服/超时：禁止停止/重启 PID `78144`；P4 故障注入覆盖 BFF 映射，真实服务中断 `NOT_VERIFIED`。
