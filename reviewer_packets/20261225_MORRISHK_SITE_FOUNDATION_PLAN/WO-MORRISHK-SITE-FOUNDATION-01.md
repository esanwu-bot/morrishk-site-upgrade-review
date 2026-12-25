# WO-MORRISHK-SITE-FOUNDATION-01

## Morrishk 独立站第一阶段开发实施工单（草案）

| 项 | 值 |
|---|---|
| 文档编号 | `WO-MORRISHK-SITE-FOUNDATION-01` |
| 版本 / 日期 | v0.2-r2-draft / 2026-12-25 |
| 编制任务 | `WO-MORRISHK-SITE-PLANNING-01`（Planning Only） |
| 文档状态 | `DRAFT_PENDING_OWNER_ACCEPTANCE` |
| R1 修订依据 | 独立 Reviewer 对 `0435cd34ec41caa72143cd602055a67bbbd8e1bf` 的 F-01～F-05；仅收紧边界，不扩大范围（F-01～F-04 已复核关闭） |
| R2 修订依据 | 独立 Reviewer 对 `bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6` 的复核：仅勘误 F-05 算术（4900ms→4700ms）与尝试次数定义，其余不变 |
| 开发批准 | `NOT_GRANTED` |
| 实施授权 | `NOT_GRANTED` |
| 生产部署 | `NOT_AUTHORIZED` |
| 应用基线 | `phase2/runtime-api-readiness-20261125` / `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| 上游契约 | product.read v4 `CONTRACT_FROZEN`；文本 SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171` |
| 本轮实际开发/测试 | 无；本文件仅为待复核、待批准的实施工单草案 |

## 1. 工单目标与完成定义

### 1.1 目标

在不依赖真实 Ds Bit、生产数据库或真实凭证的情况下，让 Morrishk 独立站通过合成 Mock 数据完成：

1. 首页、产品列表、产品详情、搜索和现有分类导航的前后端业务闭环。
2. 默认前端 Mock 模式独立启动；另支持 `API_MODE=real + PRODUCT_DATA_PROVIDER=mock` 的 Yii2 前后端闭环。
3. 未批准、身份待确认、多文档歧义或数据源异常的产品不会被误展示为正式产品。
4. 页面只依赖 Morrishk 自有产品视图，不直接依赖 Ds Bit API 响应。
5. Mock Product Repository 与将来的 Ds Bit Product Repository 通过同一应用端口替换。
6. 为将来的 Ds Bit Provider 预留应用抽象、禁用保护和内存 fake 测试；本轮不实现可连接真实服务的 HTTP Client、Token Provider 或 Client Credentials 逻辑。
7. 真实 Ds Bit 未配置时，网站仍能显式使用 Mock；选择真实 Provider 但配置不全时不得静默降级为 Mock。

### 1.2 完成定义（DoD）

只有下列全部满足才可提交“开发完成”验收：

- Mock-only 自动测试、前端 typecheck/test/build 和 PHP 7.4 语法检查通过。
- 默认 Mock 与 Yii2 Mock 两种运行方式均通过人工验收。
- 所有公开输出均执行发布过滤；未批准数据不能通过列表、详情、搜索、sitemap、JSON-LD 或缓存泄漏。
- 真实 Ds Bit Provider 仍为禁用，未发生任何真实联调。
- 测试结果、固定 commit、变更清单和未决事项齐备。
- Owner/Reviewer 完成独立复核；本工单被接受与开发完成验收是两个不同决定。

## 2. 仓库现状与事实依据

详细证据见同目录 `MORRISHK_SITE_CURRENT_STATE.md`。本工单只使用以下已确认事实：

- 仓库是“旧 Yii2 + Next.js 前台”的统一仓库，当前工作树干净。
- Next.js `16.4.6`、React `19.3.1`、next-intl、Tailwind 4、Vitest 已存在；五语种页面、首页/列表/详情/搜索/分类、Mock 适配和基础错误状态已实现。
- Node 固定 `22.22.2`，pnpm 固定 `9.12.0`。
- PHP 实施需兼容 7.4；不能使用 PHP 8+ 的 enum、attribute、match、constructor promotion 等语法。
- `frontend/src/lib/api/client.ts` 是现有唯一接口适配层，支持 `/home`、`/search`、`/models/{mpn}`、`POST /inquiries`。
- Yii2 v1 API 入口、控制器、应用服务、Repository、服务端 request_id 尚未实现。
- `config/params.php` 的兜底 URL 规则会吞 `/api`；Next middleware 未排除 `/admin`。
- 现有 OpenAPI 的 `ModelSummary.status`、`Stock.lifecycle` 不是 Ds Bit 身份/生命周期状态。
- Ds Bit `product.read` 只有单文档读取，不提供列表、搜索、展示描述、图片、分类、库存、价格或 evidence。

## 3. 范围：复用与新增

| 能力 | 复用现有实现 | 首期新增/修改 |
|---|---|---|
| 首页 | 页面、HomeSections、getHome | 合成数据标识、后端 Mock Home |
| 产品列表 | 页面、ModelList、分类卡 | 接 ProductViewRepository；补状态 |
| 产品详情 | 详情组件、JSON-LD、notFound | 发布过滤、Provider 错误与可选字段缺失处理 |
| 搜索 | 查询参数、facets、cursor、noindex | 只查 Morrishk 投影；补异常场景 |
| 分类 | 本地 CATEGORY_SLUGS | 保留；真实来源另决 |
| UI/i18n | tokens、五语种 messages、Badge | 合成提示和新文案，五语种同步 |
| API 适配 | client.ts、ApiError、request_id | 扩展类型化错误与 data_source 元数据 |
| 后端 | Yii2、Codeception、缓存配置 | 独立 API 入口、应用服务、Provider、Mock、安全边界 |
| 登录/后台 | 旧后台 Session | 仅在路由共存需要时排除 `/admin`；不改登录功能 |
| Ds Bit | 现行 v4 契约与本地 Ds Bit 实现事实 | 仅 Provider 抽象、禁用保护和内存 fake 测试；不实现真实 Client/Token Provider |

