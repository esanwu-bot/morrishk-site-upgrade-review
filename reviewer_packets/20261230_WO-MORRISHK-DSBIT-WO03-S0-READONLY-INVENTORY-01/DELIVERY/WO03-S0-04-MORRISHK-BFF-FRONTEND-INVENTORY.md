# WO03-S0-04 — Morrishk BFF 与前台只读盘点

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO03-S0-04-MORRISHK-BFF-FRONTEND-INVENTORY.md` |
| 执行工单 | `WO-MORRISHK-DSBIT-WO03-S0`（只读技术盘点） |
| 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（仅 S0；Morrishk 源码修改仍 `NOT_GRANTED`） |
| 判断基准 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39` |
| 检查日期 | 2026-12-30（Asia/Shanghai） |
| 检查环境 | Morrishk foundation `E:\workspace\独立站\morrishk-site-foundation-wt` @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78`（分支 `feat/20261229-wo-morrishk-admin-02-stage2c-product-write`，有既有未提交/未跟踪项，未触碰）；rev1 `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` @ `0146cee49adb88cf6cff203b5e8629358ea079a5`（分支 `feat/wo-web-product-query-local-01-rev1`，clean） |
| 结论性质 | 事实盘点；不选择 D-15 分支、不合并、不修改代码 |

## 1. Morrishk foundation BFF 路由与 Provider 清单

### 1.1 `/api/v1` 前台 BFF（Yii2，foundation）

`config/api.php` 路由（strict parsing，5 条既有公开路由）：

| Method / Path | 控制器 action | 现状 |
|---|---|---|
| `GET health` | `health/index` | 健康检查 |
| `GET home` | `home/index` | 首页分区，Mock 仓储 |
| `GET search` | `search/index` | 产品搜索，Mock 仓储/合成投影 |
| `GET models/<mpn:.+>` | `model/view` | 型号详情，Mock 仓储 |
| `POST inquiries` | `inquiry/create` | 询价，Mock 缓存存储 |

对应控制器：`controllers/api/v1/{BaseApiController,HealthController,HomeController,SearchController,ModelController,InquiryController}.php`。**foundation 无 `ProductQueryController`、无 `/products` 路由**。

### 1.2 Provider 抽象与装配（foundation）

- 端口：`service/dsbit/DsBitProductProvider.php` 仅定义 `readByDocumentId(string $documentId): array`，注释明确这是“未来 Ds Bit 单文档读取能力”（v4 语义），不绑定 HTTP 传输。
- 唯一实现：`DisabledDsBitProductProvider` 零 I/O，构造不持 HTTP 客户端、不读上游地址/凭据，调用即抛 `ProviderConfigException`。
- `ProductServiceFactory::create()`：`productDataProvider` 默认 `mock`；`dsbitReadEnabledFlag` 默认 `false`。当 `provider != 'mock'` 或 `DSBIT_PRODUCT_READ_ENABLED` 为真时，不构造 Mock 仓储替代，而是创建 `ProductViewService(..., providerBlocked=true)` + `NullProductCache`，在任何缓存读取前 fail-closed 抛 `ProviderConfigException`，绝不回退 Mock 缓存。
- 没有真实 Ds Bit HTTP Provider、没有 OAuth token client、没有 Ds Bit 调用配置入口。
- 仓库存在产品缓存/投影适配层（`ProductCache`、`FileProductCache`、`ProjectionBackedProductRepository`、`ProductMapper`），但当前只接 `MockProductViewRepository`。

### 1.3 `/api/admin` Admin BFF（foundation）

`config/admin-api.php` 独立管理 API（Yii2 Session Cookie + CSRF，管理员/写权限白名单）：

| Method / Path | 控制器 action |
|---|---|
| `GET health` | `health/index` |
| `GET auth/csrf` | `admin-auth/csrf` |
| `POST auth/login` | `admin-auth/login` |
| `GET auth/me` | `admin-auth/me` |
| `POST auth/logout` | `admin-auth/logout` |
| `GET products/form-options` | `product/form-options` |
| `POST products` | `product/create` |
| `GET products` | `product/index` |
| `GET products/<id>` | `product/view` |
| `PATCH products/<id>` | `product/update` |

- 独立入口 `web/admin-api/index.php`、独立 Session Cookie `MORRISHK_ADMIN_SESSID`、CSRF Header `X-CSRF-Token`、默认拒绝的管理员白名单。
- 这是 Morrishk 本地产品管理 API，依赖本地 MySQL `morrishk_admin_test`（模板），**不调用 Ds Bit，不持服务端 OAuth Client**，与 WO-03 目标中的“Admin BFF 调 API-04 `include_history=true`”不是同一能力，属于未来需新增的服务端调用主体。

## 2. 前台产品查询入口与数据消费方式（foundation）

调用链（静态代码）：

```
浏览器 GET /[locale]/search 或 /[locale]/products/[mpn]
  → Next.js 服务端 RSC 页面（frontend/src/app/[locale]/...）
  → frontend/src/lib/api/client.ts（仅服务端可导入，API_BASE_URL 不暴露为 NEXT_PUBLIC_*，不向浏览器开放 CORS）
  → API_MODE=mock：返回本地 contract mock；API_MODE=real：fetch `${API_BASE_URL}/search` 或 `/models/{mpn}`
  → Yii2 BFF /api/v1/search 或 /api/v1/models/{mpn}
  → ProductViewService（cache TTL 60s、单飞刷新、异常不写缓存、无 stale-if-error）
  → MockProductViewRepository（唯一可用仓储；真实 Provider fail-closed）
