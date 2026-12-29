# WO-MORRISHK-ADMIN-01 — Phase 1 实施计划（Stage 0 草案，未批准）

> 工单状态：`PROPOSED_NOT_APPROVED`  
> 计划状态：`DRAFT_NOT_APPROVED`  
> 日期：2026-12-29  
> 依据：`ADMIN_PHASE1_BASELINE.md`、`ADMIN_PHASE1_API_GAP_AND_AUTH_PROPOSAL.md`  
> 重要说明：本计划只用于 Owner 审阅与决策，**不构成 Stage 1/2/3 实施授权**。在 Owner 明确批准前，不执行任何代码修改、依赖安装、数据库写入、提交或推送。

---

## 1. 目标与成功标准

### 1.1 Phase 1 目标（按工单）

在现有 Yii2 后端之上，建设可运行、可连接真实 Yii2 后端、可完成登录与产品管理闭环的独立管理后台第一期：

- **M1**：管理员登录、退出、会话状态、刷新恢复、未登录拦截、统一认证失败处理。
- **M2**：产品列表（分页/查询）、详情、创建、编辑；真实后端数据；不实现删除、不伪造数据。
- **M3**：后台布局（侧边菜单、顶部栏、管理员信息、退出入口、产品菜单、面包屑、加载/空/错误状态、基础响应式）。
- 交付物、测试、本地启动说明、接口说明、验收报告与固定提交/SHA-256 清单。

### 1.2 非目标（与工单一致，禁止扩张）

订单、询盘、客户、用户/角色完整重构、分类独立 CRUD、文件存储重构、Datasheet 批量导入、PDF Parser/OCR、批量导入导出、审批流、数据库迁移/表结构重构、OAuth/Keycloak 引入或认证体系替换、生产部署/切流、旧后台删除/下线、产品物理删除。

---

## 2. 前置条件（进入 Stage 1 前必须满足）

| 前置项 | 当前状态 | 满足条件 |
|---|---|---|
| Owner 批准工单/Stage 1 | `PROPOSED_NOT_APPROVED` | 工单 §十 Owner Decision 填写 Decision ID、批准日期、批准范围、排除事项；明确允许修改的 worktree/目录 |
| D-ADM-01 前端路线 | 未决（冲突） | Owner 裁定复用 `frontend/` 或独立 SPA；若复用，旧 `docs/phase1/06...` 追加变更记录 |
| D-ADM-02 认证方案 | 未决 | 明确选择 Session Cookie+CSRF（建议）或 Token，并冻结 Cookie/CORS/CSRF 细节 |
| D-ADM-03 管理员资格 | 未决 | 确认 `Role=2` / 其他条件是否等价于管理员；禁止仅菜单控制 |
| D-ADM-04 本地数据库 | 未决 | 指定可写、结构完整的隔离本地数据库；不得用生产库或未授权改动现有 5.7 `morris` |
| D-ADM-05～08 产品字段/媒体/枚举/拓扑 | 未决 | Owner 逐项确认；未确认项不得写死为事实 |
| 依赖兼容性 spike | 未执行 | 在隔离分支验证 Refine/AntD 6/ProComponents 与 Next 16.4.6 / React 19.3.1 / TS 5.9.3 的兼容性；确认前不得修改主依赖 |
| 认证 API 契约 | 未冻结 | 基于 `ADMIN_PHASE1_API_GAP_AND_AUTH_PROPOSAL.md` 形成 Stage 1 冻结版接口说明并获 Owner 确认 |

---

## 3. 分阶段实施计划

### Stage 0：现状核查与方案整理（当前已完成交付）

- 已核查仓库、前端、Yii2 认证/角色、旧后台产品 CRUD/字段/模型、现有公开 API、本地数据库状态。
- 已输出：`ADMIN_PHASE1_BASELINE.md`、`ADMIN_PHASE1_API_GAP_AND_AUTH_PROPOSAL.md`、本实施计划。
- **不修改代码、数据库、配置，不提交/推送。**
- Gate 0：Owner 接受基线/差距报告并就 §4 决策项给出裁定，同时明确是否批准 Stage 1。

### Stage 1：前端框架、后台布局与登录（获批后执行）

#### 1.1 范围

