# A-11 HTTP Request Audit

## 1. Summary

- 生成时间：`2027-01-01T21:49:42+08:00`
- 授权依据：A-11 REV3 / `OWNER_AUTHORIZED`；补执行工单 REV1 授权本地 Keycloak 启动
- 身份分支：`MASTER_BACKUP` / `HIGH_PRIVILEGE_CREDENTIAL_USE`
- 公开 Discovery/JWKS GET：`2` 次（启动后授权验证，均 HTTP 200）
- Token Endpoint POST：`1` 次（授权上限 1；返回 `HTTP_400`，未获得 Token）
- Admin REST GET：`0` 次（Token 获取失败后停止，未进入 Admin REST 阶段）
- 重定向：`0`；自动重试：`0`；非白名单请求：`0`
- 本审计仅记录方法、URL、目标对象、响应状态、字节数和耗时；不记录 Authorization、密码、Token、Cookie、TOTP 或响应正文。

## 2. 请求明细（按发送顺序）

| 序号 | 阶段 | Method | URL | 目标 | 状态 | 字节 | 耗时ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | PREFLIGHT_PUBLIC | GET | `http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration` | 本地 Keycloak Discovery 确认 | 200 | 9030 | N/A |
| 2 | PREFLIGHT_PUBLIC | GET | `http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/certs` | 本地 Keycloak JWKS 确认 | 200 | 3248 | N/A |
| 3 | AUTH | POST | `http://127.0.0.1:8081/realms/master/protocol/openid-connect/token` | master admin token（`admin-cli` Password Grant，username=`wuxiaoxian`） | HTTP_400 | N/A | 526 |

## 3. 请求结果与停止原因

- Token Endpoint POST 仅发送 1 次，返回 `HTTP_400`。
- Keycloak 服务日志记录：`type="LOGIN_ERROR"`、`realmName="master"`、`clientId="admin-cli"`、`error="user_not_found"`、`username="wuxiaoxian"`。
- 按 A-11 REV3 第 9 节及补执行工单停止条件：Token 获取失败 / 管理员用户名与预期不一致，立即停止；未重试、未切换其他用户名或身份分支、未读取其他凭据。
- 未发送任何 Admin REST GET；未进入第一轮/第二轮配置读取。
- 未发送任何 PUT/PATCH/DELETE；未跟随重定向。

## 4. 白名单与敏感信息声明

- 每个请求发送前均校验 HTTP Method、Host=`127.0.0.1:8081`、Realm、REST Path、Request Target。
- 凭据文件仅在执行进程内存中读取，未输出或落盘密码、Access Token、Refresh Token、Cookie 或 TOTP；未保存任何响应正文。
