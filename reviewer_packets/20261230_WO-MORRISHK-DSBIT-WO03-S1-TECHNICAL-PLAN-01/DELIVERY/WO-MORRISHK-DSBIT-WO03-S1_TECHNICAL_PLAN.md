# WO-MORRISHK-DSBIT-WO03-S1 技术方案

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO-MORRISHK-DSBIT-WO03-S1-TECHNICAL-PLAN` |
| 执行工单 | `WO-MORRISHK-DSBIT-WO03-S1`（编制方案；未授权实施） |
| 编制日期 | 2026-12-30（Asia/Shanghai） |
| 合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`，审核 `PASS`） |
| S0 基线 | S0 只读盘点 `COMPLETED_WITH_DISCLOSURE` / 技术盘点结论 `PASS_WITH_DISCLOSURE`（Owner 基于执行报告评估；非 Owner 独立文件/hash/远端复核） |
| Owner 架构决策 | D-03：C（Ds Bit 服务层受控只读查询），A 备选，B 首期不采用；日期 2026-12-30，`OWNER_DECIDED` |
| Owner 基线决策 | D-15：foundation 为规范实施基线，rev1 仅特性参考、不合并；日期 2026-12-30，`OWNER_DECIDED` |
| 当前授权状态 | WO-03 整体 `PROPOSED_NOT_APPROVED`；S1～S5 全部 `NOT_GRANTED`；D-16 继续使用合成数据，`OWNER_DECISION_REQUIRED` |
| 文档性质 | 技术方案与变更设计，不含实施、DDL、回填、配置修改或授权批准 |

## 1. 目标、范围与边界

### 1.1 S1 目标

在 Consumer/API 公开之前，完成 Ds Bit Admin 领域数据基线与 C 方案服务层受控只读查询的技术准备，使后续 S2 能以 R03 合同暴露 API-01～API-04，并满足：

1. `product_business_key` 的 D-02 产品级生成、存储归属、不可变性与历史回填方案明确且可审计。
2. `document_versions` 的五值 `version_state` 与独立 `is_archived` 模型落实，当前有效版本解析和失败关闭规则明确。
3. `product_documents` 的单 active `PRIMARY` 约束和 unlink 历史保留/审计方案落实。
4. C 方案在 Ds Bit 服务层明确只读接口、认证上下文、字段白名单、对象级授权、统一错误与审计；不是给 Admin 查询加 HTTP 包装。
5. OAuth/Keycloak 依赖、隔离测试环境、验收用例及数据库/源码变更和回滚清单可评审、可拆分授权。

### 1.2 S1 范围边界

- **包含**：Ds Bit Admin 数据模型变更设计、迁移/回填工具设计、服务层只读查询模块与策略/错误/审计边界设计、测试与验收设计。
- **不包含、不授权**：实际 DDL/DML/迁移/回填执行；真实业务数据启用；Keycloak/Realm/Client/Scope/ACL/allowlist 实际配置变更；公开 Business API v1 路由/部署；Morrishk 源码修改；v4 Business API 修改；生产写入/部署/业务源仓库 Push。
- **阶段划分**：S1 交付领域基线与服务层内部只读查询能力及测试；S2 在其上实现并暴露 R03 API-01～04 的 HTTP 路由、请求校验、响应 DTO、`Cache-Control`/challenge 等外部合同；S3 实施真实 Keycloak 配置并补运行态认证验收；S4 在 D-15=foundation 基线上实现 Morrishk BFF/前台接入；S5 完整回归。S1 不把真实 Keycloak E2E 伪装为已通过。
- **隔离要求**：v4 `src/icpdf/api` 路径、字段、错误、Scope、数据域 `product_read` 全部保持不变。建议 v1 内部查询模块置于 Ds Bit Admin 包内并使用独立只读连接，不与 v4 的 `ICPDF_PRODUCT_READ_DATABASE_URL` 混用。Morrishk 永不直连 Ds Bit 数据库。

## 2. 目标架构（C：服务层受控只读查询）

### 2.1 组件与数据流

