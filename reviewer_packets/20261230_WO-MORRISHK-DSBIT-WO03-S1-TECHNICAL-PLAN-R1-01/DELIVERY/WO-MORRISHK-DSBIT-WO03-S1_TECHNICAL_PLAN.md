# WO-MORRISHK-DSBIT-WO03-S1 技术方案（R1）

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO-MORRISHK-DSBIT-WO03-S1-TECHNICAL-PLAN`（R1 修订） |
| 修订日期 | 2026-12-30（Asia/Shanghai） |
| 修订依据 | 独立复核/Owner 对提交 `a58925651f4053ffa5ceccdfd9347cf127a0400d` 给出 `NEEDS_REVISION`；针对性处理 F-01～F-12 及 PBK 编码表述 |
| 当前审核状态 | R1 待复核；不宣称 PASS，不构成 S1 实施授权 |
| 合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`） |
| S0 基线 | S0 `COMPLETED_WITH_DISCLOSURE` / `PASS_WITH_DISCLOSURE`（Owner 基于执行报告评估，非独立读取文件/哈希/远端复核） |
| Owner 架构决策 | D-03=C（Ds Bit 服务层受控只读查询）；A 备选，B 首期不采用；2026-12-30 `OWNER_DECIDED` |
| Owner 基线决策 | D-15=foundation（规范实施基线）；rev1 仅特性参考，不合并；2026-12-30 `OWNER_DECIDED` |
| 当前授权状态 | WO-03 整体 `PROPOSED_NOT_APPROVED`；S1～S5 全部 `NOT_GRANTED`；D-16 继续使用合成数据、`OWNER_DECISION_REQUIRED` |
| 文档性质 | 技术方案与变更设计；不含实施、DDL、回填、配置修改或授权批准 |

## 0. R1 修订摘要

- F-01：PBK 增加数据库层 `BEFORE UPDATE` 不可变触发器（仅允许 `NULL → 合法 PBK`）；创建、首次赋值、审计同一事务；回填不得绕过触发器/使用超级用户规避。
- F-02：PBK 迁移拆为 `0004-A`（nullable/约束/索引/触发器）、`DATA-01` 幂等回填、`0004-B`（验证后 `SET NOT NULL`）；明确新旧应用版本兼容与停写顺序。
- F-03：保留并预检现有 `documents(document_id,current_version_id) → document_versions(document_id,version_id)` 复合外键；若目标环境缺失则补建；明确版本/归档/关联操作统一锁顺序与并发冲突处理。
- F-04：列出 `product_identities.identity_state` 实际六值与转换；不再把非 CONFIRMED 合并映射为 `PENDING_BRAND/PENDING`；C-02 保持待 Owner 确认，三闸门下公开读取不输出非 CONFIRMED。
- F-05：`S1-DB-05` 独立只读数据库角色改为必选安全边界（单独授权 `S1-C`，但为 S2 对外 API 暴露前置条件，不是长期可选项）。
- F-06：细化 `products.data_version`：按受影响产品每事务恰好递增一次、事务内原子 `+1`、统一锁顺序、文档版本变化同事务递增所有 active 关联产品、枚举全部写路径并增加绕过检测测试。
- F-07～F-12：补充 unlink 三字段完整性/不可变触发器、ARCHIVED 确定性恢复规则、JSONL 审计权限/并发/持久化/轮转/防篡改边界、指针为空时 API-04 行为、旧 identity PBK 停用与差异测试、父记录删除 RESTRICT 检查。
- 编码表述统一为：**128-bit 无符号整数，MSB-first 固定宽度 26 位 Crockford Base32 编码，高位补 2 个零位**。

## 1. 目标、范围与边界

### 1.1 S1 目标

在 Consumer/API 公开之前，完成 Ds Bit Admin 领域数据基线与 C 方案服务层受控只读查询的技术准备，使后续 S2 能以 R03 合同暴露 API-01～API-04。

### 1.2 范围边界

- **包含**：Ds Bit Admin 数据模型变更设计、分阶段迁移/回填工具设计、服务层只读查询模块与策略/错误/审计边界设计、测试与验收设计。
- **不包含、不授权**：实际 DDL/DML/迁移/回填执行；真实业务数据启用；Keycloak/Realm/Client/Scope/ACL/allowlist 实际配置变更；公开 Business API v1 路由/部署；Morrishk 源码修改；v4 Business API 修改；生产写入/部署/业务源仓库 Push。
- **阶段划分**：S1 交付领域基线与服务层内部只读查询能力及测试；S2 在其上实现并暴露 R03 HTTP 合同；S3 实施真实 Keycloak 配置与运行态认证验收；S4 在 D-15=foundation 上实现 Morrishk 接入；S5 完整回归。
- **S2 安全前置门**：`S1-C`（独立只读数据库角色与最小 ACL）必须单独授权、实施并验证通过后，S2 才可对外暴露 API；仅靠 `READ ONLY` 事务不能替代数据库账号最小权限。
- **隔离要求**：v4 `src/icpdf/api` 路径、字段、错误、Scope、数据域 `product_read` 全部不变；v1 服务层使用独立只读连接，不与 v4 混用；Morrishk 永不直连 Ds Bit 数据库。

