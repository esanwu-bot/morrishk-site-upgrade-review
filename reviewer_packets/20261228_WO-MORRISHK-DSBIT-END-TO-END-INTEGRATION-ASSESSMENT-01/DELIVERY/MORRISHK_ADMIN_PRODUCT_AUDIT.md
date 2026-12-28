# MORRISHK_ADMIN_PRODUCT_AUDIT — Morrishk 后台产品能力与数据模型审计

## 0. 评估基线与授权声明

- 工单：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`；评估日期：2026-12-28（UTC+8）。
- 工单原文仍为 `PROPOSED_NOT_APPROVED`；本次按 Owner 会话直接指示做**只读**盘点，不改写工单状态，不构成实施授权。
- 未修改代码、数据库、角色/权限、OAuth/ACL，未创建产品、上传 PDF 或启动 Parser。

| 引用代号 | 仓库 / 目录 | 分支 | Commit |
|---|---|---|---|
| `MR-REV1` | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | `feat/wo-web-product-query-local-01-rev1` | `0146cee49adb88cf6cff203b5e8629358ea079a5` |
| `DSB-T3` | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/wo-admin-parser-run-review-01` | `a97fda181a38a502976a3ec544e56c78bbaff1d2` |
| `REVIEW-HEAD` | `E:\workspace\独立站\morrishk-site-upgrade-review` | `review/20261127-f04-b5-v0-6` | `c3b6935e9cdc6008326e132580a7df536711217d` |

## 1. 结论先行

1. **Morrishk 后台实际存在的是旧 Yii2 `modules/ejadmin` 管理模块，不是文档中的新 React/Ant Design 后台。** `docs/phase1/06-admin-frontend-technology-decision.md` 明确写的是“预决策/方向已定，实施前需一次确认，不构成开发批准”；没有新后台工程、没有 `/api/admin/v1` 实现。[MR-REV1: `docs/phase1/06-admin-frontend-technology-decision.md:1-10,25-33,145-160`]
2. **已有商品管理能力是旧 MySQL 同表直接维护**：商品列表/快速修改、新增/编辑、热门商品、分类、供应商/厂家页、账户/管理员维护。商品核心字段是 `PartNumber、Mid、SmallCat、Description、Quantity、UnitPrice、Image、Pdf、IsPut、Lifecycle、RoHS、DataAttr、PriceNew`，无独立 Brand、无结构化参数表、无 Document/Version、无 Evidence、无 Parser Run、无正式参数审核发布。[MR-REV1: `modules/ejadmin/models/SnSiiProduct.php:12-30,50-58`]
3. **后台产品“发布”只是旧 `IsPut`/`Lifecycle` 字段和保存动作**，不存在 Ds Bit 式身份确认、资料校验、产品审核、正式参数审批、发布同步或撤回审计；旧前台 `ProController` 直接读取旧表展示。[MR-REV1: `modules/ejadmin/controllers/ProductController.php:32,70-71,90-114,172`；`views/product/form.php:96-98`]
4. **PDF 入口只是产品表单的 `Pdf` 路径文本框 + CKFinder“选择PDF”按钮**；没有上传后登记 Document/Version、没有 PDF 解析触发、没有解析状态/Evidence 展示、没有审核/发布记录。[MR-REV1: `modules/ejadmin/views/product/form.php:95,127-128`]
5. **权限存在重大边界缺口**：旧后台基类 `commands/AdminController.php` 只校验 `Yii::$app->user->isGuest`，`AccessControl` 只有 `roles => ['@']`；`SnSiiManage` 的 `Role`（1 注册会员/2 管理员）和 `NavList` 只用于账号字段与菜单显示，未在商品等后台动作上做服务端角色/权限校验；`ProductController` 还设置了 `public $enableCsrfValidation = false`。本报告只披露，不修改。[MR-REV1: `commands/AdminController.php:35-57`；`modules/ejadmin/models/SnSiiManage.php:38-39,53-58,84-86`；`modules/ejadmin/views/layouts/header.php:18-41`；`modules/ejadmin/controllers/ProductController.php:30`]
6. **Morrishk 后台与 Ds Bit 无任何共享数据模型或写入接口**：后台不调用 Ds Bit API，Ds Bit 也不会写入旧 MySQL；两者当前只存在概念名称相似（Product/Brand/参数/PDF），不存在已验证实体映射。

