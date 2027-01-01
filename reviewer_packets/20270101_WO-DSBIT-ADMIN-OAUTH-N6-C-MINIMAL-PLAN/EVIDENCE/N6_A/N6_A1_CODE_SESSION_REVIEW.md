# N6-A1 代码与 Session 只读检查报告

| 项目 | 内容 |
|---|---|
| 所属工作令 | `WO-DSBIT-ADMIN-OAUTH-N6-LOCAL-INTEGRATION-01`（v1.1）阶段 **N6-A1** |
| 授权状态 | N6-A1 `OWNER_AUTHORIZED`；N6-A2 / N6-A3 / N6-B / N6-C `NOT_GRANTED` |
| 业务仓库 / worktree | `E:\workspace\.scratch\dsbit-readiness-01-admin` |
| 基线分支与 Commit | 分支 `feat/wo-dsbit-readiness-01-n5-runtime-config`；HEAD `54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`（N5 已验收提交） |
| 检查方式 | **纯静态源码与测试文件只读核查 + 只读 `git status`/`git diff`/`git log`** |
| 检查时间 | 2027-01-01（Asia/Shanghai） |

---

## 0. 边界遵守声明与证据等级说明

1. **严格遵守 A1 边界**：
   - 未修改任何代码、测试、配置、Schema 或 Git 历史（不 commit、不 checkout 切换分支）；
   - 未连接、未查询 PostgreSQL（包括元数据/系统表查询）；未请求或查询 Keycloak；
   - 未读取任何 Secret、密码或 Token 文件（未打开 `secrets/` 下任何文件）；未输出任何凭据明文；
   - 未启动、停止或重启任何服务/容器；未执行真实登录或任何写入操作；
   - 未开始 N6-A2、N6-A3、N6-B、N6-C。
2. **关于测试结果的证据性质（重要）**：
   - 为保持 worktree 完全干净、避免在 `admin/` 生成 `.pytest_cache` 与 `__pycache__` 写入文件，**A1 本轮未运行 `pytest`**。
   - 本报告引用的全量测试通过数 `317 passed / 13 skipped / 0 failed` 来自 N5 提交后已落盘的回归日志 `E:\workspace\.scratch\n4-evidence\pytest_admin_n5_r2_committed.log`（已核实该文件存在且内容含 `317 passed, 13 skipped, 3 warnings`），对应基线提交 `54ed51f3…`。**这属于历史执行证据，不是 A1 本轮重跑结果。**
3. **工作令第 8 节停止条件触发情况**：
   - A1 阶段未触发任何停止条件（不涉及 `prod_mgr` 与 Keycloak 的实际比对，实际一致性留给 N6-A2/A3；本报告也不声称已验证实际映射一致）。

---

## 1. 总体结论摘要（先行结论）

- **N6-A1 代码与 Session 维度的结论：`PASS_WITH_DISCLOSURE`**（仅代表“现有代码结构支持在 N5 配置开关下接入真实 Keycloak 登录”，**不代表真实 Keycloak 或真实 PG 联调已通过**）。
- **OIDC 登录主链路（N4 实现）与运行时开关（N5 实现）已经完整实现，不需要重写**；`auth.py` 完全不需要修改（且受禁改测试保护）。
- **Pilot 入口（`PostgresAdminStore` + `PostgresAuditSink`）与现有 OIDC 逻辑在代码接口层面兼容**：`complete_callback` 对用户表只做 `get_user` 读取、不写 `save_user`、不改角色；`seed_test_users=False` 已挡住启动种子写入。
- **最显著的架构事实是**：Admin 会话存储在**进程内存**（`SessionManager._sessions` 字典），**不写入 PostgreSQL**，即使 `store` 是 `PostgresAdminStore`。用户状态每次请求查 PG，审计事件写 PG。这一形态本身满足“不新增 Schema、不改身份模型”，但**需 Owner 确认接受该会话形态作为 N6 预期**。
- **发现 1 个建议关注的代码细节（审计故障下残留内存会话占槽，T-3）**（位于非禁改文件 `admin_oidc.py`）、若干非阻断性状态码/审计行为差异与**测试空白**，可通过很小改动或纯测试补齐；是否改代码由 Owner 决定（详见第 7、8 节）。

> 注：正文中所有行号均对应已核验的基线 `54ed51f3…` 文件内容。

---

## 2. 当前代码路径与调用链核对（授权项 1、3）

### 2.1 真实 OIDC 模式下的实际调用链（`local_test_auth_enabled=False`）

1. **入口跳转**：`GET /api/auth/oidc/start`（`app.py:249-254`）
   - 若 `local_test_auth` 为 `True` 抛 403；`False` 时调用 `OidcLoginService.build_authorize_url()` 返回 302 到 Keycloak `/protocol/openid-connect/auth`，带 `Cache-Control: no-store`。
   - URL 参数含 `response_type=code`、`client_id`、`redirect_uri`、`scope`（默认 `openid profile`）、`state`、`nonce`、`code_challenge`（S256）、`code_challenge_method=S256`、`claims`（Essential ACRA → ACR `{"id_token":{"acr":{"essential":true,"values":["2"]}}}`）及非强制 `acr_values`。
