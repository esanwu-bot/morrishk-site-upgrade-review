# A-11 Post-Run Integrity Report

## 1. 执行结果

- 状态：`BLOCKED`（Token 获取失败，停止于 Admin REST 之前）
- Keycloak 启动：`PASS`（启动一次，保持运行，PID 47836，127.0.0.1:8081）
- Discovery/JWKS：`PASS`（HTTP 200）
- Token Endpoint POST：`1` 次（授权上限 1），返回 `HTTP_400`，未获得 Token
- Admin REST GET：`0` 次
- 重定向/重试/非白名单请求：`0` / `0` / `0`

## 2. 运行前后状态核对

| 项目 | 执行前/检查时 | 执行后/复核 | 结论 |
| --- | --- | --- | --- |
| 8081 端口 | 启动前无监听 | 启动后 `127.0.0.1:8081` LISTENING，PID 47836 | 已按授权启动一次并保持运行 |
| Keycloak 进程 | 无 | Java 进程 PID 47836 | 未停止、未重启 |
| Keycloak 配置 | 未读取 | 未读取、未修改 | 无配置变更；无法验证配置一致性 |
| 凭据文件 | 未读取内容 | 仅在执行进程内存中读取，未输出/落盘 | 未记录明文 |
| Token | 无 | 未获取；未输出/落盘 | 无 Token 材料留存 |
| 业务仓工作区 | 两处既有 N6-B 未提交变更 | 仍为 `M admin/src/dsbit_admin/admin_oidc.py`、`?? admin/tests/test_n6b_oidc_failure_paths.py` | 未修改、未提交、未推送 |
| N6-B 文件哈希 | 见下 | 见下 | 未变 |
| PostgreSQL | 未连接 | 未连接 | 未执行 SQL 或数据修改 |
| Ds Bit Admin / Morrishk 服务 | 未启动 | 未启动 | 符合禁止项 |
| xgPmSys | 未调用 | 未调用 | 未同步 |
| Git 写操作 | 未执行 | 未执行 | 无 commit/push/PR/Merge |

N6-B 文件 SHA-256（执行前后一致）：

- `admin/src/dsbit_admin/admin_oidc.py`：`d7025fc43d25ae8bb3f8f85135b92b187548a75cc3e4581903fe82eabb32bd06`
- `admin/tests/test_n6b_oidc_failure_paths.py`：`6808c1243615776b70c4e297450cc6e9e9ca33f0f9274d5e0b9b90aa53cffa86`

## 3. 敏感信息与证据完整性

- 未保存、输出或持久化密码、Access Token、Refresh Token、Cookie、TOTP 或 Client Secret。
- 未保存 Keycloak 响应正文；`A11_CONFIG_EVIDENCE_REDACTED.json` 中 `config_evidence` 为 `null`，未将未知配置误报为通过。
- 证据包包含 10 份交付文件；`SHA256SUMS.txt` 覆盖其余 9 份文件，清单自身不纳入计算（详见 `REVIEW_REQUEST.md`）。
- Keycloak 按工单要求保持运行；未执行 A-5～A-10、未执行 xgPmSys 同步。