```

- `frontend/src/lib/api/client.ts`：`API_MODE` 仅当环境变量等于 `real` 时为 real，否则 mock；`BASE_URL` 默认 `http://127.0.0.1:8080/api/v1`；超时 `API_TIMEOUT_MS` 默认 8000ms；服务端 `fetch` 带 `next:{revalidate}`：`/search` 60 秒、`/models` 600 秒、`/home` 300 秒。
- 搜索页/型号页消费 `SearchResponse`、`ModelDetail` 以及 `data_source` 元数据；foundation 的产品展示基于合成 Mock，不存在从 Ds Bit 获取的真实产品/文档/版本数据。
- 现有详情展示能力：型号详情以 MPN 路径请求 `/models/{mpn}`，响应来自 Mock 合成目录；无 Ds Bit `product_business_key` 路由参数，无 API-03 文档列表 DTO 或 API-04 版本历史 DTO，无 `include_history` 能力。
- Foundation 没有 `ProductQueryController`，前台没有 `/[locale]/product-finder` 新页面。

## 3. rev1 额外实现（与 foundation 分叉后的增量，仅盘点）

rev1 相对分叉点 `fd25ab5` 的独有改动：49 文件、+5155/-6，含：

- 新增 BFF 路由：`GET products/query` → `product-query/index`；`GET products/detail/<key:.+>` → `product-query/detail`（`config/api.php`）。
- 新增 `controllers/api/v1/ProductQueryController.php`，仅接收 `mpn`（必填）、`brand`、`limit`（1–50）、`cursor`；显式拒绝未知参数（含 `scenario/provider`）；查询服务 `assertMockProviderOnly()` 强制 `productDataProvider='mock'` 且 `dsbitReadEnabledFlag=false`，否则抛 `ProviderConfigException`。
- 新增 `service/products/query/*`：`ProductQueryProvider` 接口、`MockProductQueryProvider`、`MockProductQueryFixtures`、`ProductQueryService`、`ProductQueryMapper`、`ProductQueryValidationException`。
- 新增前台 `/[locale]/product-finder` 页面、Server Actions 与 `ProductFinder` 组件；`client.ts` 新增 `queryLocalProducts()`、`getLocalProductDetail()` 调 `/products/query`、`/products/detail/{businessKey}`，`revalidate: 0`。
- 数据来源仍为本地 Mock/Synthetic：`dataSourceMeta()` 返回 `provider=mock, synthetic=true, cache_status=bypass`；`ProductQueryService` 无真实 HTTP 调用。
- **与 R03 的关键冲突**：rev1 的 `ProductQueryService::PBK_PATTERN='/^pbk1_[0-9a-f]{64}$/'`，fixture 中 `product_business_key` 全部为 `pbk1_<64hex>`，并显示旧字段 `brand_key`、`summary`、`attributes`、`identity_state`、`documents[].ref/version/label/type`、`primary_doc_ref`。R03 D-02 已冻结为产品级 `prd_` + 26 位大写 Crockford Base32，且 D-01/C-01 要求只返回 Ds Bit 规范字段（无 `summary` 作为 `description`、无本地商业字段），D-02 明确与 v4 `pbk1` 分离。rev1 不能直接对接到 R03，只能作为前台产品查找器参考实现经 D-15 决策后改造。