2. **回调**：`GET /api/auth/oidc/callback`（`app.py:256-261` 函数 `oidc_real_callback`）
   - 真实路由为 `GET`（满足 G4）；`local_test_auth_enabled=True` 时 403。
   - 调用 `oidc_service.complete_callback(None if error else code, state, request_id)`（`admin_oidc.py:556-604`）：
     1. 第一行即原子 `self._states.pop(state or "")`（`app.py` 注入的 `OidcStateStore` 单次有效、TTL 300s），无论后续成功失败该 state 都已销毁。
     2. 调 `token_client.exchange_code(code, entry["code_verifier"])`（`client_secret_basic` 到 token endpoint；Secret 从 `client_secret_file` 延迟读取，未配置/不可读抛 503 `UpstreamUnavailableError`）。
     3. 调 `verifier.verify(id_token, expected_nonce=entry["nonce"])` → 再单独 `compare_digest` 复核 `claims["nonce"]`（`admin_oidc.py:567-569`）。
     4. G1 身份映射：`self.store.get_user(claims["dsbit_admin_user_id"])`（第 571 行）——**只用该自定义 Claim 查 `user_id` 主键**，忽略 `sub`、`preferred_username`、`roles`、`scope`；查不到抛 401（`UnauthenticatedError`）；`active=False` 抛 403；`locked_until > utc_now()` 抛 401（第 574–577 行）。
     5. 建会话：`self.sessions.create_session(user.user_id)`（第 579 行）。
     6. 写审计：`audit_sink.append(..., outcome="SUCCESS", reason="oidc_pkce_mfa_login")`（第 580–590 行）。
     7. 签发一次性 `login_ticket`（`OidcLoginTicketStore.issue`，TTL 60s，只包含会话 `access_token` 等，**不含 IdP Token**）。
     8. 返回 `{origin}/#login_ticket=<ticket>`（origin 取自配置的 `redirect_uri`），由 `app.py` 302 返回并带 `Cache-Control: no-store`。
   - 失败路径：`except AdminError: _audit_failure(...); raise`（保留原错误码如 401/403/503），其他未知异常兜底包装成 401 `UnauthenticatedError`（第 598–603 行）；`_audit_failure` 自身用 `try/except: pass` 吞掉审计写失败（第 540–554 行）。
3. **Ticket 兑换**：`POST /api/auth/session/exchange`（`app.py:263-271`）
   - 真实模式专属，`local_test_auth_enabled=False` 才可用；`Cache-Control: no-store`；body `ticket` 非空字符串校验。
   - `OidcLoginTicketStore.consume` 先原子 pop（一次性，消费失败不恢复，TTL 60s），有效返回 `{"access_token": raw_token, "token_type": "bearer", "session_id": ...}`。
4. **前端持有会话与请求鉴权**（`static/app.js`）：
   - 页面加载时解析 URL fragment 中的 `login_ticket` 并立即 `history.replaceState` 清理（N4 已实现并验证 fragment 不发给服务器）；
   - 换得本地会话 `access_token` 后保存在浏览器 `sessionStorage` 键 `dsbit_admin_local_token`（`app.js:8,174`），后续通过 `Authorization: Bearer <raw_token>` 请求后端。
   - **IdP 的 `id_token` / `access_token` 从不返回浏览器、不存 Cookie**（会话凭证是 Admin 自己的高熵随机 token，非 Keycloak token）。
5. **后端请求鉴权**：`get_principal`（`auth.py:371-376`）→ `AuthContext.principal_from_token`（`auth.py:349-368`）：
   - `SessionManager.resolve(raw_token)` 按 SHA-256 哈希在内存会话字典中匹配（`compare_digest`），检查吊销/空闲/绝对超时并刷新 `last_seen_at`；
   - **每次请求**调用 `self.store.get_user(rec.user_id)`（`auth.py:355`）——在 Pilot 入口即查询 PG `dsbit_admin.users`；
   - 若 `user is None or not user.active`：`revoke_all_for_user(user_id, "account_disabled")` 并抛 401（`auth.py:356-359`）；
   - 构造 `Principal(roles=tuple(user.roles), ...)`（角色每次从 store 取，不信 Token 内角色）。

### 2.2 Token 验证（`admin_oidc.py` `KeycloakIdTokenVerifier`）与 G7/G3/G2

- 类位于 `admin_oidc.py:163` 起；`verify()` 对 `AdminError` 原样抛出（保留 JWKS 拉取失败的 503 不误变 401），其余异常包装为 401（`admin_oidc.py:198-204`）。
- `_verify_inner` 强制 `alg == "RS256"`（第 213 行，拒绝 alg 混淆/非 RS256）、非空 `kid`，查 JWKS 公钥（带 60s 缓存、30s 未知 kid 冷却、条件变量单飞刷新）后 `jwt.decode(..., verify_signature=True)`（验签本身由 PyJWT 完成，签名错抛 401），再 `_validate_claims` 逐项自校验（因为 `verify_exp` 等设为 False 以避免 PyJWT 默认 leeway，改由代码显式严格比较）：
  - `iss` 精确等于配置 issuer（禁尾 `/`；仅允许 `https://` 或精确 `http://127.0.0.1:8081`）；
  - `azp` 精确等于 `client_id`（`dsbit-admin-login`），`aud` 包含 `client_id`；
  - `exp > now`（零宽限）、`iat <= now`、`exp - iat <= 300`（300s 边界）、`nbf <= now`；
  - `acr` ∈ `mfa_acr_values`（默认 `("2",)`）；
  - `sub` 与 `dsbit_admin_user_id` 非空；`expected_nonce` 非空且 `compare_digest` 相等。
- 上述结论为静态代码核对；`test_admin_oidc.py` 已提供对应单元测试（见第 4 节）。

---

## 3. Pilot 入口与 `PostgresAdminStore` 适配核对（授权项 2）

### 3.1 适配成立的部分（已实现）

