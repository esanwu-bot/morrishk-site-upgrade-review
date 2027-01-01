# Ds Bit Admin N5 最小本地实施审核摘要与披露（REV2 最终送审候选版）

## 1. 基本信息
- N4 基线提交：`0aa637cc871efad7bb909c7829d7066071d9721a`
- 历次 N5 本地提交：R0 `2c9b56671b76f9cc396c9ee641df44c9989536ee` → R1 `4180eedc851963f6a7997c92ed7248fa914baeb9` → **当前 R2 `54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`**（业务分支 `feat/wo-dsbit-readiness-01-n5-runtime-config`，仅本地未推送业务仓）
- N5 Owner 状态：**`OWNER_ACCEPTANCE_PENDING`**（未修改任何 Owner 验收字段/状态）

## 2. 三轮累计最终代码行为（相对 N4 基线共 4 个文件改动）
### 2.1 种子写入隔离（R0 引入，R1/R2 未改）
- `app.py` 的 `create_admin_app` 有 `seed_test_users: bool = True`（默认兼容），真实 OIDC Pilot 在 `pilot_runtime.build_pilot_admin_app` 显式传 `seed_test_users=settings.local_test_auth_enabled`（即真实模式为 `False`），启动时不写种子用户；登录期 G1 也只查不建。

### 2.2 认证模式切换（R0 引入，R1/R2 未改）
- 复用 `local_test_auth_enabled`，无第二套模式开关；`DS_PILOT_LOCAL_TEST_AUTH_ENABLED` 默认 `true`（向后兼容），严格解析 `true/false/1/0/yes/no`。
- `pilot_auth_mode` 与 `run_pilot_admin.py` 启动横幅按实际模式显示（模拟输出文本与历史一致）。

### 2.3 真实模式配置 fail-fast（R1 引入 Issuer/Client ID 必填；R2 补齐端口双来源独立检查）
- **Issuer / Client ID**：`DS_PILOT_LOCAL_TEST_AUTH_ENABLED=false` 时 `DS_PILOT_OIDC_ISSUER` 与 `DS_PILOT_OIDC_CLIENT_ID` 必须非空白，否则 `build_pilot_admin_settings` 抛 `ValueError`（不回退 `.invalid` / `dsbit-admin-local-client`）。Secret 文件 `client_secret_file` 仍非必填、延迟读取、缺失 503。
- **端口 8090 强制（双来源独立检查，R2 最终版）**：
  - 真实模式下显式 `bind_port` 参数与 `DS_PILOT_ADMIN_PORT` 环境变量**分别独立校验**；只要任一显式值非 `8090`（含优先级掩盖方向 `bind_port=8090` + `DS_PILOT_ADMIN_PORT="8095"`）均立即抛 `ValueError`。
  - 两者均未显式给时默认 `8090`（与已注册 `http://127.0.0.1:8090/api/auth/oidc/callback` 一致）；两个都显式给 `8090` 亦通过。
  - 模拟模式不执行 8090 限制，保留原有 `bind_port` > `DS_PILOT_ADMIN_PORT` > `8092` 优先级行为。
  - `run_pilot_admin.py` 未改动：`main()` 在启动 `uvicorn` 前必经 `build_pilot_admin_settings` 校验，非 8090 启动失败。纯辅助函数 `resolve_bind_port` 本身仍只做优先级返回不做强制校验（同 R1 披露，调用方进入 `main()` 后由 settings 兜底拦截）。

## 3. 测试与全量回归（R2 提交后 HEAD `54ed51f3df…` 实跑）
- `test_n5_runtime_config.py` 共 **42 个测试用例**：实跑 **`42 passed`**（`n5_new_tests_r2_run.log`）；42 个 node ID 见 `n5_new_tests_collect_only.txt`。
- 覆盖范围：默认模拟兼容、env 读取与布尔严格解析、G9 双向路由 403/302、非 `SEED-*` 自定义 `user_id` 登录全链路与零用户创建、非法 Issuer 拒绝、Secret 缺失 503 且无网络请求、缺 Issuer/Client ID 拒绝、非 8090 端口双方向及冲突双方向拒绝、双 8090 通过与模拟端口优先级保留、启动横幅/端口辅助函数。
- **全量回归**：`317 passed, 13 skipped, 0 failed`（`pytest_admin_n5_r2_committed.log`；3 个 warning 与之前一致）。
- 测试源码 SHA-256（与 R2 提交内 blob 一致）：`4e77612222c55b7233aa1d51c7952abdca8605092baa44bfabe4d487ac348cfd`。

## 4. 强制披露（保持不变）
1. **PG 用户映射与真实 PG 登录未验证**：PG 中 `prod_mgr` 真实 `user_id` 未确认，未假设为 `SEED-PROD_MGR`。
2. **未连接 PG、无真实 PG 联调（B4）**：真实运行时 `PostgresAdminStore`/`PostgresAuditSink` 的会话/审计 PG 写入链路未在 N5 实测。
3. 未做真实 Keycloak / 真实 GUI 浏览器联调（沿用 N4 验收披露）。
4. `redirect_uri` 显式环境变量仍允许非空覆盖；代码未对自定义 `redirect_uri` 端口与 8090 的交叉一致性再加额外校验（遵循最小必要原则，默认 `redirect_uri` 为 8090）。
5. N5 保持 `OWNER_ACCEPTANCE_PENDING`，未改 Owner 字段，未触碰 N6。