## 2. 目标架构（C：服务层受控只读查询）

### 2.1 组件与数据流

```
[S2 HTTP 适配层（不在 S1）]
  → 验签 JWT → 服务端 allowlist → CallerContext → correlation_id
        ▼
[Ds Bit Admin business_read 包（S1 内部接口）]
  ProductCatalogReadService
    ├─ ProductReadRepository（显式列 SELECT，READ ONLY 事务）
    ├─ ProductVisibilityPolicy（C-01 待确认；建议 L6+SYNCED+CONFIRMED active）
    ├─ DtoMapper（R03 字段白名单，禁 ORM 直出）
    ├─ CursorCodec（opaque + 过滤/排序绑定 + 完整性校验）
    ├─ DomainError → 统一错误语义
    └─ ReadAuditSink（独立 append-only、防篡改边界、失败关闭）
        ▼
[dsbit_admin PostgreSQL]
  products / product_identities / documents / document_versions / product_documents
  （独立只读角色 dsbit_business_read；仅 SELECT 白名单表/schema USAGE）
```

### 2.2 服务层接口（S1 内部接口）

```python
class ProductCatalogReadService:
    def list_products(self, caller, filters, limit, cursor, ctx) -> ProductPage: ...
    def get_product(self, caller, product_business_key, ctx) -> ProductView: ...
    def list_documents(self, caller, product_business_key, role, limit, cursor, ctx) -> DocumentPage: ...
    def list_versions(self, caller, document_id, include_history, limit, cursor, ctx) -> VersionPage: ...
```

- `CallerContext` 只能由 S2 验签后的受信任适配层构造；服务层不接受请求参数、body、浏览器角色或自报调用方。
- `RequestContext` 至少包含 `correlation_id`、入口/时间；不记录 token/secret/请求体/参数值。
- 读事务 `READ ONLY`；审计写独立 sink，不写 `audit_events` 等业务表；审计失败 fail-closed。
- 默认无缓存（Mode R），不引入物化投影/刷新作业。

### 2.3 字段白名单与 identity_status 安全语义（F-04）

