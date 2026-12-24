# IQ-10 / IQ-11 / IQ-21 / IQ-22 依赖材料核对与责任方确认缺口

- **授权依据：** 2026-12-24 Owner 授权（推进 Q10c、Q10d 上游依赖，以形成可执行决定为目标）
- **性质：** 只读材料核对 + 依赖/责任缺口清单；本文件不代替运维、安全或客户业务责任方的书面确认
- **核对基线：** 审核仓库 `morrishk-site-upgrade-review` 的 `origin/main`（`acab0473d64dd5a4e9eac621625e04de16924584`，2026-12-23）及认证相关历史提交 `7d23704`、`b944df3`、`4651992`、`18afee9`
- **日期：** 2026-12-24（Asia/Shanghai）

## 1. 当前状态总览

| 项目 | 已有决定 / 证据 | 责任方确认 | 当前缺口 | 是否阻塞 Q10c/Q10d 技术值形成 |
|---|---|---|---|---|
| IQ-10 API 域名与环境拓扑 | `OPEN` / `PARTIALLY_CONFIRMED`；`dsb.0668xgwl.com` 为 G0 冻结预备环境（`ALLOW_PARSE=0`，不是生产解析服务）；现有部署有 Nginx IP 白名单 | 运维 + 安全：**无书面确认** | 无 dev/staging/prod 域名与拓扑决定；`0668xgwl.com` 下新子域的 DNS/TLS 控制权未确认；G0 是否复用未裁定 | **是**：issuer 主机名、证书与网络拓扑的最终生效依赖该确认 |
| IQ-11 OAuth 客户端注册与 `client_secret` 轮换责任人 | 2026-12-22 Owner 决定 **B**；`OWNER_DECIDED` / `REGISTERED`；Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换，**不含 JWT 签名密钥管理** | `wuxiaoxian` 兼任安全 + 运维，`RESPONSIBLE_PARTY_CONFIRMED`（同一人兼任，**非独立双人交叉确认**） | 轮换窗口、双活窗口、执行方式、审计记录、凭据保管要求仍 `OPEN`；不授权实际凭据操作 | 否（Q10d 将 JWT 签名密钥治理与 `client_secret` 分开；但实际 AS 客户端注册前须补齐） |
| IQ-21 非生产凭证 | 2026-12-22 Owner 决定 **A**；`OWNER_DECIDED` / `REGISTERED`；允许本地/预发非生产凭证，严格隔离、禁止生产数据；接受三项限制（非生产域名/数据；`client_secret` 不入 Git、文档或提交历史；测试后撤销） | `wuxiaoxian` 兼任客户业务负责人 + 安全，`RESPONSIBLE_PARTY_CONFIRMED`（同一人兼任，**非独立双人交叉确认**） | 仅政策方向；不授权凭据签发、创建、存储、分发、使用，不授权 OAuth/AS 实施或部署 | 否（但实际非生产凭据操作仍需单独授权） |
| IQ-22 网络路径（公网/专线/IP 白名单） | `OPEN` / `PARTIALLY_CONFIRMED`；G0 使用 Nginx IP 白名单；生产拓扑与部署位置未确认 | 运维 + 安全：**无书面确认** | 公网 HTTPS + IP 白名单（A）、专线/VPN（B）或同机内网（C）未裁定；允许的源地址/白名单未确认 | **是**：Q10c 的 HTTPS/DNS 可达性假设及生产网络边界依赖该确认 |

## 2. 与认证相关的既有决定（不重开）

| 决定 | 内容 | 依据 |
|---|---|---|
| Q4 | Access Token 形态 = **JWT** | `b944df3` 中 `OWNER_DECISION_P1-2_Q3_Q4_20261212.md` |
| Q2a / Q2c | Access Token TTL = **300s**；禁用/撤销后失效时限 **≤ TTL（300s）**；不引入 S4 撤销名单，依赖 JWT 自然过期（条件性历史实现假设与 Q10d 对齐） | 2026-12-12 `OWNER_DECISION_P1-2_Q2a_TTL_20261212.md`、`OWNER_DECISION_P1-2_Q2c_Q5_20261212.md`；2026-12-22 `OWNER_DECISION_IQ11_IQ21_IQ12.md` |
| Q3a | 原决定 `D：暂不决定`，等待 IQ-10/11/21；本轮形成新的 AS 选型结论（见决策建议文件） | `OWNER_DECISION_P1-2_Q3_Q4_20261212.md`；2026-12-24 Owner 推进授权 |
| Q3b | Token 端点错误格式遵循 RFC 6749 §5.2 | `OWNER_DECISION_P1-2_Q3_Q4_20261212.md` |
| Q5 | 认证存储（S1 Client 注册、S2 签名私钥、S3 公钥/JWKS）与产品身份阶段 B 分开申请；目前无认证存储授权 | `OWNER_DECISION_P1-2_Q2c_Q5_20261212.md` |
| Q10a / Q10b | `realm` = `dsbit-business-api`；`audience` = `dsbit-business-api`；不代表 scope 已授予 | `7d23704` 认证设计 v1.2 / 契约 v4 |
| Q10c / Q10d | 仍为 `OPEN`；本轮形成具体可执行建议值，待 Owner 签署及相关责任方书面确认后生效 | 本决策包 |

