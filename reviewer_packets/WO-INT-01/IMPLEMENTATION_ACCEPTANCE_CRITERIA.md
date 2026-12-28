# IMPLEMENTATION_ACCEPTANCE_CRITERIA — 后续实现验收标准与负面测试要求

| 字段 | 内容 |
|---|---|
| 文档性质 | `PROPOSED` 后续实现验收草案；**本工单不授权任何实现、测试执行、部署、Credential 或数据库变更** |
| 适用前提 | 仅在 D-INT 决策、契约冻结（如适用）、独立实施工单授权完成后，才可按本文件验收；验收范围以该实施工单批准范围为限 |
| 现有实现状态 | 当前本地隔离实现存在；本文件只定义未来验收标准，不表示当前已全部验收通过（本轮未执行测试） |

## 1. 验收前置条件（任一不满足不得进入实现/验收）

1. 对应契约项已按 D-INT-12 完成状态流转（至少 `OWNER_APPROVED`；若实施要求已冻结接口，则相关契约须 `CONTRACT_FROZEN` 并记录固定 Commit/SHA）；
2. 独立实施工单已明确批准范围（代码路径、环境、测试库、是否允许本地隔离服务、禁止项）；
3. 若涉及真实 AS/Client/凭据/密钥/存储/数据库 ACL/变更：各自另有 Owner 明确授权；
4. 所有未授权项（Evidence、Search/List/Write、真实数据/PDF、生产部署、Keycloak、真实 Client/Secret、Scope 变更、DB Schema/ACL）仍保持未授权；
5. 验收证据在固定提交上可复算（Commit、文件 SHA-256、测试命令与结果、日志/报告）。

## 2. 功能性验收标准（AC）

