# IQ-10 / IQ-22 依赖证据与责任矩阵

- **状态：** `ALL_ITEMS_PENDING_CONFIRMATION`
- **日期：** 2026-12-24（Asia/Shanghai）
- **依据：** `WO_IQ10_IQ22_RQ_COLLECTION_DRAFT_20261224.md`；R2 提交 `8918984`；Owner 2026-12-24 决定记录
- **说明：** 本矩阵只记录证据状态，不代替责任方签署；执行侧未填写任何确认人、确认时间或原始证据引用。

## 1. 状态定义

| 状态 | 含义 |
|---|---|
| `CONFIRMED` | 具备对应责任角色的书面确认、确认时间及可追溯原始证据，且经核验 |
| `PENDING_CONFIRMATION` | 尚未取得书面确认，或确认材料不完整 |
| `UNABLE_TO_CONFIRM` | 责任方明确表示无法确认，需保留为未解决项 |
| `REQUIRES_OWNER_DECISION` | 出现冲突、需修改 Q10c 假设或超出责任方权限，转 Owner 决定 |

## 2. 责任矩阵

| 编号 | 确认事项 | 已有证据 / 缺失点 | 责任角色 | 确认人 | 确认时间 | 状态 | 原始书面证据引用 |
|---|---|---|---|---|---|---|---|
| IQ10-01 | 根域 `0668xgwl.com` 控制权及 DNS 管理责任方 | 已有：`dsb.0668xgwl.com` 存在且为 G0 冻结预备环境；缺失：根域控制权、DNS 管理责任方及变更权限的书面依据 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ10-02 | 生产 API/AS 主机名与 issuer | 已有：R2 Q10c 技术建议值；缺失：运维/安全对生产域名及 issuer 的书面确认 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ10-03 | 预发 API/AS 主机名与 issuer | 已有：R2 Q10c 技术建议值；缺失：运维/安全对预发域名及 issuer 的书面确认 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ10-04 | 本地 localhost 域名边界 | 已有：R2 Q10c 本地 localhost 建议值；缺失：运维/安全确认不用于生产/预发 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ10-05 | 不复用 G0 `dsb.0668xgwl.com` | 已有：IQ-10 说明 G0 为冻结预备环境（`ALLOW_PARSE=0`）；缺失：正式书面确认不复用及不做别名/重定向 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ10-06 | 各环境独立 Keycloak 实例、认证数据库、客户端及签名密钥的拓扑 | 已有：Owner 2026-12-24 Q3a 决定要求独立实例/数据库；缺失：运维/安全对部署位置、DNS 与网络拓扑支撑的书面确认 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ10-07 | 各环境 TLS 证书及维护责任方 | 缺失：证书签发、续期、私钥保管责任方与流程均无书面证据 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-01 | 生产/预发采用选项 A（公网 HTTPS + IP 白名单 + 限流） | 已有：G0 使用 Nginx IP 白名单；R2 建议 A；缺失：生产/预发路径的正式书面确认（B/C 选择亦未记录） | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-02 | 白名单源 IP/CIDR 清单 | 已有：G0 allowlist 配置文件存在；缺失：生产/预发公网入口与白名单源 IP/CIDR 的书面清单或受控引用 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-03 | IP 白名单维护责任方与变更流程 | 缺失：维护责任方、申请/审批/实施/验证流程无书面记录 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-04 | 网络访问限制与限流机制责任方 | 缺失：责任方、机制与变更流程未确认；具体配额仍受 Q12 未决约束，不在本项裁定 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-05 | 网络访问限制、白名单与限流的安全责任方 | 缺失：安全责任方确认未提供 | 安全（运维配合） | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-06 | B（专线/VPN）、C（同机内网）是否正式排除 | 已有：R2 技术建议采用 A；缺失：B/C 是否正式排除的书面记录；若未排除需说明原因/条件 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |
| IQ22-07 | 入口、白名单拒绝、限流与证书状态监控/日志/核验责任方 | 已有：G0 Nginx IP 白名单存在；缺失：生产/预发监控、日志及核验责任方未确认 | 运维 + 安全 | — | — | `PENDING_CONFIRMATION` | — |

## 3. 统计与责任角色披露

```text
TOTAL_ITEMS = 14
CONFIRMED = 0
PENDING_CONFIRMATION = 14
UNABLE_TO_CONFIRM = 0
REQUIRES_OWNER_DECISION = 0
```

- **同一人兼任披露：** `PENDING_CONFIRMATION` — 尚未收到责任方关于是否由同一人兼任运维与安全的书面披露。如由 `wuxiaoxian` 兼任，须在确认表中明确记录“同一人兼任，非独立双人交叉确认”；不得表述为独立双人交叉确认。
- **IQ-11 / IQ-21 既有责任记录**（供交叉核对，不属于本矩阵新增确认）：IQ-11 为 Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换，不含 JWT 签名密钥；IQ-21 为非生产凭证政策方向；二者均已标注同一人兼任，不构成本矩阵 IQ-10/IQ-22 的书面确认。

## 4. 当前结论

- IQ-10：`OPEN`，7 项全部 `PENDING_CONFIRMATION`；
- IQ-22：`OPEN`，7 项全部 `PENDING_CONFIRMATION`；
- Q10c：技术建议值已由 Owner 于 2026-12-24 `OWNER_DECIDED`，但 **最终生效前置条件未满足**，不得宣称 issuer 域名、DNS、TLS 或网络可达性已具备部署条件；
- WP-02：仍为 `NOT_AUTHORIZED / BLOCKED`；`product.read`：`NOT_READY`。