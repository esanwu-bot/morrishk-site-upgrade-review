# REVIEW_REQUEST — WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01 工单 REV4 执行证据包

| 项目 | 内容 |
|---|---|
| 工单 | `WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01`（工单 REV4） |
| 设计依据 | N6-C 最小实施计划 REV4（计划 REV4，commit `f6ccd70892af9582d29fd3906cec8a2e28d79aee`） |
| 审核包基线 commit | `f6ccd70892af9582d29fd3906cec8a2e28d79aee`（N6-C 计划 REV4） |
| 审核分支 | `review/20270101-wo-dsbit-admin-oauth-n6-c-local-integration-01-rev4` |
| 审核包版本 | REV1（仅文档一致性修订与哈希更新；原始执行证据 Commit `30ccf4117da3ea1eae90f1faf1f06e793891f8d4` 保留为历史基线） |
| 推送授权 | Owner 明确指示“推送审核仓库”；仅推送审核仓库，不修改业务主仓，不推送业务主仓，不同步 xgPmSys |
| 执行时间（Asia/Shanghai） | 2027-01-01 19:51–20:03 |
| 执行状态 | 第一批 A-1～A-4 已按授权执行并提交证据；等待 Owner 复核；本包不构成 Owner 验收 |

## 1. 授权与边界

- Owner 已接受工单 REV4 文本（`OWNER_ACCEPTED_WITH_DISCLOSURE`，仅文本及授权边界）。
- Owner 已逐项 `GRANTED` A-1、A-2、A-3、A-4；A-4 授权时序门先于 A-2/A-3 数据库访问步骤通过。
- A-5～A-11 保持 `NOT_GRANTED`，未执行。
- 未修改业务代码、认证代码、测试代码、项目配置、数据库 Schema/角色/权限、Keycloak 资源；未执行 Git 写操作（业务仓）；未同步 xgPmSys；未访问生产环境。
- 仅按 Owner 本次指示，将执行证据包推送到审核仓库新分支。

## 2. 执行结果摘要

| 项目 | 状态 | 说明 |
|---|---|---|
| A-1 Keycloak 启动 | 完成 | 启动 1 次成功；127.0.0.1:8081；PID 12920；公开 Discovery/JWKS 200；保持运行 |
| A-2 Admin 启动 | 完成 | 真实模式 `REAL_OIDC_PKCE_MFA`；127.0.0.1:8090；加载 N6-B worktree；`access_log=False`；收尾已停止（PID 3520） |
| A-3 真实登录/MFA | 完成 | 密码 + TOTP 成功；回调 302 仅 fragment ticket；exchange 200；映射 `SEED-PROD_MGR` / `prod_mgr` / `[R2]` |
| A-4 审计/只读核对 | 完成 | 应用路径新增 5 行审计（359→364）；只读事务 `on`；`prod_mgr` 行未变 |
| C-01 | PASS | 真实 Authorization Code 登录全链路 |
| C-02 | PASS | 正向 MFA 成功；错误密码/错误 TOTP 各 1 次均被拒绝且无 Admin 会话（含技术重试披露） |
| C-03a | PASS | BFF 正向链路 |
| C-03b | NOT_TESTED | A-5 `NOT_GRANTED` |
| C-03c | PASS | 错误 state、已消费 state 重放均 401，无 Location/Set-Cookie/ticket |
| C-03d | NOT_TESTED | 7 项默认不执行 |
| C-04 | PASS | `/api/auth/me` 与 PG `users` 的 `user_id` 一致；Keycloak `sub` 未独立读取（披露） |
| C-05 子项1 | PASS | R2 `GET /api/users` 403；零数据修改 |
| C-05 子项2 | NOT_TESTED | A-6 `NOT_GRANTED` |
| C-05 子项3 | BLOCKED | A-7 `NOT_GRANTED` |
| C-06 | PASS | 有效 token 200；无效 token 401 |
| C-07 | NOT_TESTED | 本批范围裁剪，非技术阻塞 |
| C-08 本地登出 | PASS | 独立重新登录；L0=362→L1=363→L2=364；登出后 token 两次 401 |
| C-08 A-8 部分 | NOT_TESTED | 未访问 Keycloak Logout URL、未 POST、未清除 SSO Cookie |
| C-09 子项 A/B | BLOCKED | A-9/A-10 `NOT_GRANTED` |
| P0 Admin REST 配置核验 | NOT_VERIFIED | A-11 `NOT_GRANTED` |

## 3. 必须披露事项

