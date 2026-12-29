# WO-MORRISHK-ADMIN-01 旧站后台管理系统第一期建设 — Stage 0 现状基线

> 工单状态：`PROPOSED_NOT_APPROVED`  
> 本文件阶段：Stage 0（现状核查与方案整理）  
> 核查日期：2026-12-29  
> Owner Decision / Decision ID / 批准日期 / 批准范围：均待填写  
> 本文件性质：只读核查结论与差距说明；不构成 Stage 1/2 实施授权、接口冻结或认证方案批准。

---

## 0. 核查范围与证据边界

### 0.1 本轮实际执行的核查

| 类别 | 内容 | 状态 |
|---|---|---|
| 源码只读核查 | 旧站 Yii2 认证、后台控制器、产品模型/控制器/视图、公开 API 配置、前端结构与依赖 | 已执行 |
| Git 基线 | `morrishk-site-foundation-wt` 分支、HEAD、工作区状态 | 已执行 |
| 本机数据库只读查询 | MySQL 5.7.26 `morris` 库：表清单、`snsii_product` / `snsii_manage` 等字段、管理员角色汇总、行数统计 | 已执行 |
| 前置运行验证事实 | Yii2 本地启动、`morris` 缺表导致 500、8.0.12 `morrishk_demo` 表结构完整性 | 引用前置核查记录，本轮未重复启动 8.0 |
| 生产环境/真实账号 | 未访问；未尝试登录；未读取或记录任何密码、Token、Cookie 或凭据 | 未执行 |
| 代码/数据库/配置修改 | 未修改任何业务代码、数据库结构或数据、OAuth/Keycloak/Scope/ACL/Credential；未合并或推送 | 未执行 |

### 0.2 关键限制

1. 本基线基于当前本地工作树源码与本地只读数据库统计；**不代表线上实时数据或线上部署状态**。
2. 既有 `docs/database/README.md` 说明仓库不含 migrations / schema.sql / 种子数据；`README.md` 记录生产为 MySQL 5.6.50、PHP 7.4.33，但这些生产版本未在本轮独立核实。
3. 本机 5.7 `morris` 与 8.0.12 `morrishk_demo` 都未在本轮做写入或结构修改；本基线不把任何 demo 库或 `morris` 当作已批准联调库。
4. 未运行任何登录成功/失败测试；涉及行为结论来自代码静态核查。除特别注明外，未把静态推断写成“已运行验证”。

---

## 1. 仓库与运行环境基线

### 1.1 Morrishk 工作树