- **装配路径**：`pilot_runtime.build_pilot_admin_app` 构造 `PilotPostgresDatabase`（`__init__` 仅保存连接参数与期望角色名，**不在构造时连接 DB**），并把 `store=PostgresAdminStore(db)`、`audit_sink=PostgresAuditSink(db)` 传入 `create_admin_app`，传 `seed_test_users=settings.local_test_auth_enabled`（真实模式显式 `False`）。
- **不写用户、不碰 Schema**：
  - `PostgresAdminStore.__init__`（`postgres_store.py:73-75`）只包装 `database`，不执行 DDL、不连接、不建表。
  - `PostgresAdminStore.get_user(user_id)`（`postgres_store.py:228-233`）执行 `SELECT * FROM dsbit_admin.users WHERE user_id=%s`，`AdminUser.model_validate(dict(row))` 映射。
  - `AdminUser` 模型（`models.py:297-305`）字段为：`user_id`、username、display_name、`roles: list[RoleId]`、active、failed_login_count、locked_until、created_at —— **没有密码哈希列**，不存储也不读取密码；`roles` 从 PG 数组字符串经 Pydantic 自动转 `RoleId`。
  - `OidcLoginService.complete_callback` 全流程只调用 `store.get_user`，**从不调用 `store.create_user`、`store.save_user`、`store.transaction`**，符合 G1“只查不建、不改角色”和“不修改 DB 用户数据”。
  - 模拟登录方法 `AuthContext.login_local_test` 会写 `failed_login_count`/`save_user`，但真实模式下 `login_local_test` 第一行就因 `local_test_auth_enabled=False` 抛 403（`auth.py:259-260`），真实路由层也先抛 403（`app.py:229-230`），所以真实模式不会触发写用户。
- **数据库权限模型匹配（按迁移脚本静态核对）**：
  - Schema 为固定 `dsbit_admin`（限定名 SQL，不受 search_path 影响）；无 Row Level Security（`grep ROW LEVEL SECURITY / CREATE POLICY` 在 migrations 中 0 命中）。
  - 迁移脚本给数据库角色 `dsbit_admin_app` 授予 `SELECT ON ALL TABLES` 及 `dsbit_admin.users` 的写权限（`0001_dsbit_admin_schema.sql:533-555`），`audit_events` 授予 `SELECT, INSERT`、禁 `UPDATE/DELETE`（第 558–559 行）。因此现有 OIDC 的 `SELECT users` + `INSERT audit_events` 在当前角色权限设计下是足够的，**不需要 ACL/Schema 修改**。
  - `audit_events.outcome` 列为 `text NOT NULL` 无枚举 CHECK（`0001:416`），因此 `logout` 写入的 `outcome="LOGOUT"` **不会触发 CHECK 失败**。

### 3.2 Pilot 入口适配中的差异点 / 注意事项（需披露或决策）

| 编号 | 事实（源码依据） | 性质与影响 | 分类 |
|---|---|---|---|
| P-1 | **会话不存 PG**：`SessionManager` 把 `SessionRecord` 存在进程内存 `self._sessions: dict`（`auth.py:155`），即使 `store` 是 `PostgresAdminStore`，会话也不进 PG | 优点：零 Schema 变更、符合不改身份模型；代价：进程重启会话全失效（需重新走 OIDC）、不支持多实例共享（本地单进程 8090 无影响）；另外已过期的会话记录不会从字典中删除，`resolve`（`auth.py:196`）每次遍历全部历史 `SessionRecord` 做 SHA 比较（进程长期运行存在轻微 O(N) 扫描开销） | 已实现，采用内存会话策略；**建议由 Owner 明确确认接受**（若期望会话落 PG 持久化，则与“不改 Schema”冲突） |
| P-2 | **PG 查询发生在每次鉴权时**：`principal_from_token` 每次请求都执行 `store.get_user`（`auth.py:355`） | 用户角色变化、`active` 停用在外部直接改 PG 时也能在下一次请求立即生效；代价是每个业务 API 请求多一次本地 loopback 主键 `SELECT`，N6 本地单用户量级无压力 | 已实现（行为事实） |
| P-3 | **PG 不可用时的 HTTP 返回码不同**：<br>a) 登录回调里 `store.get_user` 抛 PG 连接异常 → 被 `complete_callback` `except Exception` 捕获包装成 **401**（`admin_oidc.py:601-603`）；<br>b) 已登录请求 `/api/auth/me` 中 `principal_from_token` 的 `store.get_user` 抛 PG 连接异常（非 `AdminError`）→ 由 `app.py:195-200` 全局异常处理器返回 **HTTP 500 `INTERNAL_ERROR`** | 两者均为 **fail-closed**（绝不发放或认可身份、绝不降级 Mock），无安全绕过；但状态码不是 503。前端收到 401 会跳回登录态，收到 500 按系统错误提示 | 已实现但缺少测试；返回码语义是否需调整属于**需要 Owner 决策**项（默认建议不改） |
| P-4 | **真实 OIDC 失败登录不写 `failed_login_count` / 不触发 PG 用户锁定计数**：`complete_callback` 失败只调 `_audit_failure`，而 `auth.py:271-277` 的失败计数逻辑只在 `login_local_test` | 因为真实密码与 TOTP 错误已在 Keycloak 侧失败（Keycloak 自身 Brute Force 策略本轮未核实，留给 A2），Admin 侧未对回调失败计数；同时避免了为计数去 `UPDATE dsbit_admin.users`（对只读映射反而更干净） | 已实现（设计取舍），列为行为披露 |
| P-5 | **`locked_until`（临时锁）只挡新登录，不撤销已有会话**：`principal_from_token` 只查 `user.active`，未查 `user.locked_until`（`auth.py:356`）；`complete_callback` 登录时查 `locked_until`（`admin_oidc.py:576`） | 临时锁期间老会话继续有效直到超时或登出；停用账号（`active=False`）才立即全部撤销会话。与既有 `SessionManager` 策略一致 | 已实现；锁定提示只在模拟登录测过，OIDC 登录锁定分支**缺少测试** |

