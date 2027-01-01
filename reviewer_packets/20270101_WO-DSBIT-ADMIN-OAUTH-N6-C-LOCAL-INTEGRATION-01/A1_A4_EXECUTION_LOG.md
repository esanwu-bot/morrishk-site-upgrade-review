# A1_A4_EXECUTION_LOG — WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01 工单 REV4

| 项目 | 内容 |
|---|---|
| 执行依据 | 工单 REV4（`OWNER_ACCEPTED_WITH_DISCLOSURE`） |
| Owner 授权 | A-1、A-2、A-3、A-4 全部 `GRANTED`；A-5～A-11 全部 `NOT_GRANTED` |
| A-4 授权时序门 | **通过**：Owner 已在本轮 A-2/A-3 任何可能触发 PostgreSQL 连接或审计写入的步骤开始前授予 A-4；Preflight 与执行顺序中均做了显式核对 |
| 执行代理 | TRAE |
| 执行时间（Asia/Shanghai） | 2027-01-01 19:51–20:03（以各证据文件时间戳为准） |
| 执行状态 | A-1～A-4 均按授权执行；C-01～C-09 按本批范围验证；未执行 A-5～A-11 |

## A-1：启动本地 Keycloak

| 项目 | 结果 |
|---|---|
| 授权 | `GRANTED` |
| 工作目录 | `E:\workspace\keycloak-local\keycloak-26.8.4` |
| 实际脚本路径披露 | `kc.bat` 实测位于 `bin\kc.bat`；本轮执行 `bin\kc.bat start-dev --http-host=127.0.0.1 --http-port=8081 --db=dev-file`，参数与 REV4 完全一致 |
| 启动次数 | 1 次（通过临时启动脚本 `start_keycloak_once.ps1`，经 Win32_Process.Create 启动） |
| 启动结果 | 成功；`127.0.0.1:8081` LISTENING；java PID 12920（StartTime 2027-01-01 19:51:46） |
| 既有 H2 数据目录 | 启动前仅做路径存在性与目录元数据只读确认；未删除、未重建、未迁移、未清理；运行时由 Keycloak 正常使用 |
| 公开 Discovery GET | `GET http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration` → HTTP 200 |
| 公开 JWKS GET | 通过 Discovery 的 `jwks_uri` 获取 → HTTP 200；2 个 RSA key（RS256 sig + RSA-OAEP enc） |
| 关键断言 | issuer 匹配；authorization/token endpoint 均 127.0.0.1:8081；PKCE S256 已声明；RSA signing key 存在 |
| Keycloak Admin REST | 未使用；未读取管理员凭据；未修改任何 Keycloak 资源 |
| 收尾 | 按 REV4 P5 **保持运行**；未停止、未重启；PID 12920 仍在监听 8081 |
| 证据 | `evidence/a1_public_check.json`、`evidence/keycloak-startup.log` |

## A-2：启动本地 Ds Bit Admin

| 项目 | 结果 |
|---|---|
| 授权 | `GRANTED`；A-4 已先于本步骤授权 |
| 启动方式 | 临时包装脚本 `scripts/run_admin_8090.py`，经 Win32_Process.Create 直接启动 python.exe |
| `PYTHONPATH` / 加载路径 | `E:\workspace\.scratch\dsbit-readiness-01-admin\admin\src`；`dsbit_admin.admin_oidc.__file__` 实测为 worktree 内 `admin\src\dsbit_admin\admin_oidc.py` |
| N6-B 哈希 | `admin_oidc.py` 与 `test_n6b_oidc_failure_paths.py` 启动前 SHA-256 与 REV4 记录一致 |
| 运行模式 | `local_test_auth_enabled=false`；`pilot_auth_mode=REAL_OIDC_PKCE_MFA`；bind `127.0.0.1:8090` |
| 环境变量 | 通过进程环境注入 `DS_PILOT_LOCAL_TEST_AUTH_ENABLED=false`、`DS_PILOT_OIDC_ISSUER`、`DS_PILOT_OIDC_CLIENT_ID=dsbit-admin-login`、`DS_PILOT_OIDC_REDIRECT_URI=http://127.0.0.1:8090/api/auth/oidc/callback`、`DS_PILOT_OIDC_CLIENT_SECRET_FILE`（仅路径）、`DS_PILOT_ADMIN_DATABASE_URL`；未设置 `DS_PILOT_ADMIN_PORT`；未创建/修改 `.env` |
| access_log | 关闭（`access_log=False`） |
| 启动结果 | 成功；PID 3520；`127.0.0.1:8090` LISTENING |
| 路由与健康检查 | `/api/health` 200；`/api/auth/local/test-users` 403；`/api/auth/local-login` 真实模式不可用（未调用）；`/api/auth/oidc/login-url` 403；`/api/auth/oidc/start` 302 且 `Cache-Control: no-store`，Location 指向 Keycloak 8081 authorize，query 含 `response_type=code`、`client_id=dsbit-admin-login`、`redirect_uri=http://127.0.0.1:8090/api/auth/oidc/callback`、`code_challenge_method=S256`、state/nonce/challenge/claims 均存在，`acr_values=2` |
| 代码/配置修改 | 无；未修改应用代码、认证代码、测试代码或配置文件 |
| 收尾 | 已停止本工单启动的 Admin 进程 PID 3520；`127.0.0.1:8090` 已无监听；未停止其他进程或服务 |
| 证据 | `evidence/admin-startup-info.json`、`evidence/a2_admin_health.json`、`evidence/admin-8090.log` |

