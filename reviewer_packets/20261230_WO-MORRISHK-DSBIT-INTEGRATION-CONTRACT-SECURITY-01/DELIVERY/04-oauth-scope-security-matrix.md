# 04 — OAuth / Scope / 安全边界设计矩阵

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `04-oauth-scope-security-matrix.md` |
| 日期 | 2026-12-30 |
| 性质 | 安全文字设计；**不修改 Keycloak、OAuth Client、Secret、Scope、ACL 或任何运行配置** |
| 安全状态 | 设计仅为 `DESIGN_PROPOSAL`；未授权项标 `NOT_GRANTED`/`OWNER_DECISION_REQUIRED` |

## 0. 固定基线与现状事实

沿用 01 固定基线：Ds Bit @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`；Morrishk rev1 @ `0146cee49adb88cf6cff203b5e8629358ea079a5`；Handoff-01 审核提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`。

| 现状项 | 证据等级 | 事实与证据 |
|---|---|---|
| 现行业务认证 | `VERIFIED_FACT` | `GET /product/read/{document_id}` 使用 `Authorization: Bearer <JWT>`；`auth.py` 检查单一 `product.read` Scope；无其他业务端点（`src/icpdf/api/auth.py`、`handlers.py` @ `a97fda1`） |
| 现行 OAuth 约定基线 | `DOCUMENTED_FACT` | Realm/Audience：`dsbit-business-api`；token endpoint 使用 Client Credentials + `client_secret_basic`；当前 Scope `product.read`（Handoff-01 06 / 工单 §4）；未连接真实 Keycloak 验证配置 |
| Q10d JWT/JWKS 约束 | `VERIFIED_FACT`（代码实现） | `src/icpdf/api/jwt_verifier.py` @ `a97fda1` 实现 RS256、issuer 精确匹配、audience 固定 `dsbit-business-api`、jwks 由 issuer 派生、`kid` 必填并刷新、60s JWKS cache + 30s cooldown、3s 超时、禁止 redirect、`azp` 必填、scope 字符串校验、`exp/nbf/iat` 检查；不信任 `jku/x5u/x5c`；不注入 verifier 时 fail-closed 空 body 500 |
| `product.read` 作用范围 | `VERIFIED_FACT` | 目前**只**用于 `GET /product/read/{document_id}` 的 v4 冻结合同；不能自动等同于产品列表/文档/版本/产物/Evidence 权限（Handoff-01 06/07；`handlers.py` 模块注释明确无 list/write 路由） |
| `evidence.read` | `DOCUMENTED_FACT` / `NOT_IN_CONTRACT` | 历史设计讨论中存在独立 `evidence.read`，但未实现、不在首期授权、未授予任何调用方 |
| `product.publish.read` / `product.version.read` / `product.category.read` | `DOCUMENTED_FACT`（T3 候选设计） | Handoff-01 06 记录了这批候选 Scope，但 `WO-INT-01` 仅为 CONTRACT_PROPOSED；本设计不把它们视为已存在/已批准 |
| Morrishk 真实 Provider 开关 | `VERIFIED_FACT` | `DSBIT_PRODUCT_READ_ENABLED` 默认关闭；`PRODUCT_DATA_PROVIDER` 默认 `mock`；非 mock/开启即 blocked fail-closed，不自动回退 Mock（`service/products/ProductServiceFactory.php`、`service/dsbit/*` @ `0146cee`） |

## 1. 安全设计核心结论

1. **不扩展 v4 `product.read` 的既有语义到新端点**。v4 合同已冻结且其注释明确排除 list/batch/evidence 路由；新增 v1 端点使用**新且独立的 Scope**，避免“拿到旧权限即默认可读全部产品资料”的越权扩张（`DESIGN_PROPOSAL`；D-07）。
2. **首期最小 Scope 提案（3 个新 Scope + 保留 1 个旧 Scope）**：
   - `product.read`：**仅** v4 `GET /product/read/{document_id}`（保留不变）。
   - `product.catalog.read`（新）：API-01 `/products`、API-02 `/products/{product_business_key}`。
   - `product.document.read`（新）：API-03 产品文档、API-04 文档版本、API-05 Parser Run/QC 摘要；Document Version 继承 Document 权限（同一 Scope，不再拆细，D-07 可调整）。
   - `product.artifact.read`（新）：API-06 六类产物**元数据**；不含文件内容。