## 4. 前端页面与交互要求

### 4.1 页面行为

| 页面/状态 | 要求 |
|---|---|
| 首页 | 保持现有分区；Mock 模式显示 `SYNTHETIC DATA / NOT LIVE DSBIT`；不得生成虚假 Ds Bit 推荐数据 |
| 产品列表 | 只显示通过发布策略的产品；无公开产品时显示空状态；Provider 故障与空结果严格区分 |
| 产品详情 | 未批准/歧义/不可用条目不得生成公开详情；正常条目可缺图、缺可选版本，显示占位而非伪造 |
| 搜索 | 支持现有 q/brand/category/package/stock/sort/cursor；异常时不得把“失败”显示成“0 个结果” |
| 分类 | 保留现有 slug 白名单；未知 slug 继续 404，不回退到全量产品 |
| 加工/加载 | 列表和详情提供必要 loading；避免重复请求造成元数据与页面状态不一致 |
| 错误 | 通用可恢复提示、重试、回首页/RFQ；不显示 SQL、Token、内部路径、上游响应体 |
| 404 | 仅“确认无可公开条目”使用 notFound；认证失败、超时、协议错误不得伪装成 404 |
| SEO | 搜索继续 noindex；错误/不可用/未批准内容不得进入 sitemap、canonical 或 JSON-LD |
| 响应式/可访问性 | 复用现有布局；键盘可操作、表单有 label、状态不只靠颜色、图片有 alt、360/768/1280 宽度人工检查 |

### 4.2 前端文件边界

- 组件和页面只 import `@/lib/api/types` 或 Morrishk ProductView 类型。
- Ds Bit 原始字段结构、Bearer Token、`document_id` 查询细节不得进入 React 组件。
- 新增 `SyntheticDataNotice` 等小型展示组件，不引入新 UI 框架。
- 新增文案必须同时覆盖 `en/de/ja/es/id`。
- `schema.d.ts` 只能通过 `pnpm types:api` 再生成，不手改。
- 现有 mock catalog 可保留，但须明确是站点演示数据；新增 Ds Bit 身份场景使用 `SYNTH-` 标识的专用 fixtures。

## 5. 产品展示数据模型与字段映射

### 5.1 模型分层

实施须定义以下逻辑对象，禁止用单个数组同时承担所有职责：

1. `DsBitProductReadResponse`：仅用于契约说明和 synthetic fixture 的 v4 数据结构；本轮不创建生产 HTTP Client。
2. `DsBitIdentitySnapshot`：经校验的身份与文档元数据快照。
3. `MorrishkDisplayData`：描述、图片、分类、库存、价格、文档等自有展示数据。
4. `ProductView`：面向应用的聚合视图，可映射为现有 `ModelSummary/ModelDetail`。
5. `ProductDataSourceMetadata`：provider、synthetic、fetched_at、mapping_version、cache 元数据。

### 5.2 映射与展示规则

| 上游/本地字段 | 处理 |
|---|---|
| `uid/pbk1` | 原样 nullable 保存；只有两个身份维度均 CONFIRMED 且值非空才可作为已确认身份引用 |
| `brand` | 保存为 brand_text；Morrishk `BrandRef.id/slug` 由自有品牌展示映射生成，不能伪称上游字段 |
| `mpn` | 原样保存；前端仍只 URL 编码，不归一化 |
| `identity_status` | 两个维度分别保存；不得合并成单一枚举 |
| `document_id` | 用于单读和投影关联，不作为产品身份或公开路由的默认依据 |
| `document_version=null` | 保留字段，显示“版本未提供” |
| `normalizer_version` | 仅作来源元数据，不当作产品版本 |
| `lifecycle_status` | 不创建、不推断；ACTIVE 发布来源待 Owner 决定 |
| `description/image_url/category/stock/price/params/documents` | 只能来自 Morrishk Display Data 或其他获批来源 |
| `updated_at` | 上游未提供；只能记录 Morrishk `fetched_at`，不得冒充权威更新时间 |
| 现有 `status/Stock.lifecycle` | 继续服务原网站展示语义，不与 DsBit 状态互换 |

公开 `ProductView.status` 由 Morrishk Display Data 提供：synthetic 正常商品为 `active`，纯询价商品为 `inquiry_only`；`draft` 不得公开。这里的 `active` 只是合成展示字段，**不是 Ds Bit 的 ACTIVE**。该字段不是从 `CONFIRMED/PENDING` 映射而来，`Stock.lifecycle` 同样只来自 Morrishk 展示数据。

### 5.3 发布策略

本轮只实现两类策略：

- `IdentityAdmissibilityPolicy`：校验 synthetic 输入的身份技术条件。
- `SyntheticPublicationPolicy`：校验明确标记为 synthetic 的发布规则。

策略必须在 Repository/Service 边界执行，而不是只在 UI 隐藏：

