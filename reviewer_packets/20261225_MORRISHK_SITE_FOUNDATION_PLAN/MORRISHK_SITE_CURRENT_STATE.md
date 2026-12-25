# Morrishk 独立站仓库现状与核查依据

| 项 | 值 |
|---|---|
| 文档编号 | `MORRISHK_SITE_CURRENT_STATE` |
| 版本 / 日期 | v0.1-draft / 2026-12-25 |
| 关联任务 | `WO-MORRISHK-SITE-PLANNING-01` |
| 状态 | `DRAFT_PENDING_OWNER_ACCEPTANCE` |
| 任务性质 | 只读仓库核查；未执行开发、测试、构建或服务连接 |
| 实施授权 | `NOT_GRANTED` |

## 1. 仓库基线

| 项 | 实测结果 |
|---|---|
| 应用仓库 | `E:\workspace\独立站\morrishk-site` |
| 当前分支 | `phase2/runtime-api-readiness-20261125` |
| HEAD | `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| 工作树 | `git status --short --branch` 仅显示分支行；核查前后均无未提交修改 |
| 仓库形态 | 统一仓库：根目录旧 Yii2 站点、`frontend/` Next.js 前台、`docs/phase1` 与 `docs/phase2` |
| 本轮写操作 | 无；未 fetch/pull/checkout、未安装依赖、未运行测试或构建、未连接数据库/API |
| 文档交付位置 | `E:\workspace\zcode-handler\WO-MORRISHK-SITE-PLANNING-01\`；未写入应用仓库，未创建 commit |

仓库已有 `docs/phase1`、`docs/phase2` 及其固定编号，但本任务没有给定新的 phase 编号、审核分支或文档入库规则。为避免擅自创建 `phase3` 或向应用开发分支写入，本次仅形成独立交付；是否纳入应用仓库及采用何分支，列入 `REVIEW_NOTES.md` 待 Owner 决定。

## 2. 技术栈与工程约束

| 层 | 已确认事实 | 代码/配置依据 | 对实施工单的约束 |
|---|---|---|---|
| 前端框架 | Next.js `16.4.6`，React/ReactDOM `19.3.1`，App Router | `frontend/package.json:21-29` | 复用现有 RSC/Server Action 架构，不另建第二套前台 |
| 国际化 | next-intl `4.15.1`；`en/de/ja/es/id`，默认 `en`，`localePrefix: as-needed` | `frontend/src/i18n/routing.ts`、`locales.ts` | 新文案必须覆盖五语种，不得只加英文 |
| UI | Tailwind CSS `4.3.5`；自研 tokens 与工具类；无第三方组件库 | `frontend/src/styles/tokens.css`、`frontend/src/app/globals.css`、`components/ui/Badge.tsx` | 不为工单完整而引入新 UI 框架 |
| 图标/工具 | lucide-react `1.73.0`、clsx、tailwind-merge、zod `4.6.7` | `frontend/package.json:26-29` | 复用现有依赖 |
| 类型/构建 | TypeScript `5.9.3`、PostCSS、`next build` | `frontend/package.json:31-41`、`frontend/next.config.ts` | 新字段仍从 OpenAPI 生成，不手改 `schema.d.ts` |
| Node/pnpm | Node `22.22.2`、pnpm `9.12.0`；engine-strict | `.nvmrc`、`.node-version`、`frontend/package.json:7-11`、`frontend/.npmrc` | 实施验收固定该工具链 |
| 前端测试 | Vitest `5.1.0` + jsdom；当前为纯函数测试 | `frontend/vitest.config.ts`、`src/**/*.test.ts(x)` | 新增组件/适配器测试优先复用现有依赖；E2E 新依赖另批 |
| 后端 | Yii2 basic/Advanced 混合遗留结构；Composer `yiisoft/yii2 ~2.0.14` | `composer.json:17-18`、`config/web.php` | 新模块必须兼容 PHP 7.4 与 Yii2，不使用 PHP 8+ 语法 |
| PHP 基线 | Composer 最低声明 `>=5.6`；Phase 2 文档记录本地 `7.4.3`、生产 `7.4.33` | `composer.json:17`、`docs/phase2/02_YII2_RUNTIME_REQUIREMENTS.md`、`06_PRODUCTION_ENVIRONMENT_BASELINE.md` | 实施按 PHP 7.4 兼容约束；不得擅自升级运行时 |
| 数据访问 | Yii2 ActiveRecord；`db.php` 从 `MORRISHK_DB_DSN/USERNAME/PASSWORD` 注入，表前缀 `snsii_` | `config/db.php`、`models/SnSii*.php` | Mock 首期应做到不依赖业务数据库；真实投影库另批 |
| 缓存 | 前端 Next `revalidate`；后端 `FileCache`，测试 `ArrayCache` | `frontend/src/lib/api/client.ts`、`config/web.php`、`config/test.php` | 复用接口，不新增 Redis/Elasticsearch 实现 |
| HTTP 依赖 | lock 中存在 Guzzle `7.4.1`（传递依赖） | `composer.lock` 中 `guzzlehttp/guzzle` | 真实 Client 若直接使用，须先审查并声明直接依赖；本轮未安装/修改 |

## 3. 现有前台页面与复用判断

页面根目录：`frontend/src/app/[locale]/`。

| 功能 | 现有实现与依据 | 现状判断 | 首期处置 |
|---|---|---|---|
| 首页 | `page.tsx` 调用 `getHome(locale)`；`HomeSections`；上游失败降级 | 已实现，数据为 Mock | 复用；补数据源/合成标识，不从 Ds Bit 虚构首页数据 |
| 产品列表 | `products/page.tsx` 调用 `searchModels({stock:"in_stock",limit:50})`；分类卡与 `ModelList` | 已实现；失败、空列表分支存在 | 复用；接 Yii2 Mock Provider，不重复建页 |
| 产品详情 | `products/[mpn]/page.tsx` 调用 `getModel`；规格、资产、替代料、价格、库存、JSON-LD | 已实现；`getModel` 的 HTTP 404 转 `null` 后 `notFound()` | 复用；区分“无结果”和“数据源异常”，新增身份/可用性映射 |
| 搜索 | `search/page.tsx`；`parseSearchParams`、facets、排序、cursor；noindex | 已实现；错误与空结果分支已区分 | 复用；仅查询 Morrishk 投影，不直连 Ds Bit 搜索 |
| 分类/筛选 | `categories/[slug]/page.tsx`、`lib/catalog/categories.ts`、`FacetGroup` | 已实现；分类 slug 为本地静态白名单 | 复用；真实分类来源另定，不伪称来自 Ds Bit |
| 导航 | `SiteHeader`、`SiteFooter`、`LocaleSwitcher`；原生 GET 搜索 | 已实现 | 复用；补充响应式与可访问性验收 |
| 加载状态 | `search/loading.tsx`；Next 流式/加载基础 | 部分实现 | 为列表/详情补必要 loading，不改变既有 URL |
| 错误/404 | `[locale]/error.tsx`、`not-found.tsx`；部分页面 try/catch | 已有基础 | 统一超时、认证失败、不可用、无结果的用户表现 |
| RFQ/About | `rfq/`、`about/` | 已实现 | 保持，不纳入 Ds Bit 对接改造 |
| SEO | canonical/hreflang、sitemap、robots、JSON-LD | 已实现 | 不让未批准产品进入 sitemap、JSON-LD 或可索引页面 |

现有 `frontend/src/lib/api/mock/catalog.ts` 已覆盖库存、无文档、无图、`inquiry_only`、特殊 MPN 字符等场景，但没有 Ds Bit 的 `identity_status`、`uid/pbk1`、`document_version`、`normalizer_version`，也没有品牌待确认、MPN 待确认、Ds Bit 认证失败和超时场景。

## 4. 现有 API 边界与后端缺口

### 4.1 前端唯一接口适配层

`frontend/src/lib/api/client.ts` 已实现：

- `API_MODE=mock|real`，默认 mock；mock 模式不发网络请求。
- `API_BASE_URL` 默认 `http://127.0.0.1:8080/api/v1`，`API_TIMEOUT_MS=8000`。
- `ApiError{code,requestId,httpStatus}`。
- 统一响应包 `{code,message,data,request_id,meta}`。
- 当前仅适配 `/home`、`/search`、`/models/{mpn}`、`POST /inquiries`。
- `getModel` 只把 HTTP 404 转成 `null`；其他异常上抛。