- 在 `frontend/` 下建立 `/admin` 路由区（若 D-ADM-01 选择复用方案）：
  - `/admin/login` 登录页。
  - `/admin` 后台首页/布局壳（不做统计仪表盘，不编造业务数据）。
  - `/admin/products`、`/admin/products/[id]` 等占位路由可按权限守卫接入（产品功能在 Stage 2 完成）。
  - 管理布局：侧边菜单（仅产品管理可用菜单项）、顶部栏、管理员信息、退出入口、面包屑、统一加载/空/错误状态、基础响应式。
  - 前端认证客户端：仅通过服务端管理 API；`credentials: include`（如 Cookie 方案）；CSRF Token 处理；401/403/会话过期统一跳转/提示；不把长期 Token 放 localStorage。
  - 路由守卫：未登录访问 `/admin/*` 跳转 `/admin/login`；已登录访问登录页按策略跳转；刷新后调用 `/api/admin/auth/me` 恢复。
- 后端管理认证 API（获批后新增，建议独立 `config/admin-api.php` + `web/admin-api/index.php`）：
  - `POST /api/admin/auth/login`
  - `GET /api/admin/auth/me`
  - `POST /api/admin/auth/logout`
  - 复用 `SnSiiManage` + Yii security 密码校验；显式 HttpOnly/Secure/SameSite Cookie + CSRF + Session 安全；服务端管理员资格校验（D-ADM-03）。
  - 不修改公开 `/api/v1`、不修改旧 `site/login` 与旧后台运行方式。
- 登录流程测试：正确/错误凭据、禁用账号、非管理员角色、未登录拦截、退出失效、会话过期/刷新恢复、CSRF 缺失拒绝、重复提交与错误响应。
- 依赖 spike 与锁定：先验证 Refine/AntD 6/ProComponents 与当前 Next/React/TS 版本兼容；锁定精确版本并更新 lockfile（仅获批后）。

#### 1.2 建议触及文件（仅为计划范围，不是当前改动）

- 前端（若复用 `frontend/`）：
  - `frontend/src/app/admin/**`（登录、布局、页面）
  - `frontend/src/components/admin/**`（管理组件/布局）
  - `frontend/src/lib/admin/**`（管理 API 客户端、认证/CSRF/错误映射、类型）
  - `frontend/src/middleware.ts` / `next.config.ts`（仅在需要时调整，保持前台 next-intl 路由不受影响）
  - `frontend/package.json`、`frontend/pnpm-lock.yaml`（依赖锁定）
  - 新增管理相关 `*.test.ts(x)`
- Yii2：
  - `config/admin-api.php`、`web/admin-api/index.php`（建议独立入口）
  - 新增管理 API 控制器（`controllers/api/admin/**` 或独立模块，具体命名在 Stage 1 冻结）
  - 复用 `modules/ejadmin/models/SnSiiManage.php`、`models/LoginForm.php` 的校验逻辑（尽量不修改旧类；如必须抽取服务，需最小改动并回归旧站）
  - 不修改 `config/api.php`、`controllers/api/v1/**`、旧 `ProductController` 行为
- 文档/测试：接口说明、联调启动说明、后台测试。

#### 1.3 Stage 1 出口条件

- 登录页/退出/会话恢复/未登录拦截在真实本地 Yii2 API 上通过测试。
- 服务端拒绝未授权/非管理员请求（不能只靠隐藏菜单）。
- 无硬编码凭据、无 localStorage 长期 Token、Cookie/CSRF 配置经测试验证。
- 形成 Stage 1 测试记录；未完成项明确列出。

### Stage 2：产品管理（Stage 1 通过后执行）

#### 2.1 后端产品管理 API

- `GET /api/admin/products`：分页、参数校验、白名单字段返回；支持 `partNumber`（型号/名称查询语义按决策冻结）、`isPut`、`lifecycle`、`rohs`、`smallCat`、`mid`；品牌筛选仅在有 Owner 确认的数据源后启用（默认不启用）。
- `GET /api/admin/products/{id}`：详情 + 分类/供应商名称 + 图片/PDF URL + `etag`。
- `POST /api/admin/products`：白名单字段、模型规则校验、唯一冲突映射、派生字段计算（`BigCat/PartUrl/Md5`）、事务写入 `snsii_product` + `snsii_product_search` + 既有 `snsii_product_stock` 逻辑；防重复提交。
- `PUT/PATCH /api/admin/products/{id}`：ETag 并发校验、字段白名单、`SmallCat -> BigCat` 重算、`snsii_product_search` 同步策略按 D-ADM-05；返回变更摘要与最新 ETag；不提供 DELETE。
- 所有写操作服务端权限校验 + CSRF 校验 + 参数化查询；不绕过 Yii2 业务层直接写库。
- 不新增数据库表/迁移；不修改产品唯一性/MPN/品牌匹配规则。

