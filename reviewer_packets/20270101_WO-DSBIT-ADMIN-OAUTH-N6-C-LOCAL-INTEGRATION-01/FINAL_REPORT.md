# FINAL_REPORT — WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01 工单 REV4

| 项目 | 内容 |
|---|---|
| 工单 | `WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01`（工单 REV4） |
| 设计依据 | N6-C 最小实施计划 REV4（计划 REV4，commit `f6ccd70892af9582d29fd3906cec8a2e28d79aee`） |
| Owner 授权 | A-1～A-4 `GRANTED`；A-5～A-11 `NOT_GRANTED` |
| 执行时间（Asia/Shanghai） | 2027-01-01 19:51–20:03 |
| 审核包版本 | REV1（仅文档一致性修订与哈希更新，不重新执行联调；原始执行证据 Commit `30ccf4117da3ea1eae90f1faf1f06e793891f8d4` 保留为历史基线） |
| 执行结论 | 第一批 A-1～A-4 及本批 C 项验证完成；未发现需要修改业务代码的产品缺陷；存在已披露的技术重试与未测试项 |
| 验收状态 | **待 Owner 复核**；TRAE 报告与测试结果不自动构成 Owner 验收 |

## 1. 总体结论

本轮在本地 Windows 环境完成第一批最小真实联调：

- A-1：本地 Keycloak 8081 按既有 H2 数据目录启动一次并保持运行。
- A-2：Admin 以真实模式（`REAL_OIDC_PKCE_MFA`，`local_test_auth_enabled=false`）在 127.0.0.1:8090 启动，加载 N6-B worktree 代码，`access_log=False`，无代码/配置修改；收尾已停止 Admin。
- A-3：使用现有 `prod_mgr` 测试身份完成真实 Authorization Code + 密码 + TOTP MFA 登录；BFF 读取 Client Secret，测试进程仅内存读取测试凭据；身份映射到 `SEED-PROD_MGR` / roles `[R2]`。
- A-4：通过应用路径写入 5 行审计（359→364），并用只读事务核对 `prod_mgr` 行与审计计数；未执行直接 SQL DML/DDL/权限变更。
- C-01/C-02/C-03a/C-03c/C-04/C-05 子项1/C-06/C-08 本地登出部分均按实测通过；C-03b/C-03d/C-05 子项2/C-07/C-09/P0 按授权与批次范围标记为 `NOT_TESTED`/`BLOCKED`/`NOT_VERIFIED`。

## 2. 验证结果摘要

| 项目 | 状态 | 证据 |
|---|---|---|
| A-1 Keycloak 启动/公开 Discovery/JWKS | 完成（PASS） | `evidence/a1_public_check.json` |
| A-2 Admin 真实模式启动/路由门控 | 完成（PASS） | `evidence/admin-startup-info.json`、`evidence/a2_admin_health.json` |
| A-3 真实登录/MFA/身份映射 | 完成（PASS，含披露） | `evidence/http_integration.json`、`evidence/c08_logout_audit.json` |
| A-4 审计写入与只读核对 | 完成（PASS） | `evidence/pg_baseline.json`、`evidence/a4_pg_verify.json`、`evidence/c08_logout_audit.json` |
| C-01 真实登录流程 | PASS | `evidence/http_integration.json` |
| C-02 Keycloak 认证 + TOTP MFA | PASS | `evidence/http_integration.json` |
| C-03a 合法 Token 端到端接受 | PASS | `evidence/http_integration.json` |
| C-03b 独立 Token Exchange | NOT_TESTED（A-5） | `evidence/http_integration.json` |
| C-03c state 绑定拒绝 | PASS | `evidence/http_integration.json` |
| C-03d 7 项负向 Token | NOT_TESTED（默认） | `evidence/http_integration.json` |
| C-04 身份映射 | PASS（Keycloak sub 未独立读取，披露） | `evidence/http_integration.json`、`evidence/a4_pg_verify.json` |
| C-05 子项1 权限不足拒绝 | PASS（403） | `evidence/http_integration.json` |
| C-05 子项2 映射不存在 | NOT_TESTED（A-6） | `evidence/http_integration.json` |
| C-05 子项3 禁用用户 | BLOCKED（A-7） | `evidence/http_integration.json` |
| C-06 会话创建/访问/有效性 | PASS | `evidence/http_integration.json` |
| C-07 过期/撤销/并发 | NOT_TESTED（批次范围裁剪，非技术阻塞） | `evidence/http_integration.json` |
| C-08 本地登出（L0/L1/L2） | PASS；A-8 部分 NOT_TESTED | `evidence/c08_logout_audit.json` |
| C-09 Keycloak/PG 不可用 | BLOCKED（A-9/A-10） | `evidence/http_integration.json` |
| P0 Admin REST 配置核验 | NOT_VERIFIED（A-11） | `evidence/a1_public_check.json`、`A1_A4_EXECUTION_LOG.md` |