## 3. 缺失证据与最小责任方确认事项

### 3.1 IQ-10 + IQ-22（运维 + 安全）

需由运维、安全角色提供书面确认，不能用 Owner 的推进授权代替：

1. 确认可使用的根域为 `0668xgwl.com`（或给出替代根域），并确认拟使用主机名的 DNS 控制权、TLS 证书申请/续期责任；
2. 确认环境拓扑：生产、预发、本地环境使用独立主机名、独立 Keycloak 实例、独立认证数据库、独立客户端/签名密钥，不复用 G0 `dsb.0668xgwl.com`；仅不同 realm 不视为满足隔离；
3. 确认生产与预发的网络路径选择：建议 **IQ-22 = A（公网 HTTPS + IP 白名单 + 限流）**；如选择专线/VPN 或内网，需在确认中替换 Q10c 的可达性假设；
4. 确认白名单来源地址、限流责任与生产发布前验证步骤；
5. 若 `wuxiaoxian` 继续兼任运维与安全，应在确认中如实标注“同一人兼任，非独立双人交叉确认”。

### 3.2 IQ-11（安全 + 运维 / Ds Bit 团队）

- 已有书面决定：Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换（2026-12-22，B），已标注同一人兼任；
- 建议在 Q10c/Q10d 签署前或 AS 实施前补齐：
  1. `client_secret` 轮换周期与双活窗口（建议 90 天轮换、双活 24 小时，但该建议尚未经责任方确认，不作为已决参数）；
  2. 执行方式（谁执行、通过何种受控操作）、审计记录要求、凭据保管方式；
  3. 明确 `client_secret` 由 AS/Ds Bit 侧只存哈希或受控密文，不进入 Git、文档、日志或提交历史。
- 上述剩余细节不阻塞 Q10d 的 JWT 验签算法/密钥参数形成，但在创建真实客户端和凭据前必须完成；本决策包不授权任何实际凭据操作。

### 3.3 IQ-21（客户业务 + 安全）

- 2026-12-22 决定 **A** 继续有效：允许本地/预发非生产凭证，严格隔离、禁止指向生产数据，三项限制继续有效；
- 本决策包不创建、不签发、不存储、不分发任何凭据；非生产凭据操作仍需单独授权，且不得写入仓库、文档或提交历史；
- 本地/预发测试仍须使用合成数据，不能将测试替身结果表述为生产真实调用。

## 4. 核对结论

- IQ-11、IQ-21 已有正式 Owner 决定和责任方确认（同一人兼任，非独立双人交叉确认），足以支持 Q3a/Q10c/Q10d 的技术选型和参数形成；
- IQ-10、IQ-22 仍缺少运维 + 安全的书面确认；它们是 Q10c issuer 主机名与网络可达性最终生效的前置确认，不是阻止形成具体技术值的理由；
- 本轮不修改任何 IQ 正式登记文件，不将 `Q3a/Q10c/Q10d` 冒充为已签署 Owner 决定；具体建议与待签署内容见同目录 `Q3A_Q10C_Q10D_DECISION_PROPOSAL_20261224.md`。

```text
IQ-10: OPEN / RESPONSIBLE_PARTY_CONFIRMATION_PENDING (运维 + 安全)
IQ-11: OWNER_DECIDED_B / RESPONSIBLE_PARTY_CONFIRMED (兼任；轮换细节仍 OPEN)
IQ-21: OWNER_DECIDED_A / RESPONSIBLE_PARTY_CONFIRMED (兼任；实际凭据操作未授权)
IQ-22: OPEN / RESPONSIBLE_PARTY_CONFIRMATION_PENDING (运维 + 安全)
Q3a: 原 DEFERRED；本轮形成选型建议（待 Owner 签署）
Q10c: 原 OPEN；本轮形成各环境 issuer 建议值（待 Owner 签署 + IQ-10/22 书面确认）
Q10d: 原 OPEN；本轮形成全部 JWT 参数建议值（待 Owner 签署）
```