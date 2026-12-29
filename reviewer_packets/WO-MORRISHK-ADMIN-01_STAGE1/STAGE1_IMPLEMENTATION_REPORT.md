# WO-MORRISHK-ADMIN-01 Stage 1 实施报告

- 日期：2026-12-29
- 状态：`STAGE1_LOCAL_IMPLEMENTED_SELF_VERIFIED`（本地实施并自测通过；未独立复核、未推送、未合并、未部署）
- 上游依据：Stage 0 审核包固定提交 `fe56b6a8b0058efa5fbfc2fb42ee48167dda7f1d`，Reviewer 结论 `PASS_WITH_DISCLOSURE`，Owner 已登记 `OWNER_ACCEPTED_WITH_DISCLOSURE`。
- 本轮用户指令：按建议开始实施，并将独立后台启动追加到 `start_all.ps1`。

## 1. 代码基线与提交

- 源码仓库：`E:\workspace\独立站\morrishk-site-foundation-wt`
- 分支：`feat/20261229-wo-morrishk-admin-01-stage1`
- 固定提交：`5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`
- 父提交：`fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`
- 提交范围：34 个文件，4770 行新增 / 1 行删除；`git diff --cached --check` 通过。
- 提交状态：仅本地提交；未推送到远程、未合并、未部署。
- `start_all.ps1`：原仓库中的未跟踪本地脚本；本轮已追加独立后台启动段，但仍保持未跟踪，不纳入上述固定提交，避免改动既有跟踪基线。
- 明确未触碰的既有本地环境：公开 Yii2 API（8080）、Next.js 前台（3000）、MySQL 5.7.26（3306，`morris` 库）。

## 2. 实施内容

### 2.1 独立管理 API（Yii2）

新增独立入口 `web/admin-api/index.php` / `router.php`，不修改公开 `/api/v1` 入口与路由。

| 方法 | 路径 | 行为 |
| --- | --- | --- |
| GET | `/api/admin/health` | 存活探针，不访问数据库、不创建 Session |
| GET | `/api/admin/auth/csrf` | 匿名 CSRF 初始化，返回 64 位 hex Token（只存服务端 Session） |
| POST | `/api/admin/auth/login` | 校验 `X-CSRF-Token`、账号密码、默认拒绝管理员白名单；成功后轮换 Session ID 与 CSRF Token |
| GET | `/api/admin/auth/me` | 要求已登录且通过白名单；返回最小管理员字段与当前 CSRF Token |
| POST | `/api/admin/auth/logout` | 要求 `X-CSRF-Token`；销毁服务端 Session 并过期浏览器 Cookie |

主要文件：

- `config/admin-api.php`、`config/admin-db.php`
- `web/admin-api/index.php`、`web/admin-api/router.php`
- `controllers/admin/AdminApiController.php`、`AdminAuthController.php`、`HealthController.php`
- `components/admin/AdminAccess.php`、`AdminCsrf.php`、`AdminApiErrorHandler.php`、`AdminApiException.php`、`AdminApiContext.php`

安全边界：

- **Session**：独立 `MORRISHK_ADMIN_SESSID`，`HttpOnly`、`Path=/api/admin`、`SameSite=Lax`、默认不设 `Domain`（host-only）；`Secure` 由 `MORRISHK_ADMIN_COOKIE_SECURE` 控制，本地 HTTP 为 `0`，正式 HTTPS 必须设为 `1`；默认超时 1800 秒。
- **CSRF（F-01）**：Token 只保存在服务端 Session，不写 Cookie；匿名先 `GET /api/admin/auth/csrf`，所有非 GET/HEAD/OPTIONS 请求必须携带 `X-CSRF-Token`；登录成功后轮换；登出必须 POST + CSRF。关闭 Yii 默认 CSRF Cookie（`enableCsrfCookie=false`）。
- **管理员授权（D-ADM-03 基线）**：`AdminAccess` 默认拒绝；仅 `MORRISHK_ADMIN_ALLOWED_USER_IDS` 或 `MORRISHK_ADMIN_ALLOWED_ROLES` 显式列出的账号/角色允许访问；角色白名单默认为空；不把 `Role=1/2` 硬编码为管理员；要求 `Status=1`；登录成功响应不包含密码哈希、AuthKey 等敏感字段。
- **响应安全**：统一 JSON 错误包；`Cache-Control: no-store`、`X-Content-Type-Options: nosniff`、`X-Request-Id`；不输出堆栈或 SQL。
- **未引入**：JWT、Refresh Token、OAuth、remember-me / 持久身份 Cookie。

