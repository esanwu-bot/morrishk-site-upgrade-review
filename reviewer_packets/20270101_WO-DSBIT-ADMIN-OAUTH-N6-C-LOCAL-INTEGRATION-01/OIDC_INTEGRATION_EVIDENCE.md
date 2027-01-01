# OIDC_INTEGRATION_EVIDENCE — WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01 工单 REV4

本文件为脱敏后的真实 OIDC 登录、回调、MFA、身份映射、会话与本地登出证据。**不包含**任何密码、Client Secret、Access Token、Refresh Token、Cookie、TOTP Secret、TOTP 动态码、ticket、code、state 原值或完整 session_id。

## 1. 环境与配置边界

| 项目 | 值 |
|---|---|
| Keycloak Issuer | `http://127.0.0.1:8081/realms/dsbit-business-api-local` |
| Client ID | `dsbit-admin-login` |
| Redirect URI | `http://127.0.0.1:8090/api/auth/oidc/callback` |
| Admin 模式 | `local_test_auth_enabled=false`，`pilot_auth_mode=REAL_OIDC_PKCE_MFA`，`127.0.0.1:8090` |
| Admin 加载路径 | `E:\workspace\.scratch\dsbit-readiness-01-admin\admin\src\dsbit_admin\admin_oidc.py`（N6-B worktree） |
| access_log | `False`（避免 callback 的 code/state 进入访问日志） |
| Cookie 隔离 | Keycloak 8081 使用独立手工 origin Cookie jar；Admin 8090 使用 Bearer，不发送 Keycloak Cookie；未向 8090 回传 Keycloak Cookie |

## 2. 公开 Discovery / JWKS（A-1）

- Discovery HTTP 200，issuer 与预期一致；authorization/token endpoint 均指向 `127.0.0.1:8081`；`code_challenge_methods_supported` 含 `S256`。
- JWKS HTTP 200，2 个 RSA key：RS256 signing key（use=sig）与 RSA-OAEP enc key。
- 证据：`evidence/a1_public_check.json`。

## 3. C-01 真实 Authorization Code 登录（脱敏步骤）

| 步骤 | 状态 | 脱敏要点 |
|---|---|---|
| Admin `/api/auth/oidc/start` | 302 | `Cache-Control: no-store`；Location 为 `http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/auth`；query 键：`acr_values, claims, client_id, code_challenge, code_challenge_method, nonce, redirect_uri, response_type, scope, state` |
| Keycloak 登录页 | 200 | 标题 `Sign in to dsbit-business-api-local`；密码表单 `kc-form-login`；Set-Cookie 键名：`AUTH_SESSION_ID, KC_AUTH_SESSION_HASH, KC_RESTART`（仅记录键名） |
| 密码提交 | 200 | 到达 OTP 表单 `kc-otp-login-form`（输入 `otp`、`selectedCredentialId`） |
| OTP 提交 | 302 | Location 指向 `http://127.0.0.1:8090/api/auth/oidc/callback`；query 键含 `code, iss, session_state, state`（未记录值） |
| Admin 回调 | 302 | `Cache-Control: no-store`；Location 为 `http://127.0.0.1:8090/` 且仅 fragment `#login_ticket=...`；query 键为空；`Set-Cookie` 键名为空；未返回 IdP token |
| `/api/auth/session/exchange` | 200 | `Cache-Control: no-store`；响应键 `access_token, session_id, token_type`；`token_type=bearer`；access_token 存在（长度 43，未记录值）；ticket 存在（长度 46，未记录值） |
| 同一 ticket 二次兑换 | 401 | `UNAUTHENTICATED`；一次性票据失效 |

证据：`evidence/http_integration.json`（`c01_login`）。

## 4. C-02 真实 TOTP MFA 与负向检查（脱敏）

| 子项 | 结果 |
|---|---|
| 正向表单顺序 | `username_password_form` → `otp_form`；登录成功（与 C-01 同一次真实登录） |
| 错误密码（1 次尝试） | Keycloak 200 登录页；`password_form_present=true`；`error_alert_present=true`；`generic_error_text_present=true`；未跳转 Admin 回调；Admin 活动会话数 1→1 |
| 错误 TOTP（1 次尝试） | 正确密码后到达 OTP 页；提交错误 TOTP 后 Keycloak 200 OTP 页；`otp_form_present=true`；`error_alert_present=true`；未跳转 Admin 回调；Admin 活动会话数 1→1 |

**技术重试披露（非产品缺陷）：**

