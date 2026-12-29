# WO-MORRISHK-ADMIN-01 Stage 1 测试与验证证据

- 日期：2026-12-29（Asia/Shanghai）
- 代码固定提交：`5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`
- 分支：`feat/20261229-wo-morrishk-admin-01-stage1`
- 验证性质：实施方本地自测；未独立复核。

## 1. 后端集成测试（真实 HTTP + 隔离测试库）

- 命令：`php tests/admin-api/stage1_integration.php --env-file=tools/admin-api/.env.local`
- 结果：**48 passed, 0 failed**（退出码 0）
- 原始日志：`STAGE1_BACKEND_INTEGRATION_TEST.log`
- 覆盖要点：
  - `/api/admin/health` 200 JSON、无 Set-Cookie；未知路由 JSON 404；非管理前缀由 router 拒绝。
  - 匿名 `/auth/me` 401；匿名 `/auth/csrf` 返回 64 位 hex Token；Session Cookie `HttpOnly`、`SameSite=Lax`、`Path=/api/admin`、无默认 `_csrf` Cookie。
  - 登录无 CSRF / 错误 CSRF 403/40302 且不建立会话；错误密码 401/40102；不泄露敏感字段。
  - 非白名单 Role=1、Role=2（角色白名单为空）、禁用账号、邮箱账号白名单拒绝。
  - 白名单管理员登录成功：返回最小字段与 `admin.login` 权限；CSRF 轮换；Session ID 轮换；旧 Session ID 失效。
  - `/auth/me` 返回当前管理员与当前 CSRF；登出无 CSRF / 旧 CSRF 拒绝且会话保持；有效 POST 登出成功并过期 Cookie；登出后 `/auth/me` 401。
  - 非法 JSON 返回 400/40000；缺失字段 400/40001。
  - allowlist 为空时默认拒绝所有账号；配置角色白名单时仅允许匹配角色；`MORRISHK_ADMIN_COOKIE_SECURE=1` 输出 `Secure` Cookie。

## 2. 前端单元测试与构建

- 单元测试命令：`pnpm test`（Vitest 5.1.2）
  - 结果：**1 个测试文件，5 个用例全部通过**
  - 原始日志：`STAGE1_FRONTEND_TEST.log`
- 生产构建命令：`pnpm run build`（`tsc --noEmit && vite build`）
  - 结果：**成功，退出码 0**
  - 原始日志：`STAGE1_FRONTEND_BUILD.log`
  - 产物：`dist/index.html`、`dist/assets/index-*.css`、`dist/assets/index-*.js`（约 803.18 kB，gzip 约 258.63 kB；有 chunk 体积提示）

## 3. 浏览器手工联调

在本地内置浏览器访问 `http://127.0.0.1:5174/`（由 `start_all.ps1` 启动）：

1. 未登录访问 `/` 自动跳转 `/login`，登录页正常渲染。
2. 使用非白名单 `stage1_viewer` 登录：页面显示“当前账号未被授权进入管理后台”。
3. 使用白名单 `stage1_admin` 登录：进入工作台，显示账号、昵称、邮箱、权限 `admin.login` 与“已通过管理员服务端白名单校验”。
4. 登录后刷新页面：恢复管理会话并保持在工作台。
5. 点击“退出登录”：回到登录页；再次访问受保护路径跳回 `/login`。

## 4. 数据库隔离核验（只读）

- `morrishk_admin_test.snsii_manage` 行数：5（合成账号）
- 应用账号授权：`GRANT USAGE ON *.*` + `GRANT SELECT ON morrishk_admin_test.snsii_manage`（无写权限）
- `morris.snsii_manage` 活跃行：180
- `morris.snsii_product` 行数：10,093,684
- 说明：本轮未对 `morris` 执行任何写入；上述为本地只读统计，不构成独立 Reviewer 复核。

## 5. start_all.ps1 启停验证

- 用 Windows PowerShell 5.1 执行 `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start_all.ps1`：
  - MySQL 3306：已运行（5.7.26）
  - Yii2 API 8080：启动成功
  - Next.js 前台 3000：启动成功
  - 独立管理 API 8081：启动成功，`/api/admin/health` 返回 200
  - 独立管理后台 5174：启动成功，`/` 返回 200 且包含 `Morrishk 管理后台`；`/api/admin/auth/csrf` 代理返回 200
- 用 `start_all.ps1 -Stop`：四个由脚本启动的 PID 均按预期停止并清理 PID 文件，3306 未被停止。
- 验证结束后重新执行 `start_all.ps1`，当前五个端口均处于监听状态。

## 6. Git 与范围核验

- 固定提交：`5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`（本地提交，未推送）。
- 变更：34 个文件，4770 insertions(+) / 1 deletion(-)；仅包含 `admin/`、`components/admin/`、`config/admin-*`、`controllers/admin/`、`tests/admin-api/`、`tools/admin-api/`、`web/admin-api/` 与 `.gitignore`。
- `start_all.ps1` 保持未跟踪本地脚本，不在固定提交内；其最新内容已包含独立后台启动与停止段。