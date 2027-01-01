> **历史记录**：本文档仅对应 R1（`4180eedc851963f6a7997c92ed7248fa914baeb9`）。当前最新送审版本为 R2（`54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`），请见同目录 `REV2_CHANGELOG.md`。

# N5 Review Packet REV1 修订说明（响应 Owner `REQUEST_CHANGES`）

## 1. 修订对应关系
- 业务基线（N4，不变）：`0aa637cc871efad7bb909c7829d7066071d9721a`
- R0 业务提交（REV1 修订前）：`2c9b56671b76f9cc396c9ee641df44c9989536ee`
- **R1 业务提交（当前送审）**：`4180eedc851963f6a7997c92ed7248fa914baeb9`（父提交即 `2c9b56671b76f9cc396c9ee641df44c9989536ee`，业务分支 `feat/wo-dsbit-readiness-01-n5-runtime-config`，仅本地提交、未推送业务仓库）
- R0 审核提交（保留在审核分支 git 历史中，未 rebase / 未 force push）：`6a1199ab1b34b651c21730127fa9937c63802a07`（位于本包更新审核 commit 的父提交）
- N5 当前 Owner 状态：**`OWNER_ACCEPTANCE_PENDING`**（本次未修改任何 Owner 验收字段或状态）

## 2. Owner 两项问题与代码修正对照
### 问题一：真实 OIDC 模式缺少 Issuer / Client ID 仍使用 `.invalid` 默认值
- 修正位置：`admin/src/dsbit_admin/pilot_runtime.py` 的 `build_pilot_admin_settings`（唯一逻辑改动点，约 +7 行校验）。
- 行为：当 `DS_PILOT_LOCAL_TEST_AUTH_ENABLED` 解析为 `False` 时，若 `DS_PILOT_OIDC_ISSUER` 或 `DS_PILOT_OIDC_CLIENT_ID` 未设置、为空串或纯空白，**立即抛 `ValueError`**（报错文本只含变量名、不回显配置值）；应用根本不再进入 `create_admin_app`。
- 保持不变：`DS_PILOT_OIDC_CLIENT_SECRET_FILE` 仍为非必填，未配置时 `client_secret_file=None` 并保留 Secret 延迟读取与回调 503 行为；模拟模式（`True`）下仍可使用默认 `OidcClientConfig`（含原默认占位值），向后兼容不变。

### 问题二：真实模式允许覆盖端口导致回调端口不一致
- 修正位置：同在 `build_pilot_admin_settings`（约 +2 行校验）。
- 行为：当 `local_test_auth_enabled=False` 时，解析后的端口（无论来自显式 `bind_port=` 参数还是 `DS_PILOT_ADMIN_PORT` 环境变量）若不等于 `8090`，立即抛 `ValueError`。默认仍为 `8090`。
- `run_pilot_admin.py` **未改动**（按 Owner 指定只改 `pilot_runtime.py` 与测试）：
  - 如实披露：`run_pilot_admin.resolve_bind_port(env)` 作为纯辅助函数在单独直接调用时仍会返回 `DS_PILOT_ADMIN_PORT` 指定的值；但 `main()` 启动路径是 `port = resolve_bind_port()` → `app = build_pilot_admin_app(..., bind_port=port)` → `uvicorn.run(...)`，非 8090 端口会在 `build_pilot_admin_app` 内的 `build_pilot_admin_settings` 阶段抛出 `ValueError`，发生在 `PilotPostgresDatabase`/store 构造与 `uvicorn.run` 之前，服务不会被拉起。已有测试 `test_r1_real_mode_non_8090_app_build_fails_before_store_creation` 验证 store 工厂调用次数为 0。
- 模拟模式端口覆盖能力完整保留（`bind_port` 与 `DS_PILOT_ADMIN_PORT` 均照常生效，已有测试覆盖）。

## 3. R1 相对 R0 的业务增量范围
- 仅 2 个文件变动：
  - `admin/src/dsbit_admin/pilot_runtime.py`（+6/-0）
  - `admin/tests/test_n5_runtime_config.py`（+67/-2）
- `app.py`（种子隔离逻辑）、`run_pilot_admin.py`、`auth.py`、`oidc.py`、`admin_oidc.py`、`config.py`、`.env.example` 在 `2c9b566..4180eedc851963f6a7997c92ed7248fa914baeb9` 中 diff 全部为 0。

## 4. 新增测试与回归结果（R1）
- 新增 15 个参数化/独立测试用例，N5 测试文件总计由 23 项增至 **38 项**（`n5_new_tests_collect_only.txt` 列出全部 38 个 node ID）：
  - 真实模式缺 Issuer/Client ID（未给、缺失、空串、纯空白共 7 个用例）→ `build_pilot_admin_settings` 拒绝；
  - 真实模式非 8090 端口（显式 `bind_port=8095/8092`、环境变量 `8095/8092`、参数与环境变量冲突共 5 个用例）→ settings 拒绝；
  - `build_pilot_admin_app` 非 8090 在创建 store 前失败 1 项；
  - 真实模式默认/显式 8090 允许且 Secret 延迟行为不变 1 项；
  - 模拟模式保留 8095/8093 端口覆盖与默认占位配置 1 项；
  - 同时更新原 `test_real_oidc_settings_reads_env_fields` 中“允许 8095”的旧断言为“拒绝 8095、允许 8090”。
- 新测试文件实跑：**`38 passed`**（`n5_new_tests_r1_run.log`）。
- **R1 提交后 HEAD `4180eedc85…` 全量回归**：`313 passed, 13 skipped, 0 failed`（日志 `pytest_admin_n5_r1_committed.log`，3 个 warning 与之前完全相同）。

## 5. 复核方式（增量审阅或全量审阅均可）
- 只看 R1 增量：`DELIVERY/EVIDENCE/changes/n5_rev1_2c9b566_to_4180eed.diff`（及同名 `.patch`）。
- 看 N4 → N5(R1) 全量：`DELIVERY/EVIDENCE/changes/n5_0aa637c_to_4180eed.diff`。
- git bundle：`n5_branch_0aa637c_to_4180eed.bundle` 以 N4 `0aa637cc…` 为前提，包含分支上完整的 `2c9b566` 与 `4180eed` 两个本地提交，`git bundle verify` 通过。