1. 未知枚举、缺失字段、非法组合、`PENDING_BRAND`、`PENDING`、空 uid/pbk1、多文档歧义：禁止公开。
2. 待确认记录若确实需要人工处理，只能存在于不可公开的测试/审核 fixture；首期不新增公开审核队列。
3. 通过身份技术条件的 synthetic 产品，还必须通过当前 synthetic 发布规则；`active` 仅是 Display Data 字段，不代表 Ds Bit ACTIVE。
4. 本轮不实现真实产品发布策略、生命周期映射或真实产品公开权限；真实生产发布保持 `DISABLED`。
5. synthetic 发布规则被 Owner 接受后仅用于 Mock-first 开发验收，不能外推为真实 Ds Bit 发布批准。

## 6. 后端模块与数据访问架构

### 6.1 建议模块

以下是建议路径，实施分支确定后可调整命名，但职责不可合并：

| 模块 | 职责 |
|---|---|
| `web/api/index.php` + `config/api.php` | 独立 API 入口和配置，不加载旧站兜底 UrlRules；生产环境变量显式选择 debug |
| `controllers/api/v1/*` | 只处理 HTTP、参数校验、响应包和错误映射 |
| `service/products/ProductViewService` | 用例编排、发布策略、缓存和错误转换 |
| `service/products/ProductViewRepository` | 应用查询端口：公开详情、搜索、列表 |
| `service/products/MockProductViewRepository` | 合成数据实现，无数据库、无网络 |
| `service/products/ProjectionBackedProductRepository` | 将来基于 Morrishk 投影的实现；首期不接真实数据 |
| `service/products/ProductProjectionStore` | 投影存储端口；首期仅 synthetic in-memory 实现，数据库适配器另批 |
| `service/products/ProductMapper` | 上游 DTO → IdentitySnapshot → ProductView；不直接输出给页面 |
| `service/products/IdentityAdmissibilityPolicy` | synthetic 输入的身份技术条件校验 |
| `service/products/SyntheticPublicationPolicy` | synthetic 发布闸门；不建立真实产品发布规则 |
| `service/products/ProductCache` | 缓存端口；提供 Null/Array/File 适配，不引入新缓存服务 |
| `service/products/ProductLocator` | 将 MPN 等批准键解析为唯一公开条目；歧义 fail-closed |
| `service/products/ProviderErrorMapper` | Mock/fake Provider 错误映射与日志脱敏；不连接上游 |
| `service/dsbit/DsBitProductProvider` | 仅供将来替换的 Provider 抽象；本轮无网络实现 |
| `service/dsbit/DisabledDsBitProductProvider` | 选择 dsbit 时返回配置不可用；零 HTTP、零 Token、零外部 I/O |

本轮不得创建 `DsBitProductApiClient`、`ClientCredentialsTokenProvider` 或可连接真实 Ds Bit 的 HTTP Client；这些属于后续独立授权工作包。

### 6.2 唯一首期调用拓扑

```text
Browser → Next.js（RSC / Server Actions）→ Yii2 /api/v1
```

- 浏览器只访问 Next.js，不直接访问 Yii2 或 Ds Bit。
- `client.ts` 仅从 Next.js 服务端模块（RSC 页面、Server Actions 或 server-only 模块）导入；`"use client"` 组件不得直接 import `client.ts` 或向 Yii2 发请求。RFQ 继续通过现有 `app/[locale]/rfq/actions.ts` Server Action 调用 `createInquiry`。
- `API_BASE_URL` 只在 Next.js 服务端使用；本地默认 `http://127.0.0.1:8080/api/v1`，不得暴露为 `NEXT_PUBLIC_*`。
- 首期不开放 CORS，不要求浏览器直连 Yii2；生产 Nginx 分流/域名/证书不在本轮。
- `API_MODE=real` 表示 Next.js 服务端请求 Yii2，不表示浏览器直连 Yii2，更不表示连接真实 Ds Bit。
- OpenAPI、测试和运行手册统一使用 `/api/v1` 前缀。

### 6.3 配置开关

| 开关 | 位置/默认 | 行为 |
|---|---|---|
| `API_MODE` | 现有前端配置，默认 `mock` | 决定 Next.js 服务端使用内置 Mock 还是请求 Yii2；不表示浏览器直连或 Ds Bit 连接 |
| `PRODUCT_DATA_PROVIDER` | Yii2 服务端，默认 `mock` | 选择产品数据来源；不得暴露为 `NEXT_PUBLIC_*` |
| `MOCK_SCENARIO` | 仅 provider=mock 时有效，默认 `normal` | 由运行手册控制测试场景；不允许浏览器用户任意切换 |
| `DSBIT_PRODUCT_READ_ENABLED` | 默认且本轮固定为 `false` | 本轮任何试图启用的配置均失败；不提供真实连接开关 |
| `MORRISHK_DSBIT_*` | 本轮不读取、不配置 | 真实 base URL/token endpoint/issuer/client 配置留待独立授权工作包 |

`API_MODE=real + PRODUCT_DATA_PROVIDER=mock` 是首期完整前后端验收配置，调用拓扑固定为 `Browser → Next.js → Yii2 /api/v1`。`API_MODE=mock` 是前端独立验收配置。`PRODUCT_DATA_PROVIDER=dsbit` 在首期必须保持不可启用。

### 6.4 首期 HTTP 端点

OpenAPI `servers` 已含 `/api/v1`；下表同时给出外部完整路径，OpenAPI 相对路径、测试与运行手册必须一致：

