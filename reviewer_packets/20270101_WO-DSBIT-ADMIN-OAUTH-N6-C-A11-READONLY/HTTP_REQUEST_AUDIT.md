# A-11 HTTP Request Audit

## 1. 汇总

| 项目 | 数量/结果 |
| --- | --- |
| Token Endpoint POST | `0` 次（未发送） |
| Admin REST GET | `0` 次（未发送） |
| 任何其他 HTTP 请求 | `0` 次 |
| 重定向 | `0` 次 |
| 自动重试 | `0` 次 |
| 非白名单请求 | `0` 次 |
| 非 GET 管理请求（PUT/PATCH/DELETE） | `0` 次 |
| 是否发送过认证请求 | 否 |
| 是否读取过凭据内容 | 否 |

结论：因 Preflight 发现 `127.0.0.1:8081` 无监听、本地 Keycloak 未运行，按授权单第 9 节第 2 条在发送任何请求前停止。本次实际 HTTP 请求数为 `0`，因此不存在需要列出的实际请求 URL。

## 2. 授权单计划端点（均未发送）

下表仅记录授权单第 4、5 节允许的端点模板，全部标记为 `NOT_SENT`，未解析出任何 `clientUuid` 或 `scopeId`。

| 阶段 | Method | URL 模板 | 状态 |
| --- | --- | --- | --- |
| 认证 | POST | `http://127.0.0.1:8081/realms/master/protocol/openid-connect/token` | `NOT_SENT` |
| Realm | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local` | `NOT_SENT` |
| Client | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients?clientId=dsbit-admin-login` | `NOT_SENT` |
| Default Scopes | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/{clientUuid}/default-client-scopes` | `NOT_SENT` |
| Optional Scopes | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/{clientUuid}/optional-client-scopes` | `NOT_SENT` |
| Client Scope Mappings | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/{clientUuid}/scope-mappings` | `NOT_SENT` |
| Client Roles | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/{clientUuid}/roles` | `NOT_SENT` |
| Client Protocol Mappers | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/{clientUuid}/protocol-mappers/models` | `NOT_SENT` |
| 关联 Scope Mappings | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/{scopeId}/scope-mappings` | `NOT_SENT` |
| 关联 Scope Protocol Mappers | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/{scopeId}/protocol-mappers/models` | `NOT_SENT` |

说明：`{clientUuid}` 与 `{scopeId}` 必须来自前序已授权 GET 的真实返回值；本次未发送任何 GET，因此未取得也不存在任何实际 UUID/ID。

## 3. 五项白名单校验

本次未发送任何请求，因此没有请求通过或绕过五项白名单校验；也未发生重定向跟随或重试。停止前仅执行本地只读检查：端口监听查询、进程列表查询、凭据文件元数据查询。

## 4. 敏感信息声明

本审计文件及本次执行过程未记录、未保存、未输出任何密码、Access Token、Refresh Token、Cookie、TOTP、Client Secret 或其他认证材料。