## 3. 关键证据摘要

- 真实登录：`/api/auth/oidc/start` 302 → Keycloak 密码页 200 → OTP 页 200 → 回调 302 仅 fragment `#login_ticket=...`（query 空、无 Set-Cookie）→ `/api/auth/session/exchange` 200（`token_type=bearer`）→ `/api/auth/me` 200。
- 身份映射：`/api/auth/me` 返回 `user_id=SEED-PROD_MGR`、`username=prod_mgr`、`roles=[R2]`；PG 只读查询 `dsbit_admin.users` 同行为 `SEED-PROD_MGR / prod_mgr / active=true / roles=[R2]`。
- 权限/会话：R2 `GET /api/users` → 403 `FORBIDDEN`；有效 token `/api/products` 200；无效 token 均 401 `UNAUTHENTICATED`。
- state 拒绝：错误 state 与已消费 state 重放均 401 `UNAUTHENTICATED`，无 Location/Set-Cookie/ticket。
- 本地登出：独立重新登录后 `POST /api/auth/logout` 200，`logged_out=true`，`logout_url` 仅含 `client_id`、`post_logout_redirect_uri`，无 `id_token_hint`；`T_logout` 登出后两次 `/api/auth/me` 均 401；审计 L0=362→L1=363→L2=364（登录增量 1、登出增量 1）。
- 审计：基线 359 → 最终 364，新增 5 行（2 SUCCESS、2 FAILURE、1 LOGOUT）；未记录完整 session_id。

## 4. 披露事项（必须与结论一并阅读）

1. **测试客户端技术重试（非产品缺陷）**：首次登录尝试因 Python `requests` 默认 cookiejar 未回传 HTTP loopback 下 Keycloak 的 Secure Cookie，Keycloak 记录 `cookie_not_found`；修正 Cookie 后，首次 OTP 提交因测试脚本错误按 Base32 解码测试凭据（N4 测试凭据按原始 ASCII 字节参与 HMAC）触发一次 `invalid_user_credentials`。两次均未修改任何配置/用户/MFA，未触发锁定，修正后真实登录成功；本轮有意执行的负向尝试仍严格限制为错误密码 1 次、错误 TOTP 1 次。Keycloak 运行日志可能记录了这两次技术失败事件；未对 Keycloak 数据库做直接检查/修改。
2. **C-04 Keycloak `sub` 未独立读取**：因 A-5/A-11 `NOT_GRANTED`，BFF 不暴露 ID Token 且未使用 Admin REST；本轮证明的是 `/api/auth/me` 的 `user_id` 与 PG `users` 的 `SEED-PROD_MGR` 一致且非 UUID 格式，未独立证明其与当前 Keycloak `sub` 的不等关系（历史 A2 记录 UUID 仅作背景参考）。
3. **C-08 A-8 部分未测试**：未跟随或调用 Keycloak Logout URL（含未 GET 确认页）、未发送 Logout POST、未清除/修改 Keycloak SSO Cookie；该部分为 `NOT_TESTED`。本地登出与本地会话撤销已验证。
4. **C-07 为批次范围裁剪**：C-07 A/B/C 均未执行，标记 `NOT_TESTED`；不是技术阻塞，A-1～A-4 本身不阻止执行，待 Owner 后续决定是否纳入。
5. **C-03b/C-03d/C-05 子项2/C-05 子项3/C-09**：分别因 A-5/A-6/A-7/A-9/A-10 未授权或默认不执行而标 `NOT_TESTED`/`BLOCKED`；未用历史离线测试替代真实联调结论。
6. **P0 Admin REST 配置核验为 `NOT_VERIFIED`**：A-11 未授权，未使用 Admin REST；仅完成公开 Discovery/JWKS GET 与登录行为验证。Keycloak 重启后配置一致性未通过 Admin REST 独立复核；真实登录成功可作为行为旁证，但不等于 Admin REST 配置核验。
7. **Keycloak H2 运行数据**：Keycloak 使用既有 H2 数据目录正常运行，期间登录事件/会话/OTP 状态等运行数据由 Keycloak 正常写入；未删除/重建/迁移/清理数据目录，未修改 Realm/Client/用户/角色/Mapper/MFA 配置。未直接查询或修改 Keycloak 数据库。
8. **审计写入**：5 行均为 Admin 应用正常路径产生；其中 2 行 `FAILURE` 对应 C-03c 的两次 state 拒绝；无直接 SQL DML；`prod_mgr` 用户行未变。
9. **服务收尾**：Admin 已停止（PID 3520），Keycloak 保持运行（PID 12920，8081），PostgreSQL 未停止（PID 4948，5432）；N6-B 两文件 SHA-256 与 Git 状态未变。
10. **证据扫描**：已扫描证据文件，无测试密码、TOTP Secret、Bearer token、ticket 值、Cookie 值或 access_token JSON 值；测试进程未读取 Client Secret 内容，未读取 `admin-password.txt`。
11. **Keycloak `Full scope allowed` 运行警告**：Keycloak 日志在 token endpoint 调用时记录 client `dsbit-admin-login` 的 `Full scope allowed` 开关已启用（deprecated）警告。A-11 `NOT_GRANTED`，本轮未通过 Admin REST 检查其完整 Scope 配置，也未修改该开关；不能仅凭真实登录成功认定 Client 的 Scope 配置符合最小权限要求，建议后续在 Owner 另行授权下核查。

