# IQ-10 / IQ-22 依赖证据与责任矩阵

- **状态：** `ALL_ITEMS_PENDING_CONFIRMATION`（运维/安全确认口径）
- **日期：** 2026-12-24（Asia/Shanghai）
- **依据：** `WO_IQ10_IQ22_RQ_COLLECTION_DRAFT_20261224.md`；R2 提交 `8918984`；Owner 2026-12-24 决定记录；`OWNER_LIMITED_RECEIPT_IQ10_IQ22_20261224.md`
- **说明：** 本矩阵只记录证据状态，不代替责任方签署；Owner 有限回执不构成运维或安全责任方的专业确认，也不替代其独立书面证据。

## 1. 状态定义

| 状态 | 含义 |
|---|---|
| `CONFIRMED` | 具备对应运维/安全责任角色的书面确认、确认时间及可追溯原始证据，且经核验 |
| `PENDING_CONFIRMATION` | 尚未取得对应运维/安全责任角色的书面确认，或确认材料不完整 |
| `UNABLE_TO_CONFIRM` | 对应责任方明确表示无法确认，需保留为未解决项 |
| `REQUIRES_OWNER_DECISION` | 出现冲突、需修改 Q10c 假设或超出责任方权限，转 Owner 决定 |

> **Owner 回执列说明：** `CONFIRMED_TECHNICAL` 表示 Owner 仅确认技术决策值；`REQUIRES_MODIFICATION` 表示 Owner 指出尚缺部署位置/拓扑等确认；`UNABLE_TO_CONFIRM` 表示 Owner 明确不以运维/安全责任方身份代为确认。三者均不使本表的运维/安全确认项变为 `CONFIRMED`。

## 2. 责任矩阵

| 编号 | 确认事项 | 已有证据 / 缺失点 | Owner 2026-12-24 有限回执 | 责任角色 | 确认人 | 确认时间 | 状态 | 原始书面证据引用 |
|---|---|---|---|---|---|---|---|---|
| IQ10-01 | 根域 `0668xgwl.com` 控制权及 DNS 管理责任方 | 已有：域名规划基础为 `0668xgwl.com`，`dsb.0668xgwl.com` 存在且为 G0 冻结预备环境；缺失：根域控制权、DNS 管理权限与责任方的运维书面依据 | `UNABLE_TO_CONFIRM`（待运维书面确认） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ10-02 | 生产 API/AS 主机名与 issuer | 已有：R2 技术建议值及 Owner 技术决策确认；缺失：运维/安全对生产域名及 issuer 的书面确认；不表示 DNS/TLS 已配置 | `CONFIRMED_TECHNICAL` | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | Owner 有限回执（非责任方确认） |
| IQ10-03 | 预发 API/AS 主机名与 issuer | 已有：R2 技术建议值及 Owner 技术决策确认；缺失：运维/安全对预发域名及 issuer 的书面确认；不表示 DNS/TLS 已配置 | `CONFIRMED_TECHNICAL` | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | Owner 有限回执（非责任方确认） |
| IQ10-04 | 本地 localhost 域名边界 | 已有：R2 技术建议值及 Owner 技术决策确认；缺失：运维/安全确认不用于生产/预发 | `CONFIRMED_TECHNICAL` | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | Owner 有限回执（非责任方确认） |
| IQ10-05 | 不复用 G0 `dsb.0668xgwl.com` | 已有：IQ-10 说明 G0 为冻结预备环境（`ALLOW_PARSE=0`）；Owner 确认不复用、不做别名/重定向；缺失：运维/安全书面确认 | `CONFIRMED_TECHNICAL` | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | Owner 有限回执（非责任方确认） |
| IQ10-06 | 各环境独立 Keycloak 实例、认证数据库、客户端及签名密钥的拓扑 | 已有：Owner 确认独立实例/数据库/客户端/签名密钥；缺失：实际部署位置、拓扑说明及运维/安全对 DNS/网络拓扑支撑的书面确认；不确认已部署或具备部署条件 | `REQUIRES_MODIFICATION`（部署位置/拓扑尚未取得） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | Owner 有限回执（非责任方确认） |
| IQ10-07 | 各环境 TLS 证书及维护责任方 | 已有：Owner 确认生产/预发强制 HTTPS 为技术要求；缺失：证书签发、续期、私钥保管责任方与流程的运维/安全书面确认 | `UNABLE_TO_CONFIRM`（待运维/安全书面确认） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-01 | 生产/预发采用选项 A（公网 HTTPS + IP 白名单 + 限流） | 已有：G0 使用 Nginx IP 白名单；R2 建议 A；缺失：生产/预发路径的运维/安全正式书面确认（B/C 选择亦未记录） | `UNABLE_TO_CONFIRM`（待运维/安全书面确认） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-02 | 白名单源 IP/CIDR 清单 | 已有：G0 allowlist 配置文件存在；缺失：生产/预发公网入口与白名单源 IP/CIDR 的书面清单或受控引用；不使用未经验证的地址 | `UNABLE_TO_CONFIRM`（待实际网络责任方核实） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-03 | IP 白名单维护责任方与变更流程 | 缺失：维护责任方、申请/审批/实施/验证流程无书面记录 | `UNABLE_TO_CONFIRM`（待书面确认） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-04 | 网络访问限制与限流机制责任方 | 缺失：责任方、机制与变更流程未确认；具体配额仍受 Q12 未决约束，不在本项裁定 | `UNABLE_TO_CONFIRM`（待书面确认） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-05 | 网络访问限制、白名单与限流的安全责任方 | 缺失：安全责任方确认未提供 | `UNABLE_TO_CONFIRM`（待安全书面确认） | 安全（运维配合） | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-06 | B（专线/VPN）、C（同机内网）是否正式排除 | 已有：R2 技术建议采用 A；缺失：B/C 是否正式排除的书面记录；Owner 回执未正式排除 | `UNABLE_TO_CONFIRM`（待书面确认） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-07 | 入口、白名单拒绝、限流与证书状态监控/日志/核验责任方 | 已有：G0 Nginx IP 白名单存在；缺失：生产/预发监控、日志及核验责任方未确认 | `UNABLE_TO_CONFIRM`（待书面确认） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |

