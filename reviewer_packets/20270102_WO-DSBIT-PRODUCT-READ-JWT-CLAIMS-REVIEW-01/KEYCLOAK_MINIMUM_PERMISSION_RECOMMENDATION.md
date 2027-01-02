# Keycloak 最小权限配置建议（只读建议，未执行修改）

- 关联工单：`WO-DSBIT-PRODUCT-READ-JWT-CLAIMS-REVIEW-01`、`WO-KEYCLOAK-MORRISHK-CLIENT-01`
- 依据：Ds Bit `product.read` v4 源码及冻结合同只读核对（见 `JWT_CLAIMS_REVIEW_REPORT.md`、`JWT_CLAIMS_SOURCE_EVIDENCE.md`）
- 当前状态：仅建议；Phase 1～4 及 P2 均 `NOT_GRANTED`，未修改 Keycloak

## 1. 目标 Client 建议配置

Client ID：`morrishk-product-read-local`（Phase 0 确认当前不存在）

| 配置项 | 建议值 | 依据/说明 |
| --- | --- | --- |
| Realm | `dsbit-business-api-local` | 已确认本地业务 Realm |
| Protocol | `openid-connect` | 已确认 |
| Client Authentication | `ON`（Confidential） | 已确认 |
| `publicClient` | `false` | 机密 Client，使用 `client_secret_basic` |
| `clientAuthenticatorType` | `client-secret` | 对应 `client_secret_basic` |
| `serviceAccountsEnabled` | `true` | Client Credentials 必需 |
| `standardFlowEnabled` | `false` | 本工单不使用 Authorization Code |
| `implicitFlowEnabled` | `false` | 最小权限 |
| `directAccessGrantsEnabled` | `false` | 不使用密码模式 |
| `authorizationServicesEnabled` | `false` | 不使用细粒度授权服务 |
| `fullScopeAllowed` | `false` | 避免把全量角色带入 Token；API 不依赖角色，最小化角色暴露 |
| Client Secret | 由 Phase 3 单独授权生成/交付 | 本建议不包含 Secret；不读取/输出/落盘 |

## 2. Scope 关联建议（关键待决项）

### 2.1 现状

Phase 0 确认 Realm `dsbit-business-api-local` 中：

- 不存在名为 `product.read` 的 Client Scope；
- 存在相近但不同名的 Scope：`product.catalog.read`、`product.document.read`、`product.artifact.read`；
- 不存在 `product.read` 相关 Realm Role。

### 2.2 API 的实际要求

Ds Bit 只检查 Access Token 的 `scope` Claim（空格分隔字符串），要求其中包含完整 token `product.read`：

- 仅创建名为 `product.read` 的 Scope 但不让其进入 Access Token `scope` Claim：**不满足**；
- 仅授予 Role：**不满足**（API 不读取角色）；
- 额外 Scope 不会导致 API 拒绝，但不符合最小权限原则；
- `scope` Claim 为非字符串（如数组）会被拒绝为 401 `invalid_scope_claim`。

### 2.3 建议方案

**方案 A（推荐，最小权限且不触碰共享 Scope）：**

1. Phase 2 获 Owner 明确授权后，创建专用 Client Scope `product.read`：
   - Protocol：`openid-connect`
   - `include.in.token.scope`：`true`（确保 Scope 名进入 Access Token `scope` Claim）
   - 不附加其他不必要 Mapper（Audience Mapper 建议放在 Client 层，见第 3 节）
2. 将 `product.read` 作为 **Default Client Scope** 分配给 `morrishk-product-read-local`；
   - Client Credentials 请求即使不显式传 `scope`，默认 Scope 也会包含在 Token 中；
   - 如需显式请求，可传 `scope=product.read`，但 API 不要求请求参数，只检查最终 Token Claim。
3. 不修改、不改名、不复用 `product.catalog.read`、`product.document.read`、`product.artifact.read`。

**方案 B（如 Owner 不希望创建 Default Scope）：**

- 创建/使用 `product.read` 作为 Optional Client Scope，并在 Client Credentials Token 请求中显式传 `scope=product.read`；
- 风险：请求参数遗漏时 Token 缺少 `product.read`，API 将返回 403(a)；且本工单 API 不检查请求 scope 参数，只检查 Token Claim。

**禁止：**

- 将现有 `product.catalog.read`、`product.document.read`、`product.artifact.read` 改名为 `product.read`；
- 为让 Token 出现 `product.read` 而修改其他 Client 共用的 Scope；
- 给 Client 授予 `realm-admin`、`admin` 等宽泛角色。

> 说明：`include.in.token.scope=true` 是 Keycloak 标准 Client Scope 行为；本工单未实际创建或验证，Phase 2 配置后需只读复核 Scope 属性，并在 P2 授权后用真实 Token 验证 `scope` Claim。

## 3. Audience Mapper 建议

### 3.1 API 校验事实

