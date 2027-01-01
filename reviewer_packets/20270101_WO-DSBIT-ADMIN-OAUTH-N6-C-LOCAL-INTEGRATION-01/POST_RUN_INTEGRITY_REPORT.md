# POST_RUN_INTEGRITY_REPORT — WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01 工单 REV4

| 项目 | 结果 |
|---|---|
| 收尾时间（Asia/Shanghai） | 2027-01-01 20:03 左右（以命令实测为准） |
| Admin 收尾 | 已停止本工单启动的 Admin 进程 PID 3520；`127.0.0.1:8090` 无 LISTENING；未停止其他进程 |
| Keycloak 收尾 | 按 REV4 P5 保持运行；java PID 12920 仍在运行；`127.0.0.1:8081` LISTENING |
| PostgreSQL 收尾 | 未停止、未重启、未修改服务状态；PID 4948 仍在监听 `127.0.0.1:5432` 与 `[::1]:5432` |
| 其他端口 | 8092、8000 未监听（未操作 xgPmSys） |
| 服务启动次数 | Keycloak 启动 1 次（未重试、未换参数）；Admin 启动 1 次并已停止 |

## 1. Git 与 N6-B 文件完整性

| 检查项 | 收尾实测 | 是否与基线一致 |
|---|---|---|
| worktree | `E:\workspace\.scratch\dsbit-readiness-01-admin` | 是 |
| HEAD | `54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b` | 是 |
| 分支 | `feat/wo-dsbit-readiness-01-n5-runtime-config` | 是 |
| `git status --short` | ` M admin/src/dsbit_admin/admin_oidc.py`；`?? admin/tests/test_n6b_oidc_failure_paths.py` | 是（仅 N6-B 两文件，未变化） |
| `git diff --stat` | `admin_oidc.py`：28 insertions(+), 18 deletions(-) | 是 |
| `admin_oidc.py` SHA-256 | `d7025fc43d25ae8bb3f8f85135b92b187548a75cc3e4581903fe82eabb32bd06` | 是（与 REV4 记录一致） |
| `test_n6b_oidc_failure_paths.py` SHA-256 | `6808c1243615776b70c4e297450cc6e9e9ca33f0f9274d5e0b9b90aa53cffa86` | 是（与 REV4 记录一致） |
| 业务仓 Git 写操作 | A-1～A-4 联调期间及收尾均未在业务仓执行 add/commit/push/PR/merge/分支操作 | 是 |

## 2. 未授权变更核对

