# A-11 只读核验 Preflight Report

## 1. 授权与执行标识

- 关联工单：`WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01` REV4
- 授权单：A-11 本地 Keycloak 最小权限只读核验授权单 REV3
- Owner 决策：`OWNER_AUTHORIZED`
- 身份分支：`MASTER_BACKUP`
- 高权限标记：`HIGH_PRIVILEGE_CREDENTIAL_USE`
- master 管理员用户名：`wuxiaoxian`
- 唯一凭据路径：`E:\workspace\keycloak-local\secrets\admin-password.txt`
- 目标环境：`http://127.0.0.1:8081`，Realm `dsbit-business-api-local`，Client `dsbit-admin-login`
- Preflight 时间：`2027-01-01T21:29:45+08:00`
- 执行结论：**`BLOCKED`（停止条件 §9.2：本地 Keycloak 未运行）**

## 2. 前置条件检查

| 检查项 | 实际结果 | 结论 |
| --- | --- | --- |
| 本地 8081 监听 | `netstat -ano` 对 `:8081` 无任何 LISTENING 记录；`127.0.0.1:8081` 无监听 | 不满足 |
| 本地 Keycloak 进程 | 未发现 Keycloak / Java / kc 相关运行进程 | 不满足 |
| 目标服务身份确认 | 因 127.0.0.1:8081 未监听，无法确认为本地 Keycloak；按授权单第 2、9 节不得继续 | `BLOCKED` |
| 是否自行启动服务 | 未启动、未停止、未重启 Keycloak | 符合禁止项 |
| 凭据文件元数据 | 仅检查文件元数据：存在，大小 32 字节，修改时间 `2027-01-01 08:42:54`；**未读取文件内容** | 未触发凭据读取 |
| Token Endpoint POST | 发送次数：`0` | 未认证 |
| Admin REST GET | 发送次数：`0` | 未读取配置 |
| 任何 HTTP 请求 | 发送次数：`0`（含无凭据探测、重定向、重试） | 无请求 |

## 3. 停止原因与处置

授权单第 9 节第 2 条明确规定：本地 Keycloak 未运行或需要启动服务时立即停止。授权单同时禁止启动、停止或重启 Keycloak。

因此本次在读取 `admin-password.txt` 内容之前即停止：

- 未读取 `admin-password.txt` 明文；
- 未向 Token Endpoint 发送 POST；
- 未向 Admin REST 发送任何 GET；
- 未取得任何 Keycloak 配置证据；
- 未修改任何 Keycloak、数据库、业务代码或 Git 状态；
- 未执行 A-5～A-10；
- 未执行 xgPmSys 同步。

## 4. 结果

- A-11 执行状态：`NOT_STARTED`（因前置条件不满足而停止，记为 `BLOCKED`）
- 所有配置核验项（A11-01～A11-05）：`BLOCKED`
- A11-06 最小权限判断：`NOT_VERIFIED`
- A11-07 请求与完整性检查：`PASS_WITH_DISCLOSURE`（无任何 HTTP 请求；无前后配置快照可比对）
- 既有 P0 Admin REST 配置核验状态：继续维持 `NOT_VERIFIED`

后续需 Owner 确认本地 Keycloak 已恢复运行，并明确指示是否重新执行 A-11；本次不自动重试、不自行启动服务。
