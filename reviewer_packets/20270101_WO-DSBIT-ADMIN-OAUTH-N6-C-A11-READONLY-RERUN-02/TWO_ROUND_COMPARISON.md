# A-11 两轮一致性比较报告

## 1. 比较结果

| 项目 | 状态 |
| --- | --- |
| 两轮一致性 | `PASS` |
| 第一轮 Admin REST GET | `23` 次，全部 HTTP 200 |
| 第二轮 Admin REST GET | `23` 次，全部 HTTP 200 |
| 比较对象 | Realm、Client、Default/Optional Scopes、Client Scope Mappings、Client Roles、Client Protocol Mappers、8 个关联 Scope 的 Scope Mappings 与 Protocol Mappers |
| 差异数量 | `0` |
| 配置修改 | 无 |

两轮使用同一 `clientUuid`（`47871549-3b6b-4b4c-b00f-2544bda7ac5e`）与同一组 8 个关联 `scopeId`；第二轮未增加新对象或新端点。

## 2. 比较结果摘要

| 对象 | 两轮结果 |
| --- | --- |
| Realm `dsbit-business-api-local` | 完全一致 |
| Client `dsbit-admin-login`（含 `fullScopeAllowed`） | 完全一致 |
| Default Client Scopes | 完全一致：`acr`、`profile`、`dsbit-admin-login-identity` |
| Optional Client Scopes | 完全一致：`address`、`phone`、`offline_access`、`organization`、`microprofile-jwt` |
| Client 直接 Scope Mappings | 两轮均为空对象（无映射） |
| Client Roles | 两轮均为空列表 |
| Client Protocol Mappers | 两轮均为空列表 |
| 关联 Scope Scope Mappings | 两轮一致；仅 `offline_access` Scope 含 `realmMappings`（realm role `offline_access`），其余为空 |
| 关联 Scope Protocol Mappers | 两轮一致；`acr` 1 个、`profile` 14 个、`dsbit-admin-login-identity` 1 个、`address` 1 个、`phone` 2 个、`offline_access` 0 个、`organization` 1 个、`microprofile-jwt` 2 个 |

## 3. 结论

- `comparison.equal = true`，`diff_paths = []`。
- 两轮读取之间未观察到配置差异；本次未修改任何 Keycloak 配置。
- 两轮一致仅证明读取期间配置稳定，不替代对 `Full Scope Allowed` 与 Optional Scopes 的最小权限风险判断（见 `A11_READONLY_FINDINGS.md`）。