3. **首期明确 NOT_GRANTED**：
   - `evidence.read`（独立 Scope，不授予、不纳入首期）。
   - Artifact Content（未来独立 Scope，建议名 `product.artifact.content.read`，仅候选，不授予）。
   - Candidate / Review / Formal Parameter 读取（未来候选 Scope；不纳入首期）。
4. **最小权限**：调用方只能拿到完成其角色必需的最小 Scope 集合；不接受通配 Scope（`*`/`product.*`）、不接受把 `scope` 放入 query、不接受 Basic 凭据直接访问 Business API。Keycloak/Client/Secret/Scope/ACL 的修改均为 `NOT_GRANTED`；本工单不执行。
5. **数据域隔离不可绕过**：`product.read` 与新的 v1 读取投影均通过 Business API 的受控只读投影访问；Morrishk 不得直连 Ds Bit PostgreSQL、不得访问 Admin 目录/对象存储、不得复制 Ds Bit 数据库凭据；不得因调用方持有 `product.read` 而访问 `dsbit_admin` 内部表。

## 2. Scope 与资源映射矩阵

| 资源 / 能力 | 建议 Scope | 对应 API | 首期状态 | 允许读取 | 明确禁止 / 边界 | 决策/证据 |
|---|---|---|---|---|---|---|
| 单文档产品身份快照（v4） | `product.read`（现有） | API-00 `GET /product/read/{document_id}` | **现有冻结，保持** | 仅 v4 8 字段 | 不得套用到列表/版本/解析/产物/Evidence；不得扩展响应字段 | `VERIFIED_FACT`；不修改 |
| 产品列表/搜索、产品详情 | `product.catalog.read`（新） | API-01、API-02 | **建议首期** | 产品外部键、标签、描述、品牌/MPN 摘要、身份状态、文档计数、当前主文档 ID | 不返回内部 `product_id`、价格/库存/分类（Morrishk 本地）、文档正文、Evidence | D-07；`DESIGN_PROPOSAL` |
| 产品关联 Document 列表 | `product.document.read`（新） | API-03 | **建议首期** | 关联文档摘要、角色、来源类型/来源、当前版本摘要 | Morrishk 不得写 link/unlink；不得越权读未关联/不可见文档；不暴露内部路径 | D-05/D-07/D-13 |
| Document Version 列表 | `product.document.read`（继承 Document） | API-04 | **建议首期** | 版本标签、版本 ID、状态、SHA-256、解析/QC 摘要、当前标记 | **不需要也不授予**单独版本 Scope（首期继承）；如未来历史版本/已撤回版本敏感度提高，D-13 可改为独立 Scope；不得读文件内容 | `DESIGN_PROPOSAL`；D-07/D-13 |
| Parser Run 摘要与 QC 摘要 | `product.document.read` | API-05 | **建议首期（WO-04）** | run 状态、失败阶段安全码、QC 状态/脱敏 warnings/核心计数、时间、版本引用 | 不返回 `run_dir/run_manifest_relpath/...`、原始 `error_message`、命令/环境/堆栈；`formal_parameter_count` 仅事实计数不代表可发布 | `VERIFIED_FACT` 内部字段；`DESIGN_PROPOSAL` 输出白名单 |
| Artifact Metadata | `product.artifact.read`（新） | API-06 | **建议首期（WO-04）** | 六类产物 ID、类型、状态、MIME、大小、SHA-256、创建时间、manifest 角色、完整性状态 | 不返回文件内容、不返回内部磁盘/对象存储路径；`verify=true` 只返回完整性状态；`NOT_PRODUCED` 合法 | D-09；`DESIGN_PROPOSAL` |
| Artifact Content | `product.artifact.content.read`（未来候选，**NOT_GRANTED**） | 未来内容端点（未在首期合同） | **首期不开放** | 若未来批准，仅内容响应并需前置完整性校验 | 必须与 metadata 权限分离；不得因持有 `product.artifact.read` 自动获得内容权限；不得流式返回路径/未验证文件 | D-09；`NOT_IN_CONTRACT` |
| Evidence（逐条/清单/内容） | `evidence.read`（独立，**NOT_GRANTED**） | 首期无；未来另议 | **首期不开放** | 无 | 不得由 `product.read` / `product.catalog.read` / `product.document.read` 推导；`evidence.read` 不授予；不自动把 evidence 快照放进 API-05/06 | 工单 §3.3/§4；D-10 |
| QC 详细报告 | 首期无独立读取；报告文件属 Artifact Content | 未来另议 | **首期不开放** | API-05 仅 QC 摘要；API-06 仅报告元数据 | 不得把 `qc_report.json` 内容当摘要泄漏；详细报告必须走内容权限与完整校验 | D-09；`DESIGN_PROPOSAL` |
| Candidate 摘要 | `product.candidate.read`（未来候选，**未授权**） | 首期无 | **首期不开放** | 无 | Candidate 不因存在即可读；不得暴露 Evidence 引用/正文；不得暗示已验证/正式 | D-11；`NOT_IN_CONTRACT` |
| Review 摘要/详情 | `product.review.read`（未来候选，**未授权**） | 首期无 | **首期不开放** | 无 | 审核人身份、审核备注、快照、revision 属敏感信息；不得由 QC PASS 推导 Review 结果；不开放写 | D-11；`NOT_IN_CONTRACT` |
| Formal Parameter（仅已发布） | `product.formal.read`（未来候选，**未授权**） | 首期无 | **首期不开放** | 无 | 仅能返回正式发布数据；当前无模型/表/API；不得以 Candidate/Review/QC 代替；不自动发布 | D-12；`NOT_IMPLEMENTED`/`OWNER_DECISION_REQUIRED` |

