# WO-MORRISHK-ADMIN-01 — 接口差距报告与认证方案（Stage 0）

> 工单状态：`PROPOSED_NOT_APPROVED`  
> 文档状态：`PROPOSED_NOT_APPROVED` / `CONTRACT_NOT_FROZEN`  
> 日期：2026-12-29  
> 关联基线：`ADMIN_PHASE1_BASELINE.md`  
> 说明：以下接口路径、字段与认证方案均为**供 Owner 决策的提案**，不是既有接口，也未冻结；未获明确批准前不得据此编写实现代码。

---

## 1. 接口差距结论

### 1.1 已有可复用的接口/能力

| 能力 | 现有位置 | 复用结论 |
|---|---|---|
| 管理员身份模型与密码哈希校验 | `SnSiiManage` + `LoginForm` + `Yii::$app->security->validatePassword` | 可在服务端复用账号有效性（`Status=1`）与密码校验；不直接暴露旧登录 HTML 动作 |
| Yii2 Session/User 组件 | `config/web.php`（`identityClass = SnSiiManage`、`enableAutoLogin = true`） | 若 Owner 选择 Cookie Session 方案，可作为基础；但必须补齐 Cookie/CSRF/过期/登出/角色控制 |
| 产品 ActiveRecord 与字段规则 | `modules/ejadmin/models/SnSiiProduct`、`SnSiiProductSearch` | 可复用规则与表结构；但旧控制器动作不能直接当 JSON API |
| 公开只读 API 契约 | `config/api.php` 路由 `/api/v1/*` | **仅公开只读/询盘**，无 DB/session/user；不可用于管理认证或写操作 |

### 1.2 明确不存在的接口

- 无 `/api/admin/auth/login`
- 无 `/api/admin/auth/me`
- 无 `/api/admin/auth/logout`
- 无 `/api/admin/products`（GET/POST）
- 无 `/api/admin/products/{id}`（GET/PUT/PATCH）
- 无任何管理员 Token 签发、刷新、撤销接口；`SnSiiManage::findIdentityByAccessToken()` 返回 `null`
- 无产品图片/PDF 上传 JSON API；旧后台依赖 CKFinder 选择路径
- 无操作审计 API/表

### 1.3 服务端角色与权限差距

| 项 | 现状 | 影响 |
|---|---|---|
| `AdminController` 访问条件 | `AccessControl roles => ['@']`，只要求已登录 | 任意 `Status=1` 的 `SnSiiManage` 账号可通过认证进入旧后台控制器（本机 5.7 库 180 个 active 账号，其中 Role=1 有 174 个、Role=2 有 6 个） |
| `Role` | 仅在 `ManageController` 查询管理员列表时设置 `Role=2`；无任何控制器按 Role 拦截动作 | 不能假定 Role=2 已被服务端强制；语义需 Owner 确认 |
| `NavList` | 仅在 `modules/ejadmin/views/layouts/header.php` 中控制菜单显示；UserId=1 时特殊回退显示全部菜单 | 不是服务端授权；不能把隐藏菜单当权限控制 |
| 旧后台产品写操作 CSRF | `ProductController::$enableCsrfValidation = false` | 不能照搬旧控制器写接口；新 API 必须启用 CSRF 或 Token 保护 |
| 登出动作 | 旧 `site/logout` 无 POST/CSRF 限制 | 新 API 必须使用 POST + CSRF/Token，并由服务端销毁会话 |

---

## 2. 认证方案候选（待 Owner 选择）

### 2.1 方案 A（建议）：Yii2 服务端 Session + HttpOnly Cookie + CSRF Token

**核心思路**