| # | 验收项 | 通过条件 | 验证方式 | 不通过示例 |
|---|---|---|---|---|
| AC-01 | 路由面最小化 | 仅批准的外部路由存在；OpenAPI/路由表不暴露 Admin 内部路由、Evidence、Search/List/Write 等未批准接口；现行 `product.read` 路径不做未批准改动 | 自动化路由枚举/OpenAPI 快照对比；代码审查 | 出现 `/products/search`、`/evidence`、Admin 路由挂到外部 app |
| AC-02 | 200 字段与顺序无关性 | 200 JSON 恰好包含已批准字段集合，无多余/缺失字段；`extra="forbid"`；`uid/pbk1` 仅在 `brand_status=CONFIRMED` 且 `mpn_status=CONFIRMED` 时可非 null；`identity_status` 为两个独立枚举；`document_version` 始终存在、不可靠时为 `null`；无 `lifecycle_status`、Evidence、内部 ID、路径、密钥 | 契约快照 + 模型单元测试 + 边界响应测试 | 输出 `lifecycle_status`、`uid` 在 pending 时非 null、省略 `document_version`、合并 identity_status、泄露路径 |
| AC-03 | 分层顺序不变量 | 请求形状分类 → L1 认证 → L2 Scope → 装配/查询 repository → 输出边界校验 → 审计/成功响应；400/401/403(a) 路径 repository 调用次数为 0；认证/授权不依赖资源查询结果 | 测试替身 repository 调用计数 + 审计/代码审查 | 无 scope 请求仍查库；资源存在性影响 401 响应 |
| AC-04 | 400/401/403 固定响应与挑战头 | 精确匹配 `ERROR_VISIBILITY_MATRIX.md` 的状态码、code、message、挑战头（或 403(b) 无挑战头）；错误体仅含 `error.code/message/correlation_id`；`correlation_id` 每请求独立且与审计一致；无内部信息 | 契约测试逐分支断言完整 body/header；重复请求校验 correlation_id 不同 | message 大小写/内容漂移、403(b) 带挑战头、错误体带异常/SQL/路径 |
| AC-05 | 请求形状校验 | 无凭证/non-Bearer → 401 `MISSING_CREDENTIALS`；重复 Authorization/坏 Bearer 语法/query 或 form token/混用/坏 UTF-8 → 400 `INVALID_REQUEST`；合法 Bearer 进入 L1；不把 token 值检查混入分类器 | 请求校验契约测试 + 原始头测试 | 重复头被接受、query token 被接受、分类器解码/校验 token 值 |
| AC-06 | JWT 验证语义 | 仅 RS256；拒绝 `none`/`HS256`/其他算法；拒绝非 RSA/`use` 不符/<2048 位；`kid` 必需精确匹配；issuer 精确且仅 HTTPS（loopback 例外）；aud 精确 `dsbit-business-api`（string 或包含该值的字符串 list）；`exp/iat` 必填、`exp-iat≤300s`、`nbf` 可选且≤now、0 clock skew；`azp` 必填非空；scope 缺失为空集合、类型非法为 token 无效；不信任 `jku/x5u/x5c`、不跟随 JWKS 重定向；JWKS URL 仅由 issuer 派生 | 单元测试覆盖每个声明的正向/负向用例；本地合成 RSA/JWKS fixture；不得使用真实生产密钥/凭据 | 接受 HS256/无 kid/过期 token、接受 `aud` 未含值的 list、允许 `exp-iat>300s`、接受未来 `nbf/iat`、从 jku 拉 key |
| AC-07 | JWKS 缓存/刷新与 fail-closed | 缓存 TTL 60s、强制刷新冷却 30s（进程级）、单 in-flight、总超时 3s、不跟随重定向；未知 kid 仅在受控刷新后匹配；JWKS 不可用/畸形/超时 fail-closed，不回退过期缓存/空 key，不降级为 401 或 200；外部状态码/体符合 Owner 最终对 JWKS 故障的决定（未定前不得擅自改现行空体 500） | 可控 mock JWKS 服务器/fake clock 测试缓存、冷却、并发单飞、超时、重定向拒绝、故障注入；负面测试确认无缓存回退 | 冷却期并发请求风暴、JWKS 故障返回 401/200、使用过期缓存、跟随 302 拉 key |
| AC-08 | 认证/授权/资源可见性分离 | 无 scope/缺 scope → 403(a) + `insufficient_scope` 挑战头；已授权但资源不存在或不可见 → 403(b) 无挑战头，两者资源存在与否不可区分；不返回 404（业务路径）；不因 Token 无效回显原因（全部 401 `INVALID_TOKEN`）；资源多行歧义/内部异常 → 空体 500 而非 403/任意选行 | 认证/授权/资源三层测试矩阵 + 侧信道/响应对比测试 | 不存在返回 404、scope 不足返回 401、资源不存在与内部错误混淆 |
| AC-09 | 输出边界与信息防泄露 | 输出前重新校验模型；响应不含内部 SQL/表名/路径/文件名/Token/Secret/堆栈/Evidence/Formal 参数/内部主键；错误响应同样不含；日志/审计不含 Token/Secret/完整 Evidence；OpenAPI 示例不泄露真实密钥 | 响应快照与敏感模式扫描；代码审查；日志检查 | 错误包含异常堆栈、响应包含存储路径或 SQL、日志出现 `Authorization`/JWT |
| AC-10 | 数据暴露最小化（D-INT-03/04） | 仅返回批准 8 字段；null/缺失语义正确；Morrishk 展示不合并 identity_status、不把 null 造为默认值；不开放任何 Evidence 摘要/接口/原始文件/解析文本/审查备注 | 契约测试 + 边界 null 测试 + 路由/字段扫描 | 返回 Evidence、`lifecycle_status`、未知版本被填默认、保留空串冒充版本 |
| AC-11 | Scope 与命名隔离 | 仅批准的 scope→endpoint 生效；`product.read` 不能读 Evidence；未来 Evidence 若实现必须独立 scope 并按 Owner 统一命名（不得同时使用冲突名）；多 scope token 每 endpoint 仍独立校验；精确匹配、无通配；未知 scope 不授权；无任何“任意 scope 放行” | Scope × Endpoint 测试矩阵（现行生效面全覆盖 + 候选未实现暴露面负面测试） | 持其他 scope 被允许、通配 `product.*` 放行、双命名并存 |
| AC-12 | 审计与 Correlation ID | 若纳入实施范围：覆盖路由 200/400/401/403/500；422 按决定不纳入；字段/失败策略/禁止记录按 Owner 批准后的 D-INT-09 与 D-15 决定；`correlation_id` 服务端生成、仅响应 400/401/403 回传且审计一致、200 不回传、不接受调用方指定；`caller_client_id` 仅来自已验证 Token；无 token/secret/完整 Evidence | 审计契约测试：各路径事件字段断言、审计失败注入测试、日志敏感扫描 | 200 回传 correlation_id、调用方自定 correlation_id 被采信、审计记录 Authorization、认证失败记录自报 client_id |
| AC-13 | 上游与运行保护 fail-closed（按 D-INT-11 批准后） | 未注入 verifier/repository/配置缺失 → fail-closed 500；JWKS 故障/DB 不可用/查询超时/输出边界失败/审计按批准策略失败 → 不返回 200、不回退 Mock/合成数据/静态假结果；无默认放行 verifier；超时与重试不超过批准的预算；如批准限流，429 仅在契约允许且不泄露细节 | 依赖注入缺失测试、DB 断开/超时/异常测试、JWKS 故障注入、Mock fallback 负面测试、超时预算测试 | 缺 verifier 返回 200、DB 故障回退合成数据、超时无限挂起、429 未批准即上线 |
| AC-14 | 凭据与边界合规 | 测试仅用本地合成密钥/合成数据；不创建真实 Keycloak Client/Secret/签名密钥/生产连接；不修改 Scope/ACL/DB Schema/Migration/已验收 R1/T3/Stage B-1 基线；不开放 Evidence/Search/List/Write；不推送/部署生产；无真实凭据入库/入日志；配置示例无真实 secret | 提交差异审查 + 配置/密钥扫描 + 环境/访问日志审查；越界即范围违规判 FAIL/BLOCKED | 修改已冻结基线、连接生产库、生成真实密钥、发起真实上游联调 |

