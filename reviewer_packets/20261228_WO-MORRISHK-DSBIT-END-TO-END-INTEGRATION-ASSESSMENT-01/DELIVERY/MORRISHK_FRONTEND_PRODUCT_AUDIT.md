# MORRISHK_FRONTEND_PRODUCT_AUDIT — Morrishk 前台产品能力与数据来源审计

## 0. 评估基线与授权声明

- 工单：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`
- 评估日期：2026-12-28（UTC+8）
- 工单原文状态：`PROPOSED_NOT_APPROVED`。本评估依据 Owner 在会话中直接下发工单并要求执行；不将工单原文改写为 `APPROVED`，本报告也不构成后续实施、数据写入、批量导入、正式发布或部署授权。
- 本评估性质：**只读盘点**。未修改代码、数据库、OAuth/ACL/角色/Scope，未上传/导入 PDF，未启动 Parser Run，未推送远程，未创建 Mock 数据。

| 引用代号 | 仓库 / 目录 | 分支 | Commit | 说明 |
|---|---|---|---|---|
| `MR-REV1` | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | `feat/wo-web-product-query-local-01-rev1` | `0146cee49adb88cf6cff203b5e8629358ea079a5` | 当前最新本地产品查询 worktree；工作区干净。基线 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`。 |
| `MR-DOCS` | 同上 `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/` | 同上 | 同上 | 本地闭环报告、非冻结本地接口说明。 |
| `DSB-T3` | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/wo-admin-parser-run-review-01` | `a97fda181a38a502976a3ec544e56c78bbaff1d2` | Ds Bit Admin / Parser Run / Review 当前基线；工作区干净；R1 基线 `89259ba9388998f1360ad30240694439966dfea4`。 |
| `PARSER` | `E:\workspace\icpdf-extractor-stage-b1` | `feat/wo-stage-b1-single-pdf-e2e-20261227` | `55852f126d50971c67c42f0c2613ae585217adfd` | Stage B-1 固定基线；工作区干净。 |
| `REVIEW-HEAD` | `E:\workspace\独立站\morrishk-site-upgrade-review` | `review/20261127-f04-b5-v0-6` | `c3b6935e9cdc6008326e132580a7df536711217d` | 审核与设计材料基线；引用文件为 tracked 文件；工作区另有无关未提交/未跟踪项，本评估未改动。 |
| `CHAT-PREV` | `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\wo_admin_pg_startup_verify_20261228` | 非 Git 交付目录 | 不适用 | 上一工单 `WO-DSB-ADMIN-PG-STARTUP-AND-PRODUCT-MASTER-VERIFY-01` 的已验证交付与原始证据。 |

> 说明：本文中的 `provider: "mock"` 是代码和数据来源的事实标签，不是对系统能力的贬义判断；所有“可用”均区分“界面/代码可运行”“本地合成数据闭环”“已连接真实产品主档”三种口径。

## 1. 结论先行

1. **Next.js 新前台没有任何一条链路读取 Ds Bit 真实产品主档或 Evidence。** 现有 Mock 页面、本地 `product-finder` 闭环、Yii2 旧 `/api/v1` 均停留在 Mock/合成数据层；真实 Ds Bit Provider 在前端/后端装配中被显式禁用并 fail-closed。
2. **当前真实可用的是“本地合成数据产品查询闭环”**：`ProductFinder → Server Action → client.ts → 本地 Yii2 BFF /api/v1/products/query 与 /products/detail/<key> → ProductQueryService → MockProductQueryProvider`；它确实走了真实 HTTP/SSR/Server Action，但数据全部为 `MOCK / SYNTHETIC`，不是 Ds Bit PostgreSQL 数据。
3. **旧 Next 产品页面（`/products`、`/products/[mpn]`、`/search`）仍是旧契约 Mock 页面**：默认 `API_MODE=mock` 时直接读前端 TS Mock；`API_MODE=real` 时请求的 Yii2 旧 5 条 API 也由 `MockProductViewRepository` 提供模拟记录。页面仍显示价格、库存、价格阶梯等旧契约字段，与 `product-finder` 的 B1 纯询价新契约不是同一套产品语义。
4. **旧 Yii2 前台（`controllers/ProController.php` + `views/pro/*`）是现存旧站产品入口**：读取旧 MySQL `snsii_product*`，展示 `DataAttr`、`PriceNew`、`Pdf`、`Mid` 对应厂家/供应商信息；本评估未启动线上站点、未验证线上数据，不能把它当作 Ds Bit 产品主档已接入的证据。
5. **产品参数、Datasheet 来源与 Evidence 状态在 Morrishk 前台均未接入 Ds Bit 实体**：旧 Next 页面有参数表/资料面板，但只来自 Mock DTO；`product-finder` 只有中性 `attributes`、`documents` 引用与 `primary_doc_ref=null`，没有 Evidence、解析状态、Document/Version 标识或来源追溯。

## 2. 仓库与运行边界核实

| 核实项 | 事实 | 证据 |
|---|---|---|
| 当前最新产品查询 worktree | 分支 `feat/wo-web-product-query-local-01-rev1`，HEAD `0146cee49adb88cf6cff203b5e8629358ea079a5`，工作区干净 | `[MR-REV1: git rev-parse HEAD / branch --show-current / status --porcelain]` |
| 当前基线性质 | 该 rev1 分支基于 `WO-WEB-PRODUCT-QUERY-LOCAL-01`，其报告声明上游真实接入授权 `NOT_GRANTED`，WP-A 仍为 `BLOCKED / NOT_GRANTED` | `[MR-DOCS: docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/IMPLEMENTATION_REPORT.md:1-14]` |
| 主仓库旧检出 | `E:\workspace\独立站\morrishk-site` 当前检出旧分支 `phase2/runtime-api-readiness-20261125`（HEAD `ca9a561...`），不是最新产品查询代码基线 | 本次只读 `git` 检查；工作目录不用于本文代码行号引用 |
| Next.js 与 Yii2 关系 | 同一仓库内 `frontend/` 为 Next.js 前台；Yii2 根目录提供旧前台、`/api` 与 `/admin`；`/` 由 Next.js 承载的切换方案尚未实施 | `[MR-REV1: README.md §11.2（末尾部署边界说明）]` |
| 数据模式默认值 | `MODE = process.env.API_MODE === "real" ? "real" : "mock"`；`API_BASE_URL` 默认 `http://127.0.0.1:8080/api/v1` | `[MR-REV1: frontend/src/lib/api/client.ts:23-34]` |
| 环境模板 | `frontend/.env.example` 默认 `API_MODE=mock`，并注明 `real` 仅表示请求 Yii2，不表示连接真实 Ds Bit | `[MR-REV1: frontend/.env.example:5-12]` |

## 3. 前台产品相关页面与路由盘点

### 3.1 页面清单与数据来源

| 页面/路由 | 文件与实现位置 | 当前数据来源 | 可用状态与边界 | 证据 |
|---|---|---|---|---|
| 产品目录 `/products`（localized） | `frontend/src/app/[locale]/products/(catalog)/page.tsx` | `searchModelsResult({stock:"in_stock", limit:50, sort:"relevance"})` → mock 模式读 `lib/api/mock/search`/`catalog` | 页面可渲染、可展示分类与列表；数据为 Mock；仍以“in stock”筛选；错误时显示 `upstreamError` | `[MR-REV1: frontend/src/app/[locale]/products/(catalog)/page.tsx:6,51,65,85-93]` |
| 产品详情 `/products/[mpn]` | `frontend/src/app/[locale]/products/[mpn]/page.tsx` | `getModelResult(...)` → mock 模式读 `lib/api/mock/catalog` | 旧契约详情页：显示 StockStatusView、PriceLadder、SpecTable、AssetPanel、RoHS、document_version；非 Ds Bit 数据 | `[MR-REV1: frontend/src/app/[locale]/products/[mpn]/page.tsx:5,11-15,35,99,107-112,122,155,160,168]` |
| 搜索 `/search` | `frontend/src/app/[locale]/search/page.tsx` | `searchModelsResult(query)` → mock/search 或旧 Yii2 `/api/v1/search` | 支持价格、库存、封装筛选与分页；旧契约；旧 API 游标限定 `^synth:\d+$` | `[MR-REV1: frontend/src/app/[locale]/search/page.tsx:5,44-46,105-106,123-132]`；`[MR-REV1: controllers/api/v1/SearchController.php:104]` |
| 产品查询 `/product-finder` | `frontend/src/app/[locale]/product-finder/page.tsx`；`.../actions.ts`；`components/product-finder/ProductFinder.tsx` | Server Action → `client.ts` 的 `queryLocalProducts`/`getLocalProductDetail` → 本地 Yii2 BFF `/products/query`、`/products/detail/<key>` → `MockProductQueryProvider` | 新的本地合成闭环；真实 HTTP/SSR 可运行；数据 `MOCK / SYNTHETIC`；页面 `robots: noindex,nofollow`；无价格/库存展示 | `[MR-REV1: frontend/src/app/[locale]/product-finder/page.tsx:3-4,15,32-33]`；`[MR-REV1: frontend/src/lib/api/client.ts:282,350,410]`；`[MR-REV1: config/api.php:71-72,94-98]` |
| 旧 Yii2 前台产品页 | `controllers/ProController.php`（`actionIndex/actionList/actionSub/actionItem`），`views/pro/{index,list,sub,item}.php` | 旧 MySQL `snsii_product`、`snsii_product_search`、`snssii_product_category` 等 | 生产旧站入口；本评估未启动/未验证线上；非 Ds Bit 数据源 | `[MR-REV1: controllers/ProController.php:38,91,165,295,321-329,374]`；`[MR-REV1: views/pro/item.php:25-31,63,81-89,300,306,309]` |
| 旧 Yii2 询价车/单型号询价 | `controllers/CartController.php` 与旧 `ProController` 表单 | 旧 MySQL 购物车/询价逻辑；Next 新版询盘仍为 Mock | Next 新版 `createInquiry` 在 mock 模式调用 `mockCreateInquiry`，不落库、不发信 | `[MR-REV1: frontend/src/lib/api/client.ts:263-270]`；`[MR-REV1: README.md §11.2]` |

### 3.2 Next.js 页面与 DTO 细节

- 旧的 `/products/[mpn]` 使用 `ModelDetail`：参数为 `model.params`（`ParamGroup`），资料为 `AssetPanel model={model}`，价格/库存为 `PriceLadder`/`StockStatusView`；这说明旧页面是“完整目录/交易展示”模型，而不是 B1 纯询价模型。[MR-REV1: `frontend/src/app/[locale]/products/[mpn]/page.tsx:155-168`]
- `SpecTable` 把每组参数渲染成 `label / value / unit` 三列，且缺失时显示 `specEmpty`；单位为独立字段 `p.unit`，但只存在于旧 Mock DTO，不来自 Ds Bit Formal Parameter。[MR-REV1: `frontend/src/components/product/SpecTable.tsx:10-14,39-59`]
- `AssetPanel` 只渲染 `model.image_url` 与 `model.documents`；`documents` 有 `doc.url`、`doc.type`，没有 Evidence、解析状态、Parser Run、来源页/表定位或 SHA 校验引用；缺 PDF 时显示 `assetsPdfMissing`。[MR-REV1: `frontend/src/components/product/AssetPanel.tsx:20,41-45,55-68`]
- 新 `ProductFinder` 页面在顶部明确显示 `<SyntheticDataNotice />`，详情区对 `primaryDocRef === null` 做显式说明；列表与详情均带合成来源标识。[MR-REV1: `frontend/src/components/product-finder/ProductFinder.tsx:179,217-219,401`]
- 新 `ProductFinder` 的页面标题元数据设置 `robots: { index: false, follow: false }`，避免合成页被索引。[MR-REV1: `frontend/src/app/[locale]/product-finder/page.tsx:15]`]

## 4. 后台产品功能盘点（与前台共享模型部分）

> 本节的“后台”指 Morrishk 旧 Yii2 `modules/ejadmin` 与旧前台 `ProController` 共享数据模型的部分；独立后台详细审计见 `MORRISHK_ADMIN_PRODUCT_AUDIT.md`。Next.js 新前台没有独立后台工程实现。

### 4.1 旧 Yii2 后台产品管理的实际能力

| 功能 | 代码入口 | 实际行为 | 证据 |
|---|---|---|---|
| 产品列表/快速修改 | `modules/ejadmin/controllers/ProductController.php::actionIndex` | 列表与快速编辑；页面提交 `IsPut` 时按状态表渲染 | `[MR-REV1: modules/ejadmin/controllers/ProductController.php:32,70-71]` |
| 新增/编辑产品 | `actionAdd`、`actionEdit` | 写 `snsii_product`，并同步 `snsii_product_search`；`PartUrl=Str::getLinks(PartNumber)`，`Md5=md5(PartNumber)`；`actionAdd` 取 `SmallCat` 的父分类写入 `BigCat` | `[MR-REV1: modules/ejadmin/controllers/ProductController.php:90-114,172]` |
| 热门产品 | `actionHot`、`actionHotList` | 写 `snsii_product_hot` 并直接更新 `snsii_product.Quantity/UnitPrice` | `[MR-REV1: modules/ejadmin/controllers/ProductController.php:125-151,159]` |
| 产品模型字段 | `modules/ejadmin/models/SnSiiProduct.php` | 字段：`PartNumber、PartUrl、BigCat、SmallCat、Mid、Description、Quantity、InStock、UnitPrice、ImgId、PdfId、DataAttr、PriceNew、Md5、Image、Pdf、IsPut、Lifecycle、RoHS`；无 Brand、无结构化参数表、无 Evidence/文档版本字段 | `[MR-REV1: modules/ejadmin/models/SnSiiProduct.php:12-30,50-58]` |
| 参数与价格文本解析 | `SnSiiProduct::beforeSave` 附近 | `DataAttr`/`PriceNew` 含 `^`/`:` 时按行和分隔符解析并 `Json::encode` 保存；结果只是键值文本 JSON，不是 Formal Parameter 数据模型 | `[MR-REV1: modules/ejadmin/models/SnSiiProduct.php:68-95]` |
| 产品 PDF 字段 | `views/product/form.php` | 只有 `Pdf` 文本框 + “选择PDF”按钮（注册 CKFinder 的 JS：`ckfinder.js`、`SetFileField.js`）；无上传后登记 Document/Version、无 Parser Run、无审核/发布 | `[MR-REV1: modules/ejadmin/views/product/form.php:95,127-128]` |
| 旧前台读取产品 | `ProController::actionItem`/`actionList` | 从 `snsii_product`/`snsii_product_search` 读取；`DataAttr` 经翻译键 md5 后生成 `ProAttr`；`Mid` 经 `MRow::Item` 得到厂家名称并用于 JSON-LD `Brand`；读取 `PriceNew`、`PdfUrl` | `[MR-REV1: controllers/ProController.php:256,321-329,374,429]`；`[MR-REV1: views/pro/item.php:27-31,85,300-306]` |

### 4.2 前台与后台共享的数据语义

- **共享轴**：前后台都依赖旧 MySQL 的 `PartNumber/Mid/SmallCat/DataAttr/PriceNew/Pdf/IsPut/Lifecycle`；Next.js 新前台并不读取这些字段，而是使用自己的 TypeScript Mock DTO 或 BFF Mock DTO。因此“旧前后台共享模型”与“Next 新前台模型”是两套并行体系。[MR-REV1: `modules/ejadmin/models/SnSiiProduct.php:12-30`；`frontend/src/lib/api/types.ts` / `lib/api/mock/catalog.ts`]
- **Brand 语义**：旧站没有独立 Brand 字段，`Brand` 是从 `Mid` 对应的供应商/厂家（`MRow`/`SnSiiSupplier`）推导出来的；这不等同于 Ds Bit `ProductIdentity` 或候选 Brand Registry。证据：`ProController.php:374,429`、`views/pro/item.php:85`。
- **Datasheet 语义**：旧站 `Pdf`/`PdfUrl` 是文件路径/文件名，没有 Document ID、Version ID、SHA-256、来源页/表 Evidence 或解析状态；不能将其直接视作 Ds Bit `Document`/`DocumentVersion`。

## 5. Mock、旧数据与真实 API 使用边界

### 5.1 Next.js 前端默认 Mock 路径

| 场景 | 当前路径 | 是否真实 Ds Bit | 证据 |
|---|---|---|---|
| `API_MODE` 未设为 `real` | `MODE=mock`；`getHomeResult` 读 `mock/home`，`searchModelsResult` 读 `mock/search`，`getModelResult` 读 `mock/catalog`，`createInquiry` 读 `mock/inquiry` | 否 | `[MR-REV1: frontend/src/lib/api/client.ts:33,197-199,216-218,239-241,263-268]` |
| 旧页面 `API_MODE=real` | 请求 Yii2 旧 `/api/v1`；但 Yii2 旧 API 通过 `ProductServiceFactory` 装配 `MockProductViewRepository` | 否 | `[MR-REV1: service/products/ProductServiceFactory.php:20-43]`；`[MR-REV1: config/api.php:61-65]` |
| 新 `product-finder` 页面 | 始终由 `client.ts` 请求本地 Yii2 BFF（注释明确不走 `API_MODE=mock` 的前端 TS Mock 分支） | 否，BFF 的 `productQueryService` 绑定 `MockProductQueryProvider` | `[MR-REV1: frontend/src/lib/api/client.ts:282,350-410]`；`[MR-REV1: config/api.php:94-98]` |
| 选择真实 Ds Bit Provider | `productDataProvider != "mock"` 或 `DSBIT_PRODUCT_READ_ENABLED=true` 时，`ProductServiceFactory` 构造 `providerBlocked=true` 的服务，不回退 Mock；`ProductViewService::assertProviderUsable` 抛 `ProviderConfigException` | 否，显式 fail-closed；`DsBitProductProvider` 目前唯一实现是 `DisabledDsBitProductProvider`，调用即抛 `ProviderConfigException` | `[MR-REV1: service/products/ProductServiceFactory.php:20-31]`；`[MR-REV1: service/products/ProductViewService.php:71-74,81-82]`；`[MR-REV1: service/dsbit/DisabledDsBitProductProvider.php:10-14]` |
| 新查询接口强制非 Mock 参数 | 仅允许 `mock`；若 `productDataProvider=dsbit` 或 `dsbitReadEnabledFlag=true`，新接口也 fail-closed 50301 | 否 | `[MR-DOCS: IMPLEMENTATION_REPORT.md:18-22,83-85]` |

### 5.2 前端 Mock 数据样例（用于区分“名字像真的”与“真实数据”）

- 前端 `mock/catalog.ts` 使用真实品牌名（ST、ADI、TI、onsemi）与合成/示例型号（如 `STM32F103C8T6`、`GD32F103C8T6`），并带有 `params`、`documents`、`price`、`stock`、`alternatives` 等字段；品牌名真实不代表数据来自 Ds Bit，仍为静态 Mock。[MR-REV1: `frontend/src/lib/api/mock/catalog.ts:14-18,48-130`]
- Yii2 旧 API 的 `MockFixtures` 使用 `SYNTH-*` 合成记录（如 `SYNTH-LM358-001`），带价格阶梯与库存，属于本地契约夹具。[MR-REV1: `service/products/MockFixtures.php:10-41`]
- 新查询 BFF 的 `MockProductQueryFixtures` 使用 `SYNQ-*` 与 `SYNBRAND-A/B/C`、`ORIGIN_LABEL='MOCK / SYNTHETIC'`、固定 `pbk1_<64hex>`；夹具声明非真实 Ds Bit 数据。[MR-REV1: `service/products/query/MockProductQueryFixtures.php:6-16,23-25,72-139`]

### 5.3 API 路由与真实/模拟绑定

| API 路由 | 控制器/服务 | 数据源 | 真实 Ds Bit | 证据 |
|---|---|---|---|---|
| `GET /api/v1/health` | `health/index` | 本地健康检查 | 否 | `[MR-REV1: config/api.php:61]` |
| `GET /api/v1/home` | `home/index` | `MockProductViewRepository` | 否 | `[MR-REV1: config/api.php:62]`；`[MR-REV1: service/products/ProductServiceFactory.php:34-43]` |
| `GET /api/v1/search` | `search/index`；`SearchController` | 旧 `ProductViewService` + Mock 仓储；游标要求 `^synth:\d+$` | 否 | `[MR-REV1: config/api.php:63]`；`[MR-REV1: controllers/api/v1/SearchController.php:104,116]` |
| `GET /api/v1/models/<mpn>` | `model/view`；`ModelController::actionView` | 旧 `productViewService->detail` | 否 | `[MR-REV1: config/api.php:64]`；`[MR-REV1: controllers/api/v1/ModelController.php:14-21]` |
| `POST /api/v1/inquiries` | `inquiry/create` | `MockInquiryService`（本地合成） | 否 | `[MR-REV1: config/api.php:65]`；`[MR-REV1: service/products/ProductServiceFactory.php:30-42]` |
| `GET /api/v1/products/query` | 新增 `product-query/index`；`ProductQueryController` | `ProductQueryService → MockProductQueryProvider` | 否 | `[MR-REV1: config/api.php:71,94-98]`；`[MR-REV1: controllers/api/v1/ProductQueryController.php:22-84]` |
| `GET /api/v1/products/detail/<key>` | 新增 `product-query/detail`；`ProductQueryController` | 同上 | 否 | `[MR-REV1: config/api.php:72]`；`[MR-DOCS: API_CONTRACT_LOCAL.md §2,§4]` |

## 6. 逐项验收要求回答（前台部分）

### 6.1 产品列表与搜索

- **真实可用（对客户可见的前台）**：旧 Yii2 前台 `ProController` 的产品列表、分类、搜索、详情是现存旧站实现；但它读写旧 MySQL，不是 Ds Bit；本评估未验证线上运行态。[MR-REV1: `controllers/ProController.php:38,91,165,295`]
- **Next 新前台**：`/products`、`/search` 可渲染但依赖前端 Mock 或 Yii2 Mock API；`product-finder` 可完成 MPN+Brand 精确查询、品牌引导、分页、详情，但数据全部是 `SYNQ-*` 合成夹具。[MR-REV1: `frontend/src/components/product-finder/ProductFinder.tsx`；`frontend/src/lib/api/client.ts:350-410`]
- **没有能力**：按 Ds Bit `product_business_key`/MPN 查询真实产品主档、按品牌/分类/封装等真实聚合筛选、真实分页游标、真实产品主档搜索；这些需要 Business API search/list 能力，而当前未实现（见 `DSBIT_API_INTEGRATION_AUDIT.md`）。

### 6.2 产品详情

- Next 旧详情页 `/products/[mpn]` 只消费 `getModelResult` 的旧 DTO；`ModelDetail` 包含 `params`、`documents`、价格、库存、替代料，但均为 Mock 契约数据。[MR-REV1: `frontend/src/app/[locale]/products/[mpn]/page.tsx:35,155-168`；`frontend/src/components/product/AssetPanel.tsx:41-68`]
- `product-finder` 详情页仅显示中性字段：`mpn`、`brand`、`summary`、`attributes`、`documents`（`ref/version/label/type`）与 `primary_doc_ref=null`；不显示价格、库存、Evidence、解析状态、来源页码。[MR-DOCS: `API_CONTRACT_LOCAL.md:49-64`；`IMPLEMENTATION_REPORT.md:75-86`；MR-REV1: `components/product-finder/ProductFinder.tsx:179,217-219`]

### 6.3 品牌和 MPN

- Next 旧详情/搜索中的 `brand` 来自 Mock catalog 的真实品牌名静态对象（如 `BRANDS.adi/ti/onsemi`）或旧 API 合成记录；`ModelDetail.mpn` 是页面路由参数与 Mock 型号。[MR-REV1: `frontend/src/lib/api/mock/catalog.ts:14-18,48-53`]
- `product-finder` 强制“品牌 + MPN”精确查询；缺品牌时进入品牌引导态，不从全量品牌表猜测；品牌候选来自 `MockProductQueryFixtures::reliableBrandCandidates()`，仅登记 `SYNQ-200`。[MR-DOCS: `IMPLEMENTATION_REPORT.md:47-56`；MR-REV1: `service/products/query/MockProductQueryFixtures.php:16-38`]
- 旧站品牌是从 `Mid` 推导的厂家/供应商名称，不是独立 Brand 主数据；旧后台 `modules/ejadmin` 无 brand 目录或 Brand 模型。[MR-REV1: `controllers/ProController.php:374,429`；`modules/ejadmin/views/` 目录清单；`modules/ejadmin/controllers/` 10 个控制器清单]
- **没有能力**：按 Ds Bit `ProductIdentity.mpn_norm/brand_norm` 或 `product_business_key` 查询/确认真实品牌与 MPN；没有 MpnNormalizer 的真实接入；没有品牌注册/合并/别名能力。

### 6.4 产品参数与单位

- Next 旧详情 `SpecTable` 具有 `label/value/unit`，但数据来自 Mock DTO；`Params` 没有 `evidence_ids`、来源页/表、置信度、确认状态或正式参数版本。[MR-REV1: `frontend/src/components/product/SpecTable.tsx:39-59`；`frontend/src/lib/api/mock/catalog.ts:78-104`]
- `product-finder` 的 `attributes` 是 `Record<string, string|null>`：保留 `null`（不可用）与 `""`（空值），但没有单位字段、参数分组、来源引用、Evidence 或 Formal 状态。[MR-DOCS: `API_CONTRACT_LOCAL.md:49-64`]
- 旧 Yii2 前台 `DataAttr` 为 JSON 键值文本，翻译键通过 `md5($Name)` 映射；无参数单位模型、无正式/候选区分；`ProController:321-329`。
- **没有能力**：正式产品参数（Formal Parameter）展示、参数来源 Evidence、参数审核状态、参数版本变更展示。

### 6.5 Datasheet 与来源展示

- Next 旧详情 `AssetPanel` 只显示 `documents` 的 `type/url` 与缺省占位；有 `document_version` 字段但只是 Mock DTO 字符串；没有来源、SHA-256、Document ID/Version ID、文件下载审计或解析状态。[MR-REV1: `AssetPanel.tsx:20,41-68`；`products/[mpn]/page.tsx:155-168`]
- `product-finder` 文档项只有 `ref/version/label/type`（内部 `doc_id_internal` 不暴露，`primary_doc_ref` 恒 null），文档按来源顺序全部展示、不选主；没有 Ds Bit Document/Version 导航、没有 PDF 原文件链接。[MR-DOCS: `API_CONTRACT_LOCAL.md:49-64`；`IMPLEMENTATION_REPORT.md:75-86`]
- 旧 Yii2 前台详情从 `PdfUrl`（来自 `Pdf` 字段）渲染下载；这是旧站文件字段，不是 Ds Bit Document/Artifact，也没有版本台账或 Evidence。[MR-REV1: `views/pro/item.php:27-31,63-89`]

### 6.6 Evidence 与解析状态展示

- Next 前台没有 `/evidence` 路由或 Evidence 组件；没有解析状态、Parser Run、Candidate/Formal、QC 状态、`PASS_WITH_WARNINGS`、`DERIVED_PDF NOT_PRODUCED` 等展示。[MR-REV1: `frontend/src` 全量文件检索无 evidence 组件/路由；`IMPLEMENTATION_REPORT.md:14,33-37` 声明无 `/evidence`]
- `product-finder` 只有 `synthetic`、`data_origin: "MOCK / SYNTHETIC"` 与 `documents_count`；`primary_doc_ref` 恒为 `null`，明确不选主文档。[MR-REV1: `controllers/api/v1/ProductQueryController.php` + `ProductQueryMapper`；MR-DOCS: `API_CONTRACT_LOCAL.md:49-64`]
- 旧 Yii2 前台没有 Evidence 或解析状态概念；旧后台产品表单也没有。[MR-REV1: `modules/ejadmin/views/product/form.php:84-113`]

## 7. 真实 API / Mock / 旧数据边界结论

| 边界问题 | 结论 | 依据 |
|---|---|---|
| Next 默认数据是真的吗？ | 不是；`API_MODE` 未设 `real` 时走前端 TS Mock；设 `real` 时走 Yii2 旧 API，但旧 API 仍是 Mock 仓储 | `[MR-REV1: frontend/src/lib/api/client.ts:33,197-268]`；`[MR-REV1: service/products/ProductServiceFactory.php:20-43]` |
| `product-finder` 是 Mock 吗？ | 是数据 Mock、链路真实 HTTP/SSR：真实 Server Action → BFF → `ProductQueryService`，但 Provider 固定 `MockProductQueryProvider` | `[MR-REV1: frontend/src/lib/api/client.ts:282,350-410]`；`[MR-REV1: config/api.php:94-98]` |
| 配置为真实 Ds Bit 时会怎样？ | fail-closed；不回退 Mock；旧接口和新接口均拒绝按非 Mock Provider 提供服务（503/ProviderConfigException） | `[MR-REV1: service/products/ProductServiceFactory.php:20-31]`；`[MR-REV1: service/products/ProductViewService.php:71-74]`；`[MR-DOCS: IMPLEMENTATION_REPORT.md:18-22,83-85]` |
| `DsBitProductProvider` 有真实实现吗？ | 否；接口只有一个 `DisabledDsBitProductProvider`，调用 `readByDocumentId` 直接抛 `ProviderConfigException` | `[MR-REV1: service/dsbit/DsBitProductProvider.php:10-17]`；`[MR-REV1: service/dsbit/DisabledDsBitProductProvider.php:10-14]` |
| 真实产品主档能通过已批准 API 读取吗？ | **不能**。当前既无已冻结/生产可用的 Ds Bit Business API 搜索/详情契约，Morrishk 也没有 Ds Bit OAuth Client、真实 Provider 或 evidence 读取代码 | 详见 `DSBIT_API_INTEGRATION_AUDIT.md` |

## 8. 未验证事项与披露

1. 旧 Yii2 前台/后台的线上真实数据、PHP 运行环境、MySQL 状态未在本评估启动或连接验证；只确认代码存在和字段/控制器行为。
2. Next 前端页面未在本次评估重新启动构建/浏览器验收；页面与数据行为依据 rev1 已提交代码及本地交付报告（`IMPLEMENTATION_REPORT.md`、测试证据）。
3. 多语言路径与默认语言跳转行为本次未做浏览器回归；本报告仅依据已提交页面路由与本地交付报告，不代表已重新验证所有路由可访问性。
4. 本文不把 Next Mock 数据、旧 Yii2 Mock API、旧 MySQL 字段或 `snsii_product` 记录称为 Ds Bit 产品主档。