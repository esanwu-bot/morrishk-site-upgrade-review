# A-11 本地 Keycloak 最小权限只读核验结果（RERUN-02）

## 1. 总结论

- 工单：`WO-DSBIT-ADMIN-OAUTH-N6-C-A11-READONLY-RERUN-02`（`OWNER_AUTHORIZED`）
- 执行结果：**`PASS_WITH_DISCLOSURE`**
- 授权边界：`MASTER_BACKUP` / `HIGH_PRIVILEGE_CREDENTIAL_USE`，用户名 `admin`；仅执行 1 次 Token Endpoint POST 与 A-11 REV3 白名单 GET 两轮读取。
- 请求统计：Token POST `1` 次（HTTP 200）；Admin REST GET `46` 次（R1=23、R2=23，全部 HTTP 200）；重定向/重试/非白名单请求均为 `0`。
- 两轮比较：完全一致（`diff_paths=[]`）。
- 未修改任何 Keycloak 配置；未执行 A-5～A-10；未执行真实用户登录、Token Exchange 或 Logout。

## 2. 分项状态

| 项目 | 状态 |
| --- | --- |
| Keycloak 启动/复用 | 复用运行中实例（PID 47836），未启动/停止/重启 |
| Discovery/JWKS | `PASS`（均 HTTP 200，issuer 正确） |
| Token 获取 | `PASS`（1 次 POST，HTTP 200） |
| Admin REST GET | `PASS`（46 次 GET，全部 200） |
| 两轮一致性 | `PASS`（无差异） |
| Full Scope Allowed | 实际值 `true`（已读取） |
| Protocol Mappers | 已读取（Client 直接为空；8 个关联 Scope 全部读取） |
| A-11 总体 | `PASS_WITH_DISCLOSURE` |
| P0 Admin REST 配置核验 | `PASS_WITH_DISCLOSURE`（配置已实际读取；最小权限风险需 Owner 决策） |

## 3. A11-01～A11-07 结果

| 编号 | 核验项目 | 状态 | 实际证据 |
| --- | --- | --- | --- |
| A11-01 | Realm/Client 身份 | `PASS` | Realm `dsbit-business-api-local`（id `96a4c015-a2cf-42b1-a365-3e72f24fee32`，enabled=true）；Client `dsbit-admin-login` 唯一匹配，UUID `47871549-3b6b-4b4c-b00f-2544bda7ac5e`，enabled=true |
| A11-02 | Full Scope Allowed | `PASS` | 字段存在，实际值为 `true`；仅记录实际值，不据此单独判定漏洞或合规 |
| A11-03 | Default/Optional Scopes | `PASS` | Default：`acr`、`profile`、`dsbit-admin-login-identity`；Optional：`address`、`phone`、`offline_access`、`organization`、`microprofile-jwt` |
| A11-04 | Scope/Role Mappings | `PASS` | Client 直接映射响应为空对象；Client Roles 为空列表；8 个关联 Scope 中仅 `offline_access` Scope 的 `realmMappings` 含 realm role `offline_access`，其余为空 |
| A11-05 | Protocol Mappers | `PASS` | Client 直接 Mapper 为空；`dsbit_admin_user_id` 与 `acr loa level` 位于默认 Scope，配置与冻结契约一致；其余 Scope Mapper 已读取并记录 |
| A11-06 | 最小权限判断 | `PASS_WITH_DISCLOSURE` | 配置证据充分；发现 `Full Scope Allowed=true` 与保留的 Optional Scopes 构成潜在过度授权面；有效 Token 角色影响未通过独立 Token Exchange 验证，不自行修复 |
| A11-07 | 请求与完整性检查 | `PASS` | Token POST 1 次、GET 46 次、重定向/重试/非白名单请求 0；两轮数据完全一致；未修改配置 |

## 4. 关键配置证据

### 4.1 Client 基础配置

- `clientId=dsbit-admin-login`，`enabled=true`，`protocol=openid-connect`
- `publicClient=false`（Confidential），`clientAuthenticatorType=client-secret`
- `standardFlowEnabled=true`；`implicitFlowEnabled=false`；`directAccessGrantsEnabled=false`；`serviceAccountsEnabled=false`
- `redirectUris=["http://127.0.0.1:8090/api/auth/oidc/callback"]`
- `webOrigins=["http://127.0.0.1:8090"]`
- `fullScopeAllowed=true`
- 默认 Scope：`acr`、`profile`、`dsbit-admin-login-identity`
- 可选 Scope：`address`、`phone`、`offline_access`、`organization`、`microprofile-jwt`