## 4. 字段映射与冲突清单（现有/rev1 vs R03）

| R03 字段/语义 | foundation 现有 `/search`、`/models` | rev1 `/products/query`、`/products/detail` | 冲突/差距 |
|---|---|---|---|
| `product_business_key`（`prd_` + 26 Crockford） | 无此字段（按 MPN 查询） | `pbk1_<64hex>` | **格式与语义直接冲突**；不得兼容 `pbk1` 作为 R03 key |
| `product_label` | Mock 显示名/描述 | `summary` | `summary` 类似 description/本地描述，R03 C-01 排除 `description`；需映射为规范 `product_label` 或独立本地字段 |
| `brand` / `mpn` | 有 brand/mpn 展示 | `brand`、`mpn`、`brand_key` | `brand_key` 本地供应商/品牌键，不属于 R03 白名单；需本地保存不得返回 Ds Bit 字段 |
| `normalizer_version` | 无 | 无 | 缺失 |
| `identity_status`（两独立维度） | 无 | `identity_state` 字符串 | 单枚举/本地状态，不是 R03 对象 |
| `document_count` / `current_primary_document_id` | 无 | `documents_count`、`primary_doc_ref`（恒 null） | 计数可映射；主文档规则不同（rev1 不自动选主；R03 以 `current_primary_document_id` 与 PRIMARY 唯一性为准） |
| `updated_at` / `data_version` | 仅 `data_source.fetched_at` 等元数据 | 无 | 缺失 |
| `document_id` / `title` / `source_type` / `data_origin` / `synthetic_notice` / `relation_role` / `linked_at` | 无 API-03 文档列表 | 详情 `documents[].ref/version/label/type`，隐藏 `doc_id_internal` | rev1 文档字段不足以支持 R03 API-03/04；`doc_ref` 为合成参考，不得冒充 `document_id` |
| `version_id` / `document_version` / `is_current` / `version_state` / `is_archived` / `registered_at` / `updated_at` | 无 | `document_version` 仅字符串 `version`；无 version_id/state/archived | 需 API-04 独立模型与历史 Client 规则 |
| `include_history` | 无 | 无 | F-03 未实现 |
| 数据来源标识 | `data_source.provider=mock/synthetic=true` | `synthetic=true`、`data_origin='MOCK / SYNTHETIC'` | 与 R03 `data_origin/synthetic_notice` 枚举值不同；真实链路必须保留 Ds Bit 原值，不得改写 |

## 5. 服务端凭据、缓存与 Mode R 现状