---

## 4. Callback、Ticket、身份映射与测试覆盖矩阵（授权项 6）

> 下表中的测试文件：`test_admin_oidc.py`（共 30 个测试函数含参数化）、`test_n5_runtime_config.py`（当前 42 个用例）、`test_w2_auth_permissions.py`（W2 权限与 Session 测试）。N5 提交后全量记录 `317 passed / 13 skipped / 0 failed`（历史运行日志，本轮未重跑）。

### 4.1 已实现且有测试覆盖

| 功能点 | 源码位置 | 对应测试（文件:行） | 结论 |
|---|---|---|---|
| RS256 强制、kid、弱 RSA 拒绝、签名错、iss 错、aud/azp 错（含机器 Client）、nonce 错、时间/exp-iat≤300 越界 | `admin_oidc.py:163-305` 一带 | `test_admin_oidc.py:129-272`（`test_valid_rs256...`、`test_rejects_non_rs256...`、`test_rejects_wrong_audience_or_azp...`、`test_rejects_nonce...`、`test_rejects_time_claim_violations`、`test_exact_300s_lifetime_boundary` 等） | 已实现，测试覆盖充分 |
| `acr` 校验（默认只接受 `"2"`，`None/"0"/"1"` 拒绝） | `_validate_claims` | `test_admin_oidc.py:244,251,599`（含 `test_app_rejects_low_or_missing_acr`） | 已实现，测试覆盖 |
| G7 Issuer 例外（只允许 https 或精确 `http://127.0.0.1:8081`，拒 localhost/其他端口） | `admin_oidc.py` `_validate_oidc_url` / `_validate_issuer` | `test_admin_oidc.py:331,356,371`；`test_n5_runtime_config.py` 的 `test_invalid_issuer_rejected_at_app_build` | 已实现，测试覆盖 |
| JWKS 缓存/冷却/单飞/超时与 fetcher 不跟随重定向 | `admin_oidc.py` JWKS 相关 | `test_admin_oidc.py:272-331`（`test_jwks_fetch_failure_raises_503_style_error` 等） | 已实现，测试覆盖（单测层） |
| state 一次性 pop（成功与失败后均销毁、重放 401）、TTL 300s、ticket 一次性消费（失败不恢复）、TTL 60s | `admin_oidc.py` 两个 Store + `complete_callback` 第 558 行 + `exchange_ticket` 第 605 行 | `test_admin_oidc.py:379,392,529,538,552` | 已实现，测试覆盖 |
| G1 精确映射 `dsbit_admin_user_id`（忽略 `preferred_username`/`sub`/`roles`；不创建用户；未映射 401；停用 403） | `admin_oidc.py:570-575` | `test_admin_oidc.py:564`（`test_g1_mapping_ignores_username_roles_and_never_creates_user`） | 已实现，内存 store 测试覆盖；**PG store 路径仅有 N5 内存模拟数据测试** |
| G3 拒绝机器 Client 有效签名 token（`aud/azp=dsbit-admin-bff`） | 同 G3 校验 | `test_admin_oidc.py:187,593` | 已实现，测试覆盖 |
| G9 双向门控（真实模式禁本地测试；模拟模式禁真实 OIDC；`login_local_test` 服务层自门控） | `app.py:215-289`、`auth.py:259-260,103,115` | `test_admin_oidc.py:606`；`test_r1_review_fixes.py:90`；`test_n5_runtime_config.py:161,186` | 已实现，测试覆盖 |
| fragment 传递 ticket、回调/兑换 `Cache-Control: no-store`、无 IdP token 泄露、`/api/auth/me` 返回映射用户与权限 | `admin_oidc.py:591-597`、`app.py:254-271` | `test_admin_oidc.py:495`；`test_n5_runtime_config.py:203` 附近（`test_real_oidc_login_end_to_end...`） | 已实现，进程内 HTTP 测试覆盖 |
| 权限矩阵与越权拒绝 | `permissions.py:74-76`（`ForbiddenError` 403）+ `service.py` 内各方法校验 | `test_w2_auth_permissions.py:13`（`test_permission_matrix_core_boundaries`）、`test_w5_documents.py:122` 等 | 已实现，测试覆盖（模拟登录入口）；真实 OIDC 入口仅测了 `/api/auth/me` 返回 R2 角色，**未在真实 OIDC session 下测“R2 调 R1 专属接口返回 403”**（见 4.2） |
| 本地登出撤销 session、二次访问 401、返回 `logout_url`（`client_id`+`post_logout_redirect_uri`、无 `id_token_hint`） | `app.py:303-313`、`admin_oidc.py:611-617` | `test_admin_oidc.py:624`；`test_w2_auth_permissions.py:203`（模拟模式 logout 审计 outcome=LOGOUT） | 本地部分已实现并有测试覆盖；**PG 审计异常下 logout 行为未测** |

### 4.2 已实现但缺少测试（测试空白，可用 fake/in-memory 补齐，无需真实 PG）

