# P4 ERROR HANDLING ASSESSMENT

## 1. BFF 错误处理修复

文件：`E:\workspace\独立站\morrishk-site\controllers\ApiV1ProductController.php`

- Token 获取失败与业务 API 失败已区分错误码：
  - Token：`BFF_TOKEN_TIMEOUT`（504）、`BFF_TOKEN_UNAVAILABLE`（502）、`BFF_TOKEN_INVALID_RESPONSE`（502）、`BFF_TOKEN_ERROR`（502）；
  - 上游：`BFF_UPSTREAM_TIMEOUT`（504）、`BFF_UPSTREAM_UNAVAILABLE`（502）、`BFF_UPSTREAM_INVALID_RESPONSE`（502）、`BFF_UPSTREAM_INTERNAL_ERROR`（502）。
- 严格校验 JSON 顶层类型：`decodeJsonObject()` 使用 `json_decode($body)` + `is_object()`，仅接受顶层 JSON 对象；JSON 数组（`[]` 或非空数组）、字符串、数字、`null` 均拒绝；上游 2xx 非对象返回 `502 BFF_UPSTREAM_INVALID_RESPONSE`；Token 响应同样要求顶层 JSON 对象且包含有效 `access_token`，否则返回 `BFF_TOKEN_INVALID_RESPONSE`。
- 上游 4xx/非空有效 JSON 5xx 原状态码与 JSON body 透传。
- 上游空 body 5xx（包括冲突文档 500）安全映射为 `502 BFF_UPSTREAM_INTERNAL_ERROR` JSON，不再返回空 body，不产生未捕获异常。
- 无 Secret、Token、Authorization Header 输出；失败不查询旧站 MySQL、不伪造产品数据。
- 验证：真实 E2E（8/8）与扩展本地故障注入（15/15，覆盖顶层数组/字符串/数字/null 与 Token 非对象响应）全部通过（见 `P4_E2E_RESULTS_REDACTED.json`、`P4_FAULT_INJECTION_RESULTS_REDACTED.json`）。

## 2. Ds Bit 冲突文档 500 根因分析（未修改 Ds Bit 代码）

- 触发数据：`doc-wp04-conflict-001` 在隔离测试库中同时存在 confirmed product row 与 pending identity row。
- 源码路径：
  - `E:\workspace\icpdf-extractor\src\icpdf\api\postgres_repository.py` 约 L123-L128：检测到双行冲突时 `raise ProductReadAmbiguityError(...)`；
  - `E:\workspace\icpdf-extractor\src\icpdf\api\repository.py` L39：`ProductReadAmbiguityError(RuntimeError)`；
  - `E:\workspace\icpdf-extractor\src\icpdf\api\handlers.py` 约 L754-L772：宽泛 `except Exception` 捕获后返回 `_internal_error_response()`；
  - `_internal_error_response()`（约 L300）返回空 body 500，属于合同外内部错误边界，不是正常 product.read 合同响应。
- 结论：这是 Ds Bit 对“数据歧义/输出边界失败”的 fail-closed 内部错误处理；不是 BFF 未捕获异常。修复需 Ds Bit 业务代码变更，超出 P4 授权，仅给出建议：
  1. 由 Ds Bit 明确数据歧义错误契约（例如 409/500 带稳定 JSON 错误码）；
  2. 或在数据准备阶段清理/隔离冲突测试数据；
  3. BFF 侧已通过空 5xx 安全映射避免空 body 透传。

## 3. Morrishk 全局 `site/error` 与旧 MySQL 依赖风险评估（未修改全局代码）

- `controllers/SiteController.php` L14：`SiteController extends SnSiiController`；
- `commands/SnSiiController.php` L26-L36：`init()` 调用 `$this->Lang()` 并执行 `SnSiiProductCategory::find()` 数据库查询；L57 `Lang()` 同样涉及 DB；
- 因此，未匹配路由或未捕获异常进入 Yii2 错误处理/`site/error` 时，会在控制器初始化阶段触发旧站 MySQL 查询；若 MySQL 不可用会进一步抛出异常。
- 本工单 BFF 控制器继承 `yii\web\Controller`，不继承 `SnSiiController`；其正常、输入错误、Token 错误、上游错误路径均不访问旧站 MySQL（单元测试与真实 E2E 在未配置 MySQL 环境下通过）。
- 风险范围：其他站点页面、未匹配路由、全局未捕获异常；不在本 BFF 路由内。
- 建议（后续独立工单）：为 `/api/v1` 配置独立错误处理/JSON error handler，避免 API 错误进入 `site/error`；逐步解耦全局控制器的 DB 初始化；本工单未修改全局逻辑。

## 4. HTTP Basic 独占性

- 受控负向探测：使用已交付 Secret 向本地 Keycloak 目标 Client 发送 1 次 `client_secret_post`（Client ID/Secret 放入 POST body，不输出 Secret/Token），结果 HTTP `200` 且返回了 access token（`P4_CLIENT_SECRET_POST_PROBE_REDACTED.json`，未记录 Token）。
- 结论：Keycloak 当前 `client-secret` 认证器同时接受 HTTP Basic 与 `client_secret_post`；服务端未强制 Basic 独占。
- BFF 实现明确使用 HTTP Basic；`client_secret_basic` 独占性仍为 **`NOT_VERIFIED`**（准确说服务端未拒绝 POST）。未修改 Keycloak 配置。