- 管理员通过 `POST /api/admin/auth/login` 提交用户名/邮箱与密码；Yii2 服务端用 `SnSiiManage::findByUsername()`（仅 `Status=1`）与 `Yii::$app->security->validatePassword()` 验证。
- 登录成功后在服务端建立 Yii2/PHP Session；浏览器只持有 **HttpOnly、Secure（生产/HTTPS 必开）、SameSite=Lax（同源部署）** 的会话 Cookie，不把长期 Token 存入 `localStorage`/`sessionStorage`。
- 前端从登录/`/auth/me` 响应获取短期 CSRF Token（或可读的非敏感 CSRF Cookie），所有写请求（POST/PUT/PATCH/DELETE）通过自定义请求头（例如 `X-CSRF-Token`）携带；服务端校验 CSRF。
- `GET /api/admin/auth/me` 通过服务端 Session 识别当前管理员并返回最小身份信息；未登录返回 401。
- `POST /api/admin/auth/logout` 校验 CSRF 后调用服务端登出、销毁 Session、清理 Cookie；旧会话立即失效。
- **不启用**旧后台的 30 天 `rememberMe` 默认值；管理会话使用较短的服务端过期时间（具体值待 Owner 确认），不做长期自动登录 Cookie。若要支持“记住我”，必须单独论证并重新评估安全边界。

**部署拓扑（与方案 A 配套，需 Owner 确认）**

1. **推荐：同源路径部署**。生产/预发通过反向代理将 `/admin` 路由到 Next.js、`/api/admin` 路由到 Yii2，浏览器视角为同一 origin；Cookie 为第一方 Cookie，无 CORS 通配，CSRF 防护最简单。此方案不改变公开 `/api/v1` 边界。
2. 本地开发：Next.js `127.0.0.1:3000` 与 Yii2 `127.0.0.1:8080` 端口不同但同站；若直连，需要服务端对精确 Origin 放行并允许 credentials，同时保留 CSRF；或仅在本地开发使用同源反向代理/Next 开发代理。禁止 `Access-Control-Allow-Origin: *` 与 `Access-Control-Allow-Credentials: true` 组合。
3. 生产不新增 Node 服务到旧站机器的限制仍按既有部署边界执行；本工单不授权生产部署。

**优点**

- 符合工单“优先复用 Yii2 已有的安全认证机制”。
- 无需新建 Token 签发/刷新/撤销体系；无前端持久化 Credential。
- 服务端可直接用 `Yii::$app->user->logout()` 及 Session 销毁实现退出；权限判断集中服务端。
- 同源部署下 Cookie + CSRF 是成熟方案。

**必须补齐的安全控制（Stage 1 实现并测试）**

- 登录成功/失败统一 JSON 错误（不泄露账号是否存在），失败响应不包含堆栈；记录不含密码的审计日志；对登录失败做基本限速/退避（阈值待 Owner 确认）。
- 登录后调用 `session_regenerate_id(true)`（Yii Session 可用 `regenerateID(true)`）防会话固定。
- 明确 Session Cookie 的 `HttpOnly`、`Secure`（HTTPS/生产）、`SameSite`、`path`、`domain`、过期时间；开发环境是否允许 `Secure=false` 需单独配置，不得把开发配置带入生产。
- 所有写接口校验 CSRF；`logout` 仅 POST；`GET` 接口不做状态变更。
- 管理 API 独立于公开 API：不修改 `/api/v1` 契约；不要让公开 API 加载后台 Session 或 DB。
- 明确管理员资格判定（见 §4 D-ADM-03），在登录后及 `/auth/me` 每次请求校验，非管理员返回 403 且不建立可访问管理接口的会话（或登录后立即拒绝，不签发管理权限）。
- 新管理 API 入口不暴露 `YII_DEBUG`/Gii/Debug 模块；建议使用独立的管理 API 配置/入口或明确隔离旧 Web 应用，避免复用 `web/index.php` 的 dev 硬编码配置。
- 若新建独立管理 API 配置（建议选项 A1）：使用单独的 `config/admin-api.php` + `web/admin-api/index.php`，显式注册 `db`、`user`（`SnSiiManage`）、`session`、`request`、`errorHandler`、JSON `response`；**不加载**旧 `params['UrlRules']`、旧页面控制器、公开 API 配置或 debug/gii。必须验证与旧站同域 Session/Cookie 不互相干扰（若仅服务新后台，可使用独立 Session 名称/Cookie 路径；若需共用旧站会话则另行论证，Phase 1 不建议共用）。
- 使用 ActiveRecord/服务层校验与事务，所有查询参数化/绑定；禁止旧控制器式 SQL 字符串拼接。

