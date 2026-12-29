# WO-MORRISHK-ADMIN-02 Stage 2-B 变更清单

## 1. 固定提交

| 项目 | 值 |
| --- | --- |
| 源码仓库 | `E:\workspace\独立站\morrishk-site-foundation-wt` |
| 分支 | `feat/20261229-wo-morrishk-admin-01-stage1` |
| 固定提交（HEAD） | `88ca9ef2ab4295b59c7a369f80a71bea8b3b69dd` |
| 父提交 | `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5` |
| 提交主题 | `feat(admin): stage2b readonly product management` |
| 变更统计 | 23 files changed, 2501 insertions(+), 24 deletions(-) |
| 远端推送 | 未执行（Stage 2-B 未授权远程推送源码仓库） |
| 审核仓库分支 | `review/20261229-wo-morrishk-admin-02-stage2b`（基于审核仓库当前 R3 提交创建） |

## 2. 固定提交文件清单

| 状态 | 文件 | 用途 |
| --- | --- | --- |
| M | `admin/src/App.tsx` | 新增 `/products` 与 `/products/:id` 受保护路由 |
| M | `admin/src/api/client.ts` | 导出通用 `adminRequest<T>()` 供只读 products API 复用 |
| A | `admin/src/api/products.test.ts` | 只读产品 API 客户端单测（3 tests） |
| A | `admin/src/api/products.ts` | 只读产品 API 客户端、query 构造、错误脱敏映射 |
| M | `admin/src/layouts/AdminLayout.tsx` | 只读产品菜单启用/禁用、高亮与阶段标签更新 |
| M | `admin/src/pages/DashboardPage.tsx` | 更新 Stage 2-B 只读开放与未开放事项文案 |
| A | `admin/src/pages/ProductDetailPage.tsx` | 产品只读详情页（脱敏字段、revision、无写入口） |
| A | `admin/src/pages/ProductListPage.tsx` | 产品只读列表页（筛选、表格、分页、无写入口） |
| A | `admin/src/pages/ProductPages.test.tsx` | 产品列表/详情页面测试（列表筛选、脱敏、错误态） |
| M | `admin/src/styles.css` | 只读产品列表/详情/筛选/分页样式 |
| M | `admin/src/test/setup.ts` | jsdom 兼容 stub（伪元素 getComputedStyle、ResizeObserver） |
| M | `components/admin/AdminAccess.php` | 权限增加 `product.read`，新增 `hasPermission()`；包含此前工作区 Stage 1 F-04 修正片段 |
| A | `components/admin/ProductReadService.php` | 只读产品列表/详情查询服务，仅 SELECT、参数白名单 |
| A | `components/admin/ProductRevision.php` | 固定字段顺序的 canonical JSON revision 计算 |
| M | `config/admin-api.php` | 新增产品 GET 路由；包含此前工作区 Stage 1 F-01 修正片段 |
| M | `controllers/admin/AdminApiController.php` | 新增 `requirePermission()`，缺权限返回 403/40301 |
| M | `controllers/admin/HealthController.php` | health stage 更新为 `stage2b-readonly` |
| A | `controllers/admin/ProductController.php` | 只读列表/详情控制器，无写 action |
| M | `tests/admin-api/stage1_integration.php` | 更新白名单管理员权限断言为 `admin.login` + `product.read` |
| A | `tests/admin-api/stage2b_readonly_integration.php` | Stage 2-B 只读 HTTP 集成测试（64 断言） |
| A | `tools/admin-api/setup-stage2b-fixture.php` | 仅 `morrishk_admin_test` 的合成 fixture 初始化脚本与 SELECT 授权 |
| A | `tools/admin-api/stage2b_api_latency.php` | 本地只读 API HTTP 响应时间采样脚本 |
| A | `tools/admin-api/stage2b_query_performance.php` | 隔离库 EXPLAIN 与 SQL 耗时采样脚本 |

## 3. 新增/修改接口与路由

- `GET /api/admin/products` → `ProductController::actionIndex`
- `GET /api/admin/products/<id>` → `ProductController::actionView`
- `GET /api/admin/health` → `stage: stage2b-readonly`
- 未新增 `POST/PATCH/DELETE` 产品路由。

## 4. 未纳入固定提交的工作区文件

以下文件在 Stage 2-B 开始前已存在于工作区，或属于其他工作线；本阶段未纳入固定提交，且未删除/清理：

| 状态 | 文件 | 说明 |
| --- | --- | --- |
| M | `admin/src/pages/LoginPage.tsx` | Stage 1 既有工作区改动，原样保留 |
| M | `tools/admin-api/admin-api.env.example` | Stage 1 F-01 环境变量示例，原样保留 |
| M | `tools/admin-api/setup-test-db.php` | Stage 1 F-03 测试库初始化加固，原样保留 |
| ?? | `tests/admin-api/stage1_hardening.php` | Stage 1 加固测试，原样保留 |
| ?? | `start_all.ps1` | 工作区既有启动脚本，原样保留 |
| ?? | `$c[` | 未知文件，未触碰、未删除 |

说明：`components/admin/AdminAccess.php` 与 `config/admin-api.php` 同时承载 Stage 2-B 代码和此前工作区中的 Stage 1 F-04/F-01 修正片段，因此这两个文件按完整测试通过状态纳入固定提交；其余 Stage 1 工作区改动未纳入。该事实在实施报告“披露与遗留边界”中明确登记。

## 5. 源码文件 SHA-256 清单

`STAGE2B_SOURCE_SHA256SUMS.txt` 列出固定提交 `88ca9ef...` 中全部 23 个变更文件基于 Git blob 内容计算的 SHA-256，供 Reviewer 用 `git show 88ca9ef2...:<path>` 后独立复算核对。该清单为实施方生成的证据，不冒称 Reviewer 独立复算。