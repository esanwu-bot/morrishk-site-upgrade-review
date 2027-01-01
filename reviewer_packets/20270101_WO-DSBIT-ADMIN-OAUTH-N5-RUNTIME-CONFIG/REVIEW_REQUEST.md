# 审核请求（REV2 修订版）：Ds Bit Admin N5 运行时配置最小实施

| 字段 | 内容 |
|---|---|
| 请求日期 | 2027-01-01（Asia/Shanghai，REV2 响应 Owner 第二轮 `REQUEST_CHANGES` 更新） |
| 审核包路径 | `reviewer_packets/20270101_WO-DSBIT-ADMIN-OAUTH-N5-RUNTIME-CONFIG/` |
| 审核分支 | `review/20270101-wo-dsbit-admin-oauth-n5-runtime-config` |
| 审核历史链 | `origin/main` ← `6a1199ab1b34b651c21730127fa9937c63802a07`（R0 包）← `893fa12a97e4ea2faa7bbdccb3a3d8bb00488f07`（R1 包）← 本次新审核 commit（普通追加 commit，旧审核历史完整保留） |
| 审核仓库 | `git@github.com:esanwu-bot/morrishk-site-upgrade-review.git`（仅推送审核仓库） |
| N4 基线 commit | `0aa637cc871efad7bb909c7829d7066071d9721a`（已 `OWNER_ACCEPTED_WITH_DISCLOSURE`） |
| N5 历次本地 commit | R0 `2c9b56671b76f9cc396c9ee641df44c9989536ee` → R1 `4180eedc851963f6a7997c92ed7248fa914baeb9` → **R2 `54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`**（业务仓库均未推送） |
| **N5 当前送审业务 commit** | **`54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b`**（父提交 `4180eedc851963f6a7997c92ed7248fa914baeb9`） |
| N5 Owner 状态 | **`OWNER_ACCEPTANCE_PENDING`**（未修改任何 Owner 验收状态或字段） |
| N6 | **`NOT_GRANTED`** |

## REV2 本次只补了哪一处
只改 `pilot_runtime.py` 与新增测试（R1→R2 仅 2 文件，+38 / -6）：
- 在 `build_pilot_admin_settings` 中**分别独立检查显式 `bind_port` 参数和 `DS_PILOT_ADMIN_PORT` 环境变量**：真实模式下只要任一显式值非 `8090` 就抛 `ValueError`（消除了 `bind_port=8090` 掩盖 `env="8095"` 的方向）。
- 其余 R1 校验（Issuer/Client ID 必填非空、真实模式默认 8090、Secret 延迟 503）与 R0 校验（种子隔离、G9 切换、模拟端口覆盖）全部原样保留。

## 快速复核材料索引
- **R2 增量 diff（`4180eed → 54ed51f`，推荐先审）**：`DELIVERY/EVIDENCE/changes/n5_rev2_4180eed_to_54ed51f.diff`
- **REV2 修订说明（含修改后完整端口校验代码片段）**：`DELIVERY/REV2_CHANGELOG.md`
- **N4 → N5(R2) 完整 diff**：`DELIVERY/EVIDENCE/changes/n5_0aa637c_to_54ed51f.diff`
- **实现摘要（R2 汇总版）**：`DELIVERY/REPORTS/N5_IMPLEMENTATION_SUMMARY.md`
- **测试与日志**：`DELIVERY/EVIDENCE/tests/test_n5_runtime_config.py`、42 项 node ID 列表、`42 passed` 日志 `n5_new_tests_r2_run.log`、提交后全量 `317 passed / 13 skipped / 0 failed` 日志 `pytest_admin_n5_r2_committed.log`
- **哈希与状态**：`DELIVERY/00_FILE_MANIFEST.md`、`DELIVERY/GIT_STATE.txt`、双层 `SHA256SUMS.txt` 及 `*_VERIFICATION.txt`

## 强制披露（不变）
- PG 中 `prod_mgr` 真实 `user_id` 尚未确认（未假设 `SEED-PROD_MGR`），PG 用户映射与真实 PG 登录未验证；全程未连接 PG、无真实 PG 联调。
- 本次仅向独立审核仓库推送审核分支更新（普通 push 非强制），未推送业务主仓库，未建 PR、未 Merge、未部署、未连 PG、未改 Keycloak、未改 Owner 验收状态、未处理 N6。