| 项目 | 现状 | R03 影响 |
|---|---|---|
| 服务端凭据管理 | 无 Ds Bit 凭据、无 token 客户端；Admin BFF 仅 Session Cookie 与数据库本地密码模板 | 需 S3/S4 设计服务端 Secret 存储/轮换；不得把 Token/Secret 下发浏览器 |
| BFF 缓存 | `ProductViewService::CACHE_TTL_SECONDS=60`；`FileProductCache` + 文件锁单飞；只缓存成功结果；TTL 过期物理删除，无 stale-if-error；等待超时 5s、刷新预算 20s | 当前仅 Mock；若未来用于真实 Ds Bit，60s 超过 R03“短缓存 ≤30s”的上限，且需调用方隔离、授权/撤回/链接/版本变化立即失效；否则必须 Mode R `Cache-Control: private, no-store` |
| 前台 Next.js 缓存 | `revalidate`：search 60s、models 600s、home 300s | 真实 Ds Bit 链路不得沿用 600s 缓存；需改为 no-store 或符合 R03 的短缓存策略并隔离调用方 |
| Mode R 实现 | 未实现真实 Mode R；现为 Mock 内存/文件投影 + 前台 Mock | 需 S4 实施真实 BFF Provider 直读 Ds Bit v1，默认 no-store，不缓存 4xx/5xx/隐藏/越权 |
| 错误映射 | `ProviderErrorMapper`：Provider 异常统一 HTTP 503 + `code=50301`，固定 `Service temporarily unavailable`，类别保留在服务端映射，不向浏览器返回上游 challenge/correlation_id/URL/响应体/堆栈；日志只记白名单字段（含 `correlation_id`、route、provider、cache_status 等） | 与“不泄露上游信息/不伪装成功”方向一致；但目标是所有 Provider 异常都变 503，R03 需要区分/保留 `correlation_id` 以便调用方反馈，且 Ds Bit 403(a) 等不应被误映射成对外 503 丢失语义；S4 需设计 BFF 到浏览器的错误码映射与关联 ID |
| 超时/降级 | 前台 fetch 8s 超时；BFF 缓存单飞 5s 等待、20s 刷新预算；异常不写缓存 | 需与 Ds Bit 504/503 语义对齐；不得 Mock/空列表降级 |

## 6. 前台数据调用链图

### 6.1 Foundation 现状（仅 Mock/Synthetic）

```
Browser
  │ GET /[locale]/search?q=... or /[locale]/products/{mpn}
  ▼
Next.js RSC page (server-side only)
  │ lib/api/client.ts: API_MODE=mock -> local mock (no network)
  │                   API_MODE=real -> server fetch API_BASE_URL (default http://127.0.0.1:8080/api/v1)
  ▼
Yii2 /api/v1 BFF (strict routes: /search, /models/{mpn}, /home, /health, /inquiries)
  │ controllers -> ProductViewService (60s FileCache/single-flight)
  │              -> ProductServiceFactory
  │                   ├─ productDataProvider=mock & DSBIT_PRODUCT_READ_ENABLED=false -> MockProductViewRepository
  │                   └─ any other provider/flag true -> providerBlocked=true -> ProviderConfigException (fail-closed, no I/O)
  ▼
Mock/synthetic data only; data_source.provider=mock, synthetic=true
```

### 6.2 目标 R03 调用链（尚未实现，仅规划）

```
Browser → Next.js server → Morrishk Frontend BFF (Yii2, no-store/Mode R)
  → server OAuth Client Credentials (frontend Client, Secret server-side)
  → Ds Bit Business API v1 API-01/02/03/04 (product.catalog.read / product.document.read)
  → Ds Bit 受控只读投影（D-03 未选型，未授权实施）
  → 永不直连 Ds Bit DB / Admin 存储
```

Admin BFF 历史版本目标路径：Morrishk Admin BFF 独立服务端 Client（allowlist 登记）→ Ds Bit API-04 `include_history=true`；浏览器不得持 Client Secret/Token。当前无此实现。

## 7. 结论与差距

1. Foundation BFF 的 Provider 端口仍是 v4 单文档 `readByDocumentId`，只存在 `DisabledDsBitProductProvider`；真实 Ds Bit 调用能力为零，且非 mock 配置全部 fail-closed，安全边界符合当前阶段预期。
2. Foundation 前台只消费 `/search` 和 `/models/{mpn}` Mock/Synthetic 数据；无 `product_business_key`、无 API-03/04 DTO、无版本历史展示、无真实 Mode R。
3. rev1 新增了完整本地产品查找器 Demo，但其 `pbk1_...` 业务键和 DTO 字段与 R03 冻结格式/白名单冲突，不能未经改造作为 R03 实现。
4. 缓存策略若用于真实链路需重设计（60s BFF / 600s Next.js 均超出 R03 默认 no-store 或 ≤30s 短缓存规则）；错误映射需保留 Correlation/区分认证与依赖错误，不能全部折叠为 503 或暴露上游细节。
5. 本次未修改任何 Morrishk 源码、配置、环境变量或工作区脏项。