1. 测试客户端技术重试：首次因 Python `requests` cookiejar 未回传 HTTP loopback 下 Secure Cookie，Keycloak 记录 `cookie_not_found`；修正后首次 OTP 因测试脚本错误按 Base32 解码测试凭据（N4 凭据使用原始 ASCII 字节）触发一次 `invalid_user_credentials`。未修改任何配置/用户/MFA，未触发锁定，修正后真实登录成功；有意负向尝试仍为错误密码 1 次、错误 TOTP 1 次。属测试客户端问题，非产品缺陷。
2. C-04 Keycloak `sub` 未独立读取：A-5/A-11 未授权，BFF 不暴露 ID Token，未使用 Admin REST；本轮证明 `/api/auth/me` 与 PG `users` 的 `user_id` 一致且非 UUID 格式，未独立证明其与当前 Keycloak `sub` 的不等关系。
3. C-08 A-8 部分未测试：未跟随/调用 Keycloak Logout URL（含未 GET 确认页），未发送 Logout POST，未清除/修改 Keycloak SSO Cookie。
4. C-07 为批次范围裁剪：A/B/C 均 `NOT_TESTED`，非技术阻塞，待 Owner 后续决定。
5. P0 Admin REST 配置核验 `NOT_VERIFIED`：A-11 未授权，仅使用公开 Discovery/JWKS 与登录行为证据。
6. Keycloak 使用既有 H2 数据目录正常运行，运行数据由服务正常写入；未删除/重建/迁移/清理，未修改 Realm/Client/用户/角色/Mapper/MFA 配置。
7. 收尾状态：Admin 已停止（8090 无监听）；Keycloak 保持运行（8081，PID 12920）；PostgreSQL 未停止（5432，PID 4948）；N6-B 两文件 SHA-256 与 Git 状态未变。
8. 证据泄露扫描：证据文件未包含测试密码、TOTP Secret、Bearer token、ticket 值、Cookie 值或 access_token JSON 值；测试进程未读取 Client Secret 内容，未读取 `admin-password.txt`。
9. Keycloak `Full scope allowed` 运行警告：Keycloak 日志在 token endpoint 调用时记录 client `dsbit-admin-login` 的 `Full scope allowed` 开关已启用（deprecated）警告。A-11 `NOT_GRANTED`，本轮未通过 Admin REST 检查其完整 Scope 配置，也未修改该开关；不能仅凭真实登录成功认定 Client 的 Scope 配置符合最小权限要求，建议后续在 Owner 另行授权下核查。

## 4. 证据文件索引

根目录 7 份报告：

- `PREFLIGHT_REPORT.md`
- `A1_A4_EXECUTION_LOG.md`
- `C01_C09_VALIDATION_MATRIX.md`
- `OIDC_INTEGRATION_EVIDENCE.md`
- `AUDIT_WRITE_READBACK.md`
- `POST_RUN_INTEGRITY_REPORT.md`
- `FINAL_REPORT.md`

机器可读证据与日志：

- `evidence/preflight.json`
- `evidence/a1_public_check.json`
- `evidence/admin-startup-info.json`
- `evidence/a2_admin_health.json`
- `evidence/pg_baseline.json`
- `evidence/http_integration.json`
- `evidence/c08_logout_audit.json`
- `evidence/a4_pg_verify.json`
- `evidence/execution_summary.json`
- `evidence/keycloak-startup.log`
- `evidence/admin-8090.log`

哈希清单：

- `SHA256SUMS.txt`（覆盖 7 份报告及 `evidence/` 文件；校验命令示例：`sha256sum -c SHA256SUMS.txt`）

## 5. 复核提示

- 重点复核 `FINAL_REPORT.md` 第 4 节披露、`C01_C09_VALIDATION_MATRIX.md` 的 `NOT_TESTED`/`BLOCKED`/`NOT_VERIFIED` 口径、`AUDIT_WRITE_READBACK.md` 的 359→364 与 L0/L1/L2 计数，以及 `POST_RUN_INTEGRITY_REPORT.md` 的服务收尾与哈希一致性。
- 本审核包不包含任何凭据原值；请勿要求补充 Secret/Token/Cookie/TOTP 原值。
- 本包为执行结果提交复核，不代表 Owner 验收；后续 A-5～A-11 是否开展须 Owner 另行决定。

## 6. 审核包修订记录

- 原始执行证据提交：`30ccf4117da3ea1eae90f1faf1f06e793891f8d4`（父 `f6ccd70892af9582d29fd3906cec8a2e28d79aee`，A-1～A-4 执行证据包首次推送）。
- REV1（本提交）：仅修正 `evidence/execution_summary.json`、`A1_A4_EXECUTION_LOG.md`、`POST_RUN_INTEGRITY_REPORT.md`、`FINAL_REPORT.md`、`C01_C09_VALIDATION_MATRIX.md` 中关于审核仓推送状态的旧文字，补充 Keycloak `Full scope allowed` 运行警告披露，并更新 `SHA256SUMS.txt`；未重新执行联调、未启动/停止服务、未读取凭据、未连接数据库、未修改业务主仓；保留原始执行证据提交为历史基线。