| 项 | 值 |
|---|---|
| 核查工作树 | `E:\workspace\独立站\morrishk-site-foundation-wt` |
| 分支 | `feat/20261225-morrishk-site-foundation-01` |
| HEAD | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 工作区状态 | 仅 `?? start_all.ps1`（用户此前要求的本地启动脚本，**不属于本工单改动**） |
| 主仓库参考 | `E:\workspace\独立站\morrishk-site`，分支 `phase2/runtime-api-readiness-20261125`，HEAD `ca9a5615fe24c5882eae6e8286b0073e8afe4524`（有未跟踪 docs，本轮未改动） |
| 另一 worktree | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1`，分支 `feat/wo-web-product-query-local-01-rev1`，HEAD `0146cee49adb88cf6cff203b5e8629358ea079a5`（本轮未改动） |
| 审核仓库 | `E:\workspace\独立站\morrishk-site-upgrade-review`，仍停留在 WO-INT-01 review 分支且工作区存在大量既有无关未跟踪/删除项；**本轮未创建、未提交、未推送任何审核包** |

### 1.2 后端与数据库

| 项 | 现状 | 证据/说明 |
|---|---|---|
| 应用框架 | Yii 2 Basic 单应用 | `README.md`、`config/web.php` |
| 本地 PHP | 7.4.3 NTS，`D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe` | 前置本地验证事实 |
| 生产 PHP（文档记录） | PHP 7.4.33 | `README.md`，未独立核实 |
| 本地 MySQL 5.7 | 5.7.26，`127.0.0.1:3306`，库 `morris`，当前运行 | 只读查询 |
| 5.7 `morris` 表数量 | **20 张** | `information_schema.tables` 只读查询 |
| 5.7 `morris` 关键缺表 | `snsii_product_category`、`snsii_supplier`、`snsii_product_search`、`snsii_product_hot`、`snsii_product_stock`、`snsii_product_time` 等 | 5.7 表清单核对 |
| 5.7 `morris` 数据规模 | `snsii_product` COUNT = **10,093,684** 行 | 只读 COUNT；该库不应在未授权情况下用于写入联调 |
| 8.0.12 demo | `morrishk_demo` 有 31 张表，包含 `snsii_product_category`、`snsii_product_search`、`snsii_supplier` 等完整旧站结构 | 前置本地验证记录；本轮未重新启动 8.0 |
| 数据库配置 | `config/db.php` 读取 `MORRISHK_DB_DSN` / `MORRISHK_DB_USERNAME` / `MORRISHK_DB_PASSWORD`；表前缀 `snsii_` | `config/db.php` |

**已证运行影响**：前置验证中，5.7 `morris` 缺 `snsii_product_category`，旧站首页及继承 `SnSiiController` 的登录等页面会因初始化查询该表而返回 500。当前 5.7 `morris` 不是可用于完整旧站联调的数据库状态。

### 1.3 前端工程

| 项 | 现状 |
|---|---|
| 工程位置 | `E:\workspace\独立站\morrishk-site-foundation-wt\frontend` |
| 框架与版本 | `next 16.4.6`、`react 19.3.1`、`react-dom 19.3.1`、`typescript 5.9.3`、`next-intl 4.15.1`、`zod 4.6.7` |
| 测试/工具 | `vitest 5.1.0`、`jsdom 31.0.1`、`openapi-typescript 7.13.0`、`@vitejs/plugin-react 6.3.0` |
| 运行时约束 | `engines.node >=22 <23`、`engines.pnpm >=9 <10`、`packageManager pnpm@9.12.0`；本机 Node `v22.23.4`、pnpm `9.12.0` |
| 后台依赖 | **未安装** `@refinedev/*`、`antd`、`@ant-design/*`、`@ant-design/pro-components` |
| 路由结构 | `src/app/[locale]/...`，现有 `about`、`categories/[slug]`、`products/(catalog)`、`products/[mpn]`、`rfq`、`search`；**无 `/admin` 路由** |
| 组件结构 | `src/components/{home,inquiry,layout,product,search,stock,ui}`；**无管理后台布局/组件** |
| 中间件 | `src/middleware.ts` 为 next-intl middleware，matcher 排除 `api|admin|_next|_vercel|.*\..*`；`/admin` 已被预留但无实现 |
| 后端代理 | `next.config.ts` 明确“前端独立部署：不代理后端”，无 `/api/admin` rewrite |
| API 客户端 | `src/lib/api/client.ts` 仅服务端导入；支持 `API_MODE=mock|real`，默认 `mock`；`BASE_URL` 默认 `http://127.0.0.1:8080/api/v1`；仅覆盖公开 GET/POST 契约；**无 Cookie/Session/Token 管理员认证封装**，无管理 API 方法 |
| 现有前端测试 | `src` 下 8 个 `*.test.ts(x)`：`sitemap`、`SyntheticDataNotice`、`locales`、`api/client`、`catalog/categories`、`inquiry/validation`、`search/params`、`routes`；无后台测试 |

### 1.4 既有文档与工单的架构冲突（必须在实施前裁定）

| 文档 | 既有结论 | 与本工单的差异 |
|---|---|---|
| `docs/phase1/06-admin-frontend-technology-decision.md`（v0.1，2026-11-16） | 后台方向为 **独立 React + TypeScript + Ant Design + Vite + React Router SPA**；明确“后台是独立应用，不并入 Next.js”；建议独立部署、独立会话 | 本工单要求“复用统一前端工程 `frontend/`，后台路由使用 `/admin/*`”，建议 Next.js + Refine + Ant Design 6 / ProComponents |
| `docs/phase1/04-web-frontend-plan.md` §0.2/0.3 | 后台属 Phase 2，本阶段只交付 ToC 前台；原则上独立 React + Ant Design 应用 | 本工单为新的独立工单，但直接复用当前 `frontend/`，与既有预决策不一致 |

**说明**：本工单可以被 Owner 视为对旧预决策的变更依据，但旧文档自身要求“任何偏离本方向的决定，都应追加变更记录并说明理由，而不是静默替换”。在 Owner 明确裁定前，不得把两种方案同时当作已批准方案，也不得擅自创建第二套前端工程或修改旧文档。

---

## 2. 旧站后台与认证现状

### 2.1 登录与身份模型

| 能力/事实 | 现状 | 代码证据 |
|---|---|---|
| 身份类 | `app\modules\ejadmin\models\SnSiiManage`，实现 `IdentityInterface`，表 `{{%manage}}` | `config/web.php`、`modules/ejadmin/models/SnSiiManage.php` |
| 账号查找 | `findByUsername($username)` 匹配 `UserName` 或 `Email`，且只匹配 `Status = 1` | `SnSiiManage.php` |
| 密码校验 | `LoginForm` 使用 `Yii::$app->security->validatePassword($password, $user->PassWord)`；密码字段为 `PassWord` | `models/LoginForm.php`、`SnSiiManage.php` |
| 登录入口 | `site/login`（旧站服务端页面），POST 成功后跳转 `/ejadmin-index`；旧接口不是 JSON API | `controllers/SiteController.php` |
| 会话保持 | `Yii::$app->user->login($user, $rememberMe ? 3600*24*30 : 0)`；`LoginForm::$rememberMe` 默认 `true` | `models/LoginForm.php` |
| 自动登录 | `config/web.php` 配置 `enableAutoLogin = true`；`cookieValidationKey` 来自 `MORRISHK_COOKIE_VALIDATION_KEY` 环境变量 | `config/web.php` |
| Token 支持 | `SnSiiManage::findIdentityByAccessToken()` 直接 `return null`；**无现成 Token/API 身份认证** | `SnSiiManage.php` |
| 登出入口 | `site/logout` 直接调用 `Yii::$app->user->logout()` 后 `goHome()`；未声明 POST 限制 | `SiteController.php` |
| 登录失败反馈 | 旧页面表单错误 `Incorrect username or password.`，不是统一 JSON 错误包 | `LoginForm.php`、`views/user/login.php` |
| 记住登录字段细节 | `SnSiiManage::getAuthKey()` 返回 `$this->authKey`，但模型与 `snsii_manage` 表均无 `authKey` 字段；`validateAuthKey()` 同样比较该属性。长期 Cookie 自动登录行为**未运行验证**，按代码存在风险 | `SnSiiManage.php`、`snsii_manage` 字段只读查询 |

### 2.2 会话与 Cookie 配置现状

- `config/web.php` 未显式配置 `session` 组件的 `cookieParams`（`HttpOnly`、`Secure`、`SameSite` 等），使用 Yii2/PHP 默认行为；是否满足本工单安全要求需在认证方案中明确并验证。
- `enableAutoLogin = true` 与 `rememberMe` 默认 30 天同时存在；若沿用旧会话机制，不能把“默认记住 30 天”直接带入新后台。
- `cookieValidationKey` 依赖环境变量；缺失时 Cookie 校验相关功能不可用。
- 本地 PHP 内置服务器/旧站入口 `web/index.php` 硬编码 `YII_DEBUG = true`、`YII_ENV = dev`；这是已登记的旧站风险，新管理 API 若复用同一 Web 应用，必须评估 debug/gii 暴露边界。

### 2.3 后台访问控制与权限

| 项 | 现状 | 风险/差距 |
|---|---|---|
| 访问过滤 | `commands/AdminController.php` 的 `init()` 在 `Yii::$app->user->isGuest` 时重定向 `/site/login`；`behaviors()` 的 `AccessControl` 仅允许 `roles => ['@']`（任何已登录用户） | 没有管理员角色判定 |
| 角色字段 | `snsii_manage` 有 `Role int(3) default 0`、`Status int(5) default 1`、`NavList text null`；`ManageController::actionIndex()` 查询时设置 `Role=2`，暗示旧后台管理员列表按 Role=2 管理，但该语义未在服务端鉴权中使用 | `Role=2` 的业务含义需 Owner 确认，不能仅凭代码擅自定为唯一授权规则 |
| 本机 5.7 `snsii_manage` 只读统计 | 180 条：`Role=1, Status=1` 174 条；`Role=2, Status=1` 6 条 | 若沿用 `Status=1` 登录 + `roles ['@']`，Role=1 账号也能进入后台控制器，发现越权面 |
| 菜单权限 | `NavList` 仅在 `modules/ejadmin/views/layouts/header.php` 中过滤菜单显示；`UserId == 1` 在菜单为空时显示全部菜单 | **前端菜单隐藏，不是服务端权限控制** |
| CSRF 防护 | `ProductController`、`CategoryController`、`AdController`、`InfoController` 显式 `enableCsrfValidation = false`；`AccountController`、`ManageController`、`DefaultController` 使用默认（开启）；`NewsController`、`HelpController`、`ApiController` 继承 `SnSiiController` 且关闭 CSRF | 写操作（尤其产品新增/编辑/热卖）缺少 CSRF 防护；新管理 API 不得照搬该配置 |
| 登出 CSRF/Verb | `SiteController::actionLogout` 无明确 POST/CSRF 限制；`AdminController::$behaviors` 的 `VerbFilter` 仅声明 logout，但旧 `site/logout` 动作并不在该控制器 | 存在 GET 触发登出/CSRF 风险；新后台应使用 POST + CSRF 或 Token 保护 |
| 登录日志/限速 | `AdminController::logs()` 存在但调用被注释；已核查代码路径中未见登录限速/锁定/审计 | 无法证明登录失败审计与暴力破解防护；属于认证方案需补齐的控制项 |
| 旧后台控制器清单 | Account、Ad、Api、Category、Default、Help、Info、Manage、News、Product；其中 `NewsController`、`HelpController`、`ApiController` 继承前台基类 `SnSiiController`，不受 `AdminController` 的保护（但 `News/Help` 方法是否显式检查登录需另审） | 本工单不重构旧后台，仅记录边界，不修改旧控制器 |

---

## 3. 产品数据模型与旧后台产品管理现状

### 3.1 数据表与字段（本机 5.7 `morris` 只读查询）

`snsii_product` 共 20 列：

`id, PartNumber, PartUrl, BigCat, SmallCat, Mid, Description, Quantity, InStock, UnitPrice, ImgId, PdfId, DataAttr, PriceNew, Md5, Image, Pdf, IsPut, Lifecycle, RoHS`

关键字段语义与约束（来自 `modules/ejadmin/models/SnSiiProduct.php` 与 `models/SnSiiProduct.php`）：

| 字段 | 类型/规则 | 说明 |
|---|---|---|
| `id` | int 自增 | 主键 |
| `PartNumber` | varchar(50)，必填、唯一 | 型号/MPN；`Md5 = md5(PartNumber)`，`PartUrl = Str::getLinks(PartNumber)`（新建时计算） |
| `PartUrl` | varchar(50)，必填 | 型号 URL 片段；新建时由 `PartNumber` 派生 |
| `BigCat` | smallint(2)，必填 | 大类；新建时由 `SmallCat` 对应分类的 `Pid` 查得，不由表单直接编辑 |
| `SmallCat` | smallint(3)，必填 | 小类；表单下拉来自 `SnSiiProductCategory` 树 |
| `Mid` | int(5)，必填 | 商家/供应商 ID；表单下拉来自 `SnSiiSupplier`，**不是产品品牌字段** |
| `Description` | varchar(100)，必填 | 产品描述 |
| `Quantity` | int(8)，必填 | 库存数量 |
| `InStock` | int(8)，必填 | 现货库存；旧表单为隐藏字段，模型要求必填 |
| `UnitPrice` | decimal(10,5)，必填 | 产品单价 |
| `ImgId` / `PdfId` | int，必填/默认 0 | 旧图片/PDF 资源 ID；表单不直接编辑 |
| `DataAttr` | text nullable | 规格参数；旧表单以每行 `Name^Value` 编辑，保存前转为 JSON |
| `PriceNew` | text nullable | 阶梯价格；旧表单以每行 `数量^价格` 编辑，保存前转为 JSON |
| `Md5` | char(32)，必填、唯一 | `PartNumber` 的 MD5；新建时计算 |
| `Image` | varchar(200) nullable | 图片路径（旧表单为文本输入 + CKFinder 选择按钮） |
| `Pdf` | varchar(200) nullable | PDF 路径（旧表单为文本输入 + CKFinder 选择按钮） |
| `IsPut` | tinyint(1)，必填 | 上架/展示状态；旧列表/保存处引用 `StatusHtml`，但 `config/params.php` 中未找到 `StatusHtml` 定义（旧代码潜在缺陷），枚举值需核实后再固化 |
| `Lifecycle` | tinyint(2)，默认 1 | `config/params.php`：`1 => Active`、`2 => Obsolete` |
| `RoHS` | tinyint(2)，默认 1 | `config/params.php`：`1 => RoHS Compliant`、`2 => RoHS non-compliant` |

**不存在于 `snsii_product` 的字段/能力**：

- **品牌字段**：无 `Brand` / `Manufacturer` 列。前台 `ProController::actionItem` 生成 JSON-LD 时把 `Mid` 对应供应商 `Name` 当作 `brand`，但这是旧 SEO 行为，不是可靠产品品牌字段；`SnSiiProductSearch` 规则中出现 `Manufacturer`、`Series` 是 schema 外字段，列表查询并未真正启用。
- **SEO 字段**：无独立 SEO title/keywords/description/canonical 列；旧站 SEO 信息由控制器根据型号、分类、供应商动态生成。
- **Datasheet 元数据**：无 Datasheet 标题/版本/解析状态等字段；只有 `Pdf` 路径、`PdfId`。
- **创建/更新审计字段**：无 `created_at` / `updated_at` / `updated_by` / 乐观锁版本列。
- **产品删除接口/动作**：旧后台 `ProductController` 只有 `actionIndex`（列表+内联快速修改）、`actionAdd($id=0)`（新建/复制）、`actionEdit($id)`、`actionHot($id)`、`actionHotList()`；**没有删除动作**。

### 3.2 旧后台产品控制器行为

| 动作 | 行为 | 关键缺口/风险 |
|---|---|---|
| 列表 `actionIndex` | 使用 `SnSiiProductSearch` + `ActiveDataProvider`；支持 `hasEditable` 的 POST 内联修改 `Quantity`、`UnitPrice` 等；列表视图列为 `id/PartNumber/Quantity/UnitPrice/Description`，操作按钮“设为热卖”“复制” | 无统一 JSON 契约；无可复用 API；列表默认仅按 `PartNumber` 前缀检索 `snsii_product_search`，其他筛选条件在 `SnSiiProductSearch` 中被注释；`hasEditable` 修改缺 CSRF 且直接走模型保存 |
| 新建/复制 `actionAdd($id=0)` | 加载 POST；查询 `SmallCat` 的 `Pid` 写入 `BigCat`；`PartUrl = Str::getLinks(PartNumber)`；`Md5 = md5(PartNumber)`；`save()`；随后向 `snsii_product_search` 插入 `id/PartNumber/BigCat/SmallCat/Mid`；`$id > 0` 时把已有产品载入表单用于复制 | 原始 SQL 拼接（例如分类查询）；新建时 `InStock` 是隐藏必填字段，空表单值可能触发校验失败（未运行验证）；插入搜索表不是事务；复制可能造成唯一键冲突；没有 API/JSON 错误处理 |
| 编辑 `actionEdit($id)` | `findOne($id)`，`load(POST) && save()`，成功后重定向列表 | **不重新计算 `BigCat` / `PartUrl` / `Md5`**；**不更新 `snsii_product_search`**；若改 `PartNumber` 或 `SmallCat`，派生字段与搜索索引可能不一致；无并发版本检查；无操作前后 diff/审计 |
| 热卖 `actionHot($id)` / `actionHotList` | 保存或更新 `snsii_product_hot`，并更新 `snsii_product.Quantity/UnitPrice`；存在原始 SQL 拼接 | 本工单 M2 未要求热卖管理，不应顺手纳入；仅作现状记录 |
| 全控制器 CSRF | `ProductController::$enableCsrfValidation = false` | 新管理 API 必须独立配置 CSRF/Token 防护，不能直接复用旧动作 |

### 3.3 旧后台产品表单字段（`modules/ejadmin/views/product/form.php`）

旧表单实际渲染/提交的字段：

- 基础：`PartNumber`、`PartUrl`、`SmallCat`（分类下拉）、`Mid`（供应商下拉）、`Description`、`Quantity`、`UnitPrice`、`IsPut`（checkbox）、`Lifecycle`（下拉）、`RoHS`（下拉）、隐藏 `InStock`
- 媒体路径：`Image`（文本输入 + CKFinder 选择图片）、`Pdf`（文本输入 + CKFinder 选择 PDF）
- 详细资料 Tab：`DataAttr` 多行文本、`PriceNew` 多行文本
- 未在表单中直接编辑：`BigCat`（新建由后端算）、`ImgId`、`PdfId`、`Md5`、`PartUrl`（新建由后端算，但编辑表单中仍显示可编辑）、`id`

**旧图片/PDF 机制**：旧表单通过 CKFinder 选择路径，管理端没有独立 JSON 文件上传 API；前台模型 `models/SnSiiProduct.php` 通过 `getSmallImg` / `getBigImg` / `getPdfUrl` 优先使用 `Image`/`Pdf` 路径，否则回退到 `ImgId`/`PdfId` 生成 URL。Phase 1 若要做图片/PDF 上传或替换，会超出当前工单“不包含文件存储系统重构”的边界，需要另行决策。

### 3.4 旧后台产品列表/筛选现状

- 现有列表搜索模型 `SnSiiProductSearch` 仅实际执行 `PartNumber` 前缀查询（通过 `snsii_product_search` 表）；其他 grid 筛选条件被注释。
- 无已实现的品牌筛选数据源；`Mid` 是供应商 ID，不能等同于品牌。
- `IsPut`、`Lifecycle`、`RoHS` 可作为后端字段返回，但旧列表并未提供完整的状态筛选 UI；新后台若启用状态筛选，应以现有字段定义为准，不自行重新定义业务枚举。
- 无“详情页”独立路由；旧 `edit` 页面承担加载已有数据的职责，但无只读详情视图。

---

## 4. 现有 API 能力与接口差距

### 4.1 现有公开 API（`config/api.php` / `web/api/*`）

| 项 | 现状 |
|---|---|
| 应用 ID | `morrishk-api-v1`，独立入口 `web/api/index.php`，`runtimePath = runtime/api` |
| 路由前缀 | `request.baseUrl = /api/v1` |
| 已实现路由 | `GET health`、`GET home`、`GET search`、`GET models/<mpn:.+>`、`POST inquiries` |
| 认证/会话 | `enableCookieValidation = false`；未注册 `user` / `session` / `db` 组件；无管理员登录、Cookie 或 Token 认证 |
| 数据库/业务写 | 不注册 `db`；无产品写接口；产品数据默认 `mock` 场景，`PRODUCT_DATA_PROVIDER` 默认 `mock`，`DSBIT_PRODUCT_READ_ENABLED` 默认 false |
| 公开契约文档 | `docs/phase1/03-api-contract.yaml` 仅列 `/health`、`/models/{mpn}`、`/home`、`/models`、`/search`、`/suggest`、`/categories/{slug}`、`/inquiries`、`/inquiries/{leadNo}`；无管理 API |
| 结论 | **现有 `/api/v1` 完全不能承担管理员认证或产品写操作**；不得复用它作为管理写接口，也不得为匹配新前端而改动公开 API 契约 |

### 4.2 工单建议接口 vs 现状

| 工单建议能力 | 建议路径（未冻结） | 现状 | 差距 |
|---|---|---|---|
| 管理员登录 | `/api/admin/auth/login` | 无 JSON 登录接口；仅旧站 `site/login` 表单登录 | 需新增管理认证 API + 明确的 Session/Cookie/CSRF 或 Token 方案 |
| 当前管理员 | `/api/admin/auth/me` | 无 | 需新增；返回当前身份与权限信息，不暴露密码哈希/敏感字段 |
| 退出登录 | `/api/admin/auth/logout` | 无 JSON 接口；旧 `site/logout` 为 GET 且无 CSRF | 需新增 POST 登出 + CSRF/Token + 服务端失效会话 |
| 产品列表 | `GET /api/admin/products` | 无；旧后台仅服务端 HTML 列表 | 需新增分页/筛选/字段契约；至少支持分页、名称/型号查询；品牌筛选待数据源决策 |
| 产品详情 | `GET /api/admin/products/{id}` | 无；旧后台编辑页直接加载 ActiveRecord | 需新增只读详情契约；需定义 ETag/版本或并发策略 |
| 创建产品 | `POST /api/admin/products` | 无；旧 `actionAdd` 是 HTML 表单动作 | 需新增；复用模型规则与派生字段逻辑；事务写 `snsii_product`、`snsii_product_search`、`snsii_product_stock`（如适用） |
| 编辑产品 | `PUT/PATCH /api/admin/products/{id}` | 无；旧 `actionEdit` 是 HTML 表单动作 | 需新增白名单字段更新、并发保护、BigCat/搜索索引一致性处理；不得物理删除 |

### 4.3 现有认证机制能否直接复用

**可以复用**：

- `SnSiiManage` 的账号模型、`Status=1` 有效账号过滤、`UserName`/`Email` 登录名匹配。
- `Yii::$app->security->validatePassword()` 的密码哈希校验方式。
- Yii2 的 Session / User 身份组件（若 Owner 选择 Cookie Session 方案）。

**不能直接复用/不能视为已满足**：

- 旧 `site/login` HTML 表单与 `site/logout`：不是 JSON API，退出无 POST/CSRF 保护，且 `SiteController` 继承 `SnSiiController`，在缺 `snsii_product_category` 的本地库上会 500。
- `AdminController` 的 `roles => ['@']`：只判断已登录，不判断管理员角色；`Role`/`NavList` 无服务端授权。
- `ProductController` 的 CRUD 动作：服务端渲染、CSRF 关闭、原始 SQL 拼接、编辑不更新搜索表/不重算派生字段，不能直接包装成管理 API 而不做服务端重构/校验。
- `config/api.php` 的 `/api/v1`：无 DB/session/user，且安全边界明确禁止加载旧后台会话；不可直接挂管理写接口。
- `SnSiiManage::findIdentityByAccessToken()`：返回 null，无现成 Token 能力。

---

## 5. 差距汇总（按工单模块）

### 5.1 M1 管理员登录与认证

| 工单要求 | 现状 | 差距结论 |
|---|---|---|
| 登录页面、用户名/邮箱 + 密码、错误反馈 | 仅旧服务端 HTML 登录页 | **缺失**：新后台 `/admin/login` 需新建 |
| 登录成功跳转后台首页、登录状态检测、未登录拦截 | 仅旧 `site/login` + `AdminController` 重定向 | **缺失**：需 `/api/admin/auth/*` 与前端路由守卫/会话恢复 |
| 退出登录、会话失效统一处理 | 旧 `site/logout` 为 GET、无 JSON 统一错误 | **缺失且旧动作不安全** |
| 刷新后恢复登录状态 | Yii2 Session 可支持，但新前端无认证客户端 | **缺失**：需 Cookie 会话或 Token 策略及 `/auth/me` 恢复流程 |
| 不在前端硬编码凭据、不把长期敏感 Credential 放 localStorage | 当前无后台前端 | 设计约束，需在实现阶段强制 |
| Cookie HttpOnly/Secure/SameSite/CSRF 或 Token 生命周期 | 旧 `config/web.php` 未显式配置 CSRF/Cookie 安全参数；旧产品控制器关闭 CSRF；无 Token | **关键差距**：必须由 Owner 先选认证方案 |
| 后端确认登录/失败，前端不伪造 | 需新 API 实现 | **缺失** |
| 不得隐藏菜单代替后端权限检查 | 旧后台正是菜单过滤 + `roles ['@']`；Role 未用于服务端鉴权 | **关键差距**：需定义管理员资格并在服务端校验 |
| 无管理登录 API 时先提交差距报告与认证方案 | 本文件 + `ADMIN_PHASE1_API_GAP_AND_AUTH_PROPOSAL.md` | 已按要求先提交报告，待 Owner 决策 |

### 5.2 M2 产品管理

| 工单能力 | 现状 | 差距 |
|---|---|---|
| 产品列表、分页、名称查询 | 旧 HTML GridView；搜索模型仅 PartNumber 前缀 | 需新增 JSON API（分页、名称/型号查询）；旧查询逻辑不完整 |
| MPN/型号查询（仅现有字段和接口支持时） | `PartNumber` 存在且唯一；旧搜索走 `snsii_product_search` 前缀 | 可实现，但需确认“名称查询”映射到 `PartNumber` 还是 `Description`（无独立 Name 字段） |
| 品牌筛选（仅在已有可靠数据来源时） | **无品牌字段**；`Mid` 是供应商；旧 JSON-LD 的 brand 来自供应商名 | **不可启用**：需 Owner/业务确认品牌来源；不得自行推断或用供应商冒充品牌 |
| 产品状态筛选（以现有状态定义为准） | `IsPut` 有字段但 `StatusHtml` 定义缺失待核实；`Lifecycle`/`RoHS` 有 params 定义 | 可做但需先确认 `IsPut` 取值语义；不得自行新增状态 |
| 产品详情：基础信息、型号/品牌、分类、规格参数、图片、Datasheet、SEO | 有 `PartNumber`、分类、`DataAttr`、`Image`/`Pdf`；**无品牌、无独立 SEO 字段、无 Datasheet 元数据** | 详情可展示已有字段；品牌/SEO/Datasheet 元数据不展示或按 Owner 决策另行扩展，不在 Phase 1 擅自造字段 |
| 产品创建：表单、必填/格式校验、成功失败反馈、防重复提交 | 旧 `actionAdd` 可表单新建/复制；无 JSON API、无统一错误、无幂等/防重 | 需新增 API；服务端校验/唯一冲突映射/幂等或防重策略 |
| 产品编辑：回读、修改允许字段、保存反馈、防覆盖 | 旧 `actionEdit` 回读并整模型保存；无版本控制；派生字段/搜索索引不更新 | 需新增 API；字段白名单、ETag/版本或等效并发保护、派生字段与搜索表一致性处理 |
| 只能操作后端明确允许字段 | 旧表单有部分字段可编辑；但直接 `load()` POST 存在批量赋值面 | 新 API 必须显式字段白名单，禁止 `BigCat/Md5/PartUrl` 等由客户端任意覆盖 |
| 不伪造记录/品牌/分类，不改变 MPN/唯一性规则 | 旧规则 `PartNumber` 唯一、`Md5` 唯一，`PartUrl/Md5` 由 PartNumber 生成 | 必须保留；PartNumber 编辑策略需 Owner 裁定 |
| 删除默认不纳入本期 | 旧后台无删除动作 | 保持不实现物理删除 |
| 保存前后数据反馈 | 旧后台无结构化 diff/审计 | 可在新 API 返回前后快照或变更摘要（不涉及数据库新表） |

### 5.3 M3 后台基础布局

| 要求 | 现状 | 差距 |
|---|---|---|
| 左侧菜单、顶部导航、管理员信息、退出、产品菜单、面包屑、统一加载/空/错误态、基础响应式 | 无任何后台前端实现；旧后台为 Bootstrap 4 服务端布局 | **全部缺失**；Refine/AntD 6/ProComponents 未安装，版本与 Next 16/React 19 兼容性未验证 |

### 5.4 工单明确不包含（Phase 1 边界，不得扩张）

订单、询盘、客户、用户/角色完整重构、分类独立 CRUD、文件存储系统重构、Datasheet 批量导入、PDF Parser/OCR、批量导入导出、审批流、数据库迁移/表结构重构、OAuth/Keycloak 引入或认证体系替换、生产部署/正式切流、旧版后台删除/下线，以及产品物理删除。

---

## 6. Stage 0 结论

1. **当前仓库没有可用的 `/api/admin/*` 管理后端，也没有 `/admin` 前端。** 只有旧 Yii2 服务端 HTML 后台（`modules/ejadmin`）和独立的公开只读/询盘 API（`/api/v1`）。
2. **登录认证差距最大，且必须先做方案决策**：现有登录是面向旧页面的 Session 表单登录；无 JSON API、无 Token 能力、无服务端角色授权；旧产品控制器关闭 CSRF；`Role=2` 的管理员语义未在服务端有效使用。直接包装旧接口不满足工单安全要求。
3. **产品数据模型可支撑基础 CRUD，但存在明确缺项**：无品牌字段、无 SEO 字段、无 Datasheet 元数据；`Mid` 只能当供应商；`Image`/`Pdf` 是路径字符串；`PartNumber`/`Md5` 唯一，且编辑旧逻辑不重算 `BigCat/PartUrl/Md5`、不更新 `snsii_product_search`，新 API 必须处理这些一致性边界。
4. **本地数据库状态不足以直接支撑真实联调**：5.7 `morris` 只有 20 张表且缺关键表（旧站 500）；8.0 `morrishk_demo` 有 31 张表但属于不同版本实例；Phase 1 开始前需 Owner 指定可用于本地真实 API 测试的数据库方案，且仍不得修改数据库结构或使用生产数据。
5. **前端技术路线存在文档冲突**：旧预决策明确后台为独立 React/Vite SPA、不并入 Next.js；本工单要求复用 `frontend/` Next.js `/admin/*`。需要 Owner 在 Stage 1 前明确采用哪一方案并追加变更记录。
6. **Stage 1/2 尚未获授权**：本文件仅完成 Stage 0 现状与差距说明。下一步需要 Owner 对 `ADMIN_PHASE1_API_GAP_AND_AUTH_PROPOSAL.md` 中的认证/架构/字段决策项作出裁定，并明确 Stage 1 实施范围、工作树与本地数据库后，方可进入代码实施。

---

## 7. 后续交付物（待授权后）

按工单“八、交付物”与阶段要求：

1. 本文件：`ADMIN_PHASE1_BASELINE.md`（Stage 0 核心交付）
2. `ADMIN_PHASE1_API_GAP_AND_AUTH_PROPOSAL.md`（接口差距报告与认证方案选项，待 Owner 决策）
3. `ADMIN_PHASE1_IMPLEMENTATION_PLAN.md`（实施计划草案，待 Owner 批准后执行）
4. 后续 Stage 1–3 获批后才产生的产物：后台前端代码、已授权的 Yii2 管理 API 代码、测试、API 接口说明、本地启动与联调说明、`ADMIN_PHASE1_ACCEPTANCE_REPORT.md`、固定 Git Commit/文件清单/SHA-256 清单。

> 当前均未创建或修改任何后台前端、Yii2 管理 API、测试代码、数据库结构或生产配置。
