# A-11 本地 Keycloak 最小权限只读核验结果（补执行）

## 1. 总结论

- 补执行工单：`WO-DSBIT-ADMIN-OAUTH-N6-C-A11-READONLY-RERUN-01` REV1
- 授权依据：A-11 REV3（`OWNER_AUTHORIZED`）+ 补执行 REV1（授权启动本地 Keycloak 一次）
- 执行结果：**`BLOCKED`**
- 关键事实：Keycloak 已按授权成功启动且 Discovery/JWKS 正常；但唯一一次 Token Endpoint POST 返回 `HTTP_400`，Keycloak 日志记录 `LOGIN_ERROR`、`error="user_not_found"`、`username="wuxiaoxian"`。按停止条件立即停止，未重试、未切换用户名或凭据、未发送任何 Admin REST GET。

## 2. 工单要求的分项状态

| 项目 | 状态 | 说明 |
| --- | --- | --- |
| Keycloak 启动 | `PASS` | Keycloak 26.8.4 启动一次成功；127.0.0.1:8081；PID 47836；保持运行 |
| Discovery/JWKS | `PASS` | Discovery 与 JWKS 公开 GET 均 HTTP 200；issuer 正确 |
| Token 获取 | `BLOCKED` | 唯一一次 `admin-cli` Password Grant POST 返回 HTTP 400；`user_not_found` |
| Admin REST GET | `NOT_STARTED` | 0 次；Token 获取失败后停止 |
| 两轮一致性 | `NOT_TESTED` | 未取得配置快照，无法比较 |
| Full Scope Allowed | `NOT_VERIFIED` | 未读取 Client 配置，实际值未知 |
| Mapper | `NOT_VERIFIED` | 未读取 Client/Scope Protocol Mappers |
| A-11 总体 | `BLOCKED` | 未完成配置核验；不得将 Keycloak 启动成功等同于 A-11 通过 |

## 3. A11-01～A11-07 状态

| 编号 | 核验项目 | 状态 | 说明 |
| --- | --- | --- | --- |
| A11-01 | Realm/Client 身份 | `NOT_TESTED` | 未进入 Admin REST；未读取 Realm/Client |
| A11-02 | Full Scope Allowed | `NOT_TESTED` | 未读取实际布尔值 |
| A11-03 | Default/Optional Client Scopes | `NOT_TESTED` | 未读取 |
| A11-04 | Scope/Role Mappings | `NOT_TESTED` | 未读取 |
| A11-05 | Protocol Mappers | `NOT_TESTED` | 未读取 |
| A11-06 | 最小权限判断 | `NOT_VERIFIED` | 无实际配置证据，不作合规或不合规结论 |
| A11-07 | 请求与完整性检查 | `PASS_WITH_DISCLOSURE` | 请求审计确认 Token POST 仅 1 次、无重试/重定向/非白名单请求、Admin GET 0 次；因未读取配置，配置前后一致性无法验证 |

## 4. 停止处理与披露

- 未重试 Token Endpoint POST；未改用其他用户名（例如猜测或替换 `wuxiaoxian`）；未读取其他凭据文件。
- 未执行任何 Keycloak 配置修改；未执行 A-5～A-10。
- 未连接 PostgreSQL；未修改业务代码、配置、Schema、Role、Permission 或 Git；未执行 xgPmSys 同步。
- 未保存或输出密码、Access Token、Refresh Token、Cookie、TOTP 或 Client Secret。
- Keycloak 按工单要求保持运行，未停止、未重启。
- 既有 P0 Admin REST 配置核验继续维持 `NOT_VERIFIED`。

## 5. 后续建议

需 Owner 核实本地 master 管理员用户名与凭据来源（当前 REV3 指定用户名 `wuxiaoxian` 在本机 Keycloak 返回 `user_not_found`），并明确是否重新安排 A-11；本次不自动重试或扩大授权。