#### 2.2 前端产品管理页面

- 产品列表：分页、型号/名称查询、状态筛选（以确认后的枚举为准）、空态/加载/错误态、进入详情/编辑。
- 产品详情：基础信息、分类、供应商、规格参数、图片、PDF/Datasheet 路径信息；不展示不存在的品牌/SEO/Datasheet 元数据字段（除非 Owner 另有授权并完成建模）。
- 创建表单：必填/格式校验、提交中禁用防重复、成功/失败反馈。
- 编辑表单：回读已有数据、仅提交允许字段、携带 ETag、防覆盖未加载数据、保存前后反馈。
- 媒体/字段范围按 D-ADM-06/07 冻结；不实现文件上传、不实现删除。

#### 2.3 测试

- 后端 API 集成测试（真实本地数据库，隔离测试库）：
  - 未登录 401、非管理员 403、CSRF 缺失 403；
  - 列表分页/筛选/参数边界；
  - 详情不存在 404、字段白名单与敏感字段不泄露；
  - 创建成功、必填/格式错误、重复 MPN 冲突、事务一致性（产品/搜索/库存）；
  - 编辑成功、分类变化导致 BigCat/搜索索引同步、旧 ETag 409、禁止字段不可改；
  - 不提供 DELETE。
- 前端组件/单元测试：表单校验、错误映射、认证过期处理、防重复提交、ETag 逻辑。
- 不修改旧后台集成测试的范围说明。

#### 2.4 Stage 2 出口条件

- 真实后端数据完成列表 → 详情 → 创建 → 编辑闭环；无 Mock 冒充真实数据。
- 所有验收用例有记录；未实现/限制单独列出。

### Stage 3：联调与验收

- 前后端本地联调（按同源/代理或精确 CORS 方案）。
- 登录/退出/会话失效/刷新恢复测试。
- 服务端权限与 CSRF 负向测试（含直接调用 API 绕过 UI）。
- 产品列表、分页、查询、详情、创建、编辑、重复提交、异常响应测试。
- 页面刷新、直接 URL 访问、401/403/404/409/422/500 的错误展示测试。
- 输出 `ADMIN_PHASE1_ACCEPTANCE_REPORT.md`、API 接口说明、本地启动与联调说明、固定 Git Commit、变更文件清单、SHA-256 清单。
- 提交前确认不包含未授权文件/无关工作区改动；不推送远端，除非 Owner 单独授权。

---

## 4. 测试与验收矩阵（工单 §六）

| 验收要求 | Stage | 测试设计（拟） |
|---|---|---|
| 管理员通过真实后端认证登录 | Stage 1/3 | 真实 Yii2 管理 API + 有效本地管理员账号（不记录密码）；错误凭据/禁用/非管理员 401/403 |
| 未登录不能访问受保护后台页面 | Stage 1/3 | 直接访问 `/admin`、`/admin/products`，未登录跳转 `/admin/login`；直接请求管理 API 401 |
| 退出后不能继续使用已失效会话 | Stage 1/3 | 登录→POST logout→旧 Cookie 再请求 `/auth/me`/产品 API 返回 401；刷新后不再恢复 |
| 产品列表来自真实后端 | Stage 2/3 | 断开 Mock；使用本地真实 DB；响应 `data_source` 不冒充；页面数据与 DB 只读核对 |
| 查看产品详情 | Stage 2/3 | 真实 ID 加载详情；不存在 ID 404；字段与 DB/分类/供应商一致 |
| 创建产品并在列表查询到 | Stage 2/3 | 提交合法产品→响应 201→列表按 MPN 查询命中→DB 校验（在隔离测试库） |
| 编辑产品并验证修改结果 | Stage 2/3 | 修改允许字段→保存→详情/列表/DB 校验；分类变更检查 BigCat/搜索索引同步 |
| 后端拒绝未授权管理操作 | Stage 1–3 | 未登录/非管理员直接调用 POST/PUT 被拒；缺失 CSRF 被拒；隐藏菜单之外的 URL 访问被拒 |
| 登录失败、接口异常、校验失败有明确反馈 | Stage 1–3 | 统一 JSON 错误包与前端提示；无堆栈/SQL 泄露 |
| 前端刷新后认证状态正确 | Stage 1/3 | 登录后刷新保持；过期/退出后刷新回登录页 |
| 自动化测试和手工验收记录齐全 | Stage 1–3 | Vitest + 后端 API 测试 + 手工验收记录（表格/截图/请求日志脱敏） |
| 防重复提交/并发覆盖 | Stage 2/3 | 双击/重复 POST；旧 ETag 更新返回 409；不覆盖未加载字段 |