## 3. 必测负面用例清单（最低要求）

以下用例必须逐项有自动化/可复现证据；未授权技术才可标 `NOT_AUTHORIZED` 并说明不测原因，不得以“不适用”跳过。

### 3.1 请求/认证负面用例

- N-01 无 Authorization 头 → 401 `MISSING_CREDENTIALS`，挑战头仅 `Bearer realm="dsbit-business-api"`；
- N-02 `Authorization: Basic ...` → 401 `MISSING_CREDENTIALS`；
- N-03 重复 Authorization 头 → 400 `INVALID_REQUEST` + invalid_request 挑战头；
- N-04 坏 Bearer 语法（`Bearer` 单字、`Bearer\tTOKEN`、`Bearer TOKEN extra`）→ 400 `INVALID_REQUEST`；
- N-05 query `?access_token=...`、form token、Bearer 头与 query/form 混用 → 400 `INVALID_REQUEST`（即使头 token 本身有效）；
- N-06 非法 UTF-8 urlencoded 表单 → 400 `INVALID_REQUEST`；
- N-07 过期 token（`exp<=now`）→ 401 `INVALID_TOKEN`；
- N-08 `exp-iat = 301s`、缺 `exp`/`iat`、非有限数值 → 401 `INVALID_TOKEN`；
- N-09 `iat>now`、`nbf>now`、非法 `nbf` → 401 `INVALID_TOKEN`；
- N-10 `iss` 错误（少字符、多尾斜杠、大小写变化、不同路径）→ 401 `INVALID_TOKEN`；
- N-11 `aud` 错误（不同字符串、list 不含目标、list 含非字符串）→ 401 `INVALID_TOKEN`；
- N-12 缺 `azp`/空白 `azp` → 401 `INVALID_TOKEN`；
- N-13 `scope` 为数组/对象/数字 → 401 `INVALID_TOKEN`；
- N-14 缺 `kid`、未知 `kid`、签名篡改、错误 key、RSA <2048、`use` 非 sig、`alg=none/HS256/RS384/ES256` → 401 `INVALID_TOKEN`（JWKS 不可用另属 500 类，不得伪装 401）；
- N-15 token 中含 `jku/x5u/x5c` 指向攻击者 URL → 必须忽略、不发起请求；
- N-16 合法 token 但无 `scope`/空 scope/仅其他 scope → 403(a) `FORBIDDEN` + `insufficient_scope` 挑战头；repository 调用次数=0；
- N-17 403(a) 挑战头必须 `scope="product.read"` 固定，不取自请求；
- N-18 请求/响应不得回显 token、secret、期望 issuer、异常、自报 client id。