1. 首次测试客户端尝试在约 19:56:21（本地）提交密码时，因 Python `requests` 默认 cookiejar 未回传 HTTP loopback 下 Keycloak 下发的 Secure Cookie，Keycloak 日志记录 `cookie_not_found`；未进入密码校验，未产生 Admin 回调/审计行。
2. 修正 Cookie 后，首次 OTP 提交因测试脚本错误地按 Base32 解码测试凭据（该测试凭据按 N4 记录使用原始 ASCII 字节参与 HMAC），Keycloak 记录一次 `invalid_user_credentials`；未修改 Keycloak/PG 配置或用户数据；未触发账号锁定；随后修正 TOTP 计算并在新的 30s 窗口完成 C-01 正向登录。
3. 上述两次均为测试客户端实现问题，不是 Ds Bit Admin 或 Keycloak 配置缺陷；已在本报告与 `FINAL_REPORT.md` 披露。

证据：`evidence/http_integration.json`（`c02_mfa`）、`evidence/keycloak-startup.log`。

## 5. C-03a / C-03c（脱敏）

| 项目 | 结果 |
|---|---|
| C-03a 正向接受 | 回调 302 + exchange 200 + `/api/auth/me` 200 |
| C-03c 错误 state | `GET /api/auth/oidc/callback?code=...&state=wrong-state-...` → 401 `UNAUTHENTICATED`；无 Location；无 Set-Cookie |
| C-03c 已消费 state 重放 | 复用 C-01 回调 URL 再次 GET → 401 `UNAUTHENTICATED`；无 Location；无 Set-Cookie；无 ticket/会话 |

证据：`evidence/http_integration.json`（`c03a_bff_positive`、`c03c_state_binding`）。

## 6. C-04 身份映射（脱敏）

| 项目 | 结果 |
|---|---|
| `/api/auth/me` | HTTP 200；`user_id=SEED-PROD_MGR`；`username=prod_mgr`；`display_name=产品管理员（测试）`；`roles=[R2]`；`permissions` 为列表；`session_id` 非空（仅记录前缀 `SES-` 与长度 20） |
| PG `dsbit_admin.users`（只读） | 仅 `username='prod_mgr'` 单行：`user_id=SEED-PROD_MGR`、`username=prod_mgr`、`active=true`、`roles=[R2]` |
| 一致性 | 应用响应与 PG `user_id` 一致；`user_id` 非 UUID 格式 |
| 未独立验证项 | A-5/A-11 `NOT_GRANTED`，BFF 不暴露 ID Token，Admin REST 未使用，故本轮未独立读取 Keycloak `sub`；不声称已独立证明 `user_id != Keycloak sub` |

证据：`evidence/http_integration.json`（`c04_identity`）、`evidence/a4_pg_verify.json`。

## 7. C-05 子项1 / C-06 会话与权限（脱敏）

| 检查 | 结果 |
|---|---|
| R2 `GET /api/users` | 403 `FORBIDDEN`；零数据修改 |
| 随后 `/api/auth/me` | 200（会话仍有效） |
| 有效 token `GET /api/auth/me` | 200 |
| 有效 token `GET /api/products` | 200 |
| 无效 token `GET /api/auth/me` | 401 `UNAUTHENTICATED` |
| 无效 token `GET /api/products` | 401 `UNAUTHENTICATED` |

证据：`evidence/http_integration.json`（`c05_subitem1`、`c06_session`）。

## 8. C-08 本地登出（脱敏）

| 项目 | 结果 |
|---|---|
| 独立重新登录 | 新 Cookie 会话 + 密码 + 新 30s 窗口 TOTP；取得新 `T_logout`；未复用其他 C 项 token |
| 审计计数 | L0=362 → L1=363（`preparation_login_delta=1`）→ L2=364（`logout_action_delta=1`） |
| `POST /api/auth/logout` | 200；响应键 `logged_out, logout_url`；`logged_out=true` |
| `logout_url`（仅结构，未访问） | `http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/logout`；query 键仅 `client_id, post_logout_redirect_uri`；无 `id_token_hint` |
| 本地会话撤销 | `T_logout` 访问 `/api/auth/me` → 401 `UNAUTHENTICATED`；再次访问 → 401 |
| Keycloak Logout URL / SSO Cookie | 未跟随或调用（包括未 GET 确认页）；未 POST；未清除/修改 SSO Cookie；A-8 部分 `NOT_TESTED` |

证据：`evidence/c08_logout_audit.json`。
