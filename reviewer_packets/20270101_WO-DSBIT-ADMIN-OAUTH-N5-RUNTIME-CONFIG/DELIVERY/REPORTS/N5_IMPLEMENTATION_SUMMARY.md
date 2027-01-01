# Ds Bit Admin N5 最小本地实施审核摘要与披露

## 1. 基本信息
- N4 基线提交：`0aa637cc871efad7bb909c7829d7066071d9721a`（已获 Owner `OWNER_ACCEPTED_WITH_DISCLOSURE`）
- N5 本地提交：`2c9b56671b76f9cc396c9ee641df44c9989536ee`（业务分支 `feat/wo-dsbit-readiness-01-n5-runtime-config`，未推送业务主仓库）
- N5 当前状态：**`OWNER_ACCEPTANCE_PENDING`**（待 Owner 复核代码后正式决定验收）

## 2. 代码变更要点（对应 Owner 重点复核项）

### 2.1 种子写入隔离（B1）
- `app.py` 的 `create_admin_app` 新增关键字参数 `seed_test_users: bool = True`；`if seed_test_users:` 才执行 `seed_local_test_users(store)`。默认 `True` 保持既有 275 项测试及所有现有调用方行为不变。
- `pilot_runtime.py` 的 `build_pilot_admin_app` 显式传 `seed_test_users=settings.local_test_auth_enabled`：模拟模式传 `True`（不变），真实 OIDC 模式显式传 `False`（启动零种子写入）。
- 测试 `test_create_admin_app_seed_test_users_parameter`、`test_build_pilot_admin_app_real_mode_skips_seed_and_sets_mode` 使用 `RecordingStore` 计数验证 `create_user` 调用为 0；端到端登录测试进一步断言登录全程 `create_user` 调用增量为 0。

### 2.2 认证模式切换（G9 兼容）
- 沿用 `local_test_auth_enabled`，未新增 `auth_mode`。
- 环境变量 `DS_PILOT_LOCAL_TEST_AUTH_ENABLED` 默认 `true`（未设置/空字符串均默认 `True`）；`parse_pilot_flag` 严格识别 `true/false/1/0/yes/no`（大小写不敏感），其他非空值抛 `ValueError`。
- 测试覆盖 `True` 时本地测试路由 200 / 真实 `/api/auth/oidc/start` 403，以及 `False` 时本地登录、测试用户、模拟 OIDC code、模拟回调等全部 403，真实 `/api/auth/oidc/start` 302（带 PKCE S256 与 Essential ACR `values:["2"]`，`Cache-Control: no-store`）。

### 2.3 端口与 Redirect URI（B2）
- `build_pilot_admin_settings` 端口解析：显式 `bind_port` 参数优先；否则读 `DS_PILOT_ADMIN_PORT`；均未给时模拟默认 `8092`（`DEFAULT_PILOT_ADMIN_PORT`）、真实默认 `8090`（`REAL_OIDC_DEFAULT_PORT`）。`run_pilot_admin.resolve_bind_port` 采用同一规则。
- `redirect_uri` 仅当 `DS_PILOT_OIDC_REDIRECT_URI` 非空时覆盖 `OidcClientConfig` 默认值（`OidcClientConfig` 默认 `redirect_uri` 本身即为 `http://127.0.0.1:8090/api/auth/oidc/callback`，`post_logout_redirect_uri` 默认 `http://127.0.0.1:8090/`），因此真实模式默认与 Keycloak 已注册 `8090` URI 一致。
- **披露**：若运行者另设 `DS_PILOT_ADMIN_PORT` 为其他端口而不同时设置匹配的 `DS_PILOT_OIDC_REDIRECT_URI`，`redirect_uri` 不会被强制按端口改写（会与 Keycloak 精确 URI 校验冲突）。代码未为此加额外拦截（遵循最小必要原则）。

### 2.4 环境变量清单（全部仅外部注入，不自动读 `.env`）
| 变量 | 默认（模拟） | 真实模式示例 | 说明 |
|---|---|---|---|
| `DS_PILOT_LOCAL_TEST_AUTH_ENABLED` | `true` | `false` | 唯一认证模式开关 |
| `DS_PILOT_OIDC_ISSUER` | 未覆盖（`OidcClientConfig` 默认 `.invalid`） | `http://127.0.0.1:8081/realms/dsbit-business-api-local` | 仅非空覆盖 |
| `DS_PILOT_OIDC_CLIENT_ID` | 未覆盖（默认 `dsbit-admin-local-client`） | `dsbit-admin-login` | 仅非空覆盖 |
| `DS_PILOT_OIDC_REDIRECT_URI` | 未覆盖（默认 `http://127.0.0.1:8090/api/auth/oidc/callback`） | 默认同左（可省略） | 仅非空覆盖 |
| `DS_PILOT_OIDC_CLIENT_SECRET_FILE` | 未覆盖（默认 `None`） | 本地 Secret 文件路径（本包不出现 Secret 值） | 仅路径；换 token 时延迟读取 |
| `DS_PILOT_ADMIN_PORT` | `8092`（未设时） | `8090`（未设时） | 可选显式覆盖端口 |

