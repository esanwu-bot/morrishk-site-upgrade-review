# WO-MORRISHK-ADMIN-02 Stage 2-B 测试与性能证据

## 1. 固定提交与环境

- 源码固定提交：`88ca9ef2ab4295b59c7a369f80a71bea8b3b69dd`
- 父提交：`5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`
- 测试库：本机隔离库 `morrishk_admin_test`（仅此库；未访问 `morris`）
- PHP：7.4.3 NTS（`D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe`）
- MySQL：5.7.26（本机 `127.0.0.1:3306`）
- Node：22.23.4；前端管理后台端口 `127.0.0.1:5174`；本机管理 API `127.0.0.1:8081`

## 2. 自动化测试与构建

### 2.1 Stage 1 集成回归

命令：

```powershell
php tests/admin-api/stage1_integration.php --env-file=tools/admin-api/.env.local
```

结果（原始日志：`STAGE2B_TEST_stage1_integration.log`）：

```text
Summary: 48 passed, 0 failed
```

### 2.2 Stage 2-B 后端集成测试

命令：

```powershell
php tests/admin-api/stage2b_readonly_integration.php --env-file=tools/admin-api/.env.local
```

结果（原始日志：`STAGE2B_TEST_stage2b_readonly_integration.log`）：

```text
Summary: 64 passed, 0 failed
```

覆盖要点：

- 隔离库断言为 `morrishk_admin_test`；合成 fixture `snsii_product`=5000、`snsii_product_search`=5000。
- 应用数据库账号执行 `UPDATE`、`DELETE`、`INSERT` 均被数据库拒绝；确认只读权限。
- 匿名请求返回 `401/40101`；白名单管理员登录返回 `permissions=['admin.login','product.read']`。
- 默认列表分页、`ORDER BY id ASC`、字段白名单、响应不包含 `DataAttr/PriceNew/原始路径/Cache-Control` 敏感内容；`product.read` 授权生效。
- 分页与 query 校验：`page=0`、`pageSize=0/101`、前导零、数组参数、重复 query key、未知 `sort`/`description`、非数字 id、越界 bigCat、`mid=0`、空/超长 partNumber 等返回 `400/40001`；`page*pageSize=100000` 边界接受。
- 筛选与 LIKE 转义：`id`、`partNumber`、`partUrl`、`bigCat`、`smallCat`、`mid` 组合筛选；`%`、`_` 按字面转义；中文描述返回正常。
- 详情：字段白名单与脱敏；空串与 NULL 区分；`media` 只返回 `imgId/hasImage/readOnly` 与 `pdfId/hasPdf/readOnly`，不泄露 `/synthetic/` 路径；`revision` 按 canonical JSON 独立计算比对一致。
- 产品 10003 有图、10004 有 PDF 均不泄露原始路径；不存在返回 `404/40401`，非法 id 返回 `400/40001`。
- Stage 2-B 未暴露写接口：`POST/PATCH/DELETE` 不在允许方法中，且执行产品/搜索表行数不变。
- 非白名单 `viewer` 登录仍返回 `403/40300` 且不建立会话。

### 2.3 前端测试

命令：

```powershell
cd admin
node node_modules\vitest\vitest.mjs run --reporter=verbose --testTimeout=10000
```

结果（原始日志：`STAGE2B_TEST_frontend_test.log`）：

```text
Test Files  3 passed (3)
     Tests  11 passed (11)
```

覆盖要点：

- `admin/src/api/client.test.ts`：5 tests（CSRF 获取、匿名 `/auth/me` 处理、logout 40302 刷新 CSRF、logout 401、登录错误映射）。
- `admin/src/api/products.test.ts`：3 tests（白名单 query 构造并过滤空值、详情 URL 编码、错误安全映射）。
- `admin/src/pages/ProductPages.test.tsx`：3 tests（列表渲染、PartNumber 筛选触发 query 参数、无新增/编辑按钮、详情只读脱敏、错误态“产品不存在”/重试）。

### 2.4 前端生产构建

命令：

```powershell
cd admin
node D:\Program Files (x86)\nodejs\node_modules\corepack\dist\pnpm.js run build
```

结果（原始日志：`STAGE2B_TEST_frontend_build.log`）：

```text
> morrishk-admin@0.1.0 build
> tsc --noEmit && vite build
vite v8.4.6 building client environment for production...
✓ 3100 modules transformed.
✓ built in 1.63s
```

仅有 Vite 提示 `Some chunks are larger than 500 kB after minification`（`dist/assets/index-DB81BWWS.js` 814.49 kB），不影响构建；不声称生产部署或性能结论。

## 3. 查询 EXPLAIN 与耗时证据

原始日志：`STAGE2B_PERF_query_explain.log`。脚本仅使用应用只读账号连接 `morrishk_admin_test`，执行 `SELECT/EXPLAIN`，未写入任何表或审计文件。

- 数据集：`snsii_product`=5000 行，`snsii_product_search`=5000 行，`snsii_product_category`=3 行。
- 计时口径：PHP `hrtime(true)` 单次 SQL 执行耗时；列表场景包含 `COUNT(*)` + 分页 `SELECT` 两次执行；每场景预热 3 次、采样 30 次。
- **重要披露：5000 行合成小表，仅验证索引命中与隔离环境查询路径，不代表千万级生产性能，不构成为生产性能优化结论。**

