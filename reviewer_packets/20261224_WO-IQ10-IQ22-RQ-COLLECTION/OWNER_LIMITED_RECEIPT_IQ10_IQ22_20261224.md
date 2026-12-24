# Owner 有限签署回执 — IQ-10 / IQ-22

- **决定性质：** Owner 技术决策确认及未决事项披露（不是运维/安全责任方专业确认，不替代其独立书面证据）
- **确认人：** `wuxiaoxian`（Owner / 决策人）
- **确认日期：** 2026-12-24（Asia/Shanghai）
- **对应工单：** `WO-IQ10-IQ22-RQ-COLLECTION`（`OWNER_ACCEPTED`，基线 `e6fa7b9`）
- **回执状态：** `RECORDED`；未据此将任何项目标记为运维/安全 `CONFIRMED`

## 1. 逐项回复

### IQ-10：域名、DNS 与 TLS

| 编号 | Owner 回复 | 说明 |
|---|---|---|
| IQ10-01 | `UNABLE_TO_CONFIRM` | 域名规划基础为 `0668xgwl.com`，但实际域名控制权、DNS 管理权限及 DNS 管理责任方尚待运维书面确认；责任方待确认 |
| IQ10-02 | `CONFIRMED_TECHNICAL` | Owner 确认生产主机名 `api-dsbit.0668xgwl.com`、`auth-dsbit.0668xgwl.com`，issuer 为 `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api`；此为技术决策，不代表 DNS/TLS 已配置 |
| IQ10-03 | `CONFIRMED_TECHNICAL` | Owner 确认预发主机名 `staging.api-dsbit.0668xgwl.com`、`staging.auth-dsbit.0668xgwl.com`，issuer 为 `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api`；此为技术决策，不代表 DNS/TLS 已配置 |
| IQ10-04 | `CONFIRMED_TECHNICAL` | 本地仅使用 `http://localhost:8000` 与 `http://localhost:8080/realms/dsbit-business-api`，不用于生产/预发 |
| IQ10-05 | `CONFIRMED_TECHNICAL` | 不复用 G0 `dsb.0668xgwl.com`，不做别名或重定向 |
| IQ10-06 | `REQUIRES_MODIFICATION` / 部分确认 | Owner 已确认生产、预发、本地分别采用独立 Keycloak 实例、独立认证数据库、独立客户端与签名密钥；实际部署位置和拓扑说明尚未取得，不确认已部署或已具备部署条件 |
| IQ10-07 | `UNABLE_TO_CONFIRM` | TLS 证书签发、续期及私钥保管责任方待运维/安全书面确认；生产/预发强制 HTTPS 是已确认的技术要求 |

### IQ-22：网络访问路径

| 编号 | Owner 回复 | 说明 |
|---|---|---|
| IQ22-01 | `UNABLE_TO_CONFIRM` | 选项 A（公网 HTTPS + IP 白名单 + 限流）尚未获得运维/安全书面确认 |
| IQ22-02 | `UNABLE_TO_CONFIRM` | 白名单源 IP/CIDR 待实际网络责任方核实，不填写未经验证的地址 |
| IQ22-03 | `UNABLE_TO_CONFIRM` | 白名单维护责任方及变更申请、审批、实施、验证流程待书面确认 |
| IQ22-04 | `UNABLE_TO_CONFIRM` | 网络访问限制及限流机制责任方、机制与变更流程待书面确认；具体限流配额仍属 Q12 未决项 |
| IQ22-05 | `UNABLE_TO_CONFIRM` | 网络访问限制、白名单与限流的安全责任方待书面确认 |
| IQ22-06 | `UNABLE_TO_CONFIRM` | B（专线/VPN）与 C（同机内网）尚未正式排除 |
| IQ22-07 | `UNABLE_TO_CONFIRM` | 入口、白名单拒绝、限流及证书状态监控、日志和核验责任方待书面确认 |

## 2. 签署范围说明

- 本回执是 Owner 对既有技术决策的确认，不构成运维或安全责任方的专业确认，也不替代其独立书面证据；
- 本次不声明“1–14 全部确认”；
- IQ-10、IQ-22 继续保持 `OPEN`；未取得有效原始证据的项目继续保持 `PENDING_CONFIRMATION`；
- Q10c 技术建议值的 Owner 决定不因本回执自动转为 `EFFECTIVE`；
- 本回执中的“无法确认”是 Owner 不以运维/安全责任方身份代为确认，不视为责任方最终拒绝确认，也不改变运维/安全待确认状态。

## 3. 授权边界

本回执不授权：

- WP-02 真实认证源码实施；
- Keycloak 部署、数据库创建、客户端或凭据创建；
- JWT 签名密钥生成或配置；
- DNS、TLS、Nginx、网络路由、防火墙或白名单修改；
- 真实认证连接及部署测试。

WP-02 继续保持 `NOT_AUTHORIZED / BLOCKED`，`product.read` 继续保持 `NOT_READY`。

## 4. 记录

```text
OWNER_LIMITED_RECEIPT = RECORDED
OWNER_TECHNICAL_CONFIRMED = 4 (IQ10-02, IQ10-03, IQ10-04, IQ10-05)
OWNER_REQUIRES_MODIFICATION = 1 (IQ10-06)
OWNER_UNABLE_TO_CONFIRM = 9 (IQ10-01, IQ10-07, IQ22-01..IQ22-07)
OPS_SECURITY_CONFIRMED = 0 / 14
IQ-10 = OPEN
IQ-22 = OPEN
Q10c = OWNER_DECIDED (not EFFECTIVE)
WP-02 = NOT_AUTHORIZED / BLOCKED
product.read = NOT_READY
```

签署：`wuxiaoxian`　日期：2026-12-24