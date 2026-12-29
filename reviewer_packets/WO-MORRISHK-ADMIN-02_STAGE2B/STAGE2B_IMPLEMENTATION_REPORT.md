# WO-MORRISHK-ADMIN-02 Stage 2-B 实施报告

- 工单：WO-MORRISHK-ADMIN-02
- 阶段：Stage 2-B 只读产品管理开发与验证
- 交付状态：IMPLEMENTED / LOCAL_VERIFIED / PENDING_REVIEWER_AND_OWNER_ACCEPTANCE
- 源码仓库：`E:\workspace\独立站\morrishk-site-foundation-wt`
- 源码分支：`feat/20261229-wo-morrishk-admin-01-stage1`
- 固定提交：`88ca9ef2ab4295b59c7a369f80a71bea8b3b69dd`
- 父提交：`5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`
- 审核仓库交付包：`reviewer_packets/WO-MORRISHK-ADMIN-02_STAGE2B/`

## 1. 授权依据与边界

本阶段实施依据 Owner 已确认生效的 `WO-MORRISHK-ADMIN-02 — Stage 2-A / Stage 2-B Owner Decision`（状态 `OWNER_APPROVED_WITH_DISCLOSURE / APPROVED`）中对 Stage 2-B 的单独批准：

- 授权范围：只读查询、列表、详情、分页、筛选、查询性能验证、只读前端及相应测试。
- 隔离测试环境：仅 `morrishk_admin_test`。
- fixture 前提：D2A-03 批准在 `morrishk_admin_test` 创建三张 InnoDB 合成 fixture 表；本阶段已按该授权执行。
- 本阶段未做/未授权：
  - 未实现或调用产品新增、编辑、删除、上传接口；
  - 未实现 `POST/PATCH/DELETE /api/admin/products*` 路由；
  - 未触碰 `morris` 或生产/共享数据，未执行生产写入、DDL 或迁移；
  - 未冻结 API 合同；
  - 未部署，未远程推送源码仓库；
  - 未进入 Stage 2-C；
  - D2A-01 的 `InStock=0`、`IsPut=0` 默认值仍未获批准，新增产品接口继续 BLOCKED。

## 2. 实现概览

### 2.1 隔离合成 fixture

新增 `tools/admin-api/setup-stage2b-fixture.php`，已在本机 `127.0.0.1:3306` 的 `morrishk_admin_test` 执行，脚本在执行前校验数据库名固定为 `morrishk_admin_test`，仅重建以下三张 InnoDB 合成表：

| 表 | 引擎/字符集 | fixture 内容 |
| --- | --- | --- |
| `snsii_product` | InnoDB / `utf8_general_ci` | 5000 行合成产品（id 10001..15000，PartNumber `SYN-0001`..`SYN-5000`，含中文描述、空串/NULL 混合、图片/PDF 合成路径与精确 5 位小数 UnitPrice） |
| `snsii_product_search` | InnoDB / `utf8_general_ci` | 与产品对应的 5000 行合成搜索记录 |
| `snsii_product_category` | InnoDB / `utf8_general_ci` | 3 行合成分类 |

数据库权限验证：

- 仅为应用账号 `morrishk_admin_test` 授予 `morrishk_admin_test` 上 `snsii_manage`、`snsii_product`、`snsii_product_search`、`snsii_product_category` 的 `SELECT` 权限；
- 集成测试中主动执行 `UPDATE`、`DELETE`、`INSERT` 均被数据库拒绝，应用账号无写权限、无 DDL 权限、无 `morris` 权限；
- `snsii_manage` 保持 5 行，未修改。

### 2.2 后端只读 API

新增/修改的核心文件：

