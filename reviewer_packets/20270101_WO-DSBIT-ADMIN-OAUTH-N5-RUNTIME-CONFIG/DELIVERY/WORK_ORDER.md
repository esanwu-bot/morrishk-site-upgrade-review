# N5 最小本地实施授权与 Owner 决定摘要

- Owner 决定：`OWNER_AUTHORIZED`（N4 已被 Owner 正式验收为 `OWNER_ACCEPTED_WITH_DISCLOSURE`）。
- 授权文件变更范围：
  1. `pilot_runtime.py`：读取 `DS_PILOT_LOCAL_TEST_AUTH_ENABLED` 与 OIDC Issuer / Client ID / Redirect URI / Client Secret File 路径；默认仍为模拟认证保持向后兼容；按实际模式设置 `pilot_auth_mode`。
  2. `app.py`：增加 `seed_test_users: bool = True` 参数；默认行为不变；真实 OIDC Pilot 显式传 `False`；真实 OIDC 模式构建时不调用种子用户写入逻辑。
  3. `run_pilot_admin.py`：启动横幅按实际认证模式动态显示；不增加 `.env` 自动加载。
  4. 新增 `tests/test_n5_runtime_config.py`：默认兼容、模拟/真实切换、真实模式不写种子用户、非法 Issuer 与 Secret 缺失行为；仅用 fake/in-memory store，不连接 PG。
- Owner 四项决策：
  - B1：`seed_test_users` 开关方案，真实 OIDC 禁止启动种子写入；
  - B2：使用 `127.0.0.1:8090`，复用现有 Keycloak Redirect URI；
  - B3：仅外部环境变量注入，不实现 `.env` 加载；
  - B4：不连接 PostgreSQL，不执行 PG 写入或真实 PG 联调。
- 严格禁止：改 Keycloak/Realm/Client/用户/Flow/MFA、读取或输出 Secret 值、连接/修改 PG、启停服务、修改 `auth.py`/`oidc.py`/`admin_oidc.py`、开展 N6、Push/PR/Merge/部署。
- 本次补充交付授权：将 N5 review packet 提交到独立审核仓库（只推送审核仓库，不推送业务主仓库；不 Merge、不部署、不连 PG、不改 Keycloak、不修改 Owner 验收状态、不顺带 N6）。N5 在 Owner 正式决定前保持 `OWNER_ACCEPTANCE_PENDING`。