## 3. 测试覆盖与结果
- 新增文件 `admin/tests/test_n5_runtime_config.py` 共 **23 个测试用例**（参数化展开后恰好 23 项 node ID，见 `DELIVERY/EVIDENCE/logs/n5_new_tests_collect_only.txt`）。
- 新增测试单独实跑：`23 passed`（提交后复核重跑亦 `23 passed`，日志 `n5_new_tests_run.log`）。
- **提交后 HEAD `2c9b56671b…` 全量回归**：在 `admin/` 执行 `python -X utf8 -m pytest tests -o addopts='' -q` → **`298 passed, 13 skipped, 0 failed`**（原 275 passed + 新增 23 passed；13 个 skip 为既有 PG E2E 环境依赖跳过）。完整输出见 `pytest_admin_n5_committed.log`。
- 测试全部使用 in-memory store、`RecordingStore`、monkeypatch 替换 `PilotPostgresDatabase`/`PostgresAdminStore`/`PostgresAuditSink`、`httpx.MockTransport` 与进程内 `TestClient`：无 PG 连接、无真实 Secret 读取、无监听端口/服务启停。
- 测试源码 SHA-256 与 git 提交 `2c9b56671b76f9cc396c9ee641df44c9989536ee` 中的 `admin/tests/test_n5_runtime_config.py` blob 内容完全一致（`e9088ee89bf10aa5eee40529a29c172a9d8b2acf5db4b2f568de7c6e5a430118`）。

## 4. 强制披露与未验证项
1. **PG 用户映射未验证**：PostgreSQL `dsbit_production_pilot_local` 中 `prod_mgr` 的真实 `user_id` **尚未确认**，本次**未假设其为 `SEED-PROD_MGR`**。测试中使用的是手动预置到内存 store 的自定义 ID `PG-USER-0001` 证明按 Claim 精确匹配逻辑可工作，但**真实 PG 登录成功未作为已验证结果**。后续真实 PG 联调前，必须确认 PG 用户 `user_id` 并与 Keycloak 该用户属性 `dsbit_admin_user_id` 对齐（涉及 Keycloak 属性修改时需另获授权）。
2. **无真实 PG 联调、未连接 PG（B4）**：N5 未连接、查询或写入任何 PostgreSQL 数据库。真实运行时 `build_pilot_admin_app` 仍使用 `PostgresAdminStore` 与 `PostgresAuditSink`：虽然 `seed_test_users=False` 关闭了启动种子用户写入，但真实 OIDC 登录成功时仍会通过 `sessions.create_session` 和审计事件产生会话/审计相关的 PG 写入（本次未实测该链路）。`run_pilot_admin.py` 真实启动仍需合法本地 `DS_PILOT_ADMIN_DATABASE_URL`，本次未执行真实进程启动。
3. **未做真实 Keycloak / GUI 浏览器联调（N5 范围）**：N5 验证为单测与进程内 HTTP 协议链路（注入 stub verifier / token_client）；N4 的 Keycloak 真实端到端结论沿用 N4 验收披露（含 G8 登出确认页、测试用户 UUID 变更、Essential ACR 不可满足 HTTP 400、未做真实 GUI 浏览器验收）。
4. **代码细节披露**：`OidcClientConfig` 用 `model_copy(update=...)` 覆盖环境变量（Pydantic v2 `model_copy` 默认不重复跑 validator，但 `_validate_oidc_url` / `_validate_issuer` 在 `OidcLoginService` 初始化时执行，应用构建阶段仍会 fail-fast，测试 `test_invalid_issuer_rejected_at_app_build` 已验证 `localhost`/非 8081 端口在构建时抛 `ValueError`）。
5. **Owner 验收状态**：N5 保持 `OWNER_ACCEPTANCE_PENDING`；本审核包及业务提交均不修改任何 Owner 验收字段或 xgPmSys 工单审核字段。