## A-3：真实 OIDC 登录及既有测试凭据使用

| 项目 | 结果 |
|---|---|
| 授权 | `GRANTED`；A-4 已先于本步骤授权 |
| BFF 凭据读取 | Admin BFF 按 `DS_PILOT_OIDC_CLIENT_SECRET_FILE` 路径内部读取 `dsbit-admin-login.secret`；TRAE 测试进程未读取该文件内容，未将 Secret 作为命令行参数或写入脚本/报告/日志 |
| 测试进程凭据读取 | 测试进程仅在内存中读取 `n4-test-user.txt` 的 `prod_mgr` 密码与 TOTP 材料；未打印、未复制、未落盘、未写入命令行参数/证据包 |
| 禁止项核对 | 未读取 `admin-password.txt`；测试进程未读取 Client Secret；未执行 A-5 独立 Token Exchange；未创建/修改 Keycloak Client/用户/Realm/Mapper/角色/MFA；未修改 `prod_mgr` 属性/状态；未重置密码或 TOTP；未创建或修复 Admin 用户记录 |
| 真实登录结果 | C-01 正向登录成功：Keycloak 密码表单 → OTP 表单 → 回调 302 fragment `login_ticket` → `/api/auth/session/exchange` 200（`token_type=bearer`）；映射 `SEED-PROD_MGR` / `prod_mgr` / roles `[R2]` |
| C-02 负向 | 错误密码 1 次：Keycloak 200 登录页并显示错误，未跳转 Admin 回调；错误 TOTP 1 次：Keycloak 200 OTP 页并显示错误，未跳转 Admin 回调；Admin 活动会话数保持 1 未增加 |
| 技术重试披露 | 初次测试客户端实现存在两处技术问题：① Python requests 默认 cookiejar 未回传 HTTP loopback 下 Keycloak 的 Secure Cookie，Keycloak 日志记录 `cookie_not_found`；② 初次 TOTP 计算错误地按 Base32 解码测试凭据，导致一次 `invalid_user_credentials`（非产品缺陷，未修改任何配置/用户/MFA）。修正测试客户端后所有正向/负向验证通过；未触发账号锁定，后续真实登录成功。详见 `FINAL_REPORT.md` 披露 |
| 证据 | `evidence/http_integration.json`、`evidence/c08_logout_audit.json` |

## A-4：限定 PostgreSQL 只读核对及应用审计写入

