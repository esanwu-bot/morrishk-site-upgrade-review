# A-11 Post-Run Integrity Report

## 1. 执行结果

- 状态：`BLOCKED`（Preflight 阶段停止）
- 停止原因：本地 Keycloak `127.0.0.1:8081` 无监听，未发现 Keycloak/Java 进程；按 REV3 第 9 节第 2 条停止，禁止自行启动服务。
- HTTP 请求：`0`（Token POST 0 次、Admin REST GET 0 次、其他请求 0 次、重定向 0 次、重试 0 次）。

## 2. 运行前后可观察状态

| 项目 | 执行前/检查时 | 执行后/复核 | 结论 |
| --- | --- | --- | --- |
| 8081 端口监听 | 无 `:8081` LISTENING | 复核仍无 `:8081` 监听 | 未由本次操作改变 |
| Keycloak 进程 | 未发现 | 未发现 | 未启动/停止/重启 |
| 凭据文件内容 | 未读取 | 未读取 | 仅读取元数据（存在、32 字节、mtime `2027-01-01 08:42:54`） |
| Keycloak 配置 | 未取得快照 | 未取得快照 | 未读未改；配置一致性无法验证 |
| 业务仓工作区 | 两处既有 N6-B 未提交变更 | 仍为 `M admin/src/dsbit_admin/admin_oidc.py`、`?? admin/tests/test_n6b_oidc_failure_paths.py` | 未修改、未提交、未推送 |
| N6-B 文件哈希 | 见下 | 见下 | 未变 |
| PostgreSQL | 未连接 | 未连接 | 未修改 |
| xgPmSys | 未调用 | 未调用 | 未同步 |
| Git 写操作 | 未执行 | 未执行 | 无提交/推送/PR/Merge |

N6-B 文件 SHA-256（执行前后一致）：

- `admin/src/dsbit_admin/admin_oidc.py`：`d7025fc43d25ae8bb3f8f85135b92b187548a75cc3e4581903fe82eabb32bd06`
- `admin/tests/test_n6b_oidc_failure_paths.py`：`6808c1243615776b70c4e297450cc6e9e9ca33f0f9274d5e0b9b90aa53cffa86`

## 3. 敏感信息与证据完整性

- 未保存、输出或持久化密码、Access Token、Refresh Token、Cookie、TOTP 或 Client Secret。
- 本证据包仅包含脱敏元数据、请求审计和状态说明。
- 未执行 A-5～A-10；未修改 Keycloak、数据库、业务代码、应用配置、角色权限或 Git 状态。
- 未执行 xgPmSys 同步。

## 4. 复核结论

本次执行严格遵守授权单 REV3 的停止条件，在触发“本地 Keycloak 未运行”后立即停止，没有尝试启动服务、读取凭据内容或扩大权限。A-11 当前结论为 `BLOCKED`，既有 P0 Admin REST 配置核验维持 `NOT_VERIFIED`。
