# 审核请求：Ds Bit Admin N5 运行时配置最小实施

| 字段 | 内容 |
|---|---|
| 请求日期 | 2027-01-01（Asia/Shanghai） |
| 任务标识 | Ds Bit Admin OAuth N5（本地运行时认证模式切换与配置装配最小实施） |
| 审核包路径 | `reviewer_packets/20270101_WO-DSBIT-ADMIN-OAUTH-N5-RUNTIME-CONFIG/` |
| 审核分支 | `review/20270101-wo-dsbit-admin-oauth-n5-runtime-config` |
| 审核分支基线 | `acab0473d64dd5a4e9eac621625e04de16924584`（`origin/main`） |
| 审核仓库 | `git@github.com:esanwu-bot/morrishk-site-upgrade-review.git`（仅推送审核仓库） |
| N4 基线 commit | `0aa637cc871efad7bb909c7829d7066071d9721a`（Owner 已 `OWNER_ACCEPTED_WITH_DISCLOSURE`） |
| N5 本地 commit | `2c9b56671b76f9cc396c9ee641df44c9989536ee`（分支 `feat/wo-dsbit-readiness-01-n5-runtime-config`，业务仓库未推送） |
| N5 Owner 状态 | **`OWNER_ACCEPTANCE_PENDING`**（保持至 Owner 复核后正式决定） |
| 包状态 | `N5_REVIEW_PACKET_FOR_OWNER_CODE_REVIEW` |

## 审核范围（严格限定）
1. N5 commit `2c9b56671b76f9cc396c9ee641df44c9989536ee`（仅本地提交 `2c9b566`）。
2. 相对 N4 基线 `0aa637cc871efad7bb909c7829d7066071d9721a` 的完整 diff（4 个文件，+376/-10；无任何越界文件改动）。
3. 23 项新增测试源码、收集清单与测试结果，以及提交后全量回归 `298 passed / 13 skipped / 0 failed` 原始日志。
4. 文件变更清单、git blob 与文件字节 SHA-256、审核包内文件 SHA-256 清单与复算记录、业务与审核 worktree 的 git 状态。
5. 披露：**PG 中 `prod_mgr` 实际 `user_id` 尚未确认（未假设为 `SEED-PROD_MGR`），PG 用户映射与真实 PG 登录未验证；按 B4 全程未连接 PG、未执行真实 PG 联调。**

## 建议 Owner 重点复核点（对应 Owner 指定关注点）
1. **种子写入隔离**：`app.py` 的 `seed_test_users` 默认 `True` 是否保持既有行为；真实 OIDC Pilot（`pilot_runtime.py` 中 `seed_test_users=settings.local_test_auth_enabled`）是否确实关闭种子写入；登录期 G1 是否不创建用户。
2. **认证模式切换**：`DS_PILOT_LOCAL_TEST_AUTH_ENABLED` 默认 `true` 的向后兼容、布尔解析严格性、`local_test_auth_enabled` 复用是否符合 G9（未引入 `auth_mode`）；`pilot_auth_mode` 与启动横幅是否与实际一致。
3. **端口与 Redirect URI**：B2 决策 `8090` 默认值（模拟 `8092`）与默认 `redirect_uri`/`post_logout_redirect_uri` 是否匹配 Keycloak 已注册的 `http://127.0.0.1:8090/api/auth/oidc/callback`；`DS_PILOT_ADMIN_PORT` 覆盖但不同步改 `DS_PILOT_OIDC_REDIRECT_URI` 的已知边界披露是否接受。
4. **测试覆盖是否充分、是否有越界改动**：4 个变更文件是否均在授权清单内（`auth.py`/`oidc.py`/`admin_oidc.py`/`config.py`/`.env.example` 均为 0 改动），测试是否无 PG 连接与 Secret 值泄露。

## 交付材料索引
- `DELIVERY/WORK_ORDER.md`：Owner N5 授权范围与 B1–B4 决策摘要；
- `DELIVERY/00_FILE_MANIFEST.md`：相对 N4 的文件变更清单、逐文件 SHA-256、diff/bundle 说明与包哈希规则；
- `DELIVERY/GIT_STATE.txt`：业务 worktree 与审核 worktree 状态、保护文件 0 改动核对；
- `DELIVERY/COMMANDS_AND_EXIT_CODES.txt`：执行命令与退出码；
- `DELIVERY/REPORTS/N5_IMPLEMENTATION_SUMMARY.md`：实现细节、测试覆盖、5 项强制披露；
- `DELIVERY/EVIDENCE/changes/`：完整 diff、`format-patch`、git bundle（含 verify 输出）、`changed_files.json`；
- `DELIVERY/EVIDENCE/tests/test_n5_runtime_config.py`：23 项测试完整源码（SHA-256 与 git 提交内一致）；
- `DELIVERY/EVIDENCE/logs/`：新增测试收集 ID（23 项）、新增测试运行日志、提交后全量回归原始日志；
- `SHA256SUMS.txt`（包根）与 `DELIVERY/SHA256SUMS.txt` 及各自 `*_VERIFICATION.txt`。

## 边界声明
- 本次仅向独立审核仓库 `morrishk-site-upgrade-review` 推送本审核分支，**未推送业务主仓库**，未 Merge、未部署、未连接 PG、未改 Keycloak，未修改 Owner 验收状态，未处理 N6。