| 场景 | EXPLAIN type | key | 估算 rows | Extra | 命中总行数 | COUNT+SELECT 中位耗时(ms) | p95(ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 详情 WHERE id=? | const | PRIMARY | 1 |  | 1 | 0.442 | 0.571 |
| PartNumber 前缀 LIKE | range | uq_snsii_product_PartNumber | 99 | Using index condition; Using filesort | 99 | 1.324 | 1.691 |
| PartUrl 前缀 LIKE（小写匹配 utf8_general_ci） | index | PRIMARY | 20 | Using where | 5000 | 3.559 | 5.853 |
| BigCat 精确 | ref | idx_snsii_product_BigCat | 1667 | Using index condition | 1667 | 1.785 | 2.463 |
| SmallCat 精确 | ref | idx_snsii_product_SmallCat | 1667 | Using index condition | 1667 | 1.708 | 2.598 |
| Mid 精确 | ref | idx_snsii_product_Mid | 1000 | Using index condition | 1000 | 1.460 | 2.134 |
| 默认列表（无筛选） | index | PRIMARY | 20 |  | 5000 | 2.540 | 3.211 |

补充无筛选 `COUNT(*)`：

- 结果 5000；EXPLAIN `type=index`、`key=idx_snsii_product_IsPut`、`rows=4872`、`Extra=Using index`；单次耗时 `3.612 ms`。
- `PartUrl` 在合成 fixture 中未建有针对性索引，EXPLAIN 显示 `PRIMARY` + `Using where`；后续生产规模下的索引设计需单独评估，本阶段未执行任何 DDL/迁移。

## 4. 本地只读 API HTTP 响应时间

原始日志：`STAGE2B_PERF_api_latency.log`。基址 `http://127.0.0.1:8081/api/admin`，health 已确认 `stage=stage2b-readonly`；仅 GET 只读接口，登录使用本地合成管理员测试账号。每场景预热 2 次、采样 20 次。

- **重要披露：5000 行合成数据、PHP 内置单进程服务器、本机回环，结果不代表生产网络/并发/千万级数据性能。**

| 场景 | 请求 | HTTP 状态 | 业务 code | 返回条数 | 中位耗时(ms) | p95(ms) |
| --- | --- | --- | --- | --- | --- | --- |
| 默认列表（无筛选） | `GET /products?page=1&pageSize=20` | 200 | 0 | 20 条 | 85.06 | 102.98 |
| id 精确筛选（列表） | `GET /products?id=10001` | 200 | 0 | 1 条 | 79.80 | 94.27 |
| PartNumber 前缀筛选 | `GET /products?partNumber=SYN-00` | 200 | 0 | 20 条 | 80.85 | 93.92 |
| PartUrl 前缀筛选 | `GET /products?partUrl=syn-` | 200 | 0 | 20 条 | 84.57 | 88.63 |
| BigCat 筛选 | `GET /products?bigCat=12` | 200 | 0 | 20 条 | 82.03 | 101.99 |
| SmallCat 筛选 | `GET /products?smallCat=6` | 200 | 0 | 20 条 | 79.54 | 91.99 |
| Mid 筛选 | `GET /products?mid=2` | 200 | 0 | 20 条 | 79.83 | 95.96 |
| 详情 id=10001 | `GET /products/10001` | 200 | 0 | 1 条详情 | 80.10 | 99.57 |

## 5. 浏览器只读联调证据

通过内置浏览器访问 `http://127.0.0.1:5174/`：

1. 登录页点击本地合成管理员 `stage1_admin` 并登录成功；工作台显示 Header `Stage 2-B`、权限 `admin.login` 与 `product.read`。
2. 点击“产品管理（只读）”：页面标题“产品管理（只读）”，提示“只读查询模式”；列表显示 5000 条、第 1/250 页，仅只读字段，无新增/编辑按钮。
3. 在 PartNumber 前缀输入 `SYN-00` 点击查询，显示 99 条、第 1/5 页，首行 `SYN-0001`。
4. 点击 `10003` 进入详情：展示 ID、PartNumber、PartUrl、Md5、分类、Description、Quantity、InStock、UnitPrice、IsPut、Lifecycle、RoHS、DataAttr/PriceNew、Image/Pdf 只读标记（`ImgId=103`、`PdfId=0`）及 Revision；无编辑/保存/删除/上传按钮。
5. 截图保存在审核包：
   - `STAGE2B_UI_01_LIST_TOP.png`
   - `STAGE2B_UI_02_LIST_TABLE.png`
   - `STAGE2B_UI_03_DETAIL.png`

## 6. 审核包原始日志文件

- `STAGE2B_TEST_stage1_integration.log`
- `STAGE2B_TEST_stage2b_readonly_integration.log`
- `STAGE2B_TEST_frontend_test.log`
- `STAGE2B_TEST_frontend_build.log`
- `STAGE2B_PERF_query_explain.log`
- `STAGE2B_PERF_api_latency.log`