- `components/admin/ProductRevision.php`（新增）：按固定 20 字段顺序生成规范化 JSON revision，非 NULL 字段按 JSON 字符串处理，NULL 保持 JSON null，UnitPrice 为固定 5 位小数字符串，整数按严格十进制字符串与范围校验，禁止 float，输出 `sha256-<64hex>`。
- `components/admin/ProductReadService.php`（新增）：仅执行 `SELECT`，无写表、无审计写入；列表与详情字段严格白名单。
- `controllers/admin/ProductController.php`（新增）：`GET /api/admin/products` 与 `GET /api/admin/products/<id>`，均要求 `product.read`。
- `controllers/admin/AdminApiController.php`（修改）：新增 `requirePermission()`；已登录但缺权限返回 `403/40301`。
- `components/admin/AdminAccess.php`（修改）：白名单管理员权限调整为 `['admin.login', 'product.read']`，新增 `hasPermission()`；`product.create/product.update` 不授予。
- `config/admin-api.php`（修改）：增加两个产品 GET 路由。
- `controllers/admin/HealthController.php`（修改）：health `stage` 返回 `stage2b-readonly`。

当前只读 API 行为（实现级当前契约，不构成 API 合同冻结）：

| 项目 | 行为 |
| --- | --- |
| 列表路由 | `GET /api/admin/products` |
| 详情路由 | `GET /api/admin/products/<id>` |
| 响应信封 | `{code: 0, message: 'ok', data, request_id}` |
| 权限 | 两个接口均校验登录管理员身份及 `product.read`；缺少权限 `403/40301`，非白名单 `403/40300`，匿名 `401/40101` |
| 列表 query 白名单 | `page`（默认 1）、`pageSize`（默认 20，范围 1..100）、`id`（正整数精确）、`partNumber`（1..50 字符前缀）、`partUrl`（1..50 字符前缀）、`bigCat`/`smallCat`（smallint 范围精确）、`mid`（正整数精确） |
| 非法 query | 未知键、数组参数、重复 query key、非白名单排序或描述字段均返回 `400/40001`；前导零/越界/空前缀同样拒绝 |
| 分页限制 | 强制 `page * pageSize <= 100000`；边界 `100000` 接受 |
| 排序与 LIKE | 固定 `ORDER BY id ASC`；前缀查询使用参数绑定并 `ESCAPE '!'` 转义 `%`、`_`、`!` |
| 列表项字段 | 固定顺序：`id, partNumber, partUrl, bigCat, smallCat, mid, description, quantity, inStock, unitPrice, isPut, lifecycle, rohs, imgId, pdfId, hasImage, hasPdf`；不含 `DataAttr/PriceNew/Image/Pdf/Md5/revision` |
| 详情字段 | 在列表字段后追加 `dataAttr, priceNew, md5, media, revision, permissions`；`media` 只返回 `imgId/hasImage/readOnly` 与 `pdfId/hasPdf/readOnly`，不返回原始 `Image/Pdf` 路径；`permissions.canUpdate` 当前固定为 `false` |
| 媒体存在标记 | `hasImage` / `hasPdf` 仅当原始字段为非空字符串时为 `true`；`null` 与空串均为 `false` |
| 详情错误 | 不存在的正整数 id 返回 `404/40401`；非法路径 id 返回 `400/40001` |
| 写接口 | Stage 2-B 未暴露产品写路由；测试确认 `POST/PATCH/DELETE` 不产生产品/搜索表行数变化 |

### 2.3 只读前端

前端保留 Stage 1 的登录、会话、工作台与布局，新增只读产品列表和只读详情：

- `admin/src/api/client.ts`：导出 `adminRequest<T>()`，供 products API 复用。
- `admin/src/api/products.ts`：只读列表/详情 API 客户端、query 构造与错误信息脱敏映射。
- `admin/src/pages/ProductListPage.tsx`：仅拥有 `product.read` 时启用；筛选条件（ID、PartNumber 前缀、PartUrl 前缀、BigCat、SmallCat、Mid）、原生 HTML 表单/表格/分页控件、只读媒体 Tag、空态/错误/刷新；无新增或编辑按钮。
- `admin/src/pages/ProductDetailPage.tsx`：只读字段展示、DataAttr/PriceNew 空串与 null 区分、Image/Pdf 只读标记、revision 展示、无编辑/保存/删除/上传按钮。
- `admin/src/App.tsx`、`admin/src/layouts/AdminLayout.tsx`：新增 `/products`、`/products/:id` 路由；菜单在无 `product.read` 时禁用并显示“产品管理（无权限）”；Header 标识 `Stage 2-B`。
- `admin/src/pages/DashboardPage.tsx`：更新阶段文案为 Stage 2-B 只读开放，明确新增/修改/删除与生产迁移/图片/PDF 写入未开放。
- `admin/src/styles.css`、`admin/src/test/setup.ts`：只读页面样式与测试环境兼容处理。