**不选方案 A2（直接放进旧 `config/web.php`）的理由**

- 旧 Web 应用硬编码 dev/debug 配置、旧 `SiteController`/`SnSiiController` 初始化依赖 `snsii_product_category`，且可能加载旧后台行为；与“管理 API 明确认证授权、最小暴露面”的目标冲突。仅作为备选，需额外隔离措施。

---

### 2.2 方案 B：服务端不透明 Token（或签名 JWT）

- 登录返回 Token（推荐不透明随机 Token，服务端存储可撤销状态；若用 JWT 必须实现撤销/黑名单与密钥轮换）。
- 前端必须明确存储策略：**不得把长期 Token 写入 localStorage**；若使用内存 + 刷新 Cookie，需定义 refresh token 生命周期、轮换、撤销、CSRF/重放防护。
- 需要新增 Token 表/存储或缓存、过期、刷新、撤销、登出失效、并发会话管理；现有 `SnSiiManage::findIdentityByAccessToken()` 为 `null`，无任何现成能力。
- 与旧 Yii2 Session 登录体系并存会增加两套认证语义；Phase 1 需要更多实现和测试范围。

**结论**：除非 Owner 明确要求前后端完全跨域且无法建立同源路径/反向代理，否则不建议在 Phase 1 引入 Token 体系。

---

### 2.3 方案对比摘要

| 维度 | 方案 A：Session Cookie + CSRF（建议） | 方案 B：Token |
|---|---|---|
| 复用 Yii2 现有认证 | 高（`SnSiiManage`、Session、`validatePassword`） | 低（需新建 Token 体系） |
| 前端凭据存储 | 无长期凭据；HttpOnly Cookie | 需定义内存/刷新/撤销策略，风险更高 |
| 退出/失效 | 服务端 Session 销毁即失效 | 需服务端撤销表/黑名单 |
| CSRF | 必须显式实现并测试 | Cookie 模式仍需防 CSRF；纯 Authorization header 需防 XSS 窃取 Token |
| 跨域复杂度 | 推荐同源路径部署后低 | 与部署拓扑相关，但需管理 Token 生命周期 |
| Phase 1 范围 | 可控 | 明显扩大，不建议 |

---

## 3. 建议的管理 API 契约（未冻结）

> 以下仅定义“能力与字段边界”，供 Stage 1 细化 OpenAPI/接口文档；所有路径和字段在 Owner 批准 + Stage 1 契约评审前均为 `PROPOSED`。

### 3.1 通用约定

- 基础前缀：`/api/admin`（是否带版本号 `/api/admin/v1` 由 Owner 决定；工单建议前缀为 `/api/admin/*`）。
- 请求/响应：`application/json; charset=UTF-8`；统一响应包建议沿用公开 API 风格：`{ "code": 0, "message": "ok", "data": ..., "request_id": "..." }`；错误使用非 0 业务码 + 合适 HTTP 状态码；具体错误码表在 Stage 1 契约中冻结。
- 认证：除 `POST /api/admin/auth/login` 外均要求有效管理员会话；未登录 `401`，非管理员 `403`。
- CSRF：所有写请求要求 `X-CSRF-Token`；失败 `403`。
- 错误响应不得包含 PHP 堆栈、SQL、文件路径、密码哈希、内部 Token。
- 审计：登录、退出、创建、编辑写操作记录服务端日志（至少操作者 ID、动作、目标 ID、时间、结果）；不记录密码与完整敏感请求体。是否新增审计表不在 Phase 1 范围（不执行数据库迁移）。

### 3.2 认证接口