### 2.1 Scope 命名与 Token 声明建议

- 新 Scope 建议使用小写点分、资源+动作：`product.catalog.read`、`product.document.read`、`product.artifact.read`；均不含通配符。
- Token 中 `scope` 继续使用空格分隔字符串；验证时按精确 token 比较，不做前缀/子串匹配（例如不能把 `product.read` 当 `product.catalog.read`）。现有 `auth.py` 的 scope 检查语义保持不变并仅用于 v4。
- 每个 Client 的 Scope 由其业务角色决定：
  - Morrishk 只读服务端客户端（首期建议）：可将 `product.read`、`product.catalog.read`、`product.document.read`、`product.artifact.read` 作为候选组合；**按用途拆分与否由 D-08 决定**（例如前台只授予 catalog/document，不授予 artifact；后台授予全部读取；是否拆 Client 需 Owner 决定）。
  - 不授予 `evidence.read`、`product.artifact.content.read`、`product.formal.read`、`product.candidate.read`、`product.review.read`，除非 Owner 独立批准并在 Keycloak 侧实施。
- **Audience 固定**为 `dsbit-business-api`；即使 token issuer 相同，其他 audience 的 token 也不得被接受（Q10d 已验证）。不得在 API 侧接受无 `aud` 或数组包含其他服务的宽松匹配。

## 3. OAuth / JWT / JWKS 安全控制（设计 + 现有约束）

### 3.1 现有 Q10d 约束（`VERIFIED_FACT`，不得弱化）

| 控制项 | 现行要求 / 代码行为 | 对新 v1 端点的设计要求 |
|---|---|---|
| Client Credentials | Keycloak token endpoint 使用 `client_secret_basic` 换取短期 access token；Business API 只验证 Bearer JWT | 继续使用；不在 Business API 内实现/暴露 token 签发或 Basic 认证；不将 secret 传给 API 或日志 |
| 算法 | `RS256` 仅允许（`jwt_verifier.py`） | 新端点必须复用同一 verifier/验证管线；禁止 `none`/HS* 或从 token 头选任意 alg |
| Issuer | 精确匹配配置的 issuer | 复用同一 issuer 配置；不得接受多 issuer 宽松匹配 |
| Audience | 固定 `dsbit-business-api` | 新端点强制同样 audience 校验；禁止接受无 aud/其他 aud |
| JWKS 来源 | 由 issuer 派生固定路径；不信任 token 内 `jku/x5u/x5c` | 不新增任意 URL JWKS；不绕过 TLS/证书验证 |
| `kid` 与缓存 | `kid` 必填；缓存 60s，刷新 cooldown 30s；未知 `kid` 触发受控 refresh，失败则拒绝（不重试风暴） | 新端点共享/复用同一受控 JWKS 客户端，禁止每请求新建客户端或无限刷新 |
| 网络边界 | JWKS 请求 3s 超时、禁止重定向 | 同理；超时/依赖失败 fail-closed（401/503 按认证阶段与安全策略，不降级匿名或缓存绕过） |
| Claims | 校验 `exp/nbf/iat`、`azp` 必填、`scope` 为字符串；不信任未验证 claims | 新端点复用；额外仅使用已验证 `client_id/azp` 作为调用方身份，不用 `sub` 任意值做授权 |
| Verifier 缺失 | fail-closed 空 body 500（v4 行为） | 新 v1 端点不得在 verifier 未配置时启动可访问路由；启动/依赖装配失败按 503/500 安全失败，不返回匿名 200 |
| 客户端隔离 | 当前无多调用方实现 | 审计与授权均以已验证 `azp`（及内部映射的 consumer 标识）隔离；不得用请求头自报 `X-Client-Id` 替代 token 身份 |

