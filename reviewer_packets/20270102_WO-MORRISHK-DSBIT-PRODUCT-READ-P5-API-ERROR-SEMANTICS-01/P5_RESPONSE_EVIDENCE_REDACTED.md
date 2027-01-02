# P5 REV2 脱敏响应证据 — Ds Bit product.read 异常语义

## 来源与限制声明

- 以下响应语义来自：① 冻结 `product.read v4` 契约条款；② Ds Bit 源码路径核对；③ DB-free synthetic `TestClient` 捕获（`P5_RESPONSE_SAMPLES_SYNTHETIC_RAW.txt`）。
- **不是**对运行中 Ds Bit API PID `78144` 的实时调用或抓包：REV2 禁止停止/重启/替换该进程，且不授权启动临时隔离 API 实例；本工单也未向该进程发起 HTTP 请求。
- 认证在 synthetic 测试中使用固定 Token 校验器与固定 Bearer 头（`AUTH_HEADERS`，具备 `product.read` scope），不涉及真实 Token、Keycloak 或任何凭证。
- `correlation_id` 为每次请求运行时生成的 UUID，证据中以占位符 `<runtime-uuid>` 表示；其余字段为固定常量。
- 数据均为 synthetic 标识，无真实产品数据、无 uid/pbk1 泄漏。

## 样例 1：已认证且具备 scope，document_id 不存在 → 403(b)（契约定义，PASS）

- 触发路径：`handlers.py` L707-L730 `except ProductNotFoundError` → `_contract_error_or_internal(status_code=403, code="FORBIDDEN", message=MESSAGE_FORBIDDEN, correlation_id=..., challenge=None)`（L267-L275：`challenge is None` → 不带 `WWW-Authenticate`）
- 契约依据：
  - §2.3 L61 (b)：已通过 L1 认证和 L2 `product.read` scope 校验之后，在资源层被拒绝：D-28 原有的情形，包括无权限、资源不存在、越权访问
  - §2.3 L65：响应体与 v3 §2.2 完全相同，`code` 固定为 `"FORBIDDEN"`
  - §2.3 L67 / §2.4 L79：只有 (a) 带 `WWW-Authenticate`；(b) 不带
  - AC-4 L150：已认证并具备 scope，但资源不存在、或在资源层被拒绝时，返回 403(b)；响应体与 AC-3 相同，且都不带挑战头
  - AC-5 L151-L153：防枚举，不存在与资源层拒绝按比较口径完全相同
- 实际观测（synthetic TestClient，`debug=False`；`debug=True` 下由 E5c 断言同样为 403 固定结构）：

```http
HTTP/1.1 403
content-type: application/json
content-length: 152

{"error":{"code":"FORBIDDEN","message":"The caller is not authorized to access this resource.","correlation_id":"<runtime-uuid>"}}
```

- 响应头中无 `WWW-Authenticate`。
- 对应测试：`tests/integration/test_product_read_internal_error_path.py`（E3 / E5c）、`tests/integration/test_product_read_auth_contract.py`（AC-4 / AC-5）。
- 结论：实现符合冻结契约，**PASS**；不修改，也不应改为 404。

## 样例 2：已认证且具备 scope，同一 document_id 命中多条记录（冲突/重复）→ 500 空 body（非契约，BLOCKED）

- 触发路径：
  1. `postgres_repository.py` L123-L128：`len(rows) > 1` → `raise ProductReadAmbiguityError("multiple product.read records match the requested document")`（固定消息，不含 document_id 或行数据）
  2. `handlers.py`：无针对 `ProductReadAmbiguityError` 的专用分支（全仓 grep 确认仅 repository/postgres_repository/tests/tools 引用），异常落入 L756-L772 `except Exception` → 记录 `internal_error` 审计 → `_internal_error_response()`
  3. `handlers.py` L300-L316：`return Response(status_code=500)` → 空 body
- 契约依据（缺失）：
  - 第 26 行：`500 空体 / 422 / lifecycle_status | 不在契约内 | 仍不在契约内`
  - 契约未定义“冲突/重复记录”的状态码、错误码或响应体（全文无 409，也无相关业务语义）
  - `handlers.py` L50-L61 明确：内部错误 NOT contract-defined；空 500 是最小安全措施，“no business error code is introduced for it”“the exact body/format for internal errors still needs a separate Owner decision”
  - `repository.py` L39-L49 明确：现有通用内部错误路径把它转成空 body 500，不泄漏记录数据
- 实际观测（synthetic TestClient，repository 抛出与生产相同消息的 `ProductReadAmbiguityError`；`debug=False` 与 `debug=True` 均如此，由新增测试断言）：

```http
HTTP/1.1 500
content-length: 0

```

- body 为 0 字节；无 JSON、无 `error.code`、无 `message`、无 `correlation_id`、无 `WWW-Authenticate`；不泄漏 document_id、异常消息、异常类名或 Traceback。
- 对应测试：`tests/integration/test_product_read_p5_ambiguity_semantics.py`（新增，2 个参数化用例：debug off/on）。
- 结论：**BLOCKED**。当前行为是 fail-closed 的契约外最小安全措施，不是契约响应；在 REV2 禁止发明语义的边界下不修改生产代码，等待 Owner 决定是否在契约中定义冲突语义（见 `P5_UNRESOLVED_AND_OWNER_DECISIONS.md`）。

## 对照：未认证 / scope 不足（不在 P5 修改范围，仅用于边界区分）

- 未认证：401 `MISSING_CREDENTIALS` + 挑战头 `Bearer realm="dsbit-business-api"`（契约 §2.2）
- 已认证但缺少 `product.read` scope：403(a) `FORBIDDEN` + `insufficient_scope` 挑战头（契约 §2.3(a) / AC-3）
- 这两类由既有测试覆盖（`test_product_read_auth_contract.py`），本工单未修改相关逻辑。
