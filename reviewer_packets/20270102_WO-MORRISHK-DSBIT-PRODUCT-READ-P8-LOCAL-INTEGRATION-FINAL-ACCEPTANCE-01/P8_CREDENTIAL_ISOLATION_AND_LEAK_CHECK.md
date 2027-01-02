# P8 凭据隔离与敏感信息不泄漏检查

> **REV2 修正（2027-01-02，Owner 独立复核后）**：本文的 live 扫描结果是在未获批准的 `-local` Realm 配置下取得，仅保留为运行时观察，**不作为批准基线验收通过证据**；P8 整体 `BLOCKED / OWNER_ACCEPTANCE_PENDING`。凭据隔离机制与源码核对结论不变。
>
> 范围：仅 `product.read` 单文档读取链路（Morrishk BFF → Keycloak → Ds Bit API → 隔离 PostgreSQL）。
> 声明：TRAE 未打开、读取、输出或复制 Secret 文件；未捕获、输出或落盘任何 Access Token；未调用 Keycloak 管理接口。

## 1. 凭据流隔离（源码核对）

| 环节 | 机制 | 结论 |
|---|---|---|
| Secret 存放 | 既有受 ACL 保护的凭据文件，仅由 BFF 通过 `MORRISHK_DSBIT_CLIENT_SECRET_FILE` 引用 | 未新建/移动/复制 Secret 文件 |
| Secret 读取 | `ApiV1ProductController.php` L67-L81：仅检查 `is_file/is_readable` 后 `file_get_contents` 到局部变量，`rtrim` 后用于构造 Basic 头；`unset($secret)`（L81） | 仅 BFF 进程内存使用；未写日志/响应 |
| Token 获取 | L160-L211：POST token endpoint，`Authorization: Basic <base64(client_id:secret)>`，`grant_type=client_credentials`，`scope=product.read`；`unset($basic, $body)` | Secret 不进入 URL/日志 |
| Token 使用 | L95-L96、L230-L255：仅放入上游 `Authorization: Bearer <token>` 请求头；`unset($tokenResult)` | 不输出给调用方；不写入响应 |
| 响应构造 | 成功时透传上游 JSON 体（8 字段）；错误统一 `jsonError`（`code`/`message`/`correlation_id`），不拼接异常详情（L130-L133 捕获 `\Throwable` 返回通用 500） | 不回显 Secret/Token/异常栈 |
| 缓存控制 | 所有 BFF 响应（成功/错误）设置 `Cache-Control: no-store`（L31、L43） | 降低中间缓存泄漏风险 |
| 上游限制 | 强制 API base 与 token endpoint 为 loopback（L64-L66、L146-L158）；`CURLOPT_FOLLOWLOCATION=false`、TLS 校验开启（L266-L271） | 防止凭据被发往非本地/重定向目标 |
| Scope 限制 | 强制 `MORRISHK_DSBIT_SCOPE === "product.read"`（L61-L63）；PHP 单测覆盖 scope 扩展拒绝 | 防止权限扩大 |
| Ds Bit 审计 | `audit.py` L1-L14：仅记录最小字段；显式不记录 Bearer Token、secret、原始请求头、查询串、完整 URL、参数值（含 document_id）、响应体；`request_parameter_names` 白名单仅 `document_id` | Token/Secret 不落审计日志 |
| Ds Bit 错误响应 | 400/401/403 使用固定 message/error_description 常量；无凭据/无效 Token 不回显所提交凭据（live 用例 1/2） | 符合 v4 AC-6 |

## 2. 实时泄漏扫描（`P8_LIVE_HTTP_RESULTS_REDACTED.json`）

对 12 个 live 用例的响应体与响应头扫描以下标记（不区分大小写）：`access_token`、`client_secret`、`bearer `、`authorization:`、`securestore`、`secret`、`token=`。

- 初始子串扫描命中 `bearer ` 2 次：仅出现在 Ds Bit 直连 401 响应的 `WWW-Authenticate` 头中作为 RFC 6750 challenge scheme 名称（`Bearer realm="dsbit-business-api"` 与 `Bearer realm=..., error="invalid_token", ...`），**不含任何 Token 值**；属于契约要求。
- 修正判定后：**泄漏命中 0**；所有 BFF 响应（200/400/403/405/502）均无上述标记。
- 无效 Token 请求发送的 `invalid-synthetic-token` 未在响应体或响应头中回显。
- 所有 200 响应仅含 v4 规定的 8 个字段；未包含内部字段（`pending_reasons/evidence_ref/source_run_id/requested_mpn_raw/brand_candidate_ref/variant_key_candidate/pending_id/normalized_mpn/brand_raw/lifecycle_status` 均不存在）。
- 证据文件不含 Secret、Token、Authorization 头值或凭据文件内容。

## 3. 数据库/日志侧边界

- 数据库：仅 Ds Bit API 以只读事务查询隔离库；live 前后三表行数与 md5 完全一致（`IDENTICAL=True`）；未写 DB、未改 Schema。
- Ds Bit 审计：live GET 请求按既有实现可能追加 JSONL 审计事件（仅最小字段，不含 Token/Secret/响应体）；非数据库写入。
- Keycloak：live 请求触发 Client Credentials Token 签发与登录事件记录；未修改任何 Client/Realm/Mapper/Role/用户配置。
- Morrishk BFF：未新增日志或落盘 Secret/Token；PHP 单测日志仅含测试名/耗时/断言统计。
- 工作树：Ds Bit 与 Morrishk 的 Git 状态快照与 P4 基线一致（见 `P8_PROCESS_AND_GIT_STATE.txt`）；未新增 Secret/Token 文件。

## 4. 披露

1. **BFF 运行时读取凭据**：live 成功路径由现有 BFF 进程按其设计在内存读取其配置的 Secret 文件换取 Token。TRAE 未直接读取、输出、复制或落盘 Secret；未捕获或输出 Token。若 Owner 将“不读取 Secret”解释为禁止 BFF 运行时读取该文件，则实时成功读取无法验证；特此明确披露。
2. **Keycloak Client 配置**：未独立通过管理 API 核对 Client 级配置（需管理凭据/Secret，禁止）；以 OIDC discovery + BFF 成功获取 Token + Ds Bit 接受该 Token 间接验证。
3. **client_secret_basic 独占性**：P4 已披露 Keycloak 同时接受 `client_secret_post`（HTTP 200），P8 未重新探测（需 Secret/Keycloak 操作），仍为 `NOT_VERIFIED`。
4. **Ds Bit 直连 401 无 `Cache-Control`**：观察项；v4 契约未规定缓存响应头，BFF 层已统一 `no-store`。
5. **证据脱敏**：200 响应仅保留字段集合、身份状态、版本与布尔存在性，未输出 uid/pbk1 原值；错误响应仅保留 code/message/correlation_id 存在性与结构。