## 2. 现有后台模块与功能盘点

### 2.1 模块/控制器目录

| 控制器/模块 | 作用（基于代码可见行为） | 证据 |
|---|---|---|
| `modules/ejadmin/controllers/ProductController.php` | 商品列表、快速改 `IsPut`、新增/编辑、热门产品 | `[MR-REV1: modules/ejadmin/controllers/ProductController.php:32,70,90,125,172]` |
| `CategoryController`、`NewsController`、`HelpController`、`InfoController`、`AdController` | 分类、新闻、帮助、信息页、广告等旧站内容/目录管理 | `[MR-REV1: modules/ejadmin/controllers/ 文件清单：Account/Ad/Api/Category/Default/Help/Info/Manage/News/Product]` |
| `ManageController`、`SnSiiManage` | 管理员/账号记录维护；列表设置 `Role=2` 查询参数；新增/编辑/删除账号、改密码/状态 | `[MR-REV1: modules/ejadmin/controllers/ManageController.php:27-32,41-91]` |
| `AccountController` | 当前用户资料/修改密码 | `[MR-REV1: modules/ejadmin/controllers/AccountController.php:26-54]` |
| `DefaultController` | 后台默认入口页 | `[MR-REV1: modules/ejadmin/controllers/DefaultController.php:17]` |
| `controllers/MfrController.php`（前台） | 厂家/供应商列表与详情，按 `SnSiiSupplier` 与 `snsii_product_search.Mid` 聚合产品 | `[MR-REV1: controllers/MfrController.php:26-77]` |
| `controllers/ProController.php`（前台） | 旧站产品分类/列表/详情/询价 | `[MR-REV1: controllers/ProController.php:38,91,165,295]` |

> 未发现品牌管理控制器、品牌模型或品牌视图目录；`modules/ejadmin/views/` 只有 `account/ad/category/default/help/info/layouts/manage/news/product`。`MfrController` 面向 `SnSiiSupplier` 商家/厂家，不等同于 Brand Registry。[MR-REV1: `modules/ejadmin/views/` 目录；`controllers/MfrController.php:17,26-77`]

### 2.2 现有商品字段与保存行为

| 字段/行为 | 实际含义 | 对目标集成的意义 | 证据 |
|---|---|---|---|
| `PartNumber`、`PartUrl`、`Md5` | 型号、URL 名、`md5(PartNumber)`；新增时由控制器生成 `PartUrl/Md5` | 可作为旧系统 MPN 文本，但无品牌归一/冲突/确认状态，不应直接等同 Ds Bit `mpn_norm` | `[MR-REV1: modules/ejadmin/models/SnSiiProduct.php:12-16,50-58]`；`[MR-REV1: modules/ejadmin/controllers/ProductController.php:99-100]` |
| `SmallCat`、`BigCat` | 分类 ID（后台表单选择 `SmallCat`，控制器推导 `BigCat` 写入搜索表） | 旧分类体系，不是 Ds Bit taxonomy/分类边 | `[MR-REV1: modules/ejadmin/views/product/form.php:88-89]`；`[MR-REV1: modules/ejadmin/controllers/ProductController.php:97,109-114]` |
| `Mid` | 商家/供应商 ID；旧前台 `MRow` 把其名称展示为厂家/品牌语义 | 不是独立 Brand 字段；不能证明与 Ds Bit brand identity 对应 | `[MR-REV1: modules/ejadmin/models/SnSiiProduct.php:16]`；`[MR-REV1: controllers/ProController.php:374,429]` |
| `Description`、`Quantity`、`UnitPrice`、`PriceNew` | 描述、库存、单价、阶梯价文本（`PriceNew` 解析后存 JSON） | 旧交易字段；B1 新纯询价页不展示价格/库存；不能直接映射 Ds Bit 参数 | `[MR-REV1: modules/ejadmin/models/SnSiiProduct.php:23-24,68-80]`；`[MR-REV1: views/product/form.php:90-93,112-113]` |
| `Image`、`ImgId`、`Pdf`、`PdfId` | 图片路径/ID、PDF 路径/ID | 没有 Document/Version/SHA/解析状态；旧 PDF 只是字符串引用 | `[MR-REV1: modules/ejadmin/models/SnSiiProduct.php:22-27,57]`；`[MR-REV1: views/product/form.php:94-95]` |
| `IsPut`、`Lifecycle`、`RoHS` | 上下架/发布状态、生命周期、RoHS 下拉值 | 只靠表单直接修改，无状态机/审批/校验/审计 | `[MR-REV1: views/product/form.php:96-98]`；`[MR-REV1: modules/ejadmin/controllers/ProductController.php:70-71]` |
| `DataAttr` | 自由文本参数（按行、`^`/`:` 解析成键值 JSON；前台用 `md5(名称)` 翻译键） | 没有参数类型/单位/条件/来源/置信度/候选/正式状态；无法直接作为 Ds Bit Formal Parameter | `[MR-REV1: modules/ejadmin/models/SnSiiProduct.php:83-95]`；`[MR-REV1: controllers/ProController.php:321-329]` |
| 产品保存/搜索投影 | 控制器直接写 `snsii_product` 并同步 `snsii_product_search`；无事务/审核/发布事件 | 旧站自有 MySQL 写入，不经过 Ds Bit API、无发布同步 | `[MR-REV1: modules/ejadmin/controllers/ProductController.php:90-114,172]` |