## 5. 风险与后续建议

- 未发现需要修改业务代码的缺陷；本轮不需要也不授权代码修改。
- Keycloak 当前保持运行，符合工单 REV4 收尾约定；如需停止，需 Owner 另行明确授权（A-9 仍为 `NOT_GRANTED`）。
- 第二批是否开展（A-5 独立 Token Exchange/负向 Token、A-6/A-7 映射与禁用拒绝、A-8 Keycloak Logout 确认、A-9/A-10 故障注入、A-11 Admin REST 配置核验）需 Owner 基于本报告证据另行决定；本批未执行任何第二批操作。
- A-1～A-4 联调期间及收尾未在业务主仓执行 Git 写操作（未修改业务代码/配置，未 commit/push/PR/merge）；未同步 xgPmSys。
- 联调结束并收尾后，按 Owner 指示将执行证据包单独推送审核仓：分支 `review/20270101-wo-dsbit-admin-oauth-n6-c-local-integration-01-rev4`，原始执行证据 Commit `30ccf4117da3ea1eae90f1faf1f06e793891f8d4`（父 `f6ccd70892af9582d29fd3906cec8a2e28d79aee`）；未创建 PR/Merge；本 REV1 仅为文档一致性修订与哈希更新，不重新执行联调，保留原始 Commit 为历史基线。

## 6. 交付物清单

- `PREFLIGHT_REPORT.md`
- `A1_A4_EXECUTION_LOG.md`
- `C01_C09_VALIDATION_MATRIX.md`
- `OIDC_INTEGRATION_EVIDENCE.md`
- `AUDIT_WRITE_READBACK.md`
- `POST_RUN_INTEGRITY_REPORT.md`
- `FINAL_REPORT.md`
- `evidence/*.json`（脱敏机器可读证据）
- `evidence/keycloak-startup.log`、`evidence/admin-8090.log`
- `SHA256SUMS.txt`

**当前状态：** A-1～A-4 已按授权执行并提交证据（`EXECUTED_REPORTED`）；第一批真实登录联调结果为 `PASS_WITH_DISCLOSURE`；A-5～A-11 保持 `NOT_GRANTED`；本审核包 REV1 仅修正文档记录矛盾、补充 `Full scope allowed` 警告披露并更新哈希，等待 Owner 复核；不构成 Owner 验收。