```
[未来 S2 HTTP 适配层]
  → 校验 JWT（RS256 / 精确 issuer / aud=dsbit-business-api / azp / scope）
  → 解析服务端 allowlist → CallerContext(client_id, purpose, scopes)
  → 生成 correlation_id
        ▼
[Ds Bit Admin service-layer business read package]
  ProductCatalogReadService
    ├─ ProductReadRepository（显式列查询，只读事务）
    ├─ ProductVisibilityPolicy（L6 + SYNCED + CONFIRMED active 建议规则）
    ├─ DtoMapper（R03 字段白名单，禁止直接序列化 ORM/dataclass）
    ├─ CursorCodec（opaque + 过滤/排序绑定 + 完整性校验）
    ├─ DomainError → 统一错误语义（400/401/403a/403b/404/500/503/504）
    └─ ReadAuditSink（append-only、失败关闭，不写入业务表）
        ▼
[dsbit_admin PostgreSQL]
  products / product_identities / documents / document_versions / product_documents
  （只读事务；查询层不执行写操作）
```

### 2.2 服务层接口（S1 内部接口）

建议新增 `admin/src/dsbit_admin/business_read/` 包，接口签名按领域对象表达，HTTP/JSON 序列化由 S2 适配层处理：

```python
class ProductCatalogReadService:
    def list_products(self, caller: CallerContext, filters: ProductFilters,
                      limit: int, cursor: str | None,
                      ctx: RequestContext) -> ProductPage: ...

    def get_product(self, caller: CallerContext, product_business_key: str,
                    ctx: RequestContext) -> ProductView: ...

    def list_documents(self, caller: CallerContext, product_business_key: str,
                       role: RelationRole | None, limit: int,
                       cursor: str | None, ctx: RequestContext) -> DocumentPage: ...

    def list_versions(self, caller: CallerContext, document_id: str,
                      include_history: bool, limit: int,
                      cursor: str | None, ctx: RequestContext) -> VersionPage: ...
```

关键约束：

- `CallerContext` 只能由受信任的认证适配层（S2，验签后）构造；服务层不接受请求参数、body、浏览器角色或自报调用方名称作为授权依据。
- `RequestContext` 至少包含 `correlation_id` 与内部审计需要的时间/入口；不记录 token、secret、请求体、原始路径/参数值。
- 读事务使用 `READ ONLY`（连接默认或 `SET TRANSACTION READ ONLY`）；任何读取不更新 `audit_events` 等业务表，审计写独立 append-only sink；审计失败时按 fail-closed 不返回成功。
- 服务层默认无缓存（Mode R）；不引入物化投影或刷新作业（B 首期不采用）。

### 2.3 字段白名单与输出映射