| 项目 | 结果 |
|---|---|
| 授权 | `GRANTED`；且先于 A-2/A-3 的数据库访问步骤已确认 |
| 连接目标 | `127.0.0.1:5432`，`dsbit_production_pilot_local`，角色 `dsbit_admin_app`；既有本地连接机制，未读取/输出数据库密码 |
| 只读事务 | 实测 `SHOW transaction_read_only` = `on`；所有核对查询均在只读事务中执行并回滚；`statement_timeout=5000ms` |
| 用户表只读范围 | 仅查询 `username='prod_mgr'` 单行，字段限 `user_id`、`username`、`active`、`roles`；未读取密码哈希/密码材料/其他用户记录/其他字段 |
| 身份映射核对 | PG 行：`user_id=SEED-PROD_MGR`、`username=prod_mgr`、`active=true`、`roles=[R2]`；与 `/api/auth/me` 一致 |
| 审计写入 | 仅由 Admin 应用既有业务路径触发；未执行任何直接 SQL INSERT/UPDATE/DELETE；未修改 Schema/索引/约束/角色/权限 |
| 审计基线 | Preflight/A-4 基线 `audit_events` 总行数 = 359 |
| 本次新增 | 5 行：2 行 `LOGIN/SUCCESS`（C-01、C-08 独立登录）、2 行 `LOGIN/FAILURE`（C-03c 错误 state 与已消费 state 重放）、1 行 `LOGIN/LOGOUT`（C-08 本地登出）；最终总数 = 364 |
| 审计只读查询范围 | 仅本次联调执行时间窗内、非敏感字段（`event_code`、`actor_id`、`object_type`、`outcome`、`reason`、`occurred_at`）及 `object_id` 的类型/长度布尔化；未导出全表/全库；未记录完整 session_id |
| C-08 计数 | L0=362、L1=363、L2=364；`preparation_login_delta=1`、`logout_action_delta=1`；单调递增 |
| 证据 | `evidence/pg_baseline.json`、`evidence/c08_logout_audit.json`、`evidence/a4_pg_verify.json` |

## 未执行 / 未授权项

| 项目 | 状态 | 说明 |
|---|---|---|
| A-5 | `NOT_GRANTED` | 未执行独立测试进程 Token Exchange，未读取 Client Secret |
| A-6 | `NOT_GRANTED` | 未修改 Keycloak `prod_mgr` 属性；C-05 子项2 记 `NOT_TESTED` |
| A-7 | `NOT_GRANTED` | 未修改 PG `prod_mgr.active`；C-05 子项3 记 `BLOCKED` |
| A-8 | `NOT_GRANTED` | 未跟随/调用 Keycloak Logout URL，未发送 Logout POST，未清除/修改 SSO Cookie |
| A-9 | `NOT_GRANTED` | 未停止/重启 Keycloak；C-09 子项A `BLOCKED` |
| A-10 | `NOT_GRANTED` | 未停止/恢复 PostgreSQL；C-09 子项B `BLOCKED` |
| A-11 | `NOT_GRANTED` | 未使用 Keycloak Admin REST，未读取管理员凭据；P0 配置核验 `NOT_VERIFIED`；Keycloak 日志出现 client `dsbit-admin-login` 的 `Full scope allowed` 已启用警告，未通过 Admin REST 检查或修改，不能认定 Scope 配置符合最小权限 |
| 业务代码/配置/Git 写入 | `NOT_GRANTED` | 未修改业务代码、测试代码、项目配置；A-1～A-4 联调期间未在业务工作区执行 Git add/commit/push/PR/merge |
| 生产环境 / xgPmSys 同步 | `NOT_GRANTED` | 未访问生产；未修改 xgPmSys 工单或 PM 记录；未同步 xgPmSys |
| 审核仓证据包推送（联调结束后独立交付操作） | Owner 指示后执行 | 2027-01-01 联调完成并收尾后，按 Owner 指示将证据包推送到审核仓分支 `review/20270101-wo-dsbit-admin-oauth-n6-c-local-integration-01-rev4`，原始执行证据 Commit `30ccf4117da3ea1eae90f1faf1f06e793891f8d4`；本 REV1 仅追加文档一致性修订 Commit，保留原始 Commit 为历史基线；仅审核仓，不涉及业务主仓，无 PR/Merge，无 xgPmSys 同步 |

## 执行顺序核对

1. Preflight（只读）→ 完成，见 `PREFLIGHT_REPORT.md`。
2. A-1 Keycloak 启动一次 → 成功，保持运行。
3. 公开 Discovery/JWKS GET → 成功。
4. 授权时序门：A-4 已获 Owner 授权 → 通过。
5. A-2 Admin 真实模式启动 → 成功。
6. A-3 真实登录/MFA/身份映射 → 成功（含披露的技术重试）。
7. A-4 应用审计写入及限定只读核对 → 成功。
8. C-01～C-09 本批范围验证 → 见 `C01_C09_VALIDATION_MATRIX.md`。
9. 收尾：停止 Admin、确认 Keycloak 保持运行、PG 未停止、复核 Git/N6-B 哈希 → 完成，见 `POST_RUN_INTEGRITY_REPORT.md`。
10. 证据包 → 本目录及 `SHA256SUMS.txt`。