页面和组件没有直接拼 URL，这一边界应继续保留。Ds Bit 的 200/400/401/403 原始结构只能出现在后端 Ds Bit Client/映射层，不能直接传入 React 组件。

### 4.2 现有 OpenAPI 与产品模型

`docs/phase1/03-api-contract.yaml` 是当前前台接口事实源：

- `Envelope`/`ErrorEnvelope` 必含 `request_id`。
- `ModelSummary`：`mpn/slug/brand/stock/status` 必填；`status` 为 `active|inquiry_only|draft`。
- `ModelDetail` 另含参数、文档、替代料、`docs_state`、`updated_at`、`image_url` 等。
- `BrandRef` 需要 `id:number/name/slug`。
- `Stock.lifecycle` 为 `active|nrnd|eol`，是现有网站库存生命周期字段。

**重要边界：**现有 `ModelSummary.status` 和 `Stock.lifecycle` 均不是 Ds Bit 的 `identity_status`，也不能替代未定义的 Ds Bit `lifecycle_status`。实施不得把 `CONFIRMED`、`PENDING` 等值写入这些旧枚举，或用 `stock.lifecycle=active` 证明满足 D-21 的 ACTIVE 条件。

### 4.3 Yii2 后端

- `web/index.php` 为旧站入口，当前含 dev/debug 设置；`web/api/` 独立入口不存在。
- `config/params.php:96-118` 的旧 UrlRules 含 `/<Links> → /page/info` 兜底，会吞 `/api`。
- 前台 v1 REST 控制器、服务层、Repository、API 配置均未实现。
- `SearchController` 等旧控制器服务于旧站，不应直接改造成新 v1 API。
- `service/` 仅见 `MailService.php`；旧 SQL 主要散落在控制器/模型。
- `modules/ejadmin/controllers/ApiController.php` 是后台日志埋点，不是前台产品 API。

