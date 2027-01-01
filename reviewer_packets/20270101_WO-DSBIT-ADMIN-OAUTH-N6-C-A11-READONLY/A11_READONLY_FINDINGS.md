# A-11 本地 Keycloak 最小权限只读核验结果

## 1. 总结论

- 执行状态：`BLOCKED`
- 停止条件：授权单 REV3 第 9 节第 2 条——本地 Keycloak 未运行（`127.0.0.1:8081` 无监听），且授权禁止自行启动/停止/重启 Keycloak。
- 本次未读取 `admin-password.txt` 内容，未发送 Token Endpoint POST，未发送任何 Admin REST GET，未取得任何 Keycloak 配置数据。
- 因此不能对 `Full scope allowed`、Client Scope、Role Mapping、Protocol Mapper 或最小权限状态作出判断；既有 P0 Admin REST 配置核验继续维持 `NOT_VERIFIED`。

## 2. 核验项结果

| 编号 | 核验项目 | 状态 | 说明 |
| --- | --- | --- | --- |
| A11-01 | 目标 Realm/Client 身份 | `BLOCKED` | 8081 无监听，无法连接本地 Keycloak；未发送任何 GET，未读取 Realm/Client |
| A11-02 | Full Scope Allowed | `BLOCKED` | 未取得 Client 配置，实际布尔值未知，不能确认警告对应配置 |
| A11-03 | Default/Optional Client Scopes | `BLOCKED` | 未读取 Client 关联 Scope |
| A11-04 | Scope/Role Mappings | `BLOCKED` | 未读取 Client 直接或关联 Scope 的映射 |
| A11-05 | Protocol Mappers | `BLOCKED` | 未读取 Client 或关联 Scope 的 Mapper |
| A11-06 | 最小权限判断 | `NOT_VERIFIED` | 缺少任何实际配置证据，无法对照冻结契约作出判断，不标记 PASS/FAIL |
| A11-07 | 请求与完整性检查 | `PASS_WITH_DISCLOSURE` | 已确认 HTTP 请求数为 0（无 Token POST、无 GET、无重定向、无重试、无非白名单请求）；因未取得配置快照，前后配置差异比较无法执行 |

## 3. 对照冻结契约的说明

- 既有设计/契约资料显示 `dsbit-admin-login` 为 Confidential Client，默认 Client Scopes 与 `dsbit_admin_user_id` / `acr` Mapper 有既定设计；但本次未读取当前实际配置，不能以历史文档或登录成功推定当前配置符合最小权限。
- `Full scope allowed=true` 本身不等于可利用漏洞；本次也未取得该字段实际值，因此不对其作任何安全结论。
- 未执行任何配置修改或修复建议。

## 4. 边界与未执行项

- 未读取 `E:\workspace\keycloak-local\secrets\admin-password.txt` 内容（仅元数据：存在、32 字节、mtime `2027-01-01 08:42:54`）。
- 未访问 `http://127.0.0.1:8081` 或任何其他 HTTP 端点。
- 未启动/停止/重启 Keycloak、Admin、PostgreSQL。
- 未执行 A-5～A-10；未修改数据库、业务代码、配置或 Git；未执行 xgPmSys 同步。
- 未保存密码、Token、Cookie、TOTP 或 Client Secret。

## 5. 建议下一步

需 Owner 手动恢复本地 Keycloak 运行（或明确允许启动方式）后，明确指示是否重新执行 A-11。本次不自动重试、不自动启动服务，也不扩大权限或改用其他身份。