## 3. 后台功能：已存在 / 仅占位 / 需新增

| 能力域 | 当前状态 | 具体事实与依据 |
|---|---|---|
| 产品管理 | **已存在（旧实现）** | 商品列表、新增/编辑、快速上下架、热门管理、直接写 `snsii_product` 与 `snsii_product_search`。[MR-REV1: `modules/ejadmin/controllers/ProductController.php:32-172`] |
| 文档/PDF 管理 | **仅旧字段入口，非完整功能** | 表单 `Pdf` 文本框 + CKFinder 按钮；无上传处理、无 Document/Version 表、无 SHA、无解析登记；`SnSiiProduct` 只有 `Pdf/PdfId` 字段。[MR-REV1: `views/product/form.php:95,127-128`；`models/SnSiiProduct.php:22-27`] |
| 品牌管理 | **未发现** | 无 Brand 控制器/模型/视图；`MfrController` 是供应商/厂家页；商品没有 Brand 字段。[MR-REV1: `controllers/MfrController.php:26-77`；`modules/ejadmin/views/` 目录；`models/SnSiiProduct.php:12-30`] |
| 产品参数管理 | **仅自由文本字段** | `DataAttr` 文本域，保存时解析为键值 JSON；无参数类型、单位、分组、条件、Evidence、候选/正式状态。[MR-REV1: `views/product/form.php:112`；`models/SnSiiProduct.php:83-95`] |
| PDF 上传或导入入口 | **仅图片/PDF 资源选择器；无解析入口** | `Pdf` 文本框与 CKFinder JS；“选择PDF”只是把资源路径填入字段，不调用 Ds Bit/Document/Parser。[MR-REV1: `views/product/form.php:94-95,127-128`] |
| 产品审核与发布 | **未实现审批流** | `IsPut` 复选框 + `Lifecycle` 下拉直接保存；无审核人/审核记录/驳回/撤回/正式参数审批；前台直接读旧表。[MR-REV1: `views/product/form.php:96-98`；`controllers/ProductController.php:70-71,172`] |
| 用户角色与权限 | **仅登录门槛 + 菜单显示；无动作级 RBAC** | `AdminController` 只要求登录 `roles=['@']`；`Role`/`NavList` 仅账号属性与 `header.php` 菜单过滤；`ManageController` 列表设 `Role=2` 不等于访问控制；`ProductController` 关闭 CSRF。[MR-REV1: `commands/AdminController.php:35-57`；`modules/ejadmin/models/SnSiiManage.php:38-39,57-58,84-86`；`modules/ejadmin/views/layouts/header.php:18-41`；`controllers/ProductController.php:30`] |
| 操作审计 | **未发现后台商品操作审计** | 商品控制器直接读写表，无审计事件模型/日志调用；旧后台未见对应 audit 表或服务。[MR-REV1: `modules/ejadmin/controllers/ProductController.php` 全文] |
| 新后台前端工程 | **未实施，仅预决策文档** | `docs/phase1/06-admin-frontend-technology-decision.md` 标题与正文明确“预决策、方向已定、实施前需一次确认、不构成开发批准”；没有独立 React/Vite 工程目录。[MR-REV1: `docs/phase1/06-admin-frontend-technology-decision.md:1-10,27-33]`；仓库顶层目录清单无独立后台前端工程] |
| 与 Next 新前台共享模型 | **未共享** | Next 前台使用 `frontend/src/lib/api` 的 TS DTO/Mock；旧后台与旧前台使用 Yii2 `SnSiiProduct` MySQL 结构；两者字段名/语义/数据源均不同。[MR-REV1: `modules/ejadmin/models/SnSiiProduct.php:12-30`；`frontend/src/lib/api/mock/catalog.ts:48-130`] |
| 与 Ds Bit 共享/集成 | **未实现** | 后台无 Ds Bit HTTP Client、OAuth/Token、Product/Document/Evidence API 调用；Ds Bit Admin 也无写旧 MySQL 的代码。[MR-REV1: `service/dsbit/DisabledDsBitProductProvider.php:10-14`；DSB-T3: `admin/src/dsbit_admin/app.py:201-594`] |