| 编号 | 缺口 | 源码分支位置 | 严重度 / 建议 |
|---|---|---|---|
| T-1 | **真实 OIDC 回调中账号 `locked_until` 锁定拒绝分支未测** | `admin_oidc.py:576-577`（预期 401） | 低-中：这是 G1/安全边界明确要求过的分支，建议在 N6-B 用内存 `store.create_user(AdminUser(..., locked_until=未来时间))` 补 1 个用例 |
| T-2 | **DB 不可用时的两条 fail-closed 路径未测** | 回调 `admin_oidc.py:571` → 601 捕获；请求鉴权 `auth.py:355` → `app.py:195` 返回 500 | 中（工作令第 7 节明确要求测“PostgreSQL 不可用”且 fail-closed）：可在 N6-B 用一个“`get_user` 抛 `psycopg.OperationalError` 的 fake store”（不连真实 PG）写 2 个单测，验证：回调无 ticket/无会话发放、已有 token 调 `/api/auth/me` 不返回身份数据 |
| T-3 | **PG 审计不可用（`audit_sink.append` 抛异常）时登录回调行为未测，且暴露代码小缺口** | `admin_oidc.py:579-603`：<br>① `audit_sink.append`（580 行）在 `create_session`（579 行）**之后**且在 `store.transaction()` **之外**执行；若写 PG 审计抛异常，进入 601 `except Exception` → `_audit_failure`（也失败被吞）→ 抛 **401**，但**第 579 行已创建的内存 session 没有 revoke**；<br>② 登录失败审计 `_audit_failure` 自身吞异常（553–554 行） | 中（本地行为偏差，非外部直接拿 token 的漏洞，但会占并发会话名额）：与 `login_local_test` 在事务异常时 `revoke_session` 的保护（`auth.py:308-310`）不一致。重复触发审计失败会把正常用户仅有的 2 个并发槽（`max_concurrent_sessions=2`）挤占/占满。建议在 `admin_oidc.py` 对 `create_session` 之后的异常补一个 `self.sessions.revoke_session(rec.session_id, ...)` 补偿，或把 `rec` 初始化为 None 后在异常分支按非空撤销（改动约 5 行，`admin_oidc.py` **不在禁改清单**）。需 Owner 拍板是否纳入 N6-B |
| T-4 | **`/api/auth/logout` 审计写失败（PG 不可用）未测** | `app.py:305-310`（先 revoke 内存 session 再写 audit，若 audit 抛错返回 500） | 低：结果方向安全（本地 session 已撤销），但不会返回 `logout_url` 给浏览器。可用 fake 审计抛错写 1 个测试固定现有 fail-closed 行为 |
| T-5 | **真实 OIDC Ticket 兑换所得 Session 的空闲超时/滑动续期/绝对超时未在 OIDC 入口单独测**（`SessionManager` 层在模拟登录入口已测） | `SessionManager.resolve`（`auth.py:192-202`）共用 | 低：底层是同一个 `SessionManager`（测试 100% 相同逻辑），可在 N6-B 补 1 个带 fake clock 的 OIDC 会话 TTL 集成单测即可覆盖工作令“Session 过期和失效”测试项 |
| T-6 | **真实 OIDC Session 下“用户无相应 Admin 权限（403）”未在 N4/N5 单独测**（如 R2 角色去调 R1 专属管理接口） | `permissions.py:74` + `service.py` | 低：权限矩阵本身已有测试；补 1 个测试断言以 `prod_mgr`（R2）的 OIDC 会话 token 调 `POST /api/users`（R1 权限）返回 403，即可覆盖工作令 6.2“用户无相应 Admin 权限” |
| T-7 | 回调收到 Keycloak 错误参数 `?error=access_denied&state=...` 的分支未直接按 `error` query 参数测 | `app.py:260`（`None if error else code`） | 低：`error` 分支把 code 置 `None` 后走“缺少 code 拒绝”已覆盖同一代码路径，补 1 行测试固定行为即可 |
| T-8 | Keycloak 不可用（JWKS 拉取超时/不可达）在 `complete_callback` 回调层的表现 | `admin_oidc.py:598-603` + `KeycloakIdTokenVerifier`（`UpstreamUnavailableError` 503 由 `verify` 透传） | 低-中：verifier 层 503 已测（`test_jwks_fetch_failure_raises_503_style_error`），但未测“回调路由在 JWKS 不可用时返回 503 且 state 已销毁、无会话产生”的端到端（进程内 fake fetcher 即可测，不启停真实 Keycloak） |

### 4.3 回归测试对文件修改的硬性限制（授权项 6 / N6-B 避坑依据）

`admin/tests/test_wo03_s1_regression_boundary.py`（第 19–61 行）是唯一的 git 基线对比限制测试，其规则为：

- 比较方式：`git diff --name-only a97fda181a38a502976a3ec544e56c78bbaff1d2` **加上** `git ls-files --others --exclude-standard`（**未跟踪的新文件也会被计入检查！**）。
- **禁止出现在变更/新增列表中的路径**：
  - `src/icpdf/api/` 下所有文件；
  - 路径中包含 `morrishk`（不区分大小写）的任何文件；
  - **`admin/src/dsbit_admin/auth.py`**；
  - **`admin/src/dsbit_admin/oidc.py`**；
  - 4 个旧迁移文件：`admin/migrations/0002_pdf_pipeline_artifacts.sql`（含 `.rollback.sql`）、`admin/migrations/0003_parser_run_review.sql`（含 `.rollback.sql`）。
- **明确允许修改**（不在禁止元组内）：
  - `admin/src/dsbit_admin/admin_oidc.py`（N4 新增，未被列入）；
  - `admin/src/dsbit_admin/app.py`（N4 C2 明确注释授权放开）；
  - `admin/src/dsbit_admin/pilot_runtime.py`；
  - `admin/run_pilot_admin.py`、`admin/tests/**`（注意不要命名为包含 `morrishk` 的文件名）。
