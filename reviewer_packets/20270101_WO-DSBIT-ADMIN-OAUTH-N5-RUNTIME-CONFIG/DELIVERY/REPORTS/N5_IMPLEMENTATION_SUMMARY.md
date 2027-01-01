# Ds Bit Admin N5 最小本地实施审核摘要与披露（REV1 更新版）

## 1. 基本信息
- N4 基线提交：`0aa637cc871efad7bb909c7829d7066071d9721a`
- N5 R0 提交：`2c9b56671b76f9cc396c9ee641df44c9989536ee`（上一审核提交 `6a1199ab1b34b651c21730127fa9937c63802a07` 对应内容）
- **N5 R1 当前提交：`4180eedc851963f6a7997c92ed7248fa914baeb9`**（本地分支 `feat/wo-dsbit-readiness-01-n5-runtime-config`，未推送业务仓库；按 Owner `REQUEST_CHANGES` 修正两处配置边界后产生的新 commit）
- N5 Owner 状态：**`OWNER_ACCEPTANCE_PENDING`**（未修改任何 Owner 验收字段）

## 2. REV1 两处配置边界修正（其余实现与 R0 相同）
1. **真实模式强制显式 Issuer 与 Client ID**：当 `DS_PILOT_LOCAL_TEST_AUTH_ENABLED=false` 时，`DS_PILOT_OIDC_ISSUER` 与 `DS_PILOT_OIDC_CLIENT_ID` 必须在环境变量中显式提供且非空白，否则 `build_pilot_admin_settings` 在**配置构建阶段直接抛 `ValueError`**（不再回退使用 `.invalid` 默认 issuer 或 `dsbit-admin-local-client` 默认 Client ID）。报错文本只含变量名、不含配置值。`client_secret_file` 仍保留非必填、延迟读取与缺失 503 行为不变。
2. **真实模式强制端口 8090**：真实模式下，无论来自显式 `bind_port=` 参数还是 `DS_PILOT_ADMIN_PORT` 环境变量，只要端口不是 `8090` 就抛 `ValueError`；不设置时默认 `8090`，与 Keycloak 已注册的 `http://127.0.0.1:8090/api/auth/oidc/callback` 精确一致。模拟模式保留原有端口覆盖能力（`8092` 默认，允许覆盖）。
   - 说明：`run_pilot_admin.py` 按 Owner 指定未修改；其 `main()` 调用 `build_pilot_admin_app` 时会先触发上述端口校验，`uvicorn.run` 不会执行（纯辅助函数 `resolve_bind_port` 本身未加重复校验，已在 `REV1_CHANGELOG.md` 单独披露）。

种子写入隔离与模式切换逻辑与 R0 已审部分完全一致：
- `app.py` 零改动，仍是 `seed_test_users: bool = True` 默认兼容 + 真实 OIDC Pilot 传 `False`；
- 仍只复用 `local_test_auth_enabled`（G9），无第二套 `auth_mode`；
- `auth.py`/`oidc.py`/`admin_oidc.py`/`config.py`/`.env.example` 全部 0 改动。

## 3. 环境变量清单（REV1 更新）
| 变量 | 模拟模式（默认） | 真实模式要求 | 说明 |
|---|---|---|---|
| `DS_PILOT_LOCAL_TEST_AUTH_ENABLED` | 默认 `true` | `false` | 唯一认证模式开关 |
| `DS_PILOT_OIDC_ISSUER` | 默认不覆盖（`.invalid` 占位） | **必填非空**（且 app 构建时过 G7 URL 校验） | 缺失/空白立即 `ValueError` |
| `DS_PILOT_OIDC_CLIENT_ID` | 默认不覆盖（`dsbit-admin-local-client`） | **必填非空** | 缺失/空白立即 `ValueError` |
| `DS_PILOT_OIDC_REDIRECT_URI` | 默认 `http://127.0.0.1:8090/api/auth/oidc/callback` | 默认同左（真实模式端口固定 8090） | 显式设置时须与 Keycloak 注册值一致 |
| `DS_PILOT_OIDC_CLIENT_SECRET_FILE` | `None` | 可选（建议配置路径） | 只传路径；缺失时延迟 503 |
| `DS_PILOT_ADMIN_PORT` | `8092`（未设时），允许覆盖 | **只能是 8090**（未设默认 8090） | 真实模式非 8090 立即 `ValueError` |

## 4. 测试与回归结果（R1 提交后实跑）
- `test_n5_runtime_config.py` 当前 **38 个测试用例**（原 23 项 + 新增 15 项边界测试，另更新 1 个旧用例对非 8090 的预期）；实跑 **`38 passed`**（日志 `n5_new_tests_r1_run.log`），收集 38 项 node ID 见 `n5_new_tests_collect_only.txt`。
- 测试源码 SHA-256（与提交内 blob 完全一致）：`ba03ba57cbb9b01db0e3147c70cdd795305d6b2c20a3c5de4884465b8a16d1a3`。
- **R1 提交后 HEAD `4180eedc85…` 全量回归**：`313 passed, 13 skipped, 0 failed`（3 个 warning：Starlette/httpx 弃用提示与既有 RSA 1024 测试密钥提示；日志 `pytest_admin_n5_r1_committed.log`）。

## 5. 强制披露与未验证项（与 R0 相同并保留）
1. **PG 用户映射未验证**：PG 中 `prod_mgr` 的真实 `user_id` **尚未确认**，未假设为 `SEED-PROD_MGR`；真实 PG 登录成功未作为已验证结果。
2. **无真实 PG 联调（B4）**：N5 全程未连接/查询/写入 PostgreSQL；真实运行时会话与审计仍会通过 `PostgresAdminStore`/`PostgresAuditSink` 落 PG（未实测）。
3. **N5 未做真实 Keycloak / 真实 GUI 浏览器联调**：测试为内存 store + stub verifier/token_client 的进程内协议测试；Keycloak 行为沿用 N4 验收披露。
4. `OidcClientConfig` 用 `model_copy(update=...)` 覆盖字符串字段：URL 合法性（G7）在 `create_admin_app` 实例化 `OidcLoginService` 时立即校验（`test_invalid_issuer_rejected_at_app_build` 验证启动即失败）；`build_pilot_admin_settings` 阶段负责非空必填与 8090 端口强制。
5. 未修改 Owner 验收状态，未触碰 N6。