前端列表页筛选表单、表格、分页使用原生 HTML 控件，原因是 antd `Form/Input/Table/Pagination` 在该项目当前 Vitest/jsdom 版本中会导致测试进程无法退出；替换后全部前端测试可稳定结束并完成断言。页面仍使用 antd 的 Alert、Button、Card、Space、Spin、Tag、Typography 等组件。

### 2.4 测试与验证工具

- `tests/admin-api/stage2b_readonly_integration.php`（新增）：使用临时 PHP 内置服务器与真实 Cookie/CSRF HTTP 请求验证隔离库、只读账号权限、登录权限、分页与 query 白名单、筛选/前缀转义、详情脱敏、revision、404/400、错误方法不写入以及非白名单账号拒绝。
- `tools/admin-api/stage2b_query_performance.php`（新增）：仅对 `morrishk_admin_test` 执行 `SELECT/EXPLAIN` 并采样查询耗时。
- `tools/admin-api/stage2b_api_latency.php`（新增）：对本机 `127.0.0.1:8081/api/admin` 只读 GET 接口采样 HTTP 响应时间，登录仅使用本地合成管理员账号。
- `admin/src/api/products.test.ts`、`admin/src/pages/ProductPages.test.tsx`（新增）：前端 API 客户端、页面渲染、筛选交互、只读无写按钮、详情脱敏与错误态测试。

## 3. 验证结果摘要

| 验证项 | 命令 | 结果 |
| --- | --- | --- |
| Stage 1 集成回归 | `php tests/admin-api/stage1_integration.php --env-file=tools/admin-api/.env.local` | 48 passed / 0 failed |
| Stage 2-B 后端集成 | `php tests/admin-api/stage2b_readonly_integration.php --env-file=tools/admin-api/.env.local` | 64 passed / 0 failed |
| 前端测试 | Vitest（`client.test.ts`、`products.test.ts`、`ProductPages.test.tsx`） | 3 test files / 11 tests passed |
| 前端生产构建 | `pnpm run build`（`tsc --noEmit && vite build`） | 通过；仅提示 bundle > 500 kB |
| 查询 EXPLAIN/耗时 | `php tools/admin-api/stage2b_query_performance.php --env-file=...` | 已采集，5000 行合成表 |
| HTTP 响应时间 | `php tools/admin-api/stage2b_api_latency.php --base=http://127.0.0.1:8081/api/admin` | 8 个只读场景均 HTTP 200 / code 0 |
| 浏览器只读联调 | 内置浏览器访问 `http://127.0.0.1:5174/` | 登录、列表、筛选、详情、脱敏与无写入口均验证 |

完整日志与性能表见 `STAGE2B_TEST_EVIDENCE.md` 及审核包日志文件。

## 4. 查询性能验证结论

详见 `STAGE2B_TEST_EVIDENCE.md` 第 3 节。摘要：

- 详情 `WHERE id=?`：EXPLAIN `const` / `PRIMARY`，`rows=1`，COUNT+SELECT 中位 0.442 ms。
- PartNumber 前缀 LIKE：`range` / `uq_snsii_product_PartNumber`，`rows=99`，中位 1.324 ms；因 `ORDER BY id ASC` 存在 `Using filesort`。
- PartUrl 前缀 LIKE：合成 fixture 未为 PartUrl 建有针对性索引，EXPLAIN 为 `index` / `PRIMARY` / `Using where`，命中 5000 行，中位 3.559 ms。
- BigCat/SmallCat 分别使用 `idx_snsii_product_BigCat`、`idx_snsii_product_SmallCat`（中位 1.785 / 1.708 ms），Mid 使用 `idx_snsii_product_Mid`（中位 1.460 ms）。
- 默认列表：`index` / `PRIMARY`，中位 2.540 ms；无筛选 COUNT(*) 单次约 3.612 ms。
- 本地 HTTP 响应中位约 79.54–85.06 ms，p95 约 88.63–102.98 ms。

