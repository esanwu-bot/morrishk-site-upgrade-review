# A-11 补执行 Preflight Report

## 1. 授权与范围

- 补执行工单：`WO-DSBIT-ADMIN-OAUTH-N6-C-A11-READONLY-RERUN-01` REV1（`OWNER_AUTHORIZED`）
- 只读核验依据：A-11 本地 Keycloak 最小权限只读核验授权单 REV3（`OWNER_AUTHORIZED`）
- 身份分支：`MASTER_BACKUP`
- 高权限标记：`HIGH_PRIVILEGE_CREDENTIAL_USE`
- master 管理员用户名：`wuxiaoxian`
- 唯一凭据路径：`E:\workspace\keycloak-local\secrets\admin-password.txt`
- 目标环境：`http://127.0.0.1:8081`，Realm `dsbit-business-api-local`，Client `dsbit-admin-login`

## 2. 启动前检查

- 检查时间：`2027-01-01T21:45:58+08:00`
- 8081 端口：`netstat -ano` 无 `:8081` LISTENING 或连接记录。
- Keycloak 进程：未发现 Java / Keycloak / `kc.bat` 相关运行进程。
- 已有实例判断：不存在已有 Keycloak 实例，允许按工单启动一次。
- 安装目录：`E:\workspace\keycloak-local\keycloak-26.8.4` 存在。
- 启动脚本：实际位置为 `E:\workspace\keycloak-local\keycloak-26.8.4\bin\kc.bat`（7827 字节，标准 Keycloak `bin` 目录布局）。
- 证据目录：`E:\workspace\.scratch\n6c-a11-readonly-rerun-evidence\` 启动前不存在，为本次新建。

## 3. 启动执行说明

- 启动命令按工单参数执行：`start-dev --http-host=127.0.0.1 --http-port=8081 --db=dev-file`。
- 从安装目录调用实际存在的 `bin\kc.bat` 执行上述参数；仅启动一次，未重试。
- 未修改 Keycloak 配置、H2 数据、Realm、Client、Scope、Mapper、Role、用户或 MFA。

## 4. Preflight 结论

- 启动前环境满足工单要求：`PASS`。
- 后续启动与 Discovery/JWKS 验证结果见 `KEYCLOAK_STARTUP_REPORT.md` 与 `DISCOVERY_JWKS_REPORT.md`。