| 完整端点 | OpenAPI 相对路径 | 首期行为 |
|---|---|---|
| `GET /api/v1/health` | `/health` | 无 DB、无上游依赖；返回版本及 mock/real 配置的非敏感摘要 |
| `GET /api/v1/home` | `/home` | 从 Mock Home Provider 返回现有 HomePayload；不调用 Ds Bit |
| `GET /api/v1/search` | `/search` | 只查 Mock/Projection 公开条目；失败返回 503 而非空列表 |
| `GET /api/v1/models/{mpn}` | `/models/{mpn}` | 返回公开 ProductView；未批准/歧义/不存在统一不可公开；Provider 故障返回 503 |
| `POST /api/v1/inquiries` | `/inquiries` | 仅 deterministic synthetic Mock，保持现有 RFQ 不回归；不持久化、不发送邮件、不形成真实商机 |

`/api/v1/models` 批量、`/api/v1/suggest`、`/api/v1/categories/{slug}` 聚合、`/api/v1/inquiries/{leadNo}`、真实询盘持久化不在首期。现有前端未使用这些端点，不得为“接口完整”扩大实现。

## 7. Mock 数据设计与验收要求

所有 Ds Bit 场景使用 `SYNTH-` 前缀、固定 ID、固定时间；不得使用真实客户、真实 PDF、真实证据或可识别生亂数据。

| ID | 场景 | Fixture 要求 | 预期公开结果 |
|---|---|---|---|
| SYN-001 | 正常双确认 | brand/mpn 均 CONFIRMED，uid/pbk1 非空，完整展示字段 | 可出现在列表/详情/搜索 |
| SYN-002 | 双待确认 | PENDING_BRAND + PENDING，uid/pbk1=null | 不公开；通用无结果 |
| SYN-003 | 品牌待确认 | PENDING_BRAND + CONFIRMED，uid/pbk1=null | 不公开 |
| SYN-004 | MPN 待确认 | CONFIRMED + PENDING，uid/pbk1=null | 不公开 |
| SYN-005 | 可选字段缺失 | document_version=null、image_url=null、package=null | 若 synthetic 发布策略允许，正常展示占位，不省略版本字段 |
| SYN-006 | 无产品 | 空结果集 | 空状态，不是 Provider 错误 |
| SYN-007 | Provider 超时 | 模拟连接/读取超时 | 有界重试后 503；不泄露 URL/文档 ID |
| SYN-008 | 认证失败 | 401 MISSING_CREDENTIALS / INVALID_TOKEN | 不重试、503、告警；不回退 Mock |
| SYN-009 | 权限/资源拒绝 | 403(a)/(b) | 不区分对外资源存在性；不重试 |
| SYN-010 | 服务/协议异常 | 空体 500、非法 JSON、额外/缺失字段 | ProviderUnavailable/ProtocolError；不展示部分数据 |
| SYN-011 | 非法身份组合 | 待确认但 uid/pbk1 非空 | 映射前拒绝并记录安全事件，不缓存 |
| SYN-012 | 多文档同 MPN | 两个候选 document_id | 未裁定前 fail-closed，不随机选记录 |
| SYN-013 | 正常询盘 Mock | 固定 Idempotency-Key | 返回 deterministic synthetic lead_no；无邮件/数据库副作用 |

Mock Provider 必须让正常用户 API 只能看到允许公开的数据；待确认 fixtures 仅供单元/功能测试证明“无法泄漏”，不得增加公开调试接口。

## 8. Ds Bit 对接边界与后续预留（R1）

**本节是授权边界，不是 Client/Token Provider 实现任务。**本轮仅实现 Provider 抽象、禁用保护和内存 fake 测试；不连接真实 Ds Bit。

### 8.1 本轮允许实现

- `DsBitProductProvider`：仅供将来替换的接口定义，不绑定具体 HTTP/Token 实现。
- `DisabledDsBitProductProvider`：选择 dsbit 时返回 Provider 未配置/不可用；零 HTTP、零 Token、零外部 I/O。
- `FakeDsBitProductProvider`：只存在于测试目录，使用静态 synthetic fixtures，与 Mock Repository 运行同一套 ProductViewRepository 契约测试。
- synthetic v4 数据结构可用于身份映射和发布过滤测试，但不得用于发起真实网络请求。

### 8.2 本轮明确不实现

- `DsBitProductApiClient` 或任何可连接真实 Ds Bit 的生产 HTTP Client。
- `TokenProvider`（接口或实现）、`ClientCredentialsTokenProvider`、Token 获取、刷新、吊销、跨进程缓存或真实凭证读取。
- Keycloak/AS 配置、Guzzle 新用法、真实 token endpoint、真实连接测试或重定向处理。
- list/search/batch/write/evidence 以及任何“临时可用”的隐藏真实调用开关。

以上全部属于后续独立授权工作包，不得以“骨架”“预留”或 fake 测试名义提前落地。

### 8.3 后续真实工作包约束（仅记录，不实施）

- 真实 Client 只支持 `GET /product/read/{document_id}`，按 v4 解析 200/400/401/403，并校验身份空值约束；404/422/500 不虚构结构。
- Token 只从服务端 secret 配置读取，scope 仅 `product.read`；Token 获取、刷新、缓存、吊销和跨进程存储均需单独设计与授权。
- 未来真实 Token 请求同样受单一外层 deadline 约束：Token 获取超时与重试必须与业务读取共享总预算，不得各自重置或嵌套叠加突破总预算；具体数值在真实工作包中批准。
- 真实缓存 TTL、stale-if-error、刷新与撤销策略待 OD-MSF-07 决定；本轮 Mock 数据固定，不依赖当前时间。
- 真实 HTTP 的 TLS、SSRF、重定向、网络白名单和依赖变更必须先通过安全评审；本轮不执行这些实现。