- `DtoMapper` 只组装 R03 §3.1/§7～§10 白名单字段；禁止返回 `product_id`、`PRD-...`、v4 `uid/pbk1`、`description`、Parser/QC 字段、`file_sha256`、路径、Evidence/Candidate/Review/Formal。
- 时间统一 RFC 3339 UTC `Z`；`version_state` 仅五值；`is_archived` 独立布尔；`null` 显式返回。
- `product_business_key` 严格 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`。
- **identity_status 不再使用任何未经验证的合并规则**：
  - `CONFIRMED` 且 `active=true` 时，R03 已明确的输出为 `{"brand_status":"CONFIRMED","mpn_status":"CONFIRMED"}`。
  - 现有 `identity_state` 实际六值及转换见 §3.5；非 CONFIRMED 状态不能无损映射到 R03 已明确值，不得猜测或伪装为 `PENDING_BRAND/PENDING`。
  - 在 C-01 建议三闸门成立时，所有非 CONFIRMED 产品对 API-01～04 不可见，统一按 403(b) 隐藏处理，因此公开读取不会输出这些状态；如未来 C-01 放宽或需内部历史输出，必须先由 Owner 确认 C-02 的逐项映射/合同澄清。
  - `C-02` 保持 **Owner 待确认**；S1 测试只验证三闸门隐藏与 CONFIRMED 输出，不将任何非 CONFIRMED 映射写成实施规则。
  - 无当前身份时 `identity_status=null` 仅是 R03 合同能力；在建议三闸门下无身份产品不可见，不能通过该字段确认/泄露存在性。

### 2.4 身份验证、Scope、对象授权与错误

1. **认证层（S2 实现，S1 定义接口与夹具）**：复用 `JwtTokenVerifier` 的 Q10d 语义（RS256、RSA≥2048、严格 issuer、`aud=dsbit-business-api`、`azp`、`exp/iat/nbf`、Token TTL≤300s、JWKS 派生/缓存/冷却/超时/禁重定向），不放松。
2. **Scope 精确映射**：API-01/02 需 `product.catalog.read`；API-03/04 需 `product.document.read`；v4 `product.read` 调 v1 一律 403(a)+`insufficient_scope` challenge；不支持通配。
3. **服务端 allowlist**：`client_id -> purpose(FRONTEND_BFF/ADMIN_BFF)`；重复/冲突/未知用途启动失败关闭；S1 只用 fixture；真实 Client/allowlist 与 Keycloak 配置属 S3，`.invalid` 模拟 OIDC 不能替代真实认证验收。
4. **F-03 历史视图**：`include_history=true` 仅 `purpose=ADMIN_BFF` 且 client 在 allowlist；前台/未登记/共享或无法独立证明 Admin 身份一律 403(b) 无 challenge；缺 Client claim 401。
5. **对象可见性（C-01 待确认）**：建议 API-01～04 统一沿用 `lifecycle_stage=L6` + `last_publication_sync='SYNCED'` + 当前身份 `CONFIRMED` 且 `active=true`；Admin 历史不扩展隐藏对象可见性。未知/不可见/跨产品统一 403(b)。任何放宽需 Owner 先决定。
6. **错误映射**：

| 服务层错误 | HTTP/业务码 | 要求 |
|---|---|---|
| `InvalidRequestError` | 400 `INVALID_REQUEST` | 参数/坏 cursor/非法枚举；含 `correlation_id` |
| `CredentialsMissingError` | 401 `MISSING_CREDENTIALS` | 缺凭证 |
| `InvalidTokenError` | 401 `INVALID_TOKEN` | 无效 Token/签名/iss/aud/过期/缺 Client claim |
| `InsufficientScopeError` | 403(a) `FORBIDDEN` | `WWW-Authenticate` 带 `insufficient_scope` |
| `ResourceInvisibleError` | 403(b) `FORBIDDEN` | 无 challenge；内部原因区分但外部不可区分 |
| `RouteNotFoundError` | 404 `ROUTE_NOT_FOUND` | 仅路由不存在 |
| `InternalReadError` | 500 `INTERNAL_ERROR` | 非空 envelope，安全文案，不泄露 SQL/堆栈 |
| `DependencyUnavailableError` | 503 `DEPENDENCY_UNAVAILABLE` | DB/不变量失败，不降级 Mock/空列表 |
| `UpstreamTimeoutError` | 504 `UPSTREAM_TIMEOUT` | 有界超时/告警 |

7. **只读角色（F-05）**：见 §4.3，`dsbit_business_read` 仅 `USAGE` + 五表 `SELECT`，无写权限；`DSBIT_V1_READ_DATABASE_URL` 必须使用该角色；`S1-DB-05` 定为必选，不是可选。S1 隔离测试建立测试角色验证负向权限；S2 对外暴露前必须完成正式角色授权/实施。

### 2.5 独立只读审计与 JSONL 边界（F-09）

审计事件记录：`correlation_id`、`event`、`client_id`、`purpose`、`route_key`、`outcome`、`internal_reason`（仅内部）、`requested_limit` 白名单字段；禁止 token/secret/请求体/参数值/原始路径；成功与关键错误均记录；审计失败不返回成功。

S1/隔离环境 JSONL 本地 sink 的最低要求（不得把普通可写日志宣称为不可篡改审计）：

- **权限**：专用目录与文件，仅服务运行账号可读写；POSIX `0700/0600`，Windows 禁用继承、仅服务账号/必要管理员可访问；禁止组/其他用户写权限。
- **并发**：单一 append 写入者优先；多进程时使用独立锁文件/OS 文件锁，追加+`fsync` 在锁内完成；审计行不得交错/截断；锁或写入失败即 fail-closed。
- **持久化**：追加后 `flush` 并 `fsync`（文件及目录元数据按平台可用性）；返回成功前必须完成持久化；磁盘满/IO 错误不返回成功。
- **防篡改**：每条记录包含 `seq`、`prev_hash`、规范化 JSON 的 `record_hash=SHA256(prev_hash || canonical_json(payload))`，并使用独立 `DSBIT_V1_AUDIT_HMAC_KEY` 计算 `hmac`（密钥不入日志/仓库；生产放密钥管理）；检测链断裂/序号缺口/校验失败；定期将最新 `seq/record_hash` 头摘要输出到独立受控介质/外部汇总点。
- **轮转**：按 UTC 日期或大小切分，新段首条携带前段末 `record_hash`；只新建段不截断/覆盖/重写旧段；保留策略与归档在 S1 运行手册声明。
- **定位**：S1 JSONL 仅用于隔离测试/证据；S2/S3 生产审计必须另行确定独立 WORM/append-only 存储或受控 SIEM sink 并取得授权，不能以本地可写文件替代生产不可篡改审计。

## 3. 领域实现方案

### 3.1 PBK（D-02）：归属、不可变、迁移（F-01/F-02/F-11）

- **规范归属**：`dsbit_admin.products.product_business_key text`；旧 `product_identities.product_business_key` 不再作为规范来源，S1 不 drop 旧列，旧读取路径全部停用该字段（§3.1.5）。
- **编码**：`secrets.token_bytes(16)` 得到 128-bit 无符号整数；**128-bit 无符号整数，MSB-first 固定宽度 26 位 Crockford Base32 编码，高位补 2 个零位**（字母表 `0123456789ABCDEFGHJKMNPQRSTVWXYZ`），前缀 `prd_`；全部 128-bit 范围可用，首字符仅 `0`–`7`；0 向量 `prd_` + 26 个 `0`，最大值 `prd_7` + 25 个 `Z`。禁止从 MPN/PartNumber/`product_id`/`PRD-...`/v4 `uid/pbk1` 派生；不收小写/别名/前导零省略。
- **数据库不可变（F-01）**：
  - `0004-A` 创建 `products_pbk_immutable_trg`（`BEFORE UPDATE ON products FOR EACH ROW`）：若 `OLD.product_business_key IS NOT NULL` 且 `NEW.product_business_key IS DISTINCT FROM OLD.product_business_key`，`RAISE EXCEPTION` 拒绝修改/清空；仅允许 `OLD IS NULL AND NEW IS NOT NULL` 的首次赋值。`NEW` 的格式由 CHECK 约束保证。
  - 同一迁移创建 `products_pbk_required_on_insert_trg`（`BEFORE INSERT`）：新插入产品必须带非空 PBK（否则拒绝），使旧创建路径在共存窗口无法产生 NULL PBK。
  - 触发器由普通表 owner 安装；应用运行角色不得为表 owner/超级用户，不得拥有 `DISABLE TRIGGER`/`ALTER TABLE`/`DROP TRIGGER` 权限；回填工具使用正常写权限，仅通过 `UPDATE NULL → 合法 PBK`，禁止 `session_replication_role=replica`、临时禁用触发器、以 owner/超级用户绕过。DBA/owner 的高权限仍属受控运维范围，另行审计。
  - 创建、首次赋值与 `audit_events`（`PRODUCT_CHANGE`，记录产品 ID/前后摘要/操作者/时间/原因）必须处于同一数据库事务，审计失败整体回滚。
- **两阶段迁移（F-02）**：
  1. `0004-A`：新增 nullable 列、格式 CHECK、部分唯一索引 `products_product_business_key_uq(product_business_key) WHERE product_business_key IS NOT NULL`、不可变 UPDATE 触发器、INSERT 必填触发器。旧 Admin 若继续执行无 PBK 的 `INSERT` 会被拒绝（预期 fail-closed）。
  2. `S1-DATA-01`：幂等回填，仅对 `NULL` 行在事务中 `SELECT ... FOR UPDATE` 后生成/首次赋值；逐条/批次写审计；验证 0 NULL/0 重复/全格式/旧 identity 字段不一致统计，不修改旧 identity 字段。
  3. `0004-B`：再次只读复核 `NULL=0`、重复=0、约束/索引/触发器有效后，事务内 `ALTER TABLE ... SET NOT NULL`。
- **新旧应用兼容顺序（F-02）**：迁移窗口禁止旧写版本与新版写版本并发写：
  - 窗口开始先停 Admin 写操作（或进入维护只读）→ 执行 `0004-A`（及 `0005` 领域 DDL）→ 部署并启动唯一新版 Admin（生成 PBK、软 unlink、无 `ARCHIVED` 写入）→ 运行 `DATA-01` 回填并复核 → 执行 `0004-B` 设 `NOT NULL` → 验证后恢复完整写/进入 S1 服务层测试。
  - 兼容窗口内旧版 Admin 的写请求必须被拒绝/停写；不接受“旧版继续创建 NULL PBK 产品后等回填”的做法。
  - 若 Owner 要求零停机，必须另行设计双版本兼容发布方案并重审，不在当前 S1 默认范围内。
- **旧 identity PBK 停用（F-11）**：
  - 所有新代码/Admin 读路径/业务服务只读 `products.product_business_key`；`product_identities.product_business_key` 标记 deprecated，不再写入、不再回退读取、不作为任何输出/投影来源。旧值保留仅用于历史审计。
  - `S1-DATA-01` preflight 输出 `legacy_identity_pbk_nonnull_count` 与 `mismatch_count`；测试构造旧字段非空/与新字段不同/非法格式，验证 API 和 Admin 规范读取只返回 `products` 新值，且回填不复制旧值。
- **回滚**：一旦 PBK 对外暴露，永久保留、不得清空/重生成/复用；`0004-B` 的 `NOT NULL` 不回退为可空；未对外暴露前如需回滚仅可按已批准备份/回滚脚本恢复，并记录审批与验证。

### 3.2 文档版本、当前指针、归档与并发（F-03/F-08/F-10）

- **模型**：`document_versions` 新增 `is_archived boolean NOT NULL DEFAULT false`；`version_state` CHECK 收紧为五值 `REGISTERED/VALID/SUPERSEDED/WITHDRAWN/INVALIDATED`；移除枚举/写入/转换中的 `ARCHIVED`。归档是独立方法 `archive_document_version`：置 `is_archived=true` 并写审计，不覆盖 `version_state`。
- **当前指针同文档归属（F-03）**：
  - S0 本地实库已只读确认存在复合外键 `documents(document_id,current_version_id) → document_versions(document_id,version_id) ON DELETE RESTRICT`；R1 迁移前 preflight 必须断言该约束存在、有效且 `confdeltype` 为 restrict/no action；若目标环境缺失，必须先补建；禁止删除/降级为单列 `version_id` 外键。
  - preflight 额外检查：所有非空 `current_version_id` 的版本存在、属于同一 `document_id`、`version_state='VALID'` 且 `is_archived=false`；异常逐行列出并停止（不自动选版本）。
- **当前有效版本不变量**：`current_version_id` 仅可为 `NULL` 或指向同一文档的 `version_state='VALID' AND is_archived=false` 版本；当前版本转 `WITHDRAWN`/`INVALIDATED`/归档或归档当前版本时，同一事务内置 `current_version_id=NULL`（或由 Admin 明确显式选择另一有效版本），不自动提升旧版本。
- **API-04 读取语义（F-10）**：
  - `current_version_id IS NULL` 是合法状态：任何调用方 `include_history=false` 返回 200 `items=[]`，不返回 503。
  - Admin BFF `include_history=true` 且指针为空：返回 200 全部保留版本，`is_current=false`，含五值状态与 `is_archived`；归档历史可读。
  - `current_version_id` 非空但指向非 VALID/已归档/跨文档（复合外键理论上阻止跨文档）或违反不变量：一律 503 `DEPENDENCY_UNAVAILABLE`（默认与历史视图均不猜测当前），写入内部审计；不返回不确定数据。
- **统一锁顺序与并发（F-03）**：涉及多表的状态变更统一按 `documents → document_versions（按 version_id 升序）→ products（按 product_id 升序）→ product_documents（active 行）` 获取行锁；`change_document_version_state`、`archive_document_version`、`add_document_version`、`link_document`、`unlink_document`、指针修复工具必须遵守；禁止反向先锁产品再锁文档。文档行锁串行化当前指针/状态变更；读侧使用一致性只读快照/同一查询 join 校验，不缓存半状态。并发冲突/锁超时按 503/冲突失败关闭并审计，不重试成不确定写入。
- **ARCHIVED 历史恢复确定性（F-08）**：
  - 输入：每个 `version_state='ARCHIVED'` 行的 `document_id, version_id, document_version`。
  - 候选事件：`audit_events` 中 `event_code='AUD-ADM-004'`、`object_type='document'`、`object_id=document_id`、`before_values->>'document_version'=document_version`、`after_values->>'version_state'='ARCHIVED'` 且 `before_values->>'version_state'` 属于旧允许五值（REGISTERED/VALID/SUPERSEDED/WITHDRAWN/INVALIDATED）。
  - 排序：`occurred_at DESC, audit_id DESC`；取全部候选去重前态。唯一候选且前态属于旧转换允许的 `{WITHDRAWN, INVALIDATED}`（旧 `DOC_VERSION_TRANSITIONS` 仅这两值进入 ARCHIVED）时，置 `is_archived=true, version_state=前态`；否则（无候选、前态为 ARCHIVED/非五值、出现多个不同前态、事件/版本不匹配、审计读失败）停止迁移并输出冲突清单。
  - 任何 `current_version_id` 指向待归档/恢复行的记录先由 preflight 拦截（指针修复另经明确审批）；迁移与恢复写入同一 `0005` 事务/审计，不得猜测或写回 `version_state='ARCHIVED'`。当前本地 ARCHIVED=0，但该规则对生产/其他环境同样适用。

### 3.3 产品文档关联与历史（D-05，F-07/F-12）

- 新增 `unlinked_at timestamptz NULL`、`unlinked_by text NULL`、`unlink_reason text NULL`；active 定义为 `unlinked_at IS NULL`。
- **字段完整性 CHECK（F-07）**：
  `(unlinked_at IS NULL AND unlinked_by IS NULL AND unlink_reason IS NULL) OR (unlinked_at IS NOT NULL AND unlinked_by IS NOT NULL AND btrim(unlinked_by) <> '' AND unlink_reason IS NOT NULL AND btrim(unlink_reason) <> '')`。即未解除三字段全空；已解除时间/操作者/原因均非空。解除 PRIMARY/SUPPORTING 均要求非空原因。
- **解除不可变触发器（F-07）**：`BEFORE UPDATE ON product_documents`：若 `OLD.unlinked_at IS NOT NULL`，禁止修改/清空 `unlinked_at/by/reason` 及 `link_id/product_id/document_id/relation_role/linked_at` 等历史字段；只允许一次 active→unlinked。禁止恢复已解除行，重新关联必须插入新 `link_id`。
- **唯一约束**：删除旧 `(product_id,document_id,relation_role)` 唯一约束，替换为部分唯一索引 `WHERE unlinked_at IS NULL`；新增部分唯一索引 `(product_id) WHERE relation_role='PRIMARY' AND unlinked_at IS NULL`；建议 active 排序索引 `(product_id,relation_role,linked_at DESC,document_id) WHERE unlinked_at IS NULL`。
- **父记录删除保护（F-12）**：迁移 preflight 检查 `product_documents` 对 `products`/`documents` 的外键均为 `ON DELETE RESTRICT`/`NO ACTION`（S0 本地实库已确认 RESTRICT）；若目标环境存在 CASCADE/SET NULL，先改为 RESTRICT 再迁移。任何产品/文档硬删除（包括未来维护脚本）在存在 active 或 unlinked 历史关联时均被数据库拒绝；业务归档使用软归档，不级联删除历史关联。
- **服务行为**：`link_document` 锁文档→产品后检查 active 同角色/已有 active PRIMARY，唯一冲突明确报错不换主；`unlink_document` 锁文档→产品→active 关联行，UPDATE 三字段而非 DELETE，保留 `link_id`，写审计；读投影 `document_count`/`current_primary_document_id`/API-03 只查 active 行，历史行仅 Admin 审计/未来管理查询，不进入 WO-03 响应。

### 3.4 `products.data_version` 精确规则（F-06）

- 新增 `products.data_version bigint NOT NULL DEFAULT 1 CHECK (data_version >= 1)`；初始产品=1；响应格式 `pv:<n>`。
- **受控聚合状态**：API-01/02 对外可见产品聚合（`product_label`、身份 `brand/mpn/normalizer_version/identity_status`、`document_count`、`current_primary_document_id`、`updated_at`、可见性相关 `lifecycle_stage/last_publication_sync/current_identity_id`）以及活跃关联文档的当前版本/状态/归档摘要。纯审计/事件记录、parser-run 产物与证据元数据、`audit_events` 追加、读审计日志、仅历史 review/publication 记录行不改变 API-01/02 输出时不递增；若 parser 更新改变版本对外 `updated_at` 或文档当前摘要，则视为受控聚合变化并递增。
- **每事务每产品恰好一次**：单事务内可能同时触发多原因（如新增版本+旧版本 SUPERSEDED+关联重评），以受影响 `product_id` 集合去重后每产品只执行一次原子更新：`UPDATE dsbit_admin.products SET data_version = data_version + 1, updated_at = :now WHERE product_id = :id`；事务回滚一并回滚版本号。不得对同一产品在同一事务多次 +1。
- **并发**：所有受影响产品先按 `product_id ASC` 执行 `SELECT ... FOR UPDATE` 或直接执行原子 `data_version = data_version + 1`（依赖行锁串行化），杜绝读-改-写丢失更新；与 Admin 乐观锁 `row_version` 独立，不替代/不混用。死锁通过统一锁顺序避免。
- **文档当前版本/状态/归档**：在锁 `documents`、版本行后，查询所有 `product_documents WHERE document_id=:doc AND unlinked_at IS NULL`；按 `product_id` 升序锁产品并在同一事务为每个 active 关联产品递增一次 `data_version/updated_at`；无 active 关联不递增；注销关联只影响该产品一次。
- **全部写路径清单（必须纳入）**：
  1. `create_product`：产品初始 `data_version=1`；PBK 首次赋值与审计同事务。
  2. `update_product`：`product_label` / `description` 等保存后受影响产品递增一次（`products.updated_at` 变化）。
  3. 身份路径：`submit_identity`、`supplement_brand`、`confirm_identity`、`reject_identity`、`flag_identity_conflict`、`adjudicate_identity`、`execute_action("reconfirm_identity")`：凡身份状态/字段/当前身份变化，产品递增一次。
  4. 生命周期路径：`execute_action` 中改变 `lifecycle_stage`/`last_publication_sync`/可见性或撤回状态的保存，产品递增一次；发布失败降级 `MISMATCH` 的 `_reevaluate_products_for_document` 同步递增。
  5. 关联路径：`link_document`、`unlink_document`：对应产品递增一次（`document_count`/`current_primary_document_id` 可能变化）。
  6. 文档路径：`register_document`（无既有 active 关联，不触发产品递增）；`add_document_version`、`change_document_version_state`、`archive_document_version`、`_update_version_terminal`（若改变对外版本摘要/updated_at）：所有 active 关联产品在**同一事务**各递增一次。
  7. 新工具：PBK 回填不改变对外聚合（不递增；仅首次赋值，若响应曾暴露 NULL PBK 不可发生，因为回填在 S2 之前）；当前指针修复若改变 API-03 输出，对 active 关联产品递增一次。
- **防绕过**：新增 `S1-SRC-16` `data_version.py`（`AggregateVersionTracker` 单元，按事务记录受影响产品集合，提交前统一原子递增一次）；所有 `service.py` 写路径必须调用；`postgres_store.py` 不自动隐式递增以免重复；新增/未来直接写 SQL 的工具、迁移、回填和测试夹具不得绕过；测试静态扫描/集成测试验证所有已知写路径的效果及纯审计操作不改变 `data_version`。

### 3.5 identity_state 实际枚举/转换与 C-02（F-04）

实际 `enums.py` 六值及主要状态转换（源码只读核对基线 `a97fda18...`）：

| 状态 | 含义/产生路径 | 主要转换 |
|---|---|---|
| `RAW` | 创建产品初始身份 | `submit_identity` → `INVALID` / `PENDING_BRAND` / `PENDING_CONFLICT` / `PENDING_REVIEW` |
| `PENDING_BRAND` | 规范化 Brand 无效/缺失 | `supplement_brand` → `INVALID` / `PENDING_BRAND` / `PENDING_REVIEW`；`reject_identity` → `INVALID(active=false)`；`flag_identity_conflict` → `PENDING_CONFLICT` |
| `PENDING_REVIEW` | 归一有效且无冲突，内部工作流专用 | `confirm_identity` → `CONFIRMED(active=true)`；`reject_identity` → `INVALID(active=false)`；`flag_identity_conflict` → `PENDING_CONFLICT` |
| `PENDING_CONFLICT` | 归一结果与现有 CONFIRMED active 冲突或被标记冲突 | `confirm_identity`（冲突检查通过）→ `CONFIRMED`；`adjudicate_identity(CONFIRM)` → `CONFIRMED`；`adjudicate_identity(INVALIDATE)`/`reject_identity` → `INVALID(active=false)` |
| `INVALID` | MPN 无效/驳回/裁决失效 | 不参与确认/唯一性；无自动恢复 |
| `CONFIRMED` | 人工确认/裁决通过，active=true | `execute_action("reconfirm_identity")` → `PENDING_REVIEW`（清 confirmed_*）；不能直接 `reject_identity`（需裁决流程）；其他停用路径按现有服务规则 |

- 映射结论：仅 `CONFIRMED` 可无损输出双 CONFIRMED；其余五值语义各异（缺 Brand、冲突、内部待审、无效/驳回），不得统一合并为 `PENDING_BRAND/PENDING`。
- 三闸门成立时公开服务对非 CONFIRMED 产品先判不可见 403(b)，不进入 DTO；`C-02` 保持待 Owner 确认，若未来需要输出非 CONFIRMED 或放宽 C-01，逐项映射另行合同澄清，S1 不预置猜测规则。

## 4. OAuth/Keycloak、隔离测试与只读角色

### 4.1 依赖边界

- 本地 Keycloak `127.0.0.1:8081` 当前不可达；真实 Realm/Client/Scope/Token/Admin Client/allowlist 未验证；S1 不修改 Keycloak/Realm/Client/Scope/Audience/ACL/密钥。
- S1 测试使用本地生成测试 RSA 密钥/JWKS/JWT mint helper 与 fixture client allowlist，仅测试进程/临时文件使用，不入库；真实 Keycloak E2E 属 S3 `BLOCKED/PENDING_S3`。
- D-16 继续合成/固定测试数据，不启用真实业务数据。

### 4.2 配置接口（仅清单，未写入）

见变更清单 `S1-CFG-*`：独立只读 DB URL（必须 `dsbit_business_read`）、服务端 allowlist、cursor secret、审计日志路径、审计 HMAC 密钥、JWT issuer/JWKS、查询超时。

### 4.3 独立只读数据库角色（F-05，必选）

- `S1-DB-05` 新建 `dsbit_business_read`（非 owner、无 LOGIN 超级权限继承；仅最小连接权限）：对 `dsbit_admin` schema `USAGE`，仅五表 `SELECT`（products/product_identities/documents/document_versions/product_documents），明确 `REVOKE INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER/CREATE`；不授予其他 schema/表；不读取 `product_read`。
- S1 隔离测试创建测试角色并验证：五表 SELECT 成功；INSERT/UPDATE/DELETE/TRUNCATE/DDL 失败；未授权表/无 `product_read` 访问失败；连接角色不能是 owner/app。
- `S1-C` 单独授权保留，但为 **S2 对外 API 暴露前置门禁**：在任何外部路由/部署前必须完成正式角色、ACL、连接配置与负向验证；长期可选项表述删除。未完成则 S2 不得进入外部可用状态。

## 5. 变更清单概要

详见 R1 `WO-MORRISHK-DSBIT-WO03-S1_CHANGE_LIST.md`，包含 `S1-DB-01A/01B/02/03/04/05/06`、`S1-DATA-01..05`、`S1-SRC-01..26`、`S1-CFG-01..07`、`S1-TEST-01..11`、`S1-OPS-01..03`，以及分阶段迁移顺序、回滚、授权拆分。全部 `NOT_GRANTED`。

## 6. 验收用例与完成标准

### 6.1 领域数据用例

| 用例组 | 覆盖 | 预期 |
|---|---|---|
| `S1-PBK` | 编码边界 0/2^128-1/随机 1000 次、规范校验、禁派生；DB UPDATE 触发器拒绝修改/清空已非空 PBK；仅 NULL→合法首次赋值；INSERT 触发器拒绝旧路径 NULL；创建+审计同事务回滚；回填幂等/不绕过触发器/不复制旧 identity 值；旧 identity PBK 与新列不一致时只读新列；`0004-A→DATA-01→0004-B` 顺序验证 | 全部通过；触发器/约束在数据库层生效；旧路径新插入失败；PBK 永久不可变 |
| `S1-VER` | 五值/独立归档；`ARCHIVED` 确定性恢复（唯一/缺失/重复/多前态/不匹配均按规则）；同文档复合 FK 存在/跨文档拒绝；当前指针为 NULL 时默认 `items=[]`、Admin 历史全量可读；非 VALID/归档/非法指针 503；WITHDRAWN/INVALIDATED/归档清指针不自动提升；并发锁顺序测试 | 全部通过；跨文档指针数据库拒绝；锁超时/冲突失败关闭；无不确定数据 |
| `S1-LINK` | active PRIMARY 唯一并发/预检；多 active preflight 停止；三字段 CHECK 所有非法组合拒绝；解除后三字段不可变；重链新行；历史行保留；父产品/文档 DELETE 被 RESTRICT 拒绝；FK 非 CASCADE 预检；document_count/current_primary 仅 active | 全部通过；历史关联不可被级联删除或改写 |
| `S1-VERSIONING` | 所有 §3.4 写路径每事务每产品恰好 +1；并发事务无丢失；同一事务多原因只 +1；文档当前版本/状态/归档变化同事务递增所有 active 关联产品；事务回滚版本号回滚；纯审计/读/无关 parser 元数据不递增；绕过 service 的写路径测试失败/检测 | 全部通过；无漏增/重复增 |

### 6.2 服务层与安全用例

| 用例组 | 覆盖 |
|---|---|
| `S1-READ` | 四接口分页/排序/cursor 绑定、白名单字段、UTC/null、data_version、`description`/内部字段/Parser/QC/file_sha256 排除；架构不变量失败 503；Mode R 无缓存 |
| `S1-AUTH` | CallerContext 仅受信任适配层；Scope 精确、v4 `product.read` 403(a)、Admin allowlist 历史允许、前台历史 403(b)、共享/缺失 Client fail-closed、缺 claim 401 |
| `S1-VIS` | 三闸门可见性、非 CONFIRMED 一律 403(b) 且不输出/不泄露 identity_status、隐藏/跨产品/未知统一；Admin 历史不扩展隐藏对象；C-01/C-02 待确认标注 |
| `S1-ERR` | 400/401/403a/403b/404/500/503/504 映射、500 非空脱敏、503 不降级 Mock/空列表、correlation_id |
| `S1-AUDIT` | 字段白名单、403 原因内部区分、失败/磁盘满/锁失败不返回成功；JSONL 权限、并发不交错、fsync、轮转不断链、hash/HMAC 篡改/缺口检测 |
| `S1-ROLE` | `dsbit_business_read` 五表 SELECT 成功；写/DDL/未授权表/`product_read` 全部拒绝；连接 URL 非 owner/app；S2 暴露前置门禁记录 |
| `S1-ISO` | v4 `GET /product/read/{document_id}` 字段/错误/Scope 回归不变；v1 不读 `product_read`；Morrishk 无 DB 凭据/直连 |

### 6.3 S1 完成标准（建议）

1. 变更清单中所有获授权的 `S1-DB/DATA/SRC/CFG/TEST/OPS` 项完成并通过隔离测试；未授权项保持 `NOT_GRANTED` 且未执行。
2. PBK/版本/关联/data_version/服务层白名单/权限/审计/角色负向/v4 回归全部通过，命令与输出可复核。
3. 独立只读角色 `S1-C` 在隔离环境完成负向验证；正式角色未完成前不允许 S2 对外暴露。
4. 不修改 v4、Morrishk 源码；不启用真实数据；不配置真实 Keycloak；不部署/推送业务源仓库。
5. 真实 Keycloak E2E、生产迁移/回填、S2 HTTP/外部暴露、S3 配置、S4 BFF 等仍明确列为后续且未宣称完成。

## 7. 待 Owner 在实施授权前确认/批准的参数

| 编号 | 事项 | 当前状态/建议 |
|---|---|---|
| C-01 | 可见性三闸门（L6+SYNCED+CONFIRMED active）；Admin 历史不扩展隐藏对象 | 建议沿用；**待 Owner 确认** |
| C-02 | 非 CONFIRMED `identity_status` 映射 | **待 Owner 确认；R1 不提供合并默认值**；三闸门下公开读取不输出；需合同澄清才可暴露 |
| C-03 | `products.data_version` 新增及 §3.4 递增范围 | 建议接受；待 Owner 确认 |
| C-04 | 当前指针不一致数据（含 `DOC-V101-STAGEB1`）修复策略 | 读取 503；修复工具需显式审批，不自动提升；待确认 |
| C-05 | 档案/unlinked 历史不进入 WO-03 API | 建议是；待确认 |

## 8. 结论与授权边界

R1 在保持 D-03=C、D-15=foundation 与 R03 合同不变的前提下，补齐 PBK 数据库不可变、两阶段迁移、跨文档指针校验/锁顺序、identity 状态安全、只读角色必选、data_version 精确规则及 F-07～F-12 细节。**本文件不执行任何实施，不构成 S1 授权或复核通过**；WO-03 整体仍 `PROPOSED_NOT_APPROVED`，S1～S5 仍 `NOT_GRANTED`。后续需基于 R1 与变更清单单独提交 S1 实施授权请求。