---

## 5. 风险与应对（Stage 0 已识别）

| 风险 | 影响 | 应对（需授权后执行） |
|---|---|---|
| 旧预决策文档与工单前端路线冲突 | 方向不明、返工 | 先由 Owner 裁定 D-ADM-01；若变更，追加 `06-admin-frontend-technology-decision.md` 变更记录 |
| 旧认证无角色服务端鉴权；180 个 active 账号 | 非管理员越权 | 先确认管理员资格（D-ADM-03）；新 API 显式服务端校验；不改旧后台但避免继承漏洞 |
| 旧产品控制器关闭 CSRF、原始 SQL 拼接 | 安全/注入风险 | 新 API 独立实现参数化与 CSRF；不包装旧动作；对筛选/ID 做类型校验 |
| 编辑不重算 BigCat/PartUrl/Md5、不更新搜索表 | 数据不一致 | 按 D-ADM-05 冻结策略；事务化服务层；并发 ETag；测试覆盖 |
| 产品无品牌/SEO/Datasheet 元数据 | 需求误解/伪造数据 | 基线明示缺口；不造字段；需扩展另行建模与授权 |
| 5.7 `morris` 缺表且含约 1009 万行产品数据；8.0 demo 版本不同 | 本地真实测试无法运行或误写数据 | D-ADM-04 指定隔离可写数据库；禁止写 `morris`/生产；不执行迁移 |
| Refine/AntD 6/ProComponents 与 Next 16/React 19 兼容性未知 | 依赖安装失败/运行异常 | Stage 1 前置 spike，锁定版本；必要时向 Owner 报告并停下，不擅自降级/换栈 |
| 旧 `config/web.php`/`web/index.php` dev/debug 配置 | 管理 API 暴露调试面 | 推荐独立 `admin-api` 配置/入口，关闭 debug/gii；不改生产配置 |
| Yii2 `SnSiiManage::getAuthKey()` 访问不存在的 authKey | 自动登录行为不可靠/异常 | 新管理员会话不启用 rememberMe/autoLogin 长期 Cookie；测试会话恢复与过期；如需修复旧模型另批 |

---

## 6. 明确授权边界（Stage 0 当前状态）

| 事项 | 状态 |
|---|---|
| Stage 0 现状核查与方案整理 | 已执行（只读） |
| Stage 1 前端框架/登录/布局实现 | **NOT_GRANTED**（待 Owner 批准） |
| Stage 2 产品管理 API/页面实现 | **NOT_GRANTED** |
| 修改 Yii2 认证/业务代码 | **NOT_GRANTED** |
| 修改 `frontend/` 依赖/代码 | **NOT_GRANTED** |
| 数据库结构修改/迁移/数据写入 | **NOT_GRANTED** |
| OAuth/Keycloak/Scope/ACL/Credential 变更 | **NOT_GRANTED** |
| 生产环境访问/部署/切流 | **NOT_GRANTED** |
| Git commit / push / merge | **NOT_GRANTED**（本地 commit 也需 Owner 明确许可） |
| 删除旧后台或改变旧站运行方式 | **NOT_GRANTED** |

---

## 7. 申请 Owner 下一步动作

1. 审阅 `ADMIN_PHASE1_BASELINE.md` 与 `ADMIN_PHASE1_API_GAP_AND_AUTH_PROPOSAL.md`。
2. 对 D-ADM-01～D-ADM-09 逐项给出决定/延期/拒绝。
3. 如批准 Stage 1，请明确：
   - 批准范围（M1/M3 前端 + 管理认证 API）；
   - 允许修改的 worktree 与路径；
   - 本地隔离数据库方案；
   - 是否允许安装前端管理依赖并更新 lockfile；
   - 是否允许本地 commit（不 push）；
   - 认证方案选择（建议方案 A：Yii2 Session Cookie + CSRF）。
4. 未获得上述明确授权前，本计划不进入实施。