### 2.2 独立前端（React + Vite SPA）

- 目录：`admin/`（独立工程，未复用 `frontend/` 下的 Next.js 工程）。
- 技术栈：React 19.3.1、Vite 8.4.6、TypeScript 5.9.3、Ant Design 6.7.5、React Router 7.18.8、Vitest 5.1.2。
- 页面与能力：登录页、认证上下文、受保护路由、后台布局与工作台、当前管理员信息、退出登录、错误提示。
- API 调用：`fetch` 使用 `credentials: 'include'`；登录前自动初始化匿名 CSRF；写请求自动带 `X-CSRF-Token`；登出遇到 `40302` 时重新取 CSRF 后仅重试一次；`/auth/me` 返回 401 时视为未登录。
- 默认基路径为 `/`（独立部署在管理后台域名/端口根路径）；本地 Vite 将 `/api/admin` 代理到 `http://127.0.0.1:8081`。
- 明确未实现：产品列表/新增/修改/删除、品牌/SEO/Datasheet 字段、图片/PDF 路径编辑。

### 2.3 隔离测试数据库与合成数据

- 数据库：本机 MySQL 5.7.26 新建 `morrishk_admin_test`，仅含合成 `snsii_manage` 表与 5 个合成账号。
- 应用账号：`morrishk_admin_test`，仅授予 `SELECT ON morrishk_admin_test.snsii_manage`，无写权限。
- 未使用或修改 `morris` / 生产库；只读核验结果：`morris.snsii_manage` 活跃行 180、`morris.snsii_product` 行 10,093,684，与既有基线一致。
- 初始化脚本：`tools/admin-api/setup-test-db.php`；环境示例：`tools/admin-api/admin-api.env.example`；本地实际凭据仅在忽略的 `tools/admin-api/.env.local`。

### 2.4 `start_all.ps1` 追加独立后台启动

- 在原有 MySQL → Yii2 API（8080）→ Next.js 前台（3000）之后，追加：
  - 第 4 段：独立管理 API（`127.0.0.1:8081`），从 `tools/admin-api/.env.local` 读取环境变量，健康检查 `/api/admin/health`。
  - 第 5 段：独立管理后台 React + Vite SPA（`127.0.0.1:5174`），通过 `VITE_ADMIN_DEV_API_TARGET` 指向管理 API，健康检查首页 HTTP 200 且包含 `Morrishk`。
- 新增参数：`-AdminApiPort`（默认 8081）、`-AdminFrontendPort`（默认 5174）。
- PID 文件：`runtime\start_all\admin-api.pid`、`runtime\start_all\admin-frontend.pid`。
- `-Stop` 追加停止独立管理后台与独立管理 API（仍不停止 MySQL）。
- 保持 Windows PowerShell 5.1 兼容（UTF-8 BOM、无 PS7 专属语法）；已用 `powershell.exe -NoProfile -ExecutionPolicy Bypass` 实测启动与停止。

## 3. Stage 0 Reviewer Findings 处置情况