因此首期需要新增独立 API 入口与应用层边界，而不是“给旧控制器加几个 JSON 方法”。

## 5. 登录、用户与权限

| 范围 | 现状 | 首期边界 |
|---|---|---|
| 前台 | 无登录态，公开页面；`client.ts` 不发送 Authorization | 继续匿名访问；Ds Bit 凭证只存在后端 |
| 旧后台 | `SnSiiManage` + Yii2 Session；`AdminController` 通过 `isGuest` 和 `AccessControl roles @` 保护 | 保持不动，不纳入首期开发 |
| 细粒度 RBAC | 未找到 | 不在本期补建 |
| 后台 `ApiController` | 遗留原生 SQL 埋点 | 不作为新 API 安全模板；如需整改另立工单 |

`docs/phase2/04_NEXTJS_YII2_API_INTEGRATION_DESIGN.md` 已指出 `frontend/src/middleware.ts` 未排除 `/admin`，实施 API/后台共存时必须处理；本期不改变旧后台登录。

## 6. 数据库与旧产品字段

`models/SnSiiProduct.php` 对应 `{{%product}}`，字段包括：

`id, PartNumber, PartUrl, BigCat, SmallCat, Mid, Description, Quantity, InStock, UnitPrice, ImgId, PdfId, DataAttr, PriceNew, Md5, Image, Pdf, IsPut, Lifecycle, RoHS`。

品牌通过 `Mid` 关联 `SnSiiSupplier`，不是 `BrandRef{id,name,slug}` 的直接同构实现。旧 `Lifecycle`/`IsPut` 也没有证据证明与 Ds Bit 生命周期或发布批准语义一致，不能直接映射。

本轮未连接数据库、未核对真实表结构或数据分布。Phase 2 文档中的 MySQL 版本、测试库和迁移风险属于既有文档记录，不是本轮重新验证的结果。

## 7. 测试、启动与部署

| 项 | 代码/配置事实 | 本轮状态 |
|---|---|---|
| 前端脚本 | `dev/build/start/typecheck/test/types:api` | 已读取，未执行 |
| 前端 CI | `.github/workflows/frontend-ci.yml`：Node 22.22.2、pnpm frozen、typecheck、test、build | 已读取，未触发 |
| PHP 测试 | Codeception 4 + Yii2 module + `config/test.php` | 已读取，未执行 |
| 既有 PHP 用例 | Bootstrap、Database、Migration 冒烟 | 文档记录曾通过；本轮未复跑，不写成本轮 PASS |
| 容器测试 | `docker-compose.test.yml`（MySQL 8.4 + PHP 7.4 CLI） | 文件存在；文档注明未执行，本轮也未执行 |
| 部署 | 仓库无 `deploy/`、无 nginx/FPM 配置；生产发布仍为独立授权 | 不做任何部署假设 |
| 生产基线 | Phase 2 文档记录 PHP 7.4.33、MySQL 5.7.44 等，OD-01～OD-11 仍待决 | 不作为实施批准；首期 Mock 不依赖生产库 |