## 4. 前后台共享数据模型与差异

### 4.1 旧 Yii2 前后台（同一 MySQL）

- 共享表/字段：旧后台写 `snsii_product`、`snsii_product_search`；旧前台 `ProController` 从 `snsii_product_search` 取列表、从 `snsii_product` 取属性/价格/PDF/商家。[MR-REV1: `modules/ejadmin/controllers/ProductController.php:90-114`；`controllers/ProController.php:246-259,295-329]`
- 共享语义是“旧站商品记录 + 文本参数 + 文本价格/PDF”；不包含 Ds Bit 的 `product_id / product_identity / product_document / document_version / parser_run / evidence_manifest / artifact_review / formal parameter` 等实体。

### 4.2 Next 新前台 vs 旧后台

| 维度 | 旧 Yii2 后台/旧前台 | Next 新前台 |
|---|---|---|
| 数据源 | MySQL `snsii_*` | `API_MODE=mock` → 前端 TS Mock；或 `API_MODE=real` → Yii2 Mock API；`product-finder` → Yii2 BFF MockProvider |
| 产品标识 | `PartNumber`、`id`、`Md5` | Mock 型号；`product-finder` 的 `pbk1_<64hex>` 合成业务键 |
| 参数 | `DataAttr` 自由文本/JSON | 旧 DTO `params`（有 `unit`）；新 DTO `attributes`（无单位、无 Evidence） |
| 文档 | `Pdf` 字符串路径 | 旧 DTO `documents`（`type/url`）；新 DTO `documents`（`ref/version/label/type`） |
| 发布/审核 | `IsPut`/`Lifecycle` 直接保存 | 无后台，无审核/发布 UI |
| Evidence/解析状态 | 无 | 无 |
| 证据 | `[MR-REV1: models/SnSiiProduct.php:12-30]`；`[MR-REV1: controllers/ProController.php:321-329]` | `[MR-DOCS: API_CONTRACT_LOCAL.md:49-64]`；`[MR-REV1: frontend/src/components/product/SpecTable.tsx:39-59]` |

## 5. 后台视角的差距清单

| 编号 | 差距 | 对目标链路的影响 | 当前状态 |
|---|---|---|---|
| A-01 | 无独立品牌管理/品牌归一/别名/冲突裁决 | 无法支撑 Ds Bit Brand identity 映射或 Morrishk 品牌展示同步 | 未实现 |
| A-02 | 无结构化产品参数、单位、条件、来源引用 | 无法接收或展示 Formal Parameter / Evidence | 未实现 |
| A-03 | 无 Document/Version/Artifact/Parser Run 模型 | 无法从前台/后台发起 PDF 解析、追溯版本与解析状态 | 未实现 |
| A-04 | 无产品审核、驳回、发布、撤回、审计状态机 | 无法承接 Ds Bit 的产品审核/发布门禁 | 未实现 |
| A-05 | 无服务端细粒度 RBAC；`Role`/`NavList` 非安全边界；商品控制器关闭 CSRF | 旧后台存在越权/CSRF 风险；不能直接承载新产品审核/发布职责 | 未修复（仅披露） |
| A-06 | 无 Ds Bit API Client / OAuth Token 管理 | 无法按批准 API 读取真实产品主档或 Evidence | 未实现 |
| A-07 | 新旧前台/后台数据模型割裂 | 后续切换可能重复维护/字段不一致 | 待 Owner 决策系统归属与切换方案 |

## 6. 对验收问题的回答（后台部分）

1. **Morrishk 当前哪些产品功能真实可用？**
   - 旧 Yii2 后台商品 CRUD、快速上下架、热门产品、分类/内容维护、管理员账号维护：代码存在，属于旧站生产实现；本次未启动线上验证。[MR-REV1: `modules/ejadmin/controllers/*`；`README.md §1`]
   - 旧 Yii2 前台产品列表/搜索/详情/询价：代码存在，读写旧 MySQL；本次未启动线上验证。[MR-REV1: `controllers/ProController.php`；`views/pro/*`]
   - Next 新前台仅旧 Mock 页面与本地合成 `product-finder` 闭环；没有真实产品主档能力。

2. **哪些功能仍使用 Mock 或旧数据？**
   - Next 旧页面：默认前端 TS Mock；`API_MODE=real` 时仍请求 Yii2 旧 API，而旧 API 由 `MockProductViewRepository` 提供 Mock。[MR-REV1: `frontend/src/lib/api/client.ts:33,197-268`；`service/products/ProductServiceFactory.php:34-43`]
   - Next `product-finder`：本地合成 `MockProductQueryProvider`，数据 `SYNQ-*` / `MOCK / SYNTHETIC`。[MR-REV1: `config/api.php:94-98`；`service/products/query/MockProductQueryFixtures.php:6-16`]
   - 旧 Yii2 前台/后台：使用旧 MySQL `snsii_*` 生产数据（如线上库有数据）；不是 Mock，但也不是 Ds Bit 产品主档，且无 Document/Version/Evidence/Formal 模型。

3. **Morrishk 能否通过已批准 API 读取真实产品主档？** 不能；无真实 Ds Bit Provider、无 OAuth Client、无已冻结/生产可用的搜索/详情/Evidence API。详见 `DSBIT_API_INTEGRATION_AUDIT.md`。

4. **哪些产品读取和 Evidence 读取接口已经实现？**
   - Morrishk 侧：旧 `/api/v1/health|home|search|models/<mpn>|inquiries`（Mock 仓储）；新增 `/api/v1/products/query`、`/api/v1/products/detail/<key>`（本地 MockProvider）。没有 Evidence 读取接口。[MR-REV1: `config/api.php:61-72`；`service/products/ProductServiceFactory.php:20-43`]
   - Ds Bit 侧：只有局部 `product.read` 单文档接口与 Admin 内部证据查看接口，见 `DSBIT_API_INTEGRATION_AUDIT.md` 与 `DSBIT_PDF_PIPELINE_AUDIT.md`。

5. **需要哪些 Owner 决策？** 见 `RISKS_AND_OWNER_DECISIONS.md`，后台相关至少包括：旧后台改造还是新建 React/AntD 后台、旧后台 RBAC/CSRF 整改范围、旧 MySQL 与 Ds Bit 哪一方是产品主档系统、旧站迁移/切换与双轨期限。

## 7. 未验证事项与披露

- 未启动旧 Yii2 应用、未连接旧 MySQL、未执行旧后台页面操作；对旧后台功能的判断来自代码静态盘点，不把“代码存在”写成“线上运行已验证”。
- 未检查生产服务器部署/权限配置；`Role`/`NavList` 与 `AccessController` 缺口是源码可见事实，需独立安全评估后再确定整改方案，不能在本次只读评估中擅自修复。
- 未将旧 `DataAttr`/`Pdf`/`Mid` 直接认定为 Ds Bit Formal Parameter/Document/Brand 的已成立映射。