### 3.2 Token 生命周期与调用方隔离（`DESIGN_PROPOSAL`；真实配置 `NOT_VERIFIED` / 未授权修改）

- Access token TTL：延续现有约束（≤300s 量级；真实配置值 `NOT_VERIFIED`，不得推测）；无 refresh token（Client Credentials 模式按 Keycloak 配置，本设计不要求新增）。
- 每个调用方环境（开发/测试/生产）使用独立 Client/Secret（D-08 建议）；禁止跨环境共享 secret；secret 仅存于 Morrishk 服务端密钥管理，不入仓库、不入响应、不入日志。
- 无用户 impersonation、无 `act`/delegation Scope；仅服务端到服务端调用；不接受浏览器直接携带 Morrishk client token 访问 Ds Bit（Morrishk 前台通过自身 BFF，由 BFF 持有 token 调用）。
- Scope 最小化：不因某个页面需要 artifact 元数据就给所有 Client 授予 `product.artifact.read`；按角色拆 Client/Scope 的粒度由 D-08 确认。
- Token 错误 fail-closed：缺 token -> 401 `MISSING_CREDENTIALS`；格式/签名/iss/aud/exp/jwt claims 不合法 -> 401 `INVALID_TOKEN`；Scope 不足 -> 403(a) `FORBIDDEN` + `WWW-Authenticate: Bearer error="insufficient_scope", scope="..."`（v4 兼容语义）；不得把认证失败降级为 403(b) 或匿名读取。

## 4. 授权边界、越权防护与对象级检查

1. **端点级（L2）**：路由先验证认证（L1），再检查该端点要求的 Scope（精确匹配），两者失败分别返回 401/403(a)。新端点不得复用 v4 的 `product.read` 常量作为万能检查。
2. **对象级**：通过 Scope 后，查询必须带调用方可访问范围：
   - 产品/文档/版本/Run/Artifact 的关联关系必须在服务端查询时校验；不得只凭路径中的 `product_business_key`/`document_id` 直接取对象。
   - 若目标不符合可见性/数据范围，与“不存在”统一 403(b)（D-28；无 challenge），避免通过 403/404/响应时间/计数差异枚举。具体错误映射见 07；D-14 留 Owner 决定。
   - 列表接口（API-01/03/04/06）过滤不可见项，不返回被过滤对象计数，不通过 `document_count`/总数泄露其他租户或不可见记录。
3. **跨产品越权**：
   - `GET /products/{product_business_key}/documents` 只返回该产品关联、且在调用方数据范围内的文档；不得用 `document_id` 猜测读取其他产品文档。
   - `GET /documents/{document_id}/versions`、`GET /parser-runs/{parser_run_id}`、`GET /parser-runs/{parser_run_id}/artifacts` 均从内部关系反查文档/产品可见性，拒绝“知道 ID 即可读”。
   - 若未来多租户/多客户共用 Business API，建议在所有读取投影加入 `consumer_scope`/授权主体映射；当前为单 Morrishk 集成场景，仍须落实最小权限与对象边界（`DESIGN_PROPOSAL`）。
4. **内容与路径隔离**：Artifact metadata 不返回 `storage_relpath/source_origin_path/source_relpath/source_file/run_dir/run_manifest_relpath/parse_result_relpath/qc_report_relpath`；Artifact content 未来不得通过 `send_file`/内部路径重定向，须由存储层授权读取并进行完整性校验。
5. **禁止直连与凭据隔离**：Morrishk 代码/部署中不得存在 Ds Bit DB 连接串、psql 客户端、文件挂载、S3/对象存储密钥；即使 Business API 暂时不可用也不得回退直连/Mock 冒充真实数据。当前 `DisabledDsBitProductProvider` 已 fail-closed 不构造 Mock，应保持（`VERIFIED_FACT` @ `0146cee`）。

## 5. 日志、审计与脱敏

