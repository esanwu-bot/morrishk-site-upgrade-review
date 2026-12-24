# Owner 决定 — Q3a / Q10c / Q10d

- **决定日期：** 2026-12-24（Asia/Shanghai）
- **签署人：** Owner（wuxiaoxian）
- **决定依据：** 审核仓库分支 `review/20261224-p1-2-q3a-q10c-q10d-decision` 的 R2 提交 `8918984`；该提交经 Reviewer 复核为 `PASS_WITH_DISCLOSURE`，不再要求 R3
- **对应建议文件：** `Q3A_Q10C_Q10D_DECISION_PROPOSAL_20261224.md`（R2，SHA-256 `de3502714cf0b94625d678376cf22e7042829669b11578fdd15459e75fbdff7a`）
- **性质：** Q3a、Q10c 技术建议值和 Q10d 参数决策的 Owner 决定记录；**不是实施授权或交付验收**

## 1. Owner 决定

| 决定项 | Owner 决定 | 生效边界 |
|---|---|---|
| Q3a | `OWNER_DECIDED`：选择自托管开源 Keycloak | 生产、预发、本地分别使用独立 Keycloak 实例和独立认证数据库；不共享实例、认证数据库、客户端或签名密钥 |
| Q10d | `OWNER_DECIDED`：确认 R2 全部 JWT 验证与签名密钥治理参数 | 包括 `RS256`、JWKS 缓存/刷新、3 秒总 deadline、声明校验、0 秒时钟偏差、90 天密钥轮换及 fail-closed 原则；JWKS 故障时的外部 HTTP 状态码与响应体仍按 R2 §4.3 另行决定 |
| Q10c | `OWNER_DECIDED`：确认 R2 所列技术建议值 | 最终生效仍依赖 IQ-10、IQ-22 的运维和安全书面确认 |

## 2. Q10c 保留的前置条件

- **IQ-10：** 确认根域、DNS 控制权、TLS 证书责任及环境拓扑。
- **IQ-22：** 确认生产/预发网络路径、白名单来源及限流责任。

在上述确认完成前，不宣称 issuer 域名、DNS、TLS 和网络可达性已经具备部署条件；Q10c 技术建议值虽已由 Owner 决定，但不构成网络或部署就绪声明。

## 3. 授权状态（不随本次签署扩展）

- WP-02 真实认证源码实施：**仍未授权**。
- Keycloak 部署、数据库创建、OAuth Client/凭据创建：**仍未授权**。
- JWT 签名密钥生成及实际轮换操作：**仍未授权**。
- `product.read`：**仍为 `NOT_READY`**。
- JWT 签名密钥具体责任方及其职责：仍须另行书面确认，不扩展 IQ-11 的 `client_secret` 责任范围。

## 4. 状态记录

```text
Q3a  = OWNER_DECIDED (自托管开源 Keycloak；各环境独立实例与独立认证数据库)
Q10c = OWNER_DECIDED (R2 技术建议值；生效条件：IQ-10/IQ-22 运维+安全书面确认)
Q10d = OWNER_DECIDED (R2 JWT 验证与密钥治理参数；外部 HTTP 故障语义另行决定)
WP-02 = NOT_AUTHORIZED / BLOCKED
product.read = NOT_READY
```

> 本记录仅确认技术选型与参数决定，不修改任何应用业务源码，不授权 AS 部署、认证存储实施、凭据创建或真实认证实现，也不构成 `product.read` 交付验收。