| 方法与路径（建议） | 请求 | 成功响应（data） | 主要错误 |
|---|---|---|---|
| `POST /api/admin/auth/login` | `{ "username": string, "password": string }`；`username` 支持用户名或邮箱 | `200`：`{ admin: { id, username, nickname, email? }, csrfToken }`；设置 HttpOnly Session Cookie | `400` 参数缺失；`401` 账号或密码错误（统一文案）；`403` 非管理员资格；`429` 限速（若启用） |
| `GET /api/admin/auth/me` | 无 | `200`：`{ admin: { id, username, nickname, email? }, csrfToken? }` | `401` 未登录/会话过期 |
| `POST /api/admin/auth/logout` | 空体，要求 CSRF | `200`：`{ loggedOut: true }`；服务端销毁会话并清 Cookie | `401` 已失效；`403` CSRF 失败 |

> 不返回 `PassWord`、`NavList` 原文、内部 `authKey` 等字段。

### 3.3 产品接口（字段白名单提案）

**响应字段（只读 + 可编辑）建议**：

- 只读/标识：`id`、`partNumber`、`partUrl`、`md5`、`bigCat`（及分类名称 `bigCatName`）、`smallCat`（及 `smallCatName`）、`mid`（及 `supplierName`）、`imageUrl`、`pdfUrl`、`etag`
- 可编辑：`smallCat`、`mid`、`description`、`quantity`、`inStock`、`unitPrice`、`image`（路径字符串，若 Owner 批准可编辑）、`pdf`（路径字符串，若 Owner 批准可编辑）、`isPut`、`lifecycle`、`rohs`、`dataAttr`（结构化 key-value 或受控 `Name^Value` 文本，需在契约中二选一并统一）、`priceNew`（同上）
- 不返回：`PassWord` 等管理员字段；不虚构 `brand`、`seo`、`datasheet` 字段。

**列表** `GET /api/admin/products`

- 查询参数建议：`page`（默认 1）、`pageSize`（默认 20，最大 100）、`partNumber`（型号/名称前缀或包含查询，语义需冻结）、`isPut`、`lifecycle`、`rohs`、`smallCat`、`mid`。
- **不提供 `brand` 筛选**，直到 Owner 确认可靠品牌数据源；不读取/推断 `Mid` 作为品牌。
- 响应：`{ items: [...], pagination: { page, pageSize, total, totalPages } }`。
- 查询必须使用参数绑定/ActiveRecord；排序默认 `id DESC`（或按既有需求冻结）。

**详情** `GET /api/admin/products/{id}`

- `200` 返回完整白名单字段 + `etag`；`404` 不存在。

**创建** `POST /api/admin/products`

- 请求体字段白名单：`partNumber`（必填、≤50、唯一）、`smallCat`（必填、有效分类）、`mid`（必填、有效供应商）、`description`（必填、≤100）、`quantity`（必填整数）、`unitPrice`（必填数值）、`isPut`（必填整型，取值待确认）、`lifecycle`（1/2）、`rohs`（1/2）、`dataAttr`、`priceNew`、`image`（≤200）、`pdf`（≤200）；`inStock` 由服务端规则处理（待确认，建议新记录显式传入或默认 0，不得伪造）。
- 服务端行为（复用现有规则）：计算 `BigCat = SmallCat 对应分类的 Pid`、`PartUrl = Str::getLinks(PartNumber)`、`Md5 = md5(PartNumber)`；执行 `SnSiiProduct` 校验；在事务内保存产品、写入 `snsii_product_search`，按现有 `beforeSave` 逻辑维护 `snsii_product_stock`；禁止客户端提交 `bigCat`、`partUrl`、`md5` 覆盖派生值。
- 防重复提交：服务端对同一会话/幂等键短时去重，或前端禁用提交 + 服务端唯一键冲突返回 `409`；具体采用幂等键还是纯唯一约束需在 Stage 1 冻结。唯一键冲突返回明确字段错误，不返回 SQL 错误。
- 响应 `201` 返回新记录详情（含 `id`）。

**编辑** `PUT/PATCH /api/admin/products/{id}`