### 8.4 fake 测试的总超时预算

以下数值仅用于 fake 接口测试，防止未来嵌套请求突破预算；不得据此实现真实 Token 逻辑：

- fake Token 获取**只存在于测试代码**中作为模拟预算消耗步骤（内存 fake 回调 + 可控时钟/计时桩）；生产代码不创建 `TokenProvider` 接口或类，也不需要启动 HTTP/token server。
- 保留 Next.js 服务端到 Yii2 的 8000ms 总预算；Yii2 单请求总预算不超过 5000ms。
- **fake Token 获取：**单独 **1 次**，单次超时 500ms，**不独立重试**；该步骤**不计入**下方 fake 业务读取的尝试次数上限。
- **fake 业务读取：**单次总超时 2000ms，**最多 2 次尝试**（即最多 1 次原始尝试 + 1 次重试）；仅在允许重试的瞬时故障下，于第 2 次尝试前退避 200ms。
- **共享 deadline：**Token 模拟步骤与业务读取共用同一个 **5000ms** deadline，不各自重置预算。全部步骤跑满且含 1 次退避的最坏耗时为 `500ms + 200ms + 2×2000ms = 4700ms ≤ 5000ms`。
- **预算不足即停止：**启动任何下一次操作（包括第 2 次业务读取尝试）前必须检查剩余预算与退避开销；总预算不足时不启动下一次操作，直接按超时/预算耗尽处理。
- **不重试情形：**400/401/403、非法 JSON、身份校验失败、配置错误不重试（此时业务读取只尝试 1 次）；POST `/inquiries` 不在本规则内自动重试。

### 8.5 Correlation ID 与日志

- Yii2 每响应生成自己的 `request_id` 并回填 `X-Request-Id`；Next.js 服务端保留并记录该关联。
- synthetic fixtures 可模拟 Ds Bit `error.correlation_id`，用于验证日志关联；真实上游没有定义入站关联头，不能自行宣称支持。
- 日志允许：时间、路由、状态、耗时、provider、cache status、request_id、correlation_id、脱敏错误类别。
- 日志禁止：Token、client_secret、完整 URL、原始响应体、SQL、完整文档 ID、内部堆栈给浏览器、完整个人信息。
- 浏览器只收到通用错误与 Morrishk request_id，不收到上游挑战头或内部诊断。

## 9. 错误处理、缓存与安全要求

| 情形 | 对外行为 | 内部行为 |
|---|---|---|
| 空结果 | 正常空状态 | 不写错误日志 |
| 未批准/歧义/不可公开 | 通用无结果或不可用 | 记录策略拒绝类别，不泄露资源存在性 |
| Provider 超时/认证失败/权限失败/服务异常 | HTTP 503 + 统一 ErrorEnvelope；页面显示可恢复错误 | 告警和 request/correlation 关联；不返回上游原始细节 |
| 真实 Provider 配置不全 | 明确配置错误或 503；禁止静默 Mock | 启动/请求时 fail-closed，具体时点由实现设计审查确定 |
| 参数非法 | 现有 400 字段级错误 | 不调用上游 |
| 缓存过期且刷新失败 | 不公开旧数据；返回不可用 | 记录刷新失败，禁止把 stale 当 fresh |
| SQL/文件系统异常 | 通用 500/503 | 详情只进受控服务端日志 |

安全补充：

- 首期唯一拓扑为 `Browser → Next.js → Yii2 /api/v1`；前台公开 API 不新增登录，不接收浏览器传入的 Ds Bit Token。
- 不新增 CORS；浏览器不直接访问 Yii2 或 Ds Bit。`API_BASE_URL` 和 Provider 配置仅在服务端。
- 不记录真实询盘个人数据；首期 RFQ Mock 不发送邮件。
- 本轮不创建真实 HTTP Client；未来真实连接的 TLS、SSRF、重定向和网段限制另走安全评审。
- `document_id`、内部异常和上游响应不得通过 `debug` 页面暴露。
- `.env.example` 只能放占位符；真实 `.env`/secret 不进 Git。

## 10. 任务拆分、交付物与实施顺序

所有工作项均为**建议任务**，只有 Owner 接受本工单并另行授予实施授权后才能开始。建议按 WP-00 → WP-01 → WP-02/03 → WP-04 → WP-05 → WP-06 → WP-07 → WP-08 顺序执行；任一契约或授权缺口出现时暂停对应工作项。

### WP-00：实施基线与契约增量

- 目标：固定应用 HEAD、v4 契约、依赖和 API 增量。
- 交付物：实施分支基线记录、OpenAPI 增量、数据字典、**synthetic 发布策略版本**、依赖清单。
- 验收：不修改现有 v1 字段语义；仅新增可选字段和错误响应；破坏性变更立即停止并提交 v2 决策；不建立真实 ACTIVE 发布规则。
- 禁止：在本任务规划阶段执行；不得借契约修改引入 lifecycle_status 或真实产品公开权限。

### WP-01：Yii2 独立 API 入口与请求管道