## 3. 统计与责任角色披露

```text
TOTAL_ITEMS = 14
OPS_SECURITY_CONFIRMED = 0
PENDING_CONFIRMATION = 14
UNABLE_TO_CONFIRM (责任方最终口径) = 0
REQUIRES_OWNER_DECISION = 0

OWNER_LIMITED_RECEIPT = RECORDED
OWNER_TECHNICAL_CONFIRMED = 4 (IQ10-02, IQ10-03, IQ10-04, IQ10-05)
OWNER_REQUIRES_MODIFICATION = 1 (IQ10-06)
OWNER_UNABLE_TO_CONFIRM = 9 (IQ10-01, IQ10-07, IQ22-01..IQ22-07)
```

- **同一人兼任披露：** 尚未收到运维/安全责任方关于是否同一人兼任的书面披露；如由 `wuxiaoxian` 兼任，须在确认表中明确记录“同一人兼任，非独立双人交叉确认”；不得表述为独立双人交叉确认。Owner 有限回执不替代该责任方披露。
- **IQ-11 / IQ-21 既有责任记录**（供交叉核对，不属于本矩阵新增确认）：IQ-11 为 Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换，不含 JWT 签名密钥；IQ-21 为非生产凭证政策方向；二者均已标注同一人兼任，不构成本矩阵 IQ-10/IQ-22 的书面确认。

## 4. 当前结论

- IQ-10：`OPEN`，7 项全部 `PENDING_CONFIRMATION`；Owner 有限回执中 4 项技术决策确认、1 项需补充拓扑、2 项无法确认，均不替代运维/安全确认；
- IQ-22：`OPEN`，7 项全部 `PENDING_CONFIRMATION`；Owner 有限回执均为无法确认，待实际运维/安全责任方提供书面确认；
- Q10c：技术建议值已由 Owner 于 2026-12-24 `OWNER_DECIDED`，但 **最终生效前置条件未满足**，不得宣称 issuer 域名、DNS、TLS 或网络可达性已具备部署条件；
- WP-02：仍为 `NOT_AUTHORIZED / BLOCKED`；`product.read`：`NOT_READY`。