- 其他静态扫描限制：`product_key.py` 和 `data_version.py` 不得包含 `psycopg` 或 `connect(`；`business_read/*.py` 和 `tools/*.py` 不得包含直接 `psycopg.connect`、`PostgresDatabase(`、写 SQL、`CREATE ROLE`、`GRANT`、`client_secret`（小写检查）等字样。
- 因此，**N6-B 完全不需要修改 `auth.py` 或 `oidc.py`**，不存在必须向 Owner 申请改受保护文件的必要。

---

## 5. Logout 实现核对（授权项 4）

- **本地会话登出**（`app.py:303-313`）：
  1. `Depends(get_principal)` 要求当前携带有效 Bearer token（未登录/已失效 token 调 logout 返回 401）；
  2. `auth.sessions.revoke_session(principal.session_id, "logout")` 立即标记当前会话吊销（仅吊销当前会话，不影响同用户其他并发会话）；
  3. 写审计 `event_code=LOGIN, outcome="LOGOUT"`；
  4. 真实 OIDC 模式返回 `{"logged_out": True, "logout_url": oidc_service.build_logout_url()}`；模拟模式只返回 `{"logged_out": True}`。
- **Keycloak Logout URL**（`admin_oidc.py:611-617`）：
  - 指向 `{issuer}/protocol/openid-connect/logout`（受 G7 URL 规则约束），参数为 `client_id=dsbit-admin-login` 与 `post_logout_redirect_uri`（默认 `http://127.0.0.1:8090/`）；
  - 按 G8 设计**不携带 `id_token_hint`**（不持久化 IdP Token）；
  - 前端 `app.js:275,337` 收到响应后跳转 `window.location.href = res.logout_url`。
- **已知行为与披露**：
  - **本地撤销先于审计**：如果 PG 审计写失败，本地 session 已撤销（安全方向 fail-closed），但接口返回 500，浏览器拿不到 `logout_url` 从而不会跳转去清 Keycloak SSO Cookie。即使后续再去登录，因 N4 Flow `loa-max-age=0` 仍会重输密码+TOTP（N4-D 已实测），不会因此绕过认证。
  - **Keycloak 侧确认页**：N4-D 实测 Keycloak 26.8.4 在无 `id_token_hint` 时返回自带的“确认登出”页面（HTTP 200），需用户点击确认后才清 SSO Cookie 并 302 回 `post_logout_redirect_uri`；单看本地接口测试不能宣称“浏览器一键无感登出 Keycloak”——此项沿用 N4 验收披露，N6-C 若执行需如实按此口径验证。
  - 测试覆盖：`test_g8_logout...` 覆盖了本地 session 立即 401、`logout_url` 结构与不含 `id_token_hint`；**未覆盖 PG 审计失败分支**（见 T-4）。

---

## 6. `SessionManager` 语义专项核对（授权项 5）

源码：`auth.py:139-235`；默认参数：`config.py:45-49`（绝对 3600s、空闲 900s、最大并发 2、失败锁定阈值 5 次/锁 300s）。

| 维度 | 现有实现（精确代码行为） | 测试覆盖情况 | A1 分类 |
|---|---|---|---|
| 创建（create） | `create_session(user_id)`（167–190 行）用 `secrets.token_urlsafe(32)` 生成高熵原始 token，内存中只存其 **SHA-256 hex**（`token_sha256`）和 `session_id`（`"SES-"+hex(8)`）；返回 `(raw_token, rec)`，raw_token 仅在响应时交给调用方一次 | `test_w2_auth_permissions.py:168`（通过 local-login）及 `test_admin_oidc.py:495`（通过 OIDC ticket 兑换）间接验证 | 已实现，有测试覆盖 |
| 过期判定（TTL） | `_is_expired`（158–165 行）依次检查：已撤销 `revoked` → `now >= absolute_expires_at`（绝对 3600s）→ `now - last_seen_at >= idle_ttl`（空闲 900s）。到期边界为包含等号的 `>=` | `test_session_timeout_concurrency_and_login_lockout`（`test_w2_auth_permissions.py:168-194`）用注入 fake clock 验证 901s 空闲超时与持续活动下约 4010s 绝对超时（基于模拟 local-login） | 已实现，底层有测试覆盖；真实 OIDC 入口下的 TTL 未单独测（T-5） |
| 续期语义（renewal） | **滑动空闲续期（sliding idle）**：`resolve` 每次成功解析都把 `s.last_seen_at = now`（第 200 行）；**绝对到期时间 `absolute_expires_at` 创建后永不改变**；不存在独立的 `/refresh` 或“续期接口” | `test_w2_auth_permissions.py:190-192` 连续 4 次间隔 800s（<900s）访问仍 200、最终超绝对 TTL 401，已间接证明滑动空闲续期生效 | 已实现（滑动空闲+固定绝对上限），底层有测试覆盖 |
| 并发上限 | `create_session` 在锁内统计该 `user_id` 未过期会话，达到 `max_concurrent_sessions`（默认 2）时把最旧的标记 `revoked=True, revoke_reason="superseded_by_new_session"`（第 177–180 行） | `test_w2:173-181` 连建 3 个会话后第 1 个 401、第 3 个 200 | 已实现，有测试覆盖（模拟入口） |
| 主动失效/登出 | `revoke_session` 单会话吊销（204–209 行），`logout` 调用；`revoke_all_for_user` 全量吊销（211–216 行） | `test_w2:203-206` 与 `test_admin_oidc.py:630-640` | 已实现，有测试覆盖 |
| 账号变更失效 | `principal_from_token` 发现 `user is None or not user.active` 时撤销该用户所有会话并 401（`auth.py:356-359`）；`service.py:438,457` 改角色/停用时主动 `revoke_all_for_user`（`role_changed`/`account_disabled`）。注意临时 `locked_until` 不撤销已有会话（见 P-5） | `test_role_change_and_disable_revoke_sessions_immediately`（`test_w2:92`）覆盖角色变更与账号禁用 | 已实现，有测试覆盖（模拟入口） |
| 进程边界 | **纯进程内存字典**（`_sessions`，配 `threading.RLock` 保证线程安全）：进程重启全部会话丢失；多 worker 各自独立；已过期/已撤销的 `SessionRecord` 对象不主动从字典删除（只打标记或返回 None） | 无专门测试（重启失效为内存字典自然属性） | 已实现（内存模型）；**是否需要持久化需 Owner 确认（D-2）** |
| 时钟一致性小注意 | `create_admin_app(clock=...)` 只把 `clock` 传给 `AuthContext`（`app.py:127-130`），**没有传给同函数第 133 行实例化的 `OidcLoginService`**（后者及其 state/ticket store 默认用真实 `time.time`）。生产运行时都用真实时间不受影响；但单测若给 `create_admin_app` 传 fake clock 测 OIDC ticket/state TTL，session 时钟与 ticket 时钟会不一致（N4 测试因此手动同步了 `svc._clock`、`_tickets._clock`、`_states._clock`） | N4 测试已用显式同步绕过 | 测试基建注意点（不建议为此改生产逻辑；若补 T-5 测试可直接测 `auth.sessions` 时钟或同步 `svc._clock`） |