| 类别 | 结果 |
|---|---|
| 业务代码 / 认证代码 / 测试代码 / 项目配置 | 未修改；`.env` 未创建/修改；临时脚本仅在 `E:\workspace\.scratch\n6c-evidence\` |
| 数据库 Schema / 迁移 / 角色 / 权限 / GRANT | 未修改；仅应用正常路径追加 5 行审计；只读查询在只读事务中执行 |
| Keycloak Client / Realm / 用户 / 角色 / Mapper / MFA / 属性 | 未修改；未使用 Admin REST；未读取管理员凭据；未读取 `admin-password.txt` |
| 凭据读取 | 仅 BFF 按路径读取 Client Secret；测试进程仅内存读取 `n4-test-user.txt` 的 `prod_mgr` 密码/TOTP 材料；未打印/落盘/写入证据 |
| 业务仓 Git 写操作 | 未执行；A-1～A-4 联调期间及收尾均未修改业务工作区/未执行 Git add/commit/push/PR/merge |
| 审核仓推送（联调结束后独立交付操作） | 已按 Owner 指示执行：原始执行证据包推送至审核仓分支 `review/20270101-wo-dsbit-admin-oauth-n6-c-local-integration-01-rev4`，Commit `30ccf4117da3ea1eae90f1faf1f06e793891f8d4`（父 `f6ccd70892af9582d29fd3906cec8a2e28d79aee`）；本 REV1 文档一致性修订追加新 Commit，不重写原始证据提交；仅审核仓，业务主仓未动，无 PR/Merge |
| xgPmSys / PM 同步 | 未执行 |
| 生产环境 | 未访问 |
| A-5～A-11 | 均未执行（A-5/A-6/A-7/A-8/A-9/A-10/A-11 保持 `NOT_GRANTED`） |

## 3. 服务与数据状态说明

- **Keycloak**：按 REV4 A-1/收尾要求保持运行；启动时使用既有 H2 数据目录与既有配置，未删除/重建/迁移/清理；Keycloak 运行期间按正常行为写入登录事件/会话/OTP 状态等运行数据（属于服务正常运行，不是本工单修改配置或资源）。未使用 Admin REST 复核配置，P0 Admin REST 配置核验为 `NOT_VERIFIED`（A-11 未授权）。Keycloak 日志出现 client `dsbit-admin-login` 的 `Full scope allowed` 开关已启用运行警告；本轮未通过 Admin REST 检查其完整 Scope 配置，也未修改该开关，不能仅凭登录成功认定 Client Scope 符合最小权限要求。
- **Admin**：已停止；进程内存会话随之清除，无残留 Admin 服务进程；未影响其他进程。
- **PostgreSQL**：服务保持运行；仅 `audit_events` 追加 5 行（359→364）；`prod_mgr` 行仍为 `user_id=SEED-PROD_MGR`、`active=true`、`roles=[R2]`；未执行任何 DML/DDL/权限变更（应用审计 INSERT 除外，且属于 A-4 授权范围）。
- **网络**：本轮所有 OIDC/Admin 请求均限于 `127.0.0.1:8081` 与 `127.0.0.1:8090`；未访问外部网络。

## 4. 临时脚本与日志处理

| 文件 | 处理 |
|---|---|
| `start_keycloak_once.ps1` | 保留（仅含 Keycloak 启动命令与日志重定向，无凭据） |
| `scripts/run_admin_8090.py` | 保留（仅进程环境注入与真实模式启动包装，无凭据值；Secret 仅以路径传入） |
| `scripts/a1_public_check.py` | 保留 |
| `scripts/admin_health_check.py` | 保留 |
| `scripts/pg_readonly_check.py` | 保留 |
| `scripts/run_http_integration.py` | 保留（仅内存读取测试身份材料，未写入证据；无凭据值） |
| `scripts/run_c08_logout.py` | 保留（同上） |
| `scripts/audit_readback.py` | 保留 |
| `scripts/scan_evidence.py` | 保留（凭据/令牌泄露扫描脚本） |
| `scripts/inspect_test_user_format.py` | 保留（仅输出字段名/长度，不输出值） |
| `scripts/debug_otp_form.py`、`scripts/explore_login_flow.py` | 保留（调试脚本，仅输出脱敏结构；中间 JSON 已从证据目录清理） |
| `evidence/keycloak-startup.log` | 保留；启动日志，已纳入泄露扫描，无凭据 |
| `evidence/admin-8090.log` | 保留；仅启动/运行日志（access_log 关闭），已纳入泄露扫描，无凭据 |

## 5. 证据包完整性

- 证据目录：`E:\workspace\.scratch\n6c-evidence\`
- 交付报告：`PREFLIGHT_REPORT.md`、`A1_A4_EXECUTION_LOG.md`、`C01_C09_VALIDATION_MATRIX.md`、`OIDC_INTEGRATION_EVIDENCE.md`、`AUDIT_WRITE_READBACK.md`、`POST_RUN_INTEGRITY_REPORT.md`、`FINAL_REPORT.md`
- 机器可读证据：`evidence/*.json`、`evidence/*.log`
- 哈希清单：`SHA256SUMS.txt`（覆盖上述报告与 evidence 文件；REV1 已更新受影响文件哈希）
- 审核包推送：本地证据包与审核仓包目录内容一致；原始执行提交 `30ccf4117da3ea1eae90f1faf1f06e793891f8d4` 保留为历史基线，REV1 仅追加文档一致性修订与哈希更新，未重新执行联调
- 泄露扫描：已检查证据目录文件不包含测试密码、TOTP Secret、Bearer token、login_ticket 值、AUTH_SESSION_ID/KEYCLOAK_IDENTITY/KEYCLOAK_SESSION Cookie 值或 access_token JSON 值；扫描脚本自身包含正则模式字符串，不属于实际泄露。
- 未将 Client Secret 内容交给测试进程，也未在证据中保存任何凭据原值。