- `DtoMapper` 只组装 R03 §3.1/§7～§10 白名单字段；禁止直接序列化 Pydantic/ORM/内部模型；禁止返回 `product_id`、`PRD-...`、v4 `uid/pbk1`、`description`、Parser Run ID、`parse_status`、`qc_status`、`file_sha256`、路径、Evidence/Candidate/Review/Formal。
- `updated_at`/`registered_at`/`linked_at` 统一转 RFC 3339 UTC `Z`；`null` 显式返回；`version_state` 仅五值；`is_archived` 独立布尔。
- `product_business_key` 固定 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`，十进制 128-bit MSB-first 编码；只做 opaque 格式校验，不接受小写/Crockford 别名/省略前导零/超 128-bit。
- `identity_status`：R03 仅明确对象 `{brand_status, mpn_status}` 和无身份 `null`。S1 建议仅在存在当前身份时输出对象：`CONFIRMED → {CONFIRMED, CONFIRMED}`；非 `CONFIRMED` 内部态统一保守映射为 `{brand_status: PENDING_BRAND, mpn_status: PENDING}`（若后续 Owner/合同要求更细状态，需单独澄清，不得改写 R03）。在当前建议的可见性规则下，公开可见产品必须为 CONFIRMED active 身份，因此外部通常只会看到双 CONFIRMED；仍保留完整映射测试与不可见失败关闭。
- `document_count` 仅统计 active（`unlinked_at IS NULL`）且可见关联；`current_primary_document_id` 仅来自 active PRIMARY，存在多 active PRIMARY 时按数据不一致 503/内部审计，不任意选取。
- `data_version`：建议新增产品级 `products.data_version bigint`（响应映射 `pv:<value>`），在创建产品、身份确认/变更、关联/解除、主文档变化、关联文档当前版本状态变化时事务内递增；不以可能不覆盖所有变更的 `products.row_version` 替代。

### 2.4 身份验证、Scope 与对象授权

1. **认证层（S2 复用现有验证能力，S1 定义接口与测试夹具）**：复用 `icpdf.api.jwt_verifier.JwtTokenVerifier` 的 Q10d 语义（RS256、RSA≥2048、严格 issuer、`aud=dsbit-business-api`、`azp` 必填、`exp/iat/nbf`、Token TTL≤300s、JWKS 派生/缓存/冷却/超时/禁重定向），不得放松。
2. **Scope 精确映射**：API-01/02 需 `product.catalog.read`；API-03/04 需 `product.document.read`；v4 `product.read` 调用 v1 一律 403(a)+`insufficient_scope` challenge；不支持通配/模糊匹配。
3. **服务端 allowlist**：配置 `client_id -> purpose`（`FRONTEND_BFF` / `ADMIN_BFF`），仅从验签后的 `azp`/等价 Client claim 取身份；配置有重复/冲突/未知用途时启动失败关闭。S1 只实现配置解析、校验与 fixture 测试；真实 Client ID/allowlist 与 Keycloak 配置属于 S3，不得把 `.invalid` 模拟 OIDC 当真实认证验收。
4. **F-03 历史视图**：`include_history=true` 仅 `purpose=ADMIN_BFF` 且 client 在 allowlist 时允许；前台或未登记用途 403(b) `FORBIDDEN` 无 challenge；前后台共用同一 Client 或无法证明独立 Admin 身份时一律 fail-closed，不授予历史。Token 缺 Client claim 按 401 `INVALID_TOKEN`（S2 适配层）；有效但非 Admin 按 403(b)。
5. **对象级可见性（S1 需 Owner 确认的默认规则）**：建议 API-01/02/03/04 统一采用 Ds Bit Admin 现有公开可读三闸门 `_is_publicly_readable`：`lifecycle_stage=L6` + `last_publication_sync='SYNCED'` + 当前身份 `CONFIRMED` 且 `active=true`。Admin BFF allowlist **只扩展版本历史视图，不扩展隐藏产品/文档的对象可见性**。文档/版本可见性需通过权威 active 关联解析到可见产品；未知/不可见/跨产品统一 403(b)，不泄露存在性。该规则如 Owner 需要更宽范围（例如 Admin 可见非公开产品），须在 S2 合同澄清前单独决定，不得在实现中自行放宽。
6. **错误语义（服务层异常→S2 HTTP）**：

| 服务层错误 | HTTP/业务码 | 关键要求 |
|---|---|---|
| `InvalidRequestError` | 400 `INVALID_REQUEST` | 参数/坏 cursor/非法枚举或 boolean/malformed key；含 `correlation_id` |
| `CredentialsMissingError` | 401 `MISSING_CREDENTIALS` | 缺凭证 |
| `InvalidTokenError` | 401 `INVALID_TOKEN` | Token 无效/签名/iss/aud/过期/缺 Client claim |
| `InsufficientScopeError(required)` | 403(a) `FORBIDDEN` | 附 `WWW-Authenticate ... insufficient_scope`, scope=必需值 |
| `ResourceInvisibleError(internal_reason)` | 403(b) `FORBIDDEN` | 无 challenge；内部审计区分 not_found/invisible/cross_product/非 Admin 历史；外部不可区分 |
| `RouteNotFoundError` | 404 `ROUTE_NOT_FOUND` | 仅路由不存在，不用于资源不存在 |
| `InternalReadError` | 500 `INTERNAL_ERROR` | 非空 envelope + `correlation_id`，固定安全文案，不泄露 SQL/路径/堆栈 |
| `DependencyUnavailableError`（含 DB/投影不可用、版本/指针/多 PRIMARY 不变量失败） | 503 `DEPENDENCY_UNAVAILABLE` | 不得降级 Mock/空列表；内部审计记录原因 |
| `UpstreamTimeoutError` | 504 `UPSTREAM_TIMEOUT` | 有界重试/告警 |

7. **审计**：成功与关键错误都写独立 append-only audit sink，字段至少 `correlation_id`、`event`、`client_id`、`purpose`、`route_key`、`outcome`、`internal_reason`（仅内部）、`requested_limit` 白名单等；不记录 token/secret/请求体/参数值/路径。403(a)/403(b) 内部原因必须可区分；审计失败按 fail-closed（不返回 200/关键成功）。不把审计写入只读业务事务。

## 3. 领域实现方案

### 3.1 PBK（D-02）：生成、存储归属、回填

**目标模型（建议）**：

- 在 `dsbit_admin.products` 增加规范列 `product_business_key text`，生成后永不改变；旧 `product_identities.product_business_key` 不作为规范来源，不把 identity 旧值直接搬到 products；该旧列/索引保留兼容直至独立清理评估（不在 S1 直接 drop，避免影响既有 Admin 代码/测试）。
- 生成器：`secrets.token_bytes(16)` 产生 CSPRNG 128-bit 无符号整数，MSB-first 编码为固定 26 位大写 Crockford Base32（`0123456789ABCDEFGHJKMNPQRSTVWXYZ`），加 `prd_` 前缀。全部 128-bit 范围可用，首字符仅 `0`–`7`；0 向量为 `prd_` + 26 个 `0`，最大值向量为 `prd_7` + 25 个 `Z`。禁止从 `PartNumber`、内部 `product_id`、`PRD-...`、v4 `uid/pbk1` 派生。
- 生成/绑定路径：仅 Ds Bit Admin 服务在 `create_product` 事务内生成并写入 `products.product_business_key`；任何 update/identity 路径不得接受客户端提供 PBK，不得覆盖已非空值；重复插入由唯一索引兜底。审计事件复用/扩展 `PRODUCT_CHANGE`（记录产品 ID、前后值摘要、业务原因、操作者/时间，不记录密钥）。
- 约束：`product_business_key` 格式 CHECK；非空后建部分唯一索引（或全量后 `UNIQUE`），并要求 `NOT NULL`。现有 `product_identities` 部分唯一索引不视为满足 D-02 产品级要求。
- 历史回填（通用策略，当前本地 products=0）：preflight 只读统计 null/重复/非法旧值；按 `product_id` 稳定顺序分批；每批 `SELECT ... FOR UPDATE` 锁行，仅填充 null 行；逐条写审计与批次摘要；失败可重入跳过已赋值；验证 0 null、0 duplicate、格式全通过。回填不得倒推/复用 identity 旧值。
- 回滚：已分配 PBK 永久保留，不清理不复用；代码回滚不删除列；仅在未对外暴露且 Owner 另行批准时才允许从已核实备份恢复迁移前状态。回填脚本始终幂等。

### 3.2 文档版本状态与当前有效版本（D-13）

**目标模型**：

- `document_versions` 增加 `is_archived boolean NOT NULL DEFAULT false`；`version_state` CHECK 收紧为五值 `REGISTERED/VALID/SUPERSEDED/WITHDRAWN/INVALIDATED`；`ARCHIVED` 不再允许写入 `version_state`。
- `DocumentVersionState` 枚举移除 `ARCHIVED`；新增独立归档操作/方法（例如 `archive_document_version`），归档只置 `is_archived=true` 并写审计，不覆盖/替代原 `version_state`。归档当前版本若会违反不变量，要求先显式撤回/失效/替换或显式清空指针；S1 不自动提升旧版本。
- 现有 `ARCHIVED` 行迁移：preflight 查数并由 `audit_events` 的 `change_document_version_state` 前后值恢复最后非归档状态；恢复唯一时置 `is_archived=true` + 原状态；无法唯一恢复则迁移停止并报告，禁止猜测。当前本地隔离库 `ARCHIVED=0`（仅 REGISTERED/VALID 各 1），但生产/其他测试环境仍须 preflight。
- 当前版本规则：
  1. `current_version_id` 只能为 null 或指向 `version_state=VALID` 且 `is_archived=false` 的版本。
  2. 当前版本被 `WITHDRAWN` 或 `INVALIDATED` 时，在同一事务把 `current_version_id` 置 null（不得自动提升旧版本）；恢复/选择必须是明确 Admin 操作并审计。
  3. 读取投影遇到 `current_version_id` 非空但指向非 `VALID`/已归档版本时，不返回该版本，按 503 `DEPENDENCY_UNAVAILABLE` 失败关闭并写内部审计；当前指针为 null 则按无当前有效版本处理（API-03 `current_version=null`；API-04 默认 `items=[]`）。
  4. 归档 `is_archived=true` 的版本即使状态为 VALID 也不得作为当前有效版本；读取时同样 503。
- 现有数据不一致治理：本地 `DOC-V101-STAGEB1` 当前指向 `REGISTERED` 版本。S1 提供只读 preflight + 显式修复工具（Owner/Admin 审批后执行）：建议将其 `current_version_id` 置 null 并写审计，或由 Admin 显式选择有效版本；S1 测试环境合成数据可覆盖两种结果，不在本次执行真实修复。

### 3.3 产品文档关联（D-05）：单 PRIMARY 与 unlink 历史

**目标模型**：

- `product_documents` 增加 `unlinked_at timestamptz NULL`、`unlinked_by text NULL`、`unlink_reason text NULL`；active 关联定义为 `unlinked_at IS NULL`。
- 约束：
  - 删除/替代现有 `product_documents_unique(product_id,document_id,relation_role)` 为**部分唯一索引** `(product_id,document_id,relation_role) WHERE unlinked_at IS NULL`，允许解除后重新关联并保留历史行。
  - 新增部分唯一索引 `(product_id) WHERE relation_role='PRIMARY' AND unlinked_at IS NULL`，数据库层保证每产品最多一个 active PRIMARY；服务层在事务内预检并捕获唯一冲突，返回明确内部冲突错误，不静默换主。
  - 增加 active 查询索引建议 `(product_id, relation_role, linked_at DESC, document_id)`（按 `EXPLAIN` 最终确认）。
- 服务变更：
  - `link_document` 只检查 active 行；已有 active 同角色/已有 active PRIMARY 时拒绝；唯一索引处理并发；写审计记录。
  - `unlink_document` 从物理 DELETE 改为 UPDATE `unlinked_at/by/reason`，保留同一 `link_id` 历史行；写审计（复用 `PRODUCT_CHANGE`/`DOCUMENT_CHANGE` 或必要时新增事件码，记录解除前后值、操作者、原因、时间）；重复解除按不存在/冲突失败关闭。
  - 读投影 `document_count`/`current_primary_document_id`/API-03 只查 active 行，排序 PRIMARY 优先 + `linked_at DESC` + `document_id ASC`；历史 unlinked 行仅 Admin 审计/未来管理查询可见，不进入 WO-03 对外响应。
- 迁移 preflight：检测同一产品多 active PRIMARY 或同产品/文档/角色重复 active；发现冲突时迁移停止并输出清单，不静默选主。本地隔离库 links=0，无历史冲突样本。

## 4. OAuth / Keycloak 依赖与测试环境方案

### 4.1 依赖现状与边界

- 当前本地 Keycloak 不可达，`product_read` 与 v1 均未具备真实 Client/Scope/allowlist 运行态；S1 不修改 Keycloak、Realm、Client、Scope、Audience、ACL 或环境密钥。
- S1 静态/单元验证使用测试夹具：本地生成测试 RSA 密钥与 JWKS fixture/JWT mint helper，仅测试进程使用，不写入生产/持久化 Secret；allowlist 使用 fixture client ID/purpose。
- S1 集成测试使用隔离本地测试库（如 `dsbit_admin_local` 的独立测试 schema/新隔离库，由授权后迁移工具建立）与合成数据；不启用真实业务数据；测试后清理/回滚只限测试环境，且不触碰现有已验收基线数据。
- 真实 Keycloak E2E（真实 Token `iss/aud/azp/scope/exp`、前台/Admin Client 隔离、403(a)/403(b)）登记为 **S3 依赖与 `BLOCKED/PENDING_S3`**，S1 不得宣称真实认证链路通过。

### 4.2 环境变量/配置接口（仅清单，未写入）

| 配置项 | 用途 | S1 处理 |
|---|---|---|
| `DSBIT_V1_READ_DATABASE_URL` | v1 服务层只读连接串（指向 `dsbit_admin` 隔离测试库；建议专用只读角色） | 新配置名，禁止复用 v4 `ICPDF_PRODUCT_READ_DATABASE_URL`；本地测试用临时值，不提交 Secret |
| `DSBIT_V1_CLIENT_ALLOWLIST` | 服务端 `client_id -> purpose` 映射（JSON/受控文件） | schema/校验/测试；真实 ID 待 S3 |
| `DSBIT_V1_CURSOR_SECRET` | cursor HMAC/完整性签名密钥（若采用签名 cursor） | 测试用临时生成；生产放密钥管理，缺失/弱值启动失败关闭 |
| `DSBIT_V1_READ_AUDIT_LOG` | 只读查询 append-only 审计输出 | 测试临时文件；生产 sink 选择另行授权 |
| `DSBIT_V1_JWT_ISSUER` / `DSBIT_V1_JWKS_URL`（或复用 v4 issuer 解析规则但独立命名空间） | v1 资源服务器 issuer/JWKS | S1 测试 fixture；真实 issuer 待 S3 |
| `DSBIT_V1_QUERY_TIMEOUT_SECONDS` | 查询超时转 504/503 的上限 | 默认值测试；生产调优项 |

## 5. 实施变更清单（概要，详见变更清单文档）

所有变更均已编号为 `S1-DB-*`、`S1-DATA-*`、`S1-SRC-*`、`S1-CFG-*`、`S1-TEST-*`、`S1-OPS-*`，包含具体 DDL/源码文件/回滚与验收映射，见 `WO-MORRISHK-DSBIT-WO03-S1_CHANGE_LIST.md`。

- **DB/数据**：products PBK 列/CHECK/唯一/NOT NULL、products.data_version；document_versions.is_archived/五值 CHECK/ARCHIVED 迁移；product_documents 软删除列/部分唯一索引/active 索引；只读角色/ACL；PBK 回填与 current_version 指针修复工具。全部 `NOT_GRANTED`。
- **源码（Ds Bit Admin）**：新增 `product_key.py`、`business_read/*`、迁移/工具；修改 `models.py`、`enums.py`、`service.py`、`postgres_store.py`、`config.py` 仅限上述领域；**不修改** v4 `src/icpdf/api` 与 Morrishk 源码。
- **测试**：PBK 编码/回填、版本状态/归档/当前版本、PRIMARY/unlink 历史、服务层 DTO/白名单/分页/错误/审计/allowlist/对象可见性、隔离权限负向、v4 回归不变。
- **运维/环境**：隔离测试库迁移与 fixture；真实 Keycloak、生产部署、业务源仓库 push 均不在 S1。

## 6. 验收用例与完成标准（S1 层面）

### 6.1 领域数据用例

| 用例组 | 覆盖 | 预期 |
|---|---|---|
| `S1-PBK` | 生成器边界向量（0/2^128-1）、随机 1000 次唯一/格式、非法输入拒绝、不可从 MPN/PartNumber/internal id 推导、重复唯一冲突、创建产品自动分配、update 拒绝修改、回填幂等/跳过/审计/验证 | 全部通过；本地 products=0 时回填为空操作并输出统计；合成测试数据集回填后 0 null/0 duplicate |
| `S1-VER` | 五值状态迁移、ARCHIVED 历史恢复 preflight、归档独立 `is_archived`、当前版本 WITHDRAWN/INVALIDATED 清空不提升旧版、当前指针非 VALID/归档读取 503、无指针返回 null/空 | 覆盖 R03 T-D13-01～09；失败 case 不返回不确定数据 |
| `S1-LINK` | active PRIMARY 唯一（并发插入冲突）、多 active PRIMARY preflight 拒绝、unlink 保留行/审计、重链新行、document_count/current_primary 仅计 active、历史行不外泄 | 全部通过；DB 唯一索引+服务层错误均验证 |
| `S1-MIGRATION` | 0004 forward/rollback/重复执行幂等/冲突停止/权限不足失败关闭；合成库迁移前后数据对照 | 全部通过；不修改现有 0002/0003 已验收基线 |

### 6.2 服务层与安全用例

| 用例组 | 覆盖 |
|---|---|
| `S1-READ` | 四类服务接口的分页/排序/cursor 绑定、白名单字段、时间 UTC、null、data_version、`description`/内部字段/Parser/QC/file_sha256 排除 |
| `S1-AUTH` | CallerContext 仅受信任适配层构造；Scope 精确匹配、v4 `product.read` 调 v1 403(a)、Admin allowlist 历史允许、前台历史 403(b)、共享/缺失 Client fail-closed、缺 Client claim 401（适配层契约测试） |
| `S1-VIS` | L6+SYNCED+CONFIRMED active 可见性、隐藏/跨产品/未知统一 403(b)、不泄露总数/存在性、Admin 历史不扩展隐藏产品可见性（待 Owner 确认） |
| `S1-ERR` | 400/401/403a/403b/404/500/503/504 映射、500 非空且无内部细节、503 不降级 Mock/空列表、correlation_id 全域携带 |
| `S1-AUDIT` | 成功/关键错误审计字段白名单、403(a)/403(b) 内部区分、审计失败不返回成功 |
| `S1-ISO` | v4 `GET /product/read/{document_id}` 字段/错误/Scope 回归完全不变；v1 不读取 `product_read` schema；Morrishk 无 DB 凭据/直连 |

### 6.3 S1 完成标准（建议）

1. 变更清单中所有获授权的 `S1-DB/DATA/SRC/CFG/TEST/OPS` 项完成并通过本地隔离测试；未授权项保持 `NOT_GRANTED` 且未执行。
2. PBK/版本/PRIMARY 三组领域用例、服务层白名单/授权/错误/审计/分页用例、v4 回归用例全部通过；命令与输出可复核。
3. 不修改 v4，不修改 Morrishk 源码，不启用真实数据，不配置真实 Keycloak，不部署/推送业务源仓库。
4. 真实 Keycloak E2E、生产迁移/回填、S2 HTTP 暴露、S3 配置变更、S4 BFF 实施仍明确列在后续阶段且未宣称完成。

## 7. 待 Owner 在实施授权前确认/批准的参数

| 编号 | 事项 | 建议默认 |
|---|---|---|
| C-01 | 产品/文档可见性规则是否沿用现有公开可读三闸门（L6+SYNCED+CONFIRMED active）；Admin BFF 是否仅扩展历史版本、不扩展隐藏产品可见性 | 沿用三闸门；Admin 历史不扩展隐藏对象可见性 |
| C-02 | 非 CONFIRMED 身份的 `identity_status` 映射（R03 未定义完整枚举） | 仅 CONFIRMED 输出双 CONFIRMED；非 CONFIRMED 统一保守 `{PENDING_BRAND, PENDING}`；无当前身份 `null`；若需更细映射需合同澄清 |
| C-03 | `data_version` 存储/递增范围是否接受新增 `products.data_version` 并在身份/关联/版本摘要变化时事务内递增 | 接受；响应 `pv:<n>` |
| C-04 | 当前指针不一致数据的修复策略（本地测试样本 `DOC-V101-STAGEB1` 指向 REGISTERED） | 读取 503 失败关闭；修复工具需显式 Admin/Owner 审批后置 null 或选择有效版本，不自动提升 |
| C-05 | 未来档案/未链接历史是否仅 Admin 内部可查，不进入 WO-03 API | 是；WO-03 不新增关联历史 API |

## 8. 结论与授权边界

本文件给出 S1 技术方案和变更边界，推荐以 C 方案服务层受控查询为首期实现，满足 D-02/D-05/D-13/D-14/F-03 及 v4 隔离要求。**本文件不执行任何 DDL/DML/回填、不改源码/配置/Keycloak/部署，不构成 S1 授权**；WO-03 整体仍 `PROPOSED_NOT_APPROVED`，S1～S5 仍 `NOT_GRANTED`。后续需基于本文与变更清单单独编制并提交 S1 实施授权请求，逐项明确授权范围（源码、测试、隔离库 DDL/回填、只读角色/ACL 等）。