- 目标：建立 `/api/v1` 和统一 request/error 管道，固定 `Browser → Next.js → Yii2 /api/v1` 拓扑。
- 建议文件：`web/api/index.php`、`config/api.php`、`config/api-test.php`、`controllers/api/v1/*`、请求行为类。`api-test` 不得注册 db 组件，使用 ArrayCache/文件或空邮件传输，防止仅加载测试配置即触库。
- 交付物：入口、`/api/v1/health`、`/api/v1/home`、`/api/v1/search`、`/api/v1/models/{mpn}`、`/api/v1/inquiries` Mock 控制器、request_id、ErrorEnvelope、路由测试。
- 验收：旧站兜底规则不影响 `/api`；浏览器不直接访问 Yii2；前台 API 不加载旧后台登录；`/admin` 不被 Next middleware 捕获；PHP 7.4 兼容。
- 限制：不改生产 web 入口、不部署 nginx、不改数据库、不配置浏览器直连或 CORS。

### WP-02：ProductView 端口与身份映射

- 目标：实现 Repository、Mapper、`IdentityAdmissibilityPolicy`、`SyntheticPublicationPolicy`、ProductLocator。
- 交付物：应用接口、IdentitySnapshot、DisplayData、ProductView、数据字典、映射测试。
- 验收：页面不接触上游 DTO；双待确认/品牌待确认/MPN 待确认均不公开；document_version=null 保留；多文档歧义 fail-closed。
- 限制：只实现 synthetic 发布策略；`active` 不是 Ds Bit ACTIVE；不建立真实产品发布规则、生命周期映射或真实公开权限。

### WP-03：Mock Provider 与合成数据闭环

- 目标：提供无 DB、无网络的完整后端数据。
- 交付物：MockProductViewRepository、Mock Inquiry、SYN-001～SYN-013 fixtures、场景选择配置、fixtures 校验。
- 验收：默认场景数据确定；未批准 fixture 可被测试直接访问但不能经公开 API 泄漏；所有响应 `data_source.synthetic=true`。
- 限制：不接真实数据、不随机生成、不依赖当前时间。

### WP-04：前端真实后端适配与页面状态

- 目标：让现有页面通过 `Browser → Next.js 服务端 → Yii2 Mock Provider` 完成闭环。
- 交付物：OpenAPI 生成类型、client.ts 错误扩展、服务端 API Base URL、合成数据提示、列表/详情/搜索状态、五语种文案、组件测试。
- 验收：浏览器不直接访问 Yii2；页面无 Ds Bit 原始结构依赖；错误与空结果可区分；RFQ synthetic Mock 不回归；loading/404/重试行为符合 §4。
- 限制：不重复开发页面，不新增 UI 框架，不把 Ds Bit Client 放入前端，不配置浏览器直连或 CORS。

### WP-05：缓存、异常、日志与安全

- 目标：实现有界超时、缓存、错误映射和脱敏日志。
- 交付物：ProductCache、错误类型、单飞刷新、日志字段白名单、缓存测试、安全测试。
- 验收：401/403/500/非法 JSON 不缓存；stale 不公开；无秘密/原始响应/SQL 泄漏；日志可通过 request/correlation ID 关联。
- 限制：不引入 Redis/ES，不开启真实第三方日志服务。

### WP-06：Ds Bit Provider 抽象与禁用保护

- 目标：仅验证将来的 Provider 可替换性和禁用保护；不实现真实 Client/Token Provider。
- 交付物：`DsBitProductProvider` 接口、`DisabledDsBitProductProvider`、仅测试目录使用的 `FakeDsBitProductProvider`、配置 fail-closed 测试、零外部 I/O 测试。
- 验收：选择 dsbit 时返回配置不可用；内存 fake Provider 与 Mock 通过同一 ProductViewRepository 契约测试；fake 预算测试符合 §8.4（fake Token 步骤仅在测试代码内模拟）；生产代码不存在 `DsBitProductApiClient`、`TokenProvider`、`ClientCredentialsTokenProvider` 或真实 HTTP/Token 调用。
- 限制：不创建真实凭证、不连接 Ds Bit/Keycloak、不实现 evidence/write/batch、不部署；真实 Client、Token 获取、刷新、缓存和连接测试全部另立授权工作包。

### WP-07：自动化测试与 CI 接入

- 目标：形成可重复的 Mock-only 验收。
- 交付物：PHP unit/functional tests、前端 Vitest 适配器/组件测试、静态边界扫描、CI 配置更新（如需）。
- 验收：默认测试无 DB/外网；依赖安装只在授权实施阶段按 lockfile 执行；测试报告与退出码可追溯。
- 限制：新增 Testing Library/Playwright 等依赖须另批；不得运行生产或真实 DsBit 集成测试。

### WP-08：人工验收与运行手册

- 目标：证明两种独立启动方式和异常体验。
- 交付物：环境模板、启动手册、人工验收记录、已知限制、交付 SHA256SUMS、Reviewer 交接包。
- 验收：完成 §11～§12；所有场景有截图或日志及 request_id；明确 Mock/Synthetic 标识。
- 限制：不包含生产发布、域名切换、真实联调或凭证操作。

## 11. 可执行验收标准

