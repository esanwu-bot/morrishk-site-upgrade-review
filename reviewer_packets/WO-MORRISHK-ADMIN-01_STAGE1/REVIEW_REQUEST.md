# WO-MORRISHK-ADMIN-01 Stage 1 独立审核请求

- 请求日期：2026-12-29
- 请求对象：WO-MORRISHK-ADMIN-01（旧站后台管理系统第一期建设）Stage 1 最小实施
- 审核仓库分支：`review/20261229-wo-morrishk-admin-01-stage1`
- 源码固定提交：`5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`
- 源码父提交：`fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`
- 上一阶段基线：Stage 0 审核包固定提交 `fe56b6a8b0058efa5fbfc2fb42ee48167dda7f1d`（Reviewer `PASS_WITH_DISCLOSURE`，Owner `OWNER_ACCEPTED_WITH_DISCLOSURE`）

## 1. 请审核的对象

1. `STAGE1_SOURCE_COMMIT.patch`：源码提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5` 相对父提交的完整 patch（包含提交信息、stat 与全部新增/修改内容）。
2. Stage 1 交付文档与证据：
   - `STAGE1_IMPLEMENTATION_REPORT.md`
   - `STAGE1_DECISION_AND_BOUNDARY.md`
   - `STAGE1_TEST_EVIDENCE.md`
   - `STAGE1_BACKEND_INTEGRATION_TEST.log`（48 passed / 0 failed）
   - `STAGE1_FRONTEND_TEST.log`（5 passed）
   - `STAGE1_FRONTEND_BUILD.log`（构建成功）
   - `SHA256SUMS.txt`（上述 Stage 1 交付文件的哈希清单）
   - `STAGE1_SOURCE_COMMIT_METADATA.md`（源码提交信息、文件变更表、本地快照与 patch 的 SHA-256）
3. `LOCAL_UNTRACKED_start_all.ps1`：本地未跟踪的 `start_all.ps1` 最新快照，已追加独立管理 API（8081）与独立管理后台（5174）启动/停止段。**该文件不在源码固定提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5` 中，也不在源码仓库的 Git 跟踪范围内**，仅作为本地集成脚本供核对。

## 2. 实施范围（请判断是否越界）

已实施：

- 独立 Yii2 管理 API 入口 `/api/admin/*`：
  - `GET /api/admin/health`
  - `GET /api/admin/auth/csrf`（F-01 匿名 CSRF 初始化）
  - `POST /api/admin/auth/login`（CSRF + 账号密码 + 管理员白名单；成功后轮换 Session ID 与 CSRF Token）
  - `GET /api/admin/auth/me`（要求已认证且白名单通过）
  - `POST /api/admin/auth/logout`（POST + CSRF；销毁 Session 并过期 Cookie）
- 独立 React + Vite + TypeScript + Ant Design 管理后台 `admin/`（不复用 `frontend/` 的 Next.js 工程），包含登录页、受保护路由、后台布局、工作台、退出登录。
- 默认拒绝的管理员访问策略：`MORRISHK_ADMIN_ALLOWED_USER_IDS` / `MORRISHK_ADMIN_ALLOWED_ROLES` 显式白名单；角色白名单默认为空；不把 `Role=1/2` 硬编码为管理员。
- 隔离测试库初始化脚本 `tools/admin-api/setup-test-db.php`：本地 MySQL 5.7 创建 `morrishk_admin_test` 与合成 `snsii_manage`/5 个合成账号；应用账号仅 `SELECT`。
- 后端集成测试脚本 `tests/admin-api/stage1_integration.php`；前端 Vitest 用例。

明确未实施（仍为 `NOT_GRANTED` 或后续阶段）：

- 产品 CRUD、产品字段写入、Brand/SEO/Datasheet 元数据、Image/Pdf 编辑。
- Stage 2/3、生产部署、正式数据库迁移、真实 Keycloak/OAuth/Scope/ACL 变更。
- 源码仓库推送、合并、部署。

## 3. 已被自测覆盖的点（请独立判断可信度与遗漏）

- F-01：登录无 CSRF / 错误 CSRF 被拒绝；正确 CSRF 可登录；登录后 CSRF 与 Session ID 轮换；登出无 CSRF / 旧 CSRF 被拒绝；登出成功销毁会话。
- Cookie：`MORRISHK_ADMIN_SESSID` 的 `HttpOnly`、`SameSite=Lax`、`Path=/api/admin`；本地 HTTP 不带 `Secure`，`MORRISHK_ADMIN_COOKIE_SECURE=1` 时带 `Secure`；无默认 `_csrf` Cookie。
- 授权：空白名单默认拒绝；白名单账号可登录；Role=1 非白名单拒绝；Role=2 在角色白名单为空时拒绝；显式配置角色白名单后仅匹配角色允许；禁用账号拒绝；错误密码不泄露账号存在性。
- 响应：登录响应不包含密码哈希、AuthKey 等敏感字段；错误响应统一 JSON，不输出堆栈。
- 前端：登录前自动获取匿名 CSRF；写请求带 `X-CSRF-Token`；`/auth/me` 401 视为未登录；登出遇 40302 重新取 Token 后仅重试一次；浏览器手工验证登录、未授权提示、刷新恢复会话、退出。
- `start_all.ps1`：Windows PowerShell 5.1 下启动全套服务（3306/8080/3000/8081/5174），`-Stop` 停止四个脚本服务并保留 MySQL；已实测后重新启动。

## 4. 披露与边界

- 本审核包是实施方本地自测与文档快照，不包含 E2E 自动化浏览器测试、生产配置、真实凭据或 `.env.local` 文件。
- Reviewer 可读取本审核仓库中的 patch、文档和日志；但不能直接访问本地源码仓库、运行态进程、隔离测试数据库或实际 `.env.local`，因此无法仅凭本包独立复现源码文件哈希、数据库行数或运行态结果（与 Stage 0 F-05 同类披露）。
- `start_all.ps1` 为本地未跟踪脚本快照，不属于源码固定提交；如果 Reviewer 认为需要将其纳入正式版本管理，请作为 finding 提出。
- 文档中的 D-ADM-02～08 仅表述为 Stage 1 本地实现基线，不构成生产认证/部署/角色语义的最终冻结，也不构成 Stage 2 授权。
- 未执行远程推送源码仓库、合并或生产部署。

## 5. 建议审核重点

1. 认证与会话安全：CSRF Token 生成/保存/轮换、Session Fixation 防护、登出销毁、Cookie 属性与同源边界。
2. 管理员默认拒绝与白名单逻辑：是否存在未授权绕过、角色误判、信息泄露或配置错误放行。
3. 前端认证流程：是否错误缓存/暴露 Token、是否正确处理 401/403/40302、是否存在超出 Stage 1 的界面或写操作。
4. 测试覆盖与测试脚本有效性：断言是否真实经由 HTTP、是否可能假阳性、是否遗漏异常路径。
5. 隔离测试库与最小权限：是否可能触及 `morris` 或引入真实数据。
6. `start_all.ps1` 快照的启动/停止顺序、PID 校验、环境变量作用域与失败清理。
7. 范围合规性：是否保持 Stage 1 最小范围，未越界进入产品管理、生产迁移或部署。

请给出独立审核结论（`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`）及需要保留的 findings。