# 审核请求（REV1 修订版）：Ds Bit Admin N5 运行时配置最小实施

| 字段 | 内容 |
|---|---|
| 请求日期 | 2027-01-01（Asia/Shanghai，REV1 响应 Owner `REQUEST_CHANGES` 更新） |
| 审核包路径 | `reviewer_packets/20270101_WO-DSBIT-ADMIN-OAUTH-N5-RUNTIME-CONFIG/` |
| 审核分支 | `review/20270101-wo-dsbit-admin-oauth-n5-runtime-config`（旧提交 `6a1199ab1b34b651c21730127fa9937c63802a07` 保留在历史中，本包在其上追加新 commit） |
| 审核分支基线 | `origin/main` |
| 审核仓库 | `git@github.com:esanwu-bot/morrishk-site-upgrade-review.git`（仅推送审核仓库） |
| N4 基线 commit | `0aa637cc871efad7bb909c7829d7066071d9721a`（已 `OWNER_ACCEPTED_WITH_DISCLOSURE`） |
| N5 R0 commit | `2c9b56671b76f9cc396c9ee641df44c9989536ee`（已作代码复核，结论 `REQUEST_CHANGES`） |
| **N5 R1 当前送审 commit** | **`4180eedc851963f6a7997c92ed7248fa914baeb9`**（业务本地分支 `feat/wo-dsbit-readiness-01-n5-runtime-config`，业务仓库未推送） |
| N5 Owner 状态 | **`OWNER_ACCEPTANCE_PENDING`**（未修改任何 Owner 验收状态或字段） |
| 包状态 | `N5_REVIEW_PACKET_REV1_FOR_OWNER_CODE_REVIEW` |

## REV1 本次修订只做了什么
针对 Owner `REQUEST_CHANGES` 提出的两个问题，**只改 `pilot_runtime.py` 与新增/更新测试**，新增本地 commit `4180eedc851963f6a7997c92ed7248fa914baeb9`（相对 `2c9b56671b76f9cc396c9ee641df44c9989536ee` 仅 2 文件改动：+73/-2）：
1. **真实模式强制非空 Issuer 与 Client ID**：`DS_PILOT_LOCAL_TEST_AUTH_ENABLED=false` 时缺少（含空串/纯空白）`DS_PILOT_OIDC_ISSUER` 或 `DS_PILOT_OIDC_CLIENT_ID` 即在 `build_pilot_admin_settings` 抛 `ValueError`，不再回退 `.invalid` / `dsbit-admin-local-client` 默认值；`client_secret_file` 延迟读取与缺失 503 不变。
2. **真实模式强制端口 8090**：显式 `bind_port` 或 `DS_PILOT_ADMIN_PORT` 指定非 `8090` 立即抛 `ValueError`；默认仍为 `8090`；模拟模式端口覆盖保持原能力。`run_pilot_admin.py` 未改（`main()` 经 `build_pilot_admin_app` 在 `uvicorn.run` 之前被拒，纯辅助函数行为已在 `REV1_CHANGELOG.md` 如实披露）。

未改动：`app.py` 的种子隔离参数与逻辑、模式开关复用 `local_test_auth_enabled`、Keycloak、PG、其他禁改文件；N5 验收状态仍为 `OWNER_ACCEPTANCE_PENDING`。

## 快速复核材料索引
- **R1 增量 diff（推荐先审，仅 2 文件）**：`DELIVERY/EVIDENCE/changes/n5_rev1_2c9b566_to_4180eed.diff`
- **N4 → N5(R1) 完整 diff**：`DELIVERY/EVIDENCE/changes/n5_0aa637c_to_4180eed.diff`
- **REV1 修订对照与披露**：`DELIVERY/REV1_CHANGELOG.md`
- **更新后实现摘要**：`DELIVERY/REPORTS/N5_IMPLEMENTATION_SUMMARY.md`（含 38 项测试与 `313 passed / 13 skipped / 0 failed` 说明）
- **测试源码与日志**：`DELIVERY/EVIDENCE/tests/test_n5_runtime_config.py`、`DELIVERY/EVIDENCE/logs/`（38 项 node ID 列表、`38 passed` 日志、提交后全量 `313 passed` 日志）
- **哈希与清单**：`DELIVERY/00_FILE_MANIFEST.md`、包根与 `DELIVERY/` 双层 `SHA256SUMS.txt`（含复算校验记录）。

## 强制披露（未变）
- PG 中 `prod_mgr` 真实 `user_id` 尚未确认（未假设 `SEED-PROD_MGR`），PG 用户映射与真实 PG 登录未验证；全程未连接 PG、无真实 PG 联调。
- 本次仅向独立审核仓库推送审核分支更新（普通 push 非强制），未推送业务主仓库，未建 PR、未 Merge、未部署、未连 PG、未改 Keycloak、未改 Owner 验收状态、未处理 N6。