| # | 验收项 | 通过标准 |
|---|---|---|
| AC-01 | 前端 Mock 独立启动 | 无 Yii2/DB/Ds Bit 配置时，首页、列表、详情、搜索可用；无业务 API 外呼 |
| AC-02 | Yii2 Mock 闭环 | 固定 `Browser → Next.js → Yii2 /api/v1`；`API_MODE=real`、`PRODUCT_DATA_PROVIDER=mock` 时四个既有端点可用；浏览器不直连 Yii2，无 DB/Ds Bit 连接 |
| AC-03 | 工具链 | Node 22.22.2、pnpm 9.12.0 下 typecheck/test/build 通过 |
| AC-04 | PHP 兼容 | 新增 PHP 文件通过 7.4 语法检查；Mock-only Codeception 通过 |
| AC-05 | 正常闭环 | SYN-001 从首页/列表进入详情并可被搜索，URL/MPN 特殊字符处理正确 |
| AC-06 | 发布过滤 | SYN-002/003/004 不出现在任何公开 API、页面（含首页嵌套条目）、sitemap、JSON-LD 或公开缓存 |
| AC-07 | 非法身份组合 | SYN-011 被拒绝，不能形成 ProductView |
| AC-08 | 多文档安全 | SYN-012 在规则未决前不可随机选记录 |
| AC-09 | 可选字段 | document_version=null 保留；缺图/缺包显示占位，不伪造 |
| AC-10 | 空结果 | SYN-006 显示空状态，不显示 Provider 错误 |
| AC-11 | Provider 异常 | SYN-007～010 显示可恢复错误；API 为 503 ErrorEnvelope，不伪装空结果 |
| AC-12 | 替换能力 | Mock 与仅测试目录的内存 Fake Provider 通过同一 ProductViewRepository 契约测试；无 HTTP/Token 实现 |
| AC-13 | 前端解耦 | 组件无 Ds Bit Client/上游 DTO/Token 引用；只依赖 Morrishk 类型；浏览器不直接访问 Yii2 |
| AC-14 | 配置安全 | 选择 dsbit Provider 时明确失败，不静默回退 Mock；生产代码不存在真实 HTTP Client、TokenProvider/ClientCredentials 实现 |
| AC-15 | fake 超时/重试 | fake Token 单独 1 次（500ms，不独立重试，仅测试内模拟，不计入业务读取次数）；fake 业务读取最多 2 次（2000ms/次，第 2 次前退避 200ms）；二者共享同一 5000ms deadline（最坏 500+200+2×2000=4700ms），剩余总预算不足时不启动下一次操作；400/401/403/非法响应不重试 |
| AC-16 | 缓存安全 | 异常和未批准记录不缓存；刷新失败不公开 stale 数据 |
| AC-17 | 日志关联 | 每个错误有 request_id；synthetic correlation_id 可关联；敏感值零泄漏 |
| AC-18 | 凭证边界 | 浏览器响应、Git、日志、测试快照不含 secret/token；无真实凭证创建 |
| AC-19 | 既有功能 | 五语种、RFQ synthetic Mock、后台登录代码未被破坏；搜索 noindex 保持 |
| AC-20 | 人工体验 | 360/768/1280 宽度、键盘操作、loading/error/empty 状态通过并留证据 |
| AC-21 | 真实联调禁止 | 全过程无 Ds Bit/Keycloak/生产连接；DsBit Provider 仍禁用 |
| AC-22 | 交付追溯 | 固定 commit、文件清单、测试输出、SHA256SUMS、未决事项齐全 |

## 12. 测试范围与预期结果

### 12.1 自动测试（实施后执行，本轮未执行）

- **映射单测：**双确认、双待确认、单维待确认、null uid/pbk1、非法非空身份、未知枚举、document_version=null、缺可选展示字段。
- **发布策略测试：**对 list/detail/search/sitemap/JSON-LD 各入口分别断言未批准数据不可见。
- **Repository 契约测试：**同一套测试运行 Mock 与仅测试目录的内存 Fake Provider。
- **HTTP 契约测试：**Envelope/ErrorEnvelope、request_id、503、404、400、request_id 响应头；统一 `/api/v1` 路径。
- **禁用保护测试：**选择 dsbit 时零外部 I/O 并返回配置不可用；fake Token（单独 1 次）与 fake 业务读取（最多 2 次）共享 5000ms deadline 的预算测试符合 §8.4。
- **静态越界扫描：**生产代码不得出现 `DsBitProductApiClient`、`ClientCredentialsTokenProvider`、`TokenProvider` 生产实现、真实 Token 获取/刷新或新增 Guzzle 调用；组件不得 import Ds Bit Client/DTO；`"use client"` 文件不得 import `client.ts`。
- **缓存测试：**TTL、并发单飞、异常不缓存、stale 不公开。
- **前端测试：**ApiError 分类、状态组件、合成标识、五语种 key 完整性、特殊 MPN URL、Next 服务端请求 Yii2 而非浏览器直连。
- **构建测试：**`pnpm typecheck && pnpm test && pnpm build`；PHP 7.4 lint 和 Mock-only Codeception。

现有 DatabaseTest、MigrationTest、Docker 集成测试不属于默认 Mock-only 验收；需单独数据库授权后执行。

### 12.2 人工验收

1. 前端 Mock 模式逐页检查首页、列表、详情、搜索、分类、空结果和合成标识。
2. 通过 `Browser → Next.js → Yii2 Mock` 重复上述检查，确认浏览器没有直接请求 Yii2，并核对响应 `data_source` 与 request_id。
3. 切换 MOCK_SCENARIO 为 timeout/auth/forbidden/malformed，验证错误、重试、日志和恢复。
4. 用 SYN-002/003/004 的 MPN 直接请求详情和搜索，确认不能公开。
5. 检查 sitemap、robots、canonical、JSON-LD、页面源码和网络响应，确认无未批准或内部数据。
6. 检查 RFQ synthetic Mock、旧后台登录代码未受影响；不进行真实邮件或真实询盘。
7. 记录浏览器宽度、键盘路径、控制台/服务端日志、request_id 和测试环境；不在截图中包含秘密。