### 3.2 资源/错误/泄露负面用例

- N-19 不存在的 `document_id` → 403(b) `FORBIDDEN`、无挑战头；
- N-20 存在但模拟不可见的资源 → 403(b) 同 #N-19，状态/体/挑战头/可观察时延不区分；
- N-21 同一 `document_id` 多行/歧义 → 空体 500，不选任意行、不泄露身份；
- N-22 repository 连接失败/查询超时/异常 → 空体 500，无 SQL/路径/表名；
- N-23 JWKS 不可用/刷新超时/缓存冷却且无有效缓存 → 空体 500（或 Owner 最终决定的故障响应），不返回过期缓存验签成功、不返回 401、不返回 200；
- N-24 输出边界注入多余字段（如 `lifecycle_status`、`storage_path`）→ 模型拒绝 → 空体 500，不返回该字段；
- N-25 成功响应缺失任一必填字段、`uid/pbk1` 违反 null 约束、`document_version` 被省略、identity enum 非法 → 不返回 200/半成品；
- N-26 错误响应敏感模式扫描：无 SQL、无绝对路径、无文件名、无表名、无堆栈、无 token/secret。

### 3.3 运行/审计/授权负面用例

- N-27 未注入 verifier/repository、缺必需配置 → 空体 500 fail-closed，绝不默认放行；
- N-28 审计 sink 写入失败 → 按 Owner 批准后的决定断言（当前最小实现：成功路径空体 500、非成功保留原响应；如改为 D-15 A5：业务响应不变+告警且非阻塞）；
- N-29 审计记录不得含 Authorization/token/secret/headers/query/full URL/request body/response body/完整 Evidence；`caller_client_id` 在认证失败时为空；
- N-30 correlation_id：每请求唯一；400/401/403 回传且与审计一致；200 不回传；外部传入 `X-Correlation-ID` 不采信；
- N-31 未批准路由（Evidence/Search/List/Write/Admin）不得在外部 app/OpenAPI 中暴露；请求它们不得返回业务数据（框架 404 外）；
- N-32 配置/代码中无真实 secret、无真实 Keycloak client、无生产连接串；测试使用合成数据/合成密钥。

## 4. 证据与验收判定

| 验收结论 | 条件 |
|---|---|
| `PASS` | 前置条件满足；AC-01~AC-14 全部通过；所有负面用例有可复算证据；无范围违规；固定提交与 SHA-256 清单一致 |
| `PASS_WITH_DISCLOSURE` | 全部阻断项通过，但存在明确、非隐藏、经 Owner 接受的披露项（如测试数量/环境限制/已知非阻断差异） |
| `BLOCKED` | 前置授权/契约冻结/环境不满足，或关键验收项因依赖未决无法验证；不得声称完成 |
| `FAIL` | 任一阻断 AC 不通过、出现未授权实现/真实 Credential/生产访问/数据库变更/修改已冻结基线/证据不可复算；视为范围违规并停止 |

## 5. 本轮（WO-INT-01）不适用声明

- 上述 AC 是**后续实现工单**的验收要求，不是对当前实现已全部通过的声明；
- 本轮只读核查没有执行测试/启动服务/连库/改代码；因此本轮交付的验收标准为 `PROPOSED`，等待 Owner 决策与独立 Reviewer 核验；
- 在 Owner 明确批准并另行授权实施前，任何代码、数据库、OAuth/Keycloak、真实 Client/Credential、Scope/ACL、Evidence、Search/List/Write、真实数据/PDF、部署操作均保持 `NOT_AUTHORIZED`。