重要限制：上述数据来自 5000 行合成 fixture、PHP 内置单进程服务器与本机回环，仅用于验证索引命中和隔离环境查询路径，不代表千万级生产数据或并发场景性能，不构成生产优化或上线结论。

## 5. 浏览器只读联调证据

在内置浏览器中访问本地 Vite 管理后台（`http://127.0.0.1:5174/`），使用本地合成管理员账号登录后验证：

- 工作台显示 `Stage 2-B` 与只读开放文案；
- “产品管理（只读）”菜单可用；列表显示 `共 5000 条，第 1 / 250 页`；
- 输入 PartNumber 前缀 `SYN-00` 查询后显示 `共 99 条，第 1 / 5 页`；
- 打开产品 `10003` 详情，显示只读基础信息、DataAttr/PriceNew 区分、Image/Pdf 脱敏标记（`ImgId=103` / `PdfId=0`）与 revision；
- 页面无新增、编辑、保存、删除、上传按钮。

截图文件：

- `STAGE2B_UI_01_LIST_TOP.png`
- `STAGE2B_UI_02_LIST_TABLE.png`
- `STAGE2B_UI_03_DETAIL.png`

## 6. 披露与遗留边界

1. **F-02 继续保留**：Stage 2-A 设计的 PHP 7.4 外部持久化助手未实现、未实测；本阶段只读，未触及该写入路径。
2. **F-06 未被本提交完全消除**：为使固定提交可运行/可测试，与 Stage 2-B 共享的文件 `components/admin/AdminAccess.php`、`config/admin-api.php` 中此前工作区已有的 Stage 1 F-04/F-01 修正片段随本提交进入固定源码提交；但 `admin/src/pages/LoginPage.tsx`、`tools/admin-api/admin-api.env.example`、`tools/admin-api/setup-test-db.php`、`tests/admin-api/stage1_hardening.php`、`start_all.ps1` 等仍在工作区未提交，不追认 F-06 已关闭。
3. **F-07 继续保留**：原 Stage 2-A 与 R2/R3 的历史哈希独立复算问题保持原披露；本报告只提供 Stage 2-B 固定提交的 Git blob SHA-256 清单，未声称独立复核。
4. **F-11 继续保留为实现约束**：Stage 2-B 未实现写入、审计 JSONL、pending recovery 或审计轮转；F-11 的并发/轮转/整行追加验证仍属于 Stage 2-C 前置实施验收要求。
5. **D2A-01～D2A-06 实施范围说明**：本阶段只完成 D2A-03 fixture 与只读实现；D2A-02 编辑白名单、D2A-05 乐观锁/行锁、D2A-06 JSONL 审计和外部持久化助手均未在 Stage 2-B 实现，因为写接口未获授权且未进入 Stage 2-C。
6. **查询性能口径限制**：合成数据仅 5000 行；未对生产 `morris` 执行任何读取或性能测试；PartUrl 在合成 fixture 无索引的结果需在后续生产评估中单独设计索引授权。
7. **API 合同未冻结**：本阶段接口与字段为实现和验证结果，不构成 API 合同冻结或 Stage 2-C 授权。
8. **源码未推送**：固定提交仅在本地源码仓库；未对本机其他目录、`morris`、生产或远程源码仓库执行推送/部署/写入。
9. **工作区残留**：源码仓库仍有未提交的 Stage 1 工作区文件及未知未跟踪文件 `$c[`（未触碰、未删除）；`morris`/生产未触碰。

## 7. 当前结论

Stage 2-B 只读产品管理已完成隔离 fixture、后端只读 API、只读前端、自动化测试、生产构建、查询性能证据与浏览器只读联调；后端 64 项 Stage 2-B 集成测试、48 项 Stage 1 回归测试及前端 11 项测试全部通过。该交付等待 Reviewer 独立复核与 Owner 验收；在本报告所列授权边界内，不自动进入 Stage 2-C，不自动冻结 API 合同，不自动推送到远程仓库。