首期测试必须拆成：

1. **默认 Mock-only**：无数据库、无网络、无真实凭证；作为本次开发工单的核心自动验收。
2. **可选集成环境**：PHP/MySQL/Codeception 或 Ds Bit 隔离环境，只有另行授权后才能执行；不得把现有 DatabaseTest 当作 Mock-only 的默认前置。

## 8. 已有能力与首期缺口矩阵

| 能力 | 现状 | 首期判断 |
|---|---|---|
| 首页/列表/详情/搜索/分类页面 | 已实现 | 复用 |
| 五语种、UI tokens、基础错误/空状态 | 已实现 | 复用并补场景 |
| 前端 mock/real 适配 | 已实现；real 未联调 | 保留并扩展 |
| Yii2 v1 API 入口与控制器 | 未实现 | 新增 |
| 统一 request_id 服务端生成 | 仅契约和前端读取；Yii2 未实现 | 新增 |
| Product Repository/Provider | 未实现通用抽象 | 新增 |
| Ds Bit 字段映射与发布过滤 | 未实现 | 新增 |
| OAuth2 Client Credentials | 未实现 | 仅预留适配器，不接真实服务 |
| Ds Bit `product.read` Client | Morrishk 侧未实现 | 仅预留，不连接 |
| Mock 异常/待确认数据 | 部分库存/文档边界；无 Ds Bit 场景 | 扩展 |
| 生产部署/数据库迁移 | 未授权、未验证 | 不在首期 |

## 9. 关键证据索引

以下路径均相对 `E:\workspace\独立站\morrishk-site`，基线均为 `ca9a5615fe24c5882eae6e8286b0073e8afe4524`：

- `frontend/package.json`、`frontend/next.config.ts`、`frontend/vitest.config.ts`
- `frontend/src/i18n/routing.ts`、`frontend/src/middleware.ts`
- `frontend/src/lib/api/client.ts`、`types.ts`、`schema.d.ts`
- `frontend/src/lib/api/mock/{home,search,catalog,inquiry}.ts`
- `frontend/src/app/[locale]/{page.tsx,products/page.tsx,products/[mpn]/page.tsx,search/page.tsx,categories/[slug]/page.tsx,error.tsx,not-found.tsx}`
- `frontend/src/components/{layout,product,search,stock,ui}/`
- `docs/phase1/03-api-contract.yaml`、`docs/phase1/04-web-frontend-plan.md`
- `docs/phase2/04_NEXTJS_YII2_API_INTEGRATION_DESIGN.md`、`10_OWNER_DECISION_REGISTER.md`
- `config/{web,console,test,db,params}.php`
- `web/index.php`、`controllers/SiteController.php`、`controllers/ProController.php`
- `commands/AdminController.php`、`models/LoginForm.php`、`models/SnSiiProduct.php`
- `codeception.yml`、`tests/unit/`、`tests/_migrations/`、`docker-compose.test.yml`
- `.github/workflows/frontend-ci.yml`、`.nvmrc`、`.node-version`
- `composer.json`、`composer.lock`

## 10. 未能核实的事项

1. 真实数据库表结构、数据量、数据质量及旧 `IsPut/Lifecycle` 的业务含义：`UNKNOWN`，本轮未连接数据库。
2. `API_MODE=real` 与真实 Yii2 的运行结果：`UNKNOWN`，后端尚不存在且本轮未运行。
3. 现有测试在当前洁净工作树上的通过情况：`UNKNOWN`，本轮禁止运行测试。
4. 生产 nginx/FPM/数据库的实际可用配置：仅复用既有文档，不作为本轮验证结论。
5. `description/image_url/category/stock/price/documents` 的权威业务来源：现有契约有字段，但 Ds Bit `product.read` 不提供，需 Owner 决定。
6. 同一 MPN 对应多个 Ds Bit `document_id` 时的选择规则：`UNKNOWN`，需 Owner 决定。
7. OAuth AS/token endpoint/issuer 的生产值、凭证保管平台及网络策略：`UNKNOWN`，不得用本地示例代替。
8. Ds Bit `lifecycle_status` 与 D-21 ACTIVE 的发布校验来源：现行 product.read 契约未提供，需 Owner 决定。

本文件仅说明“仓库中已有什么、没有什么”，不表示任何实施、测试或生产授权。