### 4.2 身份与 ACR Mapper

- `dsbit-admin-login-identity` Scope（默认）中的 `dsbit_admin_user_id`：
  - `protocolMapper=oidc-usermodel-attribute-mapper`
  - `user.attribute=dsbit_admin_user_id`，`claim.name=dsbit_admin_user_id`
  - `id.token.claim=true`；`access.token.claim=false`；`userinfo.token.claim=false`；`introspection.token.claim=false`
  - `multivalued=false`；`jsonType.label=String`
- `acr` Scope（默认）中的 `acr loa level`：
  - `protocolMapper=oidc-acr-mapper`
  - `id.token.claim=true`、`access.token.claim=true`、`userinfo.token.claim=true`、`introspection.token.claim=true`
- Client 直接 Protocol Mappers 为空列表；上述关键 Mapper 均通过默认 Scope 生效。

### 4.3 关联 Scope 的 Mapper 概览

| Scope | 分配类型 | Mapper 数量与名称 |
| --- | --- | --- |
| `acr` | Default | 1：`acr loa level`（`oidc-acr-mapper`） |
| `profile` | Default | 14：标准 profile 声明 Mapper（`full name`、`family name`、`given name`、`username`、`nickname`、`picture`、`website`、`gender`、`birthdate`、`zoneinfo`、`locale`、`profile`、`updated at` 等） |
| `dsbit-admin-login-identity` | Default | 1：`dsbit_admin_user_id` |
| `address` | Optional | 1：`address`（`oidc-address-mapper`） |
| `phone` | Optional | 2：`phone number`、`phone number verified` |
| `offline_access` | Optional | 0 |
| `organization` | Optional | 1：`organization`（`oidc-organization-membership-mapper`） |
| `microprofile-jwt` | Optional | 2：`groups`（`oidc-usermodel-realm-role-mapper`）、`upn` |

### 4.4 Scope / Role 映射

- Client 直接 `scope-mappings`：响应为空对象，无直接 Realm/Client 映射。
- Client Roles：空列表。
- 关联 Scope 中仅 `offline_access` 的 `realmMappings` 包含 realm role `offline_access`（非 composite、非 clientRole）；其余 Scope 的 `scope-mappings` 响应为空对象。

## 5. A11-06 最小权限风险判断

1. **`Full Scope Allowed=true`**：Keycloak 日志中的 deprecated 警告对应此开关实际启用。该配置可能使签发给本 Client 的 Token 包含用户的完整有效 Realm/Client 角色，而不是仅限显式 Scope 映射。本次未读取用户角色分配，也未通过独立 Token Exchange 验证实际 Token 角色内容（A-5 未授权），因此不能直接认定存在可利用漏洞，也不能认定最小权限合规。
2. **保留的 Optional Client Scopes**：`address`、`phone`、`offline_access`、`organization`、`microprofile-jwt` 均仍关联在 Client 上。当前 Admin 应用代码的授权请求配置为 `scope=("openid", "profile")`，不会主动请求这些 Optional Scopes；但配置层面允许在授权请求携带这些 Scope 时生效，其中 `offline_access` 关联 `offline_access` Realm Role，`microprofile-jwt` 含 `groups` 角色映射，`organization` 含组织成员映射。实际通过其他授权请求携带 Optional Scopes 时的 Token 行为未验证。
3. **默认 Scope 与关键 Mapper**：`acr`、`profile`、`dsbit-admin-login-identity` 与既有 N4 契约一致；`dsbit_admin_user_id` 与 `acr loa level` 配置符合契约要求；Client 无直接角色/映射/Mapper。
4. **建议**：由 Owner 评估是否需要后续最小化配置（例如关闭 `Full Scope Allowed`、移除非必要 Optional Scopes）。本次按授权不执行任何修复或配置修改。

## 6. 边界与披露

- 未修改 Keycloak 配置、Realm、Client、Scope、Mapper、Role、用户、MFA；未执行 A-5～A-10。
- 未连接 PostgreSQL；未修改业务代码、配置、Schema、Role、Permission 或 Git；未执行 xgPmSys 同步。
- 未保存或输出密码、Access Token、Refresh Token、Cookie、TOTP 或 Client Secret；Token 仅内存使用。
- Keycloak 保持运行，未停止/重启。
- 本报告仅代表 A-11 配置只读核验结果，不构成 Owner 验收决定。
