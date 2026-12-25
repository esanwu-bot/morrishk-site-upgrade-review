# Morrishk ↔ Ds Bit Business API 对接现状、缺口与准入条件

| 项 | 值 |
|---|---|
| 文档编号 | `MORRISHK_DS_BIT_INTEGRATION_GAP` |
| 版本 / 日期 | v0.2-r1-draft / 2026-12-25 |
| 关联任务 | `WO-MORRISHK-SITE-PLANNING-01` |
| R1 修订依据 | 独立 Reviewer 对 `0435cd34ec41caa72143cd602055a67bbbd8e1bf` 的 F-01～F-05；与工单 R1 边界对齐 |
| 状态 | `DRAFT_PENDING_OWNER_ACCEPTANCE` |
| 本轮实际连接 | 无；未调用任何 Ds Bit、Keycloak、数据库或生产服务 |
| 真实联调授权 | `NOT_GRANTED` |

## 1. 核查基线

| 对象 | 基线 | 状态/限制 |
|---|---|---|
| Morrishk 应用仓库 | `E:\workspace\独立站\morrishk-site` | `phase2/runtime-api-readiness-20261125` / `ca9a5615fe24c5882eae6e8286b0073e8afe4524`；干净 |
| Ds Bit 本地代码仓库 | `E:\workspace\icpdf-extractor` | `feat/product-read-wp04-functional-integration-20261224` / `96ec641547880910ec3989c3f797d666291e0067` |
| Ds Bit 工作树 | 有 1 个 tracked 测试文件未提交修改，另有 untracked 文件 | 本轮未清理；未提交内容不作为冻结契约依据 |
| WP-04 交付证据包 | review 仓库 commit `ee99e8158d970add5884306ab1ae9b1ca26429d4`，对应代码 `96ec641…` | D01 自述“实施完成，待独立 Reviewer 复核”；不是 Owner/Reviewer 已接受证明 |
| 现行读取契约 | product.read v4，`CONTRACT_FROZEN` | 文件内容 SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`；提交 `7d237049b9772f134e90417574fc825e89ecbc0b` |
| v3 保留基线 | `cd120ef` / 冻结 `f1626dc` | 200 字段与身份约束继续沿用；不把 v4 误写成另一套产品模型 |
| 后续真实联调的目标形态（非本轮实现） | Yii2 服务端到 Ds Bit 服务端直连、单调用方、OAuth2 Client Credentials、Ds Bit 签发凭证、Morrishk 安全保存、不经 API Gateway | 上游对接架构决策，不是本轮实现或授权；用户侧唯一首期拓扑为 `Browser → Next.js → Yii2 /api/v1` |
| 首期 API 范围 | 仅 `product.read` | 不含 `evidence.read`、批量、列表、写入或原始证据/截图 |

## 2. 决策、契约与实现的区别

| 事项 | 已确定决策/契约 | 已有代码实现 | 尚未实现/未授权 |
|---|---|---|---|
| product.read 响应与错误 | v4 已冻结 | Ds Bit 本地 FastAPI 路由与模型 | Morrishk Client 尚未实现 |
| 调用路径 | 上游侧：Yii2 服务端直连 Ds Bit，不经网关（后续真实工作包）；用户侧首期固定 `Browser → Next.js → Yii2 /api/v1` | 无 Morrishk 侧实现 | 本轮只实现 Next.js 服务端到 Yii2 `/api/v1` 的 Mock 闭环；真实网络策略、隔离环境、联调未授权 |
| 认证 | OAuth2 Client Credentials；仅 `product.read` scope；audience/realm=`dsbit-business-api` | Ds Bit 有 RS256/JWKS 验证器及本地合成 JWT 测试 | Morrishk token 获取、缓存、刷新、吊销处理未实现 |
| 凭证 | 由 Ds Bit 侧生成并分发，Morrishk 保管 | 无真实凭证 | 签发、client 注册、保管平台、轮换均未授权 |
| 本地 Ds Bit 服务 | 仅 loopback、合成 PostgreSQL/审计材料 | `python -m icpdf.api.server` 绑定 `127.0.0.1` | 生产/预发、Keycloak 部署、公网暴露未授权 |
| 单读 | `GET /product/read/{document_id}` | Ds Bit 已提交实现；WP-04 有本地合成客户端 | 不能用于直接填充列表/搜索；Morrishk 投影同步未设计 |
| `evidence.read` | 早期 Scope v2 曾讨论；后续 product.read 路径明确排除 | 未纳入当前路由 | 首期禁止实现或预留可用调用 |
| `lifecycle_status` | v3/v4 均不纳入响应 | 模型明确禁止新增 | 发布所需 ACTIVE 来源待 Owner 决定 |
| 真实部署 | 单独授权 | 无 | 不在本任务/首期 |

### 2.1 现行 v4 契约要点

成功响应（200）：

```json
{
  "uid": "<string|null>",
  "pbk1": "<string|null>",
  "brand": "<string>",
  "mpn": "<string>",
  "identity_status": {
    "brand_status": "<CONFIRMED|PENDING_BRAND>",
    "mpn_status": "<CONFIRMED|PENDING>"
  },
  "document_id": "<string>",
  "document_version": "<string|null>",
  "normalizer_version": "<string>"
}
```

- `brand_status` 与 `mpn_status` 是两个独立维度，禁止合并成一个枚举。
- 任一维度不是 `CONFIRMED` 时，`uid`/`pbk1` 必须为 `null`。
- `brand`/`mpn` 可以是未确认的解析文本；返回文本不等于身份已确认。
- `document_id` 是文档处理标识，不是产品身份标识。
- `document_version` 字段必须存在；无可靠版本依据时为 `null`，不能省略。
- `normalizer_version` 格式仍需实现阶段定义，不能由 Morrishk 自行解释为业务版本。
- `lifecycle_status` 不在契约中；不得创建 `CONFIRMED_ACTIVE` 等新值。

### 2.2 认证与错误语义

| 上游结果 | v4 含义 | Morrishk 侧预定处理 |
|---|---|---|
| 200 + 合法字段 | 单文档读取成功 | 先校验身份约束，再映射；不得直接透传整个响应给页面 |
| 400 `INVALID_REQUEST` | 认证请求格式错误 | 配置/客户端缺陷；不重试，不向用户暴露请求细节 |
| 401 `MISSING_CREDENTIALS` | 缺少可用 Bearer 凭证 | `AuthenticationFailure`；禁用真实 Provider 并告警，不回退 Mock |
| 401 `INVALID_TOKEN` | Token 无效、过期、撤销等统一类别 | 同上；不得根据对外的 message 猜具体原因 |
| 403(a) `FORBIDDEN` | scope 不足；带 `insufficient_scope` 挑战 | `PermissionFailure`；不重试，不向用户透露资源是否存在 |
| 403(b) `FORBIDDEN` | 资源不存在或资源层拒绝，统一 403 | `ProductUnavailable`；公共页面用通用不可用/不存在表现 |
| 404/422/500 | 不在 v4 契约内；500/422 未契约化 | `ProtocolError` 或 `ProviderUnavailable`；不解析虚构错误字段 |
| 超时/连接失败/非法 JSON | 传输或协议故障 | 有界重试仅限允许的瞬时故障；保留 request/correlation 关联 |

**D-28 边界：**资源不存在、无权限和越权访问统一 403 是阶段性简化，不适用于 401 认证失败。Morrishk 不得为了页面可诊断性把 403 改写成“确定不存在”或“确定无权限”对外文案。

**表内适用阶段说明：**上表“Morrishk 侧预定处理”描述 synthetic fixtures 在本轮模拟的错误语义，以及后续独立授权工作包中真实 Client 的预定处理；本轮不发起任何真实上游 HTTP 请求。

**Correlation ID 边界：**v4 规定 Ds Bit 为每个 400/401/403 响应生成 `correlation_id`，没有定义 Morrishk 可向 Ds Bit 传入任意关联 ID 的请求头语义。本轮仅在 synthetic fixtures 中模拟 `correlation_id` 以验证“Morrishk `request_id` + correlation_id”日志关联；真实联调获批接入后再关联真实上游 `correlation_id`，不得自行宣称上游支持入站 propagation。

## 3. 字段映射与所有权

### 3.1 权威身份字段

| Ds Bit 字段 | Morrishk 内部映射 | 展示规则 |
|---|---|---|
| `uid` | `dsbit_identity.uid`（nullable） | 不作为页面路由唯一依据；只有两个维度均 CONFIRMED 且值非空时才可作为已确认身份引用 |
| `pbk1` | `dsbit_identity.pbk1`（nullable） | 同上；不得把 `document_id` 当作 `pbk1` 替代品 |
| `brand` | `dsbit_identity.brand_text` | 权威解析文本；Morrishk `BrandRef.id/slug` 是自有展示映射，不是 Ds Bit 返回值 |
| `mpn` | `dsbit_identity.mpn_text` | 不在前端归一化；多文档歧义需解决后才能生成公开详情 |
| `identity_status.brand_status` | `dsbit_identity.brand_status` | 原样保存；`PENDING_BRAND` 不得公开为正式产品 |
| `identity_status.mpn_status` | `dsbit_identity.mpn_status` | 原样保存；`PENDING` 不得公开为正式产品 |
| `document_id` | `dsbit_document.document_id` | 仅用于单读与投影关联；日志避免记录完整值；不等同产品身份 |
| `document_version` | `dsbit_document.document_version`（nullable，字段保留） | 页面显示“版本未提供”，不能省略或伪造版本 |
| `normalizer_version` | `dsbit_document.normalizer_version` | 仅作来源/兼容性元数据；不当作产品版本 |
| `lifecycle_status` | 不存在 | 不创建映射；需要另行决定发布 ACTIVE 的权威来源 |

### 3.2 Morrishk 自有展示字段

以下字段**不由 product.read 提供**，不能声称来自 Ds Bit：

`description、image_url、category、package、params、stock、price、documents、alternatives、slug、SEO 文案、BrandRef.id/slug`。

首期 Mock 中这些字段由明确标注的合成 Display Data 提供。真实接入前，Owner 必须决定其权威来源、更新责任和冲突处理；不能因 product.read 返回 `brand/mpn` 就推导出库存、价格、图片或文档。

### 3.3 本地缓存/来源元数据

建议的投影元数据（均为 Morrishk 自有，不是 Ds Bit 字段）：

- `provider`：`mock` 或 `dsbit_product_read`；首期真实 Provider 保持禁用。
- `synthetic`：Mock 必须为 `true`。
- `fetched_at`：Morrishk 实际获取时间；API 没有权威 `updated_at`。
- `source_document_version`：可空，保留 null 语义。
- `normalizer_version`：来源版本元数据。
- `mapping_version`：Morrishk 映射器版本。
- `cache_key/cache_status/ttl_expires_at`：缓存键、命中/未命中/过期及到期时间。
- `last_request_id/last_correlation_id`：仅受控日志，不公开给浏览器。
- `publication_policy_version`：采用的发布规则版本；首期只允许 synthetic 策略。

## 4. 关键架构缺口

### 4.1 单文档读取不能生成列表和搜索

`GET /product/read/{document_id}` 只有单读能力，没有列表、搜索或批量接口。因此：

- 不得为首页/列表/搜索循环调用单读接口并称为“同步”。
- 不得把 Ds Bit 响应直接作为搜索索引。
- 首期列表/搜索只读取 Morrishk `ProductProjection` 或 Mock。
- 真实投影如何首次填充、增量更新、删除传播、冲突处理，需要单独设计和授权。
- 真实 Ds Bit Provider 未配置时，列表/搜索应使用显式 Mock 模式或返回不可用；不得混入伪造的 Ds Bit 数据。

### 4.2 MPN 与 document_id 不是一一等价

现有前台路由是 `/products/{mpn}`，上游读取键是 `document_id`，且 Ds Bit WP-04 材料明确存在“同一身份多文档”场景。实施必须：

1. 保存 `document_id → identity snapshot` 的投影关联。
2. 由 Morrishk `ProductLocator` 根据 MPN/其他已批准键解析公开条目。
3. 只有唯一、已批准的映射才能生成详情；多文档冲突时 fail-closed，不随机选一条。
4. 多文档选择、优先级及是否按版本展示，交 Owner 决策。

### 4.3 发布规则缺少 ACTIVE 依据

product.read 只给两个身份维度，没有 D-21 所需的完整 ACTIVE 生命周期证明。首期只实现双层 synthetic 策略（`IdentityAdmissibilityPolicy` + `SyntheticPublicationPolicy`）：

- **技术前置条件（`IdentityAdmissibilityPolicy`）：**`brand_status=CONFIRMED && mpn_status=CONFIRMED && uid!=null && pbk1!=null`；任一不满足即不得公开为正式产品。
- **synthetic 发布前置条件（`SyntheticPublicationPolicy`）：**通过技术前置的 synthetic 数据还须通过本轮 synthetic 发布规则，`publication_policy_version` 本期仅指该 synthetic 策略版本。
- `PENDING_BRAND`、`PENDING`、空身份标识、非法状态组合、未知状态、多文档歧义：一律不进入公开列表/详情/搜索/sitemap/JSON-LD。
- `ProductView.status=active` 只是 Morrishk synthetic Display Data 字段，**不是 Ds Bit ACTIVE**；`Stock.lifecycle` 同样只来自 Morrishk Display Data。
- 本轮不实现真实产品发布策略、生命周期映射或真实产品公开权限；真实生产发布在 ACTIVE 来源未裁定前保持 `DISABLED`。
- synthetic 规则经 Owner 接受后仅用于 Mock-first 开发验收，必须显著标记 synthetic，不能外推为真实生产规则。

### 4.4 Token 获取与保管未落地（本轮不实现 TokenProvider）

**本轮边界（F-01）：**Morrishk 首期只实现 `DsBitProductProvider` 抽象、`DisabledDsBitProductProvider` 禁用保护和仅测试目录使用的内存 `FakeDsBitProductProvider`。**本轮不创建 `TokenProvider` 接口/实现、不创建 `ClientCredentialsTokenProvider` 或 `DsBitProductApiClient`、不实现 Token 获取/刷新/缓存，也不搭建 fake HTTP/token server**；超时预算中的 fake Token 步骤只在测试代码内以内存回调模拟。

以下事项仅作为**后续独立授权工作包**的前置决策清单，未决定前均不得自行填值或提前实现：

- AS 选型与 token endpoint；
- issuer 与非回环 JWKS 地址；
- client 注册、client_id/client_secret 签发；
- secret manager/文件权限/环境注入方式；
- token TTL、刷新提前量、401 后刷新次数与吊销策略；
- Token 请求超时、重试与业务请求总预算的共享关系（任何嵌套 Token 请求不得突破外层单一 deadline）；
- PHP-FPM 跨进程 token 缓存/单飞存储（不得假定静态变量跨请求持久）；
- 出站代理、TLS、DNS、网络白名单。

本地示例 issuer 不能直接作为生产配置。Keycloak 部署/修改不在本任务授权范围。

## 5. 现有 Ds Bit 代码可复用的证据与限制

| 代码 | 可确认内容 | 不能据此宣称 |
|---|---|---|
| `src/icpdf/api/handlers.py:560-681` | 单读路由、认证/scope 先于资源查询、输出前重校验、成功审计后返回 200 | 不代表 Morrishk 已能调用 |
| `src/icpdf/api/models.py:24-109` | 两个独立身份状态枚举、uid/pbk1 空值约束、无 lifecycle_status | 不代表所有数据已正确发布 |
| `src/icpdf/api/repository.py:52-97` | 单读 Repository 抽象与 synthetic 仓储 | 不是列表/搜索或投影同步 |
| `src/icpdf/api/server.py` | 仅回环本地入口，注入真实 JWKS verifier/隔离 PostgreSQL/JSONL 审计 | 不是生产部署 |
| `tools/wp04_local_client.py:63-140` | loopback 限制、预配置 Bearer token、超时脱敏、路径编码 | 不是 Client Credentials 实现，也不是可复用的生产 HTTP Client |
| `docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md` | 仓库记录本地合成联调设计与覆盖 | 本轮未运行，不能写成本轮验证 PASS |

WP-04 交付包的 D01 仍写“实施完成，待独立 Reviewer 复核”；D06 记录完整套件存在 1 个既有 pipeline.py Windows CRLF 字节失败，并声明其余测试通过。这些均为执行方证据包内容，本轮未复跑，也未找到其后的独立验收结论，不能写成本轮 PASS 或生产 READY。D01 还记录应用仓库远端未推送、远端分支仍为 WP-03 基线 `27e7227…`；本轮未访问远端核实该陈述。

未提交的 `tests/integration/test_product_read_request_validation.py` 修改涉及“缺少 document_id 路径段返回 404”。该行为不在 v4 冻结契约中，且工作树改动未固定；实施不得把它当作已冻结上游契约，需先取得固定 commit 或明确客户端防错行为。

## 6. 建议的 Morrishk 数据访问边界（R1）

首期唯一调用拓扑：`Browser → Next.js（RSC / Server Actions）→ Yii2 /api/v1`。浏览器不直接访问 Yii2 或 Ds Bit，不开放 CORS，`API_BASE_URL` 仅服务端可见。

```text
Browser
   │ 同源请求（禁止直连 Yii2 / Ds Bit）
   ▼
