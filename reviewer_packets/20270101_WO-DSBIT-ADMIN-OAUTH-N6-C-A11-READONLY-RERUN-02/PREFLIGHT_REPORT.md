# A-11 RERUN-02 Preflight Report

## 1. 授权与目标

- 工单：`WO-DSBIT-ADMIN-OAUTH-N6-C-A11-READONLY-RERUN-02`（`OWNER_AUTHORIZED`）
- 只读核验依据：A-11 REV3（`OWNER_AUTHORIZED`）
- 身份分支：`MASTER_BACKUP`
- 高权限标记：`HIGH_PRIVILEGE_CREDENTIAL_USE`
- Master 管理员用户名：`admin`（Owner 已纠正）
- Token Client：`admin-cli`
- Grant Type：Password Grant
- 凭据路径：`E:\workspace\keycloak-local\secrets\admin-password.txt`
- Token Endpoint：`http://127.0.0.1:8081/realms/master/protocol/openid-connect/token`
- 目标环境：`http://127.0.0.1:8081`，Realm `dsbit-business-api-local`，Client `dsbit-admin-login`

## 2. 执行前检查

- 检查时间：`2027-01-01T22:02:26+08:00`
- 8081 端口：`127.0.0.1:8081` 处于 LISTENING，PID `47836`。
- Keycloak 进程：`java.exe` PID `47836` 运行中。
- 处理方式：按工单直接复用现有 Keycloak，不重复启动；本次未启动、停止或重启服务。
- Discovery/JWKS：已执行公开只读 GET，均 HTTP 200，issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api-local`，详见 `DISCOVERY_JWKS_REPORT.md`。
- 凭据文件：仅在执行进程内存中读取；单行 UTF-8，仅移除末尾 CR/LF；未输出密码，未读取其他凭据文件。
- 证据目录：`E:\workspace\.scratch\n6c-a11-readonly-rerun02-evidence\` 为本次新建。

## 3. 结论

- Preflight：`PASS`，满足继续执行 Token 获取与白名单 Admin REST GET 的前置条件。
- 未修改任何 Keycloak 配置或数据。