**关于“Session 续期”的工作令问题（回应 v1.1 第 5 节）**：
现有 `SessionManager` 已实现“**空闲窗口内活动自动滑动续期（续到 900s 后推）+ 固定 3600s 绝对上限**”的机制。**A1 认为现有语义满足常规后台会话要求，不需要新增续期接口，更不需要修改禁改文件 `auth.py`**。

---

## 7. 缺口与最小必要修改建议（供 N6-B 决策，本阶段未改任何代码）

以下建议严格遵循最小必要原则、不改 Schema、不改身份模型、不改 `auth.py`/`oidc.py`：

### 建议 A：可选的小代码加固（唯一建议改生产代码的候选点，仅改 `admin_oidc.py`）
- **S-1（对应 T-3）**：`admin_oidc.py` `complete_callback` 在 `create_session` 之后若审计写入或 ticket 签发失败，补偿撤销刚创建的内存会话，避免孤儿会话占用并发槽。
  - 改动位置：仅 `admin/src/dsbit_admin/admin_oidc.py` 一个函数内（预计净增 5–8 行）。
  - 替代最小方案：如果 Owner 认为“孤儿会话无 token 泄露、仅内部计数问题”可接受，也可**不改代码**、只加测试固定“失败不发 ticket/无 token 泄露”行为，并在报告中披露孤儿会话占槽行为。**从最小改动原则看，两种方案都合理，交由 Owner 选择。**
- **不建议为 N6 修改的点**：不为 PG 故障把返回码 401/500 强改 503、不为登录失败加 PG `failed_login_count` 写库（保持真实模式对 `users` 表只读）、不清理/重构 `SessionManager` 字典、不加 Session 持久化表、不动 `app.js`（除非 GUI 测试发现具体交互问题）。

### 建议 B：补齐自动化测试（全部无需连真实 PG、不改 Keycloak）
如进入 N6-B，建议在现有 `admin/tests/` 下新增一个测试文件（例如 `test_n6_oidc_session_edges.py`，文件名不含 `m-o-r-r` 禁用词，完全合规），用内存 store / fake `get_user` 抛错 / fake audit 抛错 + 进程内 `TestClient` 覆盖：

1. 回调层账号临时锁定分支（用户 `locked_until` 为未来时间）→ 401、无 ticket、无新增会话（补 T-1）；
2. DB `get_user` 模拟连接异常：回调 401 且无 token 无 fragment ticket；已签发 session 调 `/api/auth/me` 拒绝且不泄露身份（补 T-2，验证 fail-closed 无 Mock 降级）；
3. 审计 sink 模拟写 PG 异常：回调拒绝且绝不返回 session token（若采纳 S-1，同时断言无孤儿会话残留/未挤掉合法老会话；若不改代码，断言内存会话不返回外部且行为如实记录）（补 T-3）；
4. 登出时审计异常 → 本地会话已吊销（补 T-4）；
5. 真实 OIDC 登录（Ticket 兑换）产出的会话走空闲超时、滑动续期与绝对超时 401（补 T-5）；
6. 以真实 OIDC 会话（非 local-login）测试 `prod_mgr` 越权访问 R1 管理接口返回 403，以及“未登录/匿名无 token 访问”返回 401/403（补 T-6）；
7. 回调 `?error=access_denied&state=...` 分支拒绝且 state 一次性销毁（补 T-7）；JWKS 拉取不可用（mock fetcher 超时抛错）时回调返回 503 且 state 已销毁、无新会话（补 T-8）。
8. N5 既有 42 项测试及全部现有回归保持通过（预计 N6-B 完成后全量测试数 > 317，原 13 个 PG E2E 继续按环境条件跳过）。

---

## 8. 分类汇总表（按工作令要求 6 类口径）