Next.js pages / RSC / Server Actions（client.ts 仅服务端导入）
        │ 仅依赖 Morrishk OpenAPI 与 ProductView；服务端 API_BASE_URL
        ▼
Yii2 /api/v1 Controllers（/api/v1/health、/api/v1/home、/api/v1/search、/api/v1/models/{mpn}、/api/v1/inquiries）
        ▼
ProductViewService ── IdentityAdmissibilityPolicy ── ProductMapper
        │            └ SyntheticPublicationPolicy（仅 synthetic）
        ▼
ProductViewRepository
   ├── MockProductViewRepository（首期）
   ├── ProjectionBackedRepository（首期仅 synthetic in-memory，不接真实数据）
   └── DsBitProductProvider 抽象
          ├── DisabledDsBitProductProvider（本轮选择 dsbit 时 fail-closed，零 I/O）
          └── [虚线·后续独立授权工作包，本轮不实现]
                真实 HTTP Client（DsBitProductApiClient）
                TokenProvider / ClientCredentialsTokenProvider
                Token 获取/刷新/缓存与连接测试
```

硬性规则：

1. React 组件不得 import Ds Bit Client、上游 schema、`DsBitIdentitySnapshot` 原始类型或 `client.ts`（`"use client"` 组件只经 RSC/Server Action 获取数据）。
2. 页面只接收 Morrishk `ModelSummary/ModelDetail/ProductView`。
3. `API_MODE` 只控制“Next.js 服务端使用内置 Mock 还是请求 Yii2 `/api/v1`”；`PRODUCT_DATA_PROVIDER` 只控制“Yii2 产品数据来自 Mock 还是 Ds Bit Provider”。
4. `API_MODE=real` 不代表浏览器直连 Yii2，也不代表连接真实 Ds Bit；`PRODUCT_DATA_PROVIDER=dsbit` 在本轮返回配置不可用，不静默改为 Mock。
5. 所有公开 API 路径统一挂载在 `/api/v1` 下；OpenAPI `servers`、OpenAPI 相对路径、测试与运行手册保持一致。
6. 本轮只有 Mock 与仅测试目录的内存 Fake Provider 运行同一套 `ProductViewRepository` 契约测试和 synthetic 发布过滤测试；真实 Client/Token 实现及其 fake-server/联调测试只允许在后续独立授权工作包中开发和验收。

## 7. 后续真实 API 联调准入清单

**适用阶段：本节全部属于后续独立授权的真实 Client/联调工作包，不属于本工单首期的交付或授权。**在此之前及本节全部满足前，`PRODUCT_DATA_PROVIDER=dsbit` 必须保持禁用，且本轮不实现清单中的真实 Client 或 Client Credentials：

- [ ] Owner 已另行签发真实 Client/Token 实现的开发授权（与联调授权区分）及真实联调授权，固定环境、窗口、路径、数据和停止条件。
- [ ] Ds Bit 侧固定 commit 与 v4 契约无歧义；未提交测试改动已处置；任何契约增量已冻结。
- [ ] AS/token endpoint/issuer/JWKS、client 注册、scope、凭证签发与保管方式已决定。
- [ ] 仅非生产隔离环境、合成数据、最小网络白名单；无生产库、真实客户数据、真实 PDF 或真实证据。
- [ ] Morrishk 投影填充/更新机制、多文档 MPN 选择、展示字段来源、ACTIVE 发布依据已决定。
- [ ] 凭证只出现在后端 secret 配置；浏览器、Git、日志、错误响应、测试快照均不包含 secret/token。
- [ ] （后续工作包范围）Client Credentials、token 缓存/刷新/吊销、Token 与业务读取共享外层总预算的超时/有限重试、缓存失效和 request/correlation 日志关联通过 fake server 测试。
- [ ] 400/401/403、404/422/500、超时、非法 JSON、资源不存在、scope 不足及防枚举测试通过。
- [ ] 不含 API Gateway、`evidence.read`、批量/列表/写入、原始证据或截图。
- [ ] Reviewer 完成独立复核；Owner 接受联调结果后，才可讨论生产部署。

## 8. 本轮未核验与禁止推断

- 未验证 Ds Bit 测试通过情况，未连接其隔离数据库或本地服务。
- 未验证 Morrishk 到 Ds Bit 的网络、DNS、TLS 或凭证。
- 未验证 Keycloak/AS 的任何实际配置。
- 未验证真实产品数据、多文档分布、brand/MPN 质量。
- 未验证缓存 TTL 对状态撤销和发布安全的影响。
- 未验证生产 PHP 7.4/MySQL 5.7 与未来投影存储的兼容性。

本文件只说明对接缺口和准入条件，不授予任何真实连接、开发或部署权限。
