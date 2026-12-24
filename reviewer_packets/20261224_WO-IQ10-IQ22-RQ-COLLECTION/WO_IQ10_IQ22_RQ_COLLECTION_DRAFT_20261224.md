# WO-IQ10-IQ22-RQ-COLLECTION — Q10c 生效前置条件书面确认收集工单（草案）

- **工单状态：** `PROPOSED_NOT_APPROVED`
- **日期：** 2026-12-24（Asia/Shanghai）
- **目标：** 收集并核实 IQ-10、IQ-22 所需的运维与安全书面确认，为 Q10c 的最终生效提供依据。
- **依据：** 2026-12-24 Owner 决定（Q3a/Q10c/Q10d，依据 R2 `8918984`）；Q10c 已 `OWNER_DECIDED`，但最终生效仍依赖 IQ-10、IQ-22 运维和安全书面确认。
- **边界：** 本工单属于书面确认收集与技术决策准备；不把 Q3a/Q10c/Q10d 的既有签署扩大解释为实施授权。

## 1. 工作范围

### IQ-10：域名、DNS 与 TLS

1. 确认 `0668xgwl.com` 域名控制权及 DNS 管理责任方；
2. 确认生产、预发、本地环境域名与拓扑；
3. 确认是否复用 G0 `dsb.0668xgwl.com`；**不得默认复用**；
4. 确认各环境 TLS 证书及维护责任方。

### IQ-22：网络访问路径

1. 对公网 HTTPS + IP 白名单 + 限流方案（A）作书面确认；
2. 确认白名单源 IP、维护责任方及变更流程；
3. 确认网络访问限制、限流策略及安全责任方；
4. 记录专线/VPN（B）、同机内网（C）是否正式排除。

## 2. 当前执行状态

- 本工单尚未获 Owner 批准，保持 `PROPOSED_NOT_APPROVED`；
- 已准备空白书面确认表、责任矩阵和未解决事项清单，供责任方填写与签署；
- **当前 `CONFIRMED = 0`、`PENDING_CONFIRMATION = 14`**；没有任何运维或安全书面确认被代填、代签或推定；
- 未取得签字及原始书面证据前，IQ-10、IQ-22 仍为 `OPEN`，Q10c 仍不具备最终生效条件；
- Reviewer 复核报告尚未出具，执行侧不代写 Reviewer 结论。

## 3. 交付物与当前状态

| 交付物 | 对应文件 | 当前状态 |
|---|---|---|
| 工单草案 | `WO_IQ10_IQ22_RQ_COLLECTION_DRAFT_20261224.md` | `DRAFT`（待 Owner 批准） |
| IQ-10/IQ-22 书面确认材料 | `IQ10_IQ22_WRITTEN_CONFIRMATION_FORM_20261224.md` | `BLANK_TEMPLATE_PENDING_SIGNATURE` |
| 依赖证据与责任矩阵 | `IQ10_IQ22_RESPONSIBILITY_MATRIX_20261224.md` | `ALL_ITEMS_PENDING_CONFIRMATION` |
| 未解决事项清单 | `IQ10_IQ22_OPEN_ITEMS_20261224.md` | `OPEN` |
| Reviewer 复核报告 | 待 Reviewer 在提交后出具 | `PENDING_REVIEWER`（不代写） |
| SHA-256 清单 | `SHA256SUMS.txt` | 已生成（覆盖当前包内文件） |

## 4. 明确排除

- 不修改应用源码，不启动 WP-02；
- 不创建 Keycloak 实例、数据库、realm、client 或凭据；
- 不生成或配置 JWT 签名密钥；
- 不修改 DNS、Nginx、TLS、网络路由或防火墙；
- 不连接 AS，不部署，不进行真实认证测试；
- 不修改 IQ-10/IQ-22 的正式状态，不将 `PENDING_CONFIRMATION` 标记为 `CONFIRMED`。

## 5. 工单完成后的顺序

1. Reviewer 核验 IQ-10/IQ-22 证据及责任矩阵；
2. Owner 根据核验结果决定 IQ-10/IQ-22 是否确认，以及 Q10c 是否具备最终生效条件；
3. 单独提交 WP-02 真实认证实现授权申请；
4. 获得新授权后，才开始真实 JWT 验证实施。

> 本文件仅为工单草案；在 Owner 明确批准前，不将本工单视为已批准或已进入执行授权。