| 分类标签 | 事项 |
|---|---|
| **已实现** | Authorization Code + PKCE S256、state/nonce、GET Callback、一次性 fragment Ticket（60s）兑换、G1 `dsbit_admin_user_id` 精确映射、RS256/iss/aud/azp/TTL≤300/acr="2"/nonce 校验、JWKS 缓存/超时、G7 loopback HTTP 精确例外、G9 双向开关、本地会话创建/绝对 TTL 3600s/空闲 TTL 900s 滑动续期/并发上限 2/登出与停用撤销、Logout URL（无 `id_token_hint`）、内存会话+PG 用户/审计的 Pilot 入口装配 |
| **有测试覆盖** | 上述 Token 验证全部负向、state/ticket 一次性与过期、G1 忽略伪造 username/roles 且不建用户与未映射/停用拒绝、G9 双向 403、fragment/no-store/me 链路、本地登出与 logout_url 结构、权限矩阵、Session 并发/空闲/绝对/滑动续期与改角色/禁用失效（后几项主要在模拟登录入口覆盖，共用同一底层类） |
| **缺少测试** | 真实回调的 `locked_until` 分支（T-1）、DB 不可用 fail-closed 路径（T-2）、审计写失败登录回调行为（T-3）、登出审计失败分支（T-4）、真实 OIDC session 的 TTL 过期与越权 403 端到端单测（T-5、T-6）、`?error=` 与回调层 JWKS 不可用（T-7、T-8）、PG `PostgresAdminStore.get_user` 在真实 OIDC 流程中的联调覆盖（依赖真实 PG，留 N6-C） |
| **当前入口不适配** | **严格意义上未发现“导致无法接入”的入口不适配**：Pilot 入口 + `PostgresAdminStore` 接口与 OIDC 流程兼容。存在的**形态差异/限制**需 Owner 知悉：①会话在进程内存而非 PG（P-1）；②请求级 PG 查询异常映射为 500、回调 PG 异常包装为 401（P-3）；③审计在事务外独立短连接写入、PG 审计故障时失败审计静默丢失且可能残留孤儿内存会话（T-3） |
| **尚未实现** | 会话持久化到 PostgreSQL（当前为进程内存设计，需 Schema 才能做，工作令禁止加 Schema）；Keycloak 无 `id_token_hint` 下的“无感一键登出 Keycloak”（属 IdP 策略限制，有确认页披露）；真实 Keycloak/真实 PG 的 N6 联调与真实 GUI 浏览器点击验收（属 N6-C/未授权范围，不在 A1 宣称已实现） |
| **需要 Owner 决策** | 见下方第 9 节 D-1 至 D-5 |

---

## 9. 需要 Owner 决策事项与给 N6-A2/A3、N6-B 的建议

| 编号 | 决策问题 | A1 建议 | 紧迫程度 |
|---|---|---|---|
| **D-1** | **接受现有“内存会话 + PG 用户/审计”作为 N6 会话模型吗？**（还是要求会话必须持久化到 PG？） | 建议接受现有内存会话：零 Schema 变更、不改 `auth.py`、本地单进程 8090 完全够用。若要求会话落 PG 将违背“不新增 Schema”约束 | 进入 N6-B 前建议明确 |
| **D-2** | **T-3 孤儿会话补偿撤销（S-1）是否纳入 N6-B 最小代码修改？**（只改 `admin_oidc.py` 约 5 行） | 建议采纳 S-1（小、明确、不改变成功路径行为，消除审计故障挤占并发槽的隐患）；同时不动 `auth.py` 与 PG 写入逻辑 | 进入 N6-B 授权时决定 |
| **D-3** | **PG 异常返回码是否保持现状（回调 401 / 请求态 500，均 fail-closed）？** | 建议保持现状不改，仅加测试验证“绝不发 token、绝不泄露身份”，在工作令报告中如实写明状态码 | 进入 N6-B 授权时确认 |
| **D-4** | **是否建议进入 N6-B？** | **A1 代码/Session 维度建议：可以先进入 N6-B（仅限非受保护文件 `admin_oidc.py` + `tests/` 的最小改动），但强烈建议按顺序先完成 N6-A2 与 N6-A3（只读）再决定 N6-B/C 是否启动真实联调。** 原因：如果 A3 发现 PG `prod_mgr.user_id` ≠ Keycloak Claim（历史值 `SEED-PROD_MGR`），将触发 v1.1 工作令**第 8 节停止条件 1**（必须立即停止并单独申请映射修改授权），N6-C 无法联调 | 顺序决策 |
| **D-5** | **A2 / A3 授权前提准备（提示，非本阶段执行）** | A2 需允许用本地管理员只读 `GET` Admin REST（并只读用户 `dsbit_admin_user_id` 属性值用于比对，不读 Secret）；A3 需明确 PG 连接配置来源并限定只读事务查询 `dsbit_admin.users` 非敏感列 | 后续单独授权时 |

---

## 10. 核查完整性自证

- 本次 A1 结束后业务仓库预期状态：HEAD 仍为 `54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`，分支仍为 `feat/wo-dsbit-readiness-01-n5-runtime-config`，`git status --porcelain` 输出为空（clean）。
- 本报告文件写入 `d:\Documents\Trae-CN\temp_20261229_01\N6_A1_CODE_SESSION_REVIEW.md`（在业务仓库工作树之外，不会成为 `git ls-files --others` 的未跟踪文件，因此不会影响 `test_wo03` 边界测试）。
- 下一步停在 N6-A1 交付处，不自动进入 N6-A2/A3/B/C。A2、A3、B、C 当前均 `NOT_GRANTED`。