- 必须携带加载详情时获得的 `etag`（请求头 `If-Match` 或请求体字段）；服务端比较当前行摘要，不一致返回 `409`，避免覆盖未加载/已变更数据。
- 仅允许更新白名单中的可编辑字段；不允许通过批量赋值修改 `id`、`md5`、`partUrl`（除非 Owner 明确允许并实现事务重算）、`bigCat` 直接覆盖。
- 当 `smallCat` 变化时，服务端必须同步重算 `bigCat`；当 `PartNumber`/分类/`Mid` 变化影响搜索索引时，服务端必须在同一事务内更新 `snsii_product_search`（或明确将 `partNumber` 设为编辑不可变，见 D-ADM-05）。
- 返回更新前后字段差异摘要（不记录敏感数据）与最新 `etag`；`400/422` 校验失败；`404` 不存在；`409` 并发冲突；不允许物理删除（不提供 DELETE）。

### 3.4 字段缺口清单（需 Owner 决策，不在代码里擅自补齐）

| 工单提及 | 现有字段/能力 | 差距与建议 |
|---|---|---|
| 产品名称 | 无独立 `Name` 字段；有 `PartNumber`（型号）与 `Description`（描述） | 列表“名称查询”映射需确认：建议 Phase 1 只做 `PartNumber` 查询，不虚构 `Name` 字段 |
| MPN / 型号 | `PartNumber` + `PartUrl` + `Md5` | 可做；编辑可变性需决策（见 D-ADM-05） |
| 品牌 | 无 `Brand`/`Manufacturer` 列；`Mid` 是供应商 | **Phase 1 不启用品牌筛选/品牌字段**；若业务需要，另行数据建模授权 |
| 产品分类 | `BigCat`/`SmallCat` + `snsii_product_category` 树 | 可做；分类下拉数据源与编辑同步规则需实现 |
| 规格参数 | `DataAttr`（JSON 存储） | 可做；需要明确前端编辑格式与后端转换，保持与旧 `Name^Value` 兼容 |
| 产品图片 | `Image` 路径、`ImgId` | 可展示；上传/替换文件存储不在本期；是否允许编辑路径字符串需决策 |
| Datasheet / 文档 | `Pdf` 路径、`PdfId` | 同上；无 Datasheet 元数据字段，不擅自新增 |
| SEO 信息 | 无存储字段，运行时生成 | Phase 1 不展示/不新增 SEO 字段；若需管理 SEO 另行建表和迁移授权 |
| 产品状态 | `IsPut`（取值语义待核实）、`Lifecycle`、`RoHS` | 可做；`IsPut` 的 `StatusHtml` 未定义需确认后再冻结枚举 |
| 删除 | 旧后台无删除动作 | Phase 1 不实现物理删除；如需要另行工单 |

---

## 4. 待 Owner 决策事项（D-ADM）

> 以下每项都必须由 Owner 明确裁定或延期；本文件不代替批准。未裁定前，相关实现保持暂停。