| 项目 | 要求（`DESIGN_PROPOSAL`，与现有 v4 最小审计兼容） |
|---|---|
| 记录字段 | `timestamp`、`correlation_id`、`operation`（固定路由标识）、`outcome`（allow/deny/error/success）、`reason`（稳定枚举）、`status_code`、`client_ip`、已验证 `client_id`（`azp`）；可选资源**类型**与安全审计 ID（只在不含敏感内容的内部审计存储，不由调用方提供）；请求参数**名称**白名单 |
| 绝不记录 | Authorization header、token、client secret、Cookie、请求/响应 body、原始 query string、Evidence 内容、审核备注、Artifact 内容、内部磁盘/对象存储路径、SQL/堆栈/异常消息、数据库凭据 |
| 参数值 | 延续现有 v4 规则：只记参数名，不记 `product_business_key/document_id/parser_run_id/artifact_id` 等值（`handlers.py` 注释第 37–48 行）；如未来需记录 opaque 资源 ID 供关联审计，须 Owner 另批并脱敏/哈希 |
| 成功 fail-closed | 延续 v4 成功审计写入失败则拒绝成功响应（空 body 500 / v1 安全 503），不得“审计失败仍返回数据”；新端点应保持 fail-closed 语义（`handlers.py` 注释第 43–48 行） |
| 审计告警 | 认证/Scope/对象越权/完整性校验失败（`HASH_MISMATCH`/`FILE_MISSING`）/502-503/504 均应有运维告警与限流；响应消息保持通用，不返回内部诊断 |
| 日志隔离 | Business API 审计日志与 Morrishk 业务日志分离；Morrishk 侧不得复制 token、Artifact 内容或 Ds Bit 内部路径；错误请求保留 correlation_id 便于双向排查 |

## 6. 失败模式与安全边界（对应 07 错误表）

- **Token/Scope 失败**：401/403(a)，立即拒绝，不访问业务存储（fail-closed）。JWKS 刷新失败不得使用过期不可信密钥放行；若缓存密钥仍有效且未过期内可按现行策略验证，否则拒绝。
- **依赖/桥接失败**：`product.catalog.read` / `product.document.read` / `product.artifact.read` 的只读投影不可用 -> 503 `DEPENDENCY_UNAVAILABLE`，不降级到空列表/假数据/直连 Admin DB；与认证失败严格区分。
- **数据完整性失败**：`verify=true` 或未来内容读取时 `FILE_MISSING`/`HASH_MISMATCH` 不得返回文件内容成功；按 07 记录并告警；不向调用方泄露存储位置。
- **未授权对象**：统一 403(b) 无 challenge，不泄露存在性；D-14 允许 Owner 选择不同的存在性策略，但必须全端点一致。
- **Rate Limit/429**：当前无实现；若未来启用，须有明确配额与 `Retry-After`，不因限流向未认证请求泄露内部状态。首期设计不承诺 429。

## 7. 变更禁止与未验证披露

- 明确**未执行**：修改 Keycloak Realm/Client/Secret/Scope，修改 OAuth 配置、ACL、数据库角色/权限，创建/提升 token，启用真实 Provider，修改 Business API/Auth 源码，远程 Push/部署。
- **`NOT_VERIFIED`**：真实 Keycloak Realm 配置、token TTL 实际值、Client 数量与 Scope 分配、生产 JWKS 可达性/证书链、真实 Morrishk secret 存储方式、任何生产环境运行态；本设计仅基于固定源码/Handoff-01 文档，未连接真实 OAuth/生产环境。
- **`OWNER_DECISION_REQUIRED`**：D-07（新 Scope 命名/是否复用旧 Scope）、D-08（Client 拆分/环境隔离/TTL 与 Scope 组合）、D-09（Artifact Content 是否/何时开放及独立 Scope）、D-10（`evidence.read` 是否永久不开放或未来独立设计）、D-14（403/404 存在性策略）。

## 8. 参考证据索引

- `src/icpdf/api/auth.py`、`handlers.py`、`models.py`、`jwt_verifier.py`、`config.py` @ `a97fda1`
- `src/icpdf/api/migrations/001_product_read_schema.sql` @ `a97fda1`
- Handoff-01 `06-business-api-gap-matrix.md`、`07-owner-decisions.md` @ `2cda0c6`
- Morrishk `service/products/ProductServiceFactory.php`、`service/dsbit/DsBitProductProvider.php`、`service/dsbit/DisabledDsBitProductProvider.php` @ `0146cee`
- `WO-INT-01` 审核包（`CONTRACT_PROPOSED`，非批准基线）@ `66af832453322776ae1002ac3cce59980a175c6a`

> 本文件不构成 OAuth/Keycloak/ACL 修改授权；所有新 Scope、Client、TTL 和配置变更必须独立授权后实施。