## 13. 技术风险、依赖与待决问题

| 风险/依赖 | 影响 | 处置 |
|---|---|---|
| 发布 ACTIVE 来源缺失 | 真实产品不能安全公开 | 真实发布保持 DISABLED；Owner 决策前仅 synthetic |
| 单读无列表/搜索 | 无法形成真实目录 | 首期只用 Mock/Projection；投影填充另批 |
| MPN 多文档歧义 | 详情可能选错产品 | ProductLocator fail-closed；选择规则待决 |
| 展示字段无来源 | 真实详情不完整 | Owner 决定 Display Data 权威来源 |
| PHP 7.4 与现代依赖 | 实现可能不兼容 | 语法 lint；禁止擅升运行时或引依赖 |
| v1 契约变更 | 可能破坏现有类型/页面 | 仅增量可选字段；破坏性变更升版评审 |
| 缓存旧状态 | 待确认或撤销记录可能继续公开 | 默认无 stale、短 TTL、异常不缓存 |
| token/真实 Client 超出本轮 | 授权范围混淆或提前联调 | 本轮只保留抽象/禁用/内存 fake；真实 Client、Token 获取/刷新/缓存和连接测试另立工作包 |
| Guzzle 仅传递依赖 | 直接使用可维护性不足或提前引入真实 Client | 本轮不新增 Guzzle 调用或依赖声明；后续真实 HTTP Client 工作包再做依赖审查 |
| 新 E2E/UI 测试依赖 | lockfile/供应链变化 | 优先现有栈；新增需 Owner 批准 |
| 生产 OD-01～OD-11 未决 | 生产兼容与发布不可推断 | 首期不触生产；生产另批 |

需 Owner 决定的详细清单见 `REVIEW_NOTES.md`。任何待决项被实施代码“自行假定”时，应暂停对应 WP。

## 14. 不在首期范围内

- 真实 Ds Bit、Keycloak、生产/预发连接或真实凭证。
- 生产 `DsBitProductApiClient`、真实 HTTP Client、`TokenProvider`/`ClientCredentialsTokenProvider`、Token 获取/刷新/吊销/跨进程缓存及真实连接测试（全部另立独立授权工作包）。
- 真实产品发布策略、D-21 ACTIVE 生命周期映射或真实产品公开权限（本轮仅 `IdentityAdmissibilityPolicy` + `SyntheticPublicationPolicy`）。
- `evidence.read`、原始证据、截图、批量、列表、写入 API 或 API Gateway。
- 真实产品同步、搜索索引填充、真实数据导入。
- 生产数据库 DDL、迁移、读写、备份或服务重启。
- 真实询盘持久化、邮件、CRM、后台 RBAC 改造。
- 新登录、前台用户系统、第三方组件库、移动 App。
- 生产 nginx/FPM 配置、部署、DNS、TLS、域名切换、发布。
- lifecycle_status 枚举创造、D-21 ACTIVE 的替代判断。
- 为通过验收而删除/覆盖既有脏工作树、测试或历史证据。

## 15. 后续真实 API 联调准入条件

真实联调是独立工作包，至少满足：

1. Owner 单独授权固定环境、窗口、代码 commit、合成数据、允许路径和停止条件。
2. v4 契约及后续增量冻结；Ds Bit 未提交改动已处置。
3. token endpoint/AS/issuer/JWKS、client 注册、凭证签发/保管/轮换决定。
4. 投影填充、多文档选择、Display Data、ACTIVE 发布依据决定。
5. 本工单的 Mock-only 与内存 fake 测试已通过验收；后续真实 Client/Token 工作包自身的 fake-server 测试在该工作包内另行实施和验收。
6. 非生产隔离环境、最小网络白名单、无生产数据和真实证据。
7. Reviewer 复核安全、缓存、日志、错误和防枚举测试。
8. 联调结果提交 Owner；不得自动转入生产部署。

## 16. 后续生产部署的独立授权条件

即使开发验收和真实联调通过，生产部署仍需另行书面授权，至少包括：

- 固定发布 commit、配置清单、数据库/投影变更与回滚包。
- 生产 PHP/MySQL 兼容性、迁移与备份验证；OD-01～OD-11 相关决策完成。
- 凭证保管、最小权限、审计、告警、runbook 和应急撤销。
- 缓存 TTL/刷新/撤销、监控、容量与限流策略批准。
- 维护窗口、发布人、验收人、回滚触发条件和停止条件。
- 不包含在本次 Planning Only 或本工单草案中的任何默示授权。

## 17. 交付与状态

实施完成后应形成：源码变更清单、契约与数据字典、测试代码和结果、两种启动手册、人工验收记录、风险/待决清单、固定 commit、SHA256SUMS 和 Reviewer 交接包。

```text
WO-MORRISHK-SITE-FOUNDATION-01: DRAFT_PENDING_OWNER_ACCEPTANCE
PLANNING_DELIVERY: DRAFT_PREPARED
OWNER_ACCEPTANCE: PENDING
DEVELOPMENT_STARTED: NO
DEVELOPMENT_ACCEPTANCE: PENDING
IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
DSBIT_LIVE_INTEGRATION: NOT_AUTHORIZED
PRODUCTION_DEPLOYMENT: NOT_AUTHORIZED
```