| 编号 | 决策事项 | 建议方案 | 影响/依赖 |
|---|---|---|---|
| **D-ADM-01** | 前端技术路线冲突：复用 `frontend/` Next.js `/admin/*` + Refine/AntD 6/ProComponents，还是遵循既有 `docs/phase1/06-admin-frontend-technology-decision.md` 的独立 Vite SPA？ | 若按本工单目标，建议复用 `frontend/` 并追加旧预决策的变更记录；若坚持旧预决策，则应修改工单范围，不能在两个工程间摇摆 | 决定目录、依赖、构建、部署单元；Refine/AntD 与 Next 16/React 19 兼容性需 Stage 1 spike |
| **D-ADM-02** | 管理认证方案：方案 A（Yii2 Session + HttpOnly Cookie + CSRF，建议）还是方案 B（Token）？ | **建议方案 A**；推荐独立 `admin-api` Yii2 配置/入口，不加载旧页面/debug，不与公开 `/api/v1` 混用 | 决定 `/api/admin/auth/*`、CSRF/Cookie、CORS、登出与会话实现 |
| **D-ADM-03** | 管理员资格判定：哪些 `snsii_manage` 记录允许进入新后台？ | 建议先由业务确认 `Status=1 AND Role=2` 是否等价于管理员；代码只能证明 `ManageController` 以 `Role=2` 查询管理员列表，不能证明所有 Role=2 都有管理权限。确认后服务端每次请求校验；禁止仅靠 `NavList` 菜单隐藏 | 决定 403 规则、登录拒绝时机、测试用例；直接关系越权风险 |
| **D-ADM-04** | 本地真实联调数据库：5.7 `morris`（20 表、缺关键表、约 1009 万产品行）与 8.0.12 `morrishk_demo`（31 表、不同版本实例）如何选择？ | 建议在隔离环境准备与生产结构一致、可写的本地库（优先解决 5.7 缺表问题，不得改动生产/现有 `morris` 数据）；未明确前不执行任何 DB 写入测试 | 决定 Stage 1/2 集成测试能否真实读写；不得执行数据库迁移/结构修改 |
| **D-ADM-05** | 产品标识与派生字段策略：编辑时是否允许修改 `PartNumber`？`PartUrl`/`Md5`/`BigCat`/`snsii_product_search` 如何保持一致？ | 建议 Phase 1：**`PartNumber`、`PartUrl`、`Md5` 编辑不可变**；`SmallCat` 变化时事务内重算 `BigCat` 并同步 `snsii_product_search`；新建沿用现有派生规则。若要求改 MPN，则必须定义重算与搜索索引事务，且保留唯一性规则 | 决定产品编辑 API 契约、并发与数据一致性测试；防止破坏 MPN/唯一性规则 |
| **D-ADM-06** | 图片/PDF、品牌、SEO、Datasheet 元数据范围：Phase 1 是否只展示/编辑现有路径字符串？ | 建议 Phase 1：只读展示 + 仅允许编辑既有 `Image`/`Pdf` 路径文本（如 Owner 认为路径可编辑有风险则改为只读）；**不新增品牌字段、SEO 字段、Datasheet 元数据、上传/文件存储重构** | 防止超出工单“不包含”范围；决定详情/表单字段集合 |
| **D-ADM-07** | `InStock` 与 `IsPut` 枚举：新建时 `InStock` 如何处理？`IsPut` 允许取值是什么？ | 建议 `InStock` 后端默认 0 或显式要求输入（需确认业务语义）；`IsPut` 从现有生产数据/旧逻辑核实 `StatusHtml` 后冻结；不得自行编造 | 决定创建表单校验与状态筛选 |
| **D-ADM-08** | 部署/开发拓扑与 Cookie 参数：生产同源路径反向代理还是跨域？本地 3000/8080 如何处理？会话超时/是否“记住我”？ | 建议生产同源路径（`/admin` + `/api/admin` 同域），本地显式精确 Origin + credentials 或本地代理；管理会话短时超时，默认不启用 30 天记住我；具体超时由 Owner 确认 | 决定 Cookie `SameSite`/`Secure`/CORS/CSRF 实现与测试 |
| **D-ADM-09** | 阶段推进授权：是否批准 Stage 1 实施？工作树、可修改目录、是否允许本地 commit（不 push）？ | 本文件不申请自动授权；请 Owner 明确批准范围、工作树、允许修改文件与提交策略 | 未获批准前不写任何后台前端/管理 API 代码 |

---

## 5. 本轮未做与不建议做的事项

- 未修改 `config/web.php`、`config/api.php`、旧后台控制器、产品模型、数据库或任何生产配置。
- 未安装 Refine/AntD/ProComponents，未修改 `frontend/package.json` 或 lockfile。
- 未创建 `/admin` 页面或 `/api/admin/*` 端点，未编写测试，未提交/推送任何分支。
- 不建议直接把旧 `site/login`、`ProductController` 的 HTML 动作或 `config/api.php` 包装成新管理 API；这会绕过 CSRF、角色授权及产品一致性问题。
- 不建议在 Phase 1 内偷偷新增品牌字段、SEO 字段、Datasheet 元数据表、数据库迁移或文件上传系统；这些均超出当前工单范围，需单独授权。