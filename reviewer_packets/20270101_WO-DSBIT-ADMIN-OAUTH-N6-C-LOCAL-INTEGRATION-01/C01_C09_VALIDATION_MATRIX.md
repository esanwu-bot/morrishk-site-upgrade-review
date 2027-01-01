# C01_C09_VALIDATION_MATRIX — WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01 工单 REV4

| 项目 | 内容 |
|---|---|
| 验证依据 | N6-C 最小实施计划 REV4（计划 REV4）+ 工单 REV4 |
| 执行时间（Asia/Shanghai） | 2027-01-01 19:51–20:03 |
| 证据目录 | `E:\workspace\.scratch\n6c-evidence\` |
| 审核包版本 | REV1（仅文档一致性修订与哈希更新，不重新执行联调） |
| 状态说明 | 每项按实际结果记录 `PASS` / `FAIL` / `BLOCKED` / `NOT_TESTED`；`NOT_VERIFIED` 仅用于 A-11 未授权下的 P0 Admin REST 配置核验 |
| 重要声明 | 历史离线测试通过不替代本轮真实联调；本轮结论仅限本地 Keycloak 8081 + Admin 8090 + PG `dsbit_production_pilot_local` 实际执行范围 |

## 总览

| 编号 | 计划 REV4 验证目标 | 本批结果 | 说明 |
|---|---|---|---|
| C-01 | 真实 OIDC Authorization Code 登录流程 | **PASS** | Keycloak 密码+TOTP → 回调 302 fragment → exchange 200 |
| C-02 | Keycloak 身份认证及真实 TOTP MFA | **PASS** | 正向成功；错误密码/错误 TOTP 各 1 次均被拒绝且无 Admin 会话；含技术重试披露 |
| C-03 | ID Token 签名、issuer、audience、有效期验证 | 子项分别记录 | 见 C-03a/b/c/d |
| C-03a | 合法 Token 端到端接受（BFF 正向链路） | **PASS** | 回调 302 + exchange 200 + `/api/auth/me` 200 |
| C-03b | 独立测试进程 PKCE Token Exchange 与内存验签 | **NOT_TESTED** | A-5 `NOT_GRANTED`；测试进程未读取 Client Secret、未执行 Token Exchange |
| C-03c | state/nonce 会话绑定拒绝 | **PASS** | 错误 state 与已消费 state 重放均 401，无 Location/Set-Cookie/ticket |
| C-03d | 7 项独立负向 Token 拒绝 | **NOT_TESTED** | 本批默认全部不执行 |
| C-04 | `dsbit_admin_user_id` 映射到现有 Admin `user_id` | **PASS** | `/api/auth/me` 与 PG `users` 只读查询均为 `SEED-PROD_MGR`；Keycloak sub 未独立读取（披露） |
| C-05 | 禁用用户、映射不存在、权限不足的拒绝行为 | 子项分别记录 | 子项1 PASS；子项2 NOT_TESTED；子项3 BLOCKED |
| C-05 子项 1 | 权限不足拒绝（R2 访问 `/api/users`） | **PASS** | R2 会话 `GET /api/users` → 403 `FORBIDDEN`；`/api/auth/me` 仍 200；零数据修改 |
| C-05 子项 2 | 映射不存在用户拒绝 | **NOT_TESTED** | A-6 `NOT_GRANTED`；未修改 Keycloak 属性 |
| C-05 子项 3 | 禁用用户拒绝 | **BLOCKED** | A-7 `NOT_GRANTED`；未修改 PG `prod_mgr.active` |
| C-06 | Admin Session 创建、访问及有效性 | **PASS** | 有效 token `/me` 200、`/api/products` 200；无效 token 均 401 `UNAUTHENTICATED` |
| C-07 | Session 过期、撤销及并发限制 | **NOT_TESTED** | 本批范围裁剪，非技术阻塞；A/B/C 均不执行 |
| C-08 | Logout 与审计（L0/L1/L2 五拍） | 本地登出 **PASS**；A-8 部分 **NOT_TESTED** | 独立重新登录；L0=362→L1=363→L2=364；本地会话撤销；未访问 Keycloak Logout URL；未做 A-8 |
| C-09 | Keycloak/PG 不可用时错误映射与 fail-closed | **BLOCKED** | A-9/A-10 `NOT_GRANTED`；未停止/重启服务；离线测试仅旁证 |
| P0（Admin REST 配置核验） | Keycloak 配置在线只读核验 | **NOT_VERIFIED** | A-11 `NOT_GRANTED`；仅使用公开 Discovery/JWKS 与登录行为证据；Keycloak 日志出现 client `dsbit-admin-login` 的 `Full scope allowed` 已启用警告，未通过 Admin REST 检查或修改，不能认定 Scope 配置符合最小权限 |
| A-6（作为独立授权项） | 临时修改/恢复 Keycloak `prod_mgr` 属性 | **BLOCKED** | A-11 前置条件缺失且 A-6 未授权；C-05 子项2 按工单口径记 `NOT_TESTED` |

## 分项证据

### C-01 真实 OIDC Authorization Code 登录流程 — PASS

| 步骤 | 实测结果 | 证据 |
|---|---|---|
| `/api/auth/oidc/start` | 302，`Cache-Control: no-store`，Location 指向 `127.0.0.1:8081` authorize；query 含 `response_type=code`、`client_id=dsbit-admin-login`、`redirect_uri=http://127.0.0.1:8090/api/auth/oidc/callback`、`code_challenge_method=S256`、state/nonce/challenge/claims | `evidence/a2_admin_health.json`、`evidence/http_integration.json` |
| Keycloak 登录页 | 200；密码表单 `kc-form-login`（`username`/`password`） | `evidence/http_integration.json` |
| 密码提交后 | 200；OTP 表单 `kc-otp-login-form`（`otp`/`selectedCredentialId`） | `evidence/http_integration.json` |
| OTP 提交后 | 302 指向 `127.0.0.1:8090/api/auth/oidc/callback`，query 键含 code/iss/session_state/state（未记录值） | `evidence/http_integration.json` |
| Admin 回调 | 302，`Cache-Control: no-store`；Location 仅 fragment `#login_ticket=...`，query 为空；`Set-Cookie` 键名列表为空；无 IdP token | `evidence/http_integration.json` |
| 票据兑换 | `POST /api/auth/session/exchange` → 200，`Cache-Control: no-store`，响应键 `access_token`/`session_id`/`token_type`，`token_type=bearer`；token 仅内存使用，未落盘 | `evidence/http_integration.json` |
| 票据一次性 | 同一 ticket 二次兑换 → 401 `UNAUTHENTICATED` | `evidence/http_integration.json` |

### C-02 Keycloak 身份认证及真实 TOTP MFA — PASS

| 子项 | 实测结果 | 证据 |
|---|---|---|
| 正向（C-01 同一次真实登录） | 表单顺序：`username_password_form` → `otp_form`；登录成功 | `evidence/http_integration.json` |
| 错误密码（1 次尝试） | Keycloak 返回 200 登录页，错误提示存在；未跳转 Admin 回调；Admin 活动会话数 1→1（未新增） | `evidence/http_integration.json` |
| 错误 TOTP（1 次尝试） | 正确密码后到达 OTP 页；提交错误 TOTP 后 Keycloak 返回 200 OTP 页，错误提示存在；未跳转 Admin 回调；Admin 活动会话数 1→1（未新增） | `evidence/http_integration.json` |
| 披露 | 测试客户端开发过程中有两次技术重试：① cookie 未回传导致 Keycloak `cookie_not_found`；② 初次 TOTP 算法错误（Base32 解码 vs 凭据原始 ASCII 字节）导致一次 `invalid_user_credentials`。均非产品缺陷；未修改任何配置/用户/MFA；未触发锁定；修正后上述正向/负向验证通过。详见 `FINAL_REPORT.md` | `evidence/keycloak-startup.log`、`FINAL_REPORT.md` |

### C-03a 合法 Token 端到端接受 — PASS

- C-01 回调 302 + exchange 200 + `GET /api/auth/me`（Bearer）200，返回 `user_id=SEED-PROD_MGR`、`username=prod_mgr`、`roles=[R2]`、`session_id` 非空。
- 证据：`evidence/http_integration.json`（`c01_login`、`c03a_bff_positive`）。

### C-03b 独立测试进程 Token Exchange — NOT_TESTED

- A-5 `NOT_GRANTED`；测试进程未读取 `dsbit-admin-login.secret`，未直接调用 Keycloak token endpoint 做独立 Token Exchange/内存验签。
- 证据：`evidence/http_integration.json`（`c03b`）。

### C-03c state/nonce 会话绑定拒绝 — PASS

| 子项 | 实测结果 | 证据 |
|---|---|---|
| 错误 state + 虚拟 code | `GET /api/auth/oidc/callback` → 401 `UNAUTHENTICATED`；无 Location；无 Set-Cookie | `evidence/http_integration.json` |
| 已消费 state 重放（复用 C-01 回调 URL） | 同一回调再次 GET → 401 `UNAUTHENTICATED`；无 Location；无 Set-Cookie；未签发 ticket/会话 | `evidence/http_integration.json` |
| 审计旁证 | 两次失败均在 `audit_events` 产生 `AUD-ADM-001 / FAILURE / reason=oidc_pkce_login_failed`（2 行） | `evidence/a4_pg_verify.json` |

### C-03d 7 项独立负向 Token 拒绝 — NOT_TESTED

- 本批不执行需要独立进程/额外凭据或修改 Keycloak 配置的负向实验；7 项默认全部 `NOT_TESTED`。
- 证据：`evidence/http_integration.json`（`c03d`）。

### C-04 身份映射 — PASS

| 核对项 | 结果 |
|---|---|
| `/api/auth/me` | `user_id=SEED-PROD_MGR`、`username=prod_mgr`、`display_name=产品管理员（测试）`、`roles=[R2]`、`session_id` 非空（仅记录前缀 `SES-` 与长度 20，不记录完整值） |
| PG `dsbit_admin.users` 只读查询（`username='prod_mgr'` 单行） | `user_id=SEED-PROD_MGR`、`username=prod_mgr`、`active=true`、`roles=[R2]` |
| 一致性 | 应用响应与 PG 记录 `user_id` 一致；`user_id` 非 UUID 格式（36 位带 4 个连字符为 false） |
| 披露 | A-5/A-11 `NOT_GRANTED`，BFF 不暴露 ID Token，Admin REST 未使用，因此本轮未独立读取 Keycloak `sub`；不能以本轮证据声称已独立验证 `user_id != Keycloak sub`，仅以历史 A2 记录（UUID `edd8fadc-73fc-49cf-b008-99dc5f4a5a17`）作为背景参考 |
| 证据 | `evidence/http_integration.json`（`c04_identity`）、`evidence/a4_pg_verify.json` |

### C-05 拒绝行为

| 子项 | 状态 | 实测结果 | 证据 |
|---|---|---|---|
| 子项 1（权限不足） | **PASS** | R2 会话 `GET /api/users` → 403 `FORBIDDEN`；随后 `/api/auth/me` 仍 200；零数据修改 | `evidence/http_integration.json` |
| 子项 2（映射不存在） | **NOT_TESTED** | A-6 `NOT_GRANTED`；未修改 Keycloak `prod_mgr` 属性 | `evidence/http_integration.json` |
| 子项 3（禁用用户） | **BLOCKED** | A-7 `NOT_GRANTED`；未修改 PG `prod_mgr.active` | `evidence/http_integration.json` |

### C-06 Admin Session 创建、访问及有效性 — PASS

| 检查 | 结果 |
|---|---|
| 有效 token `GET /api/auth/me` | 200，`session_id` 非空 |
| 有效 token `GET /api/products` | 200 |
| 无效 token `GET /api/auth/me` | 401 `UNAUTHENTICATED` |
| 无效 token `GET /api/products` | 401 `UNAUTHENTICATED` |
| 证据 | `evidence/http_integration.json`（`c06_session`） |

### C-07 Session 过期、撤销及并发限制 — NOT_TESTED（批次范围裁剪）

- 本批不执行 C-07 A 独立撤销计数实验、不执行 C-07 B 并发上限与独立收尾实验、不执行 C-07 C 真实 TTL 等待。
- 原因：工单 REV4 明确批次范围裁剪，**非技术阻塞**（A-1～A-4 本身不阻止执行，待 Owner 后续决定）。
- C-08 本地登出过程中观察到的会话失效仅在 C-08 项下记录，不记为 C-07 `PASS`。
- 证据：`evidence/http_integration.json`（`c07`）、`evidence/c08_logout_audit.json`。

### C-08 Logout 与审计 — 本地登出部分 PASS；A-8 部分 NOT_TESTED

| 五拍 / 检查 | 结果 |
|---|---|
| 独立重新登录 | 使用新的 Cookie 会话重新完成密码+TOTP 登录，取得新 `T_logout`；未复用 C-01/C-06/C-07 任何 token（C-07 未执行） |
| L0（登录前审计总数） | 362 |
| L1（独立登录后审计总数） | 363；`preparation_login_delta = 1` |
| L2（本地登出后审计总数） | 364；`logout_action_delta = 1` |
| 本地登出 | `POST /api/auth/logout`（Bearer `T_logout`）→ 200；响应键 `logged_out`、`logout_url`；`logged_out=true` |
| `logout_url` 结构（未访问） | scheme=http，host=127.0.0.1，port=8081，path=`/realms/dsbit-business-api-local/protocol/openid-connect/logout`；query 键仅 `client_id`、`post_logout_redirect_uri`；无 `id_token_hint` |
| 登出后本地会话 | `T_logout` 访问 `/api/auth/me` → 401 `UNAUTHENTICATED`；再次访问 → 401 |
| 审计行 | 本窗口 2 行：`AUD-ADM-001/SUCCESS/oidc_pkce_mfa_login`、`AUD-ADM-001/LOGOUT`；`object_type=admin_session`；未记录完整 session_id |
| Keycloak Logout URL / SSO Cookie | 未跟随或调用 Keycloak Logout URL；未发送 Logout POST；未清除/修改 Keycloak SSO Cookie；A-8 部分 `NOT_TESTED` |
| 证据 | `evidence/c08_logout_audit.json`、`evidence/a4_pg_verify.json` |

### C-09 Keycloak/PG 不可用时错误映射与 fail-closed — BLOCKED

| 子项 | 状态 | 说明 |
|---|---|---|
| 子项 A（Keycloak 不可用） | **BLOCKED** | A-9 `NOT_GRANTED`；未停止/重启 Keycloak；离线测试仅旁证 |
| 子项 B（PostgreSQL 不可用） | **BLOCKED** | A-10 `NOT_GRANTED`；未停止/恢复 PostgreSQL；离线测试仅旁证 |
| 证据 | `evidence/http_integration.json`（`c09`） |

## 未授权项执行核对

- A-5、A-6、A-7、A-8、A-9、A-10、A-11 均未执行；未读取 Keycloak 管理员凭据；未访问 `admin-password.txt`。
- 未修改业务代码、测试代码、项目配置、数据库 Schema/角色/权限、Keycloak 资源；A-1～A-4 联调期间未在业务工作区执行 Git 写操作；未同步 xgPmSys。
- 联调结束并收尾后，按 Owner 指示将证据包推送审核仓（分支 `review/20270101-wo-dsbit-admin-oauth-n6-c-local-integration-01-rev4`，原始执行证据 Commit `30ccf4117da3ea1eae90f1faf1f06e793891f8d4`）；本 REV1 仅追加文档修订 Commit，不重写原始证据提交，无 PR/Merge，业务主仓未动。
- 未停止 PostgreSQL；Admin 已按收尾停止；Keycloak 保持运行。