- API 要求 `aud` 等于 `dsbit-business-api`，或为字符串数组且包含 `dsbit-business-api`；
- 允许额外 Audience，但最小权限建议只添加必要值；
- API 只使用 Access Token；不依赖 ID Token、UserInfo、Introspection。

### 3.2 建议配置

**配置层级：目标 Client 的 Client-level Mapper（推荐）**

理由：该 Client 为单用途 Client；放在 Client 层可避免修改共享 Client Scope 影响其他 Client。若 Owner 后续决定多个 Client 共用 `product.read` Scope，再单独评估是否将 Mapper 上移到专用 Scope。

Mapper 建议：

```json
{
  "name": "product-read-audience",
  "protocol": "openid-connect",
  "protocolMapper": "oidc-audience-mapper",
  "consentRequired": false,
  "config": {
    "included.client.audience": "dsbit-business-api",
    "access.token.claim": "true",
    "id.token.claim": "false",
    "userinfo.token.claim": "false",
    "introspection.token.claim": "false"
  }
}
```

说明：

- `access.token.claim=true`：确保 `dsbit-business-api` 进入 Access Token `aud`；
- 其余 Token 类型关闭：API 不使用，减少暴露；
- 若 Keycloak 仍自动添加其他 Audience（如 `account`），API 会接受包含 `dsbit-business-api` 的数组；但仍应复核 Token，避免不必要 Audience；
- 本建议不修改任何 Keycloak Mapper。

## 4. Roles / Service Account 建议

| 项目 | 建议 |
| --- | --- |
| Realm Role | 不需要；不要授予 `realm-admin`、`admin` 或其他角色 |
| Client Role | 不需要 |
| Service Account Role | 不需要；API 不读取 `realm_access`/`resource_access`/`roles` |
| `fullScopeAllowed` | 建议 `false`；避免全量角色进入 Token |
| 默认角色 | Keycloak 可能给 Service Account 默认角色；API 不读取，但不应额外添加角色 |

**披露**：Ds Bit API 不校验 `azp` 是否等于 `morrishk-product-read-local`，仅要求非空 `azp` 作为 `client_id`。因此最小权限还依赖 Realm 内 Client/Scope 治理；如需 API 层 Client 白名单，属于额外代码变更，需另行授权。

## 5. Ds Bit 侧配置建议

| 环境变量 | 建议值 | 说明 |
| --- | --- | --- |
| `ICPDF_PRODUCT_READ_ISSUER` | `http://127.0.0.1:8081/realms/dsbit-business-api-local` | 必须逐字符匹配；不得带尾随 `/`；代码无规范化 |
| `ICPDF_PRODUCT_READ_HOST` | `127.0.0.1` | 本地服务仅允许 loopback |
| `ICPDF_PRODUCT_READ_PORT` | 默认 `8000` 或 Owner 指定 | 当前未启动服务 |
| `ICPDF_PRODUCT_READ_DATABASE_URL` | 由 P1-B/P2 单独授权提供 | 可能含凭据，当前未读取/未设置 |
| `ICPDF_PRODUCT_READ_AUDIT_LOG` | 由 P1-B/P2 单独授权确认路径 | 当前未设置 |

说明：API 只校验 Access Token 的 `iss`/`aud`/`scope`/时间/`azp`；`grant_type`、`client_secret_basic` 由 Keycloak Client 配置保证，API 不读取请求认证参数。

## 6. 建议的 Phase 2 授权参数（供 Owner 决策）

Phase 1（Client 创建）与 Phase 2（Scope/Mapper/Roles）需分别授权；建议 Owner 在授权中明确：

1. 创建 Client `morrishk-product-read-local`，参数按第 1 节；`fullScopeAllowed=false`；
2. 是否授权创建新的 Client Scope `product.read`，并设为目标 Client 的 Default Scope；
3. 是否授权在目标 Client 上创建第 3 节 Audience Mapper；
4. 确认不授予任何 Realm/Client/Service Account Role；
5. Phase 3 单独授权 Client Secret 的生成/查看/交付方式；
6. Phase 4 只读复核 Client/Scope/Mapper 配置，并核验 `product.read` 与 `aud` 的实际 Token Claim（P2 另授权）。

## 7. 待 Owner 决策/未验证事项

- 当前 `product.read` Client Scope 不存在，必须由 Owner 决定是否创建；本报告未创建。
- 本报告未验证 Keycloak 实际 Token 输出；`scope`/`aud` 的实际 Claim 需 P2 授权后用真实 Token 核验。
- 本报告未验证 Client Secret 或任何凭据；Phase 3 未授权。
- API 无 `azp` 白名单；若需要限制调用 Client，需单独代码变更授权，本工单不做。
- 合同 v4 将 Issuer（Q10c）与 Token 校验方式（Q10d）置于合同之外；本地 Issuer 偏差已由 Owner B-5 接受，不得修改合同或 Realm。