| 编号 | 处置 |
| --- | --- |
| F-01 登录 CSRF 初始化缺口 | 已在代码中通过匿名 `GET /api/admin/auth/csrf` + 服务端 Session Token + 登录/登出校验与轮换解决；集成测试覆盖登录无 Token/错误 Token/正确 Token、登出无 Token/旧 Token/正确 Token。 |
| F-02 Stage 0 文档提交状态表述不一致 | 不修改已固定审核提交 `fe56b6a...` 中的历史文档；本报告为新阶段独立记录。 |
| F-03 测试数据库数据来源 | 已创建独立 `morrishk_admin_test`，仅合成账号与合成数据，不复制生产数据、不修改 `morris`。 |
| F-04 图片/PDF 路径安全边界 | Stage 1 无产品字段/媒体编辑接口，不涉及路径写入；该边界继续作为 Stage 2 前置条件。 |
| F-05 本地事实未独立复核 | 本轮仍为实施方本地自测；未由独立 Reviewer 复核源码、数据库与运行态。 |

## 4. D-ADM 事项处理口径

- D-ADM-01：按 Owner 已明确决定执行——独立 React + Vite SPA，不复用 `frontend/`。
- D-ADM-02～08：按用户建议作为 Stage 1 本地实现基线落地；不将其表述为生产环境最终冻结或 Stage 2 授权。详见 `STAGE1_DECISION_AND_BOUNDARY.md`。
- D-ADM-09：依据用户直接指令“按建议开始实施”，执行 Stage 1 最小范围；Stage 2 产品管理、生产部署、正式迁移、角色/ACL 扩展仍为 `NOT_GRANTED`。

## 5. 本地运行与测试

启动全部本地服务：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start_all.ps1
```

停止由脚本启动的服务（不停止 MySQL）：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start_all.ps1 -Stop
```

本地地址：

- 独立管理后台：`http://127.0.0.1:5174/`
- 独立管理 API：`http://127.0.0.1:8081/api/admin/health`
- 公开 Yii2 API：`http://127.0.0.1:8080/api/v1/health`
- Next.js 前台：`http://127.0.0.1:3000/de`

本地合成账号（仅测试库，不可用于任何真实环境）：

| id | 用户名 | 密码 | Role | Status | 预期 |
| --- | --- | --- | --- | --- | --- |
| 1 | `stage1_admin` | `Stage1Admin!2026` | 1 | 1 | 在 `MORRISHK_ADMIN_ALLOWED_USER_IDS=1` 时允许登录 |
| 2 | `stage1_viewer` | `Stage1Viewer!2026` | 1 | 1 | 不在白名单时 403 |
| 3 | `stage1_role2` | `Stage1Role2!2026` | 2 | 1 | 角色白名单为空时 403 |
| 4 | `stage1_disabled` | `Stage1Disabled!2026` | 1 | 0 | 401（禁用账号） |
| 5 | `stage1_email` | `Stage1Email!2026` | 1 | 1 | 可用邮箱解析身份，但不在白名单时 403 |

自动化测试命令：

```powershell
& 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe' tests\admin-api\stage1_integration.php --env-file=tools\admin-api\.env.local
cd admin
node 'D:\Program Files (x86)\nodejs\node_modules\corepack\dist\pnpm.js' test
node 'D:\Program Files (x86)\nodejs\node_modules\corepack\dist\pnpm.js' run build
```

## 6. 已知限制与未授权事项

- 本阶段未实现产品 CRUD、产品字段扩展、图片/PDF 路径编辑、Stage 2/3。
- 未做生产部署、生产数据库迁移、真实 Keycloak/OAuth/Scope/ACL 变更。
- 未实现登录限流、账号锁定、安全审计日志；如进入生产前建议补充。
- `health` 仅表示进程存活，不检查数据库连通性。
- 前端生产构建存在约 803 kB 单 chunk 的体积提示，Stage 1 可接受，后续可按路由拆包。
- 自动化测试为实施方本地自测，尚未经独立 Reviewer 复核；Stage 1 交付尚未登记 Owner 正式验收。