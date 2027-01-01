# A-11 两轮一致性比较报告

## 1. 结果

| 项目 | 状态 |
| --- | --- |
| 两轮一致性 | `NOT_TESTED` |
| 第一轮 Admin REST GET | 未启动（0 次） |
| 第二轮 Admin REST GET | 未启动（0 次） |
| 配置快照差异 | 无可比较数据 |

## 2. 原因

- Token Endpoint POST 唯一一次请求返回 `HTTP_400`；Keycloak 日志记录 `LOGIN_ERROR`、`error="user_not_found"`、`username="wuxiaoxian"`。
- 按停止条件，Token 获取失败后立即停止；未重试、未切换身份、未进入 Admin REST 阶段。
- 因此未读取 Realm、Client、Client Scopes、Scope Mappings、Client Roles 或 Protocol Mappers，无法执行两轮相同对象读取和差异比较。

## 3. 未作推断

- `Full Scope Allowed`：`NOT_VERIFIED`（未读取实际值）。
- Default/Optional Client Scopes：`NOT_VERIFIED`。
- Scope/Role Mappings：`NOT_VERIFIED`。
- Protocol Mappers（含 `dsbit_admin_user_id` Mapper）：`NOT_VERIFIED`。
- 未依据历史文档、警告日志或第一批登录成功结果推断当前配置值。
