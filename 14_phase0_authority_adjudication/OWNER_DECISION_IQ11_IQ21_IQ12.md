# Owner Decision：IQ-11 / IQ-21 / IQ-12（2026-12-22）

| 字段 | 内容 |
|---|---|
| 文档性质 | Owner 书面决定固化（正式登记依据） |
| 工单 | `P1-2-IQ-OWNER-DECISION-20261222-01` 阶段 B（正式登记更新准备） |
| 决策人 | `wuxiaoxian` |
| 决定日期 | `2026-12-22` |
| 证据基线 | `esanwu-bot/morrishk-site-upgrade-review` `77fe37499b9f867fcad1551f0516c8f2c10ea125` |
| 登记对象 | IQ-11、IQ-21、IQ-12（仅 Q2a、Q2c 子项） |
| 独立 Reviewer 验收 | `PENDING`（未完成） |

## 1. IQ-11：接受 B

- **决定**：接受 **B**——Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换。
- **责任范围**：仅限上述两项（OAuth 客户端注册与 `client_secret` 轮换）；**不含 JWT 签名密钥管理与轮换**。
- **继续 OPEN**：轮换窗口、双活窗口、执行方式、审计记录、凭据保管要求。
- **授权边界**：**不授权**实际凭据操作。
- **责任方确认口径**：2026-12-22 责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`；`wuxiaoxian` 兼任安全 + 运维，属于同一人兼任确认，**不是独立双人交叉确认**。
- **确认稿**：`reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/WO-IQ11_CLIENT_SECRET_ROTATION_SIGNOFF_DRAFT.md`（SHA256 `422ffc67c2210a001898e740bce4c9ffca483cb743c0c66f6dd9b7104b17dd0c`）。
- **登记后状态**：责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`；Owner 决定状态 `OWNER_DECIDED`；正式登记状态 `REGISTERED`（对象：IQ-11）；独立 Reviewer 验收 `PENDING`。

## 2. IQ-21：接受 A 并逐项接受三项附加限制

- **决定**：接受 **A**——允许本地/预发非生产凭证，严格隔离，禁止指向生产数据。
- **Owner 逐项接受的附加限制**：
  1. 仅使用非生产域名和非生产数据；
  2. `client_secret` 不进入 Git、文档或提交历史；
  3. 测试结束后撤销凭证。
- **统一操作授权边界**：仅允许非生产凭证政策方向，**不构成**凭据签发、创建、存储、分发、使用、OAuth/AS 实施或部署授权。具体凭据操作仍须取得对应的单独授权。
- **责任方确认口径**：2026-12-22 责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`；`wuxiaoxian` 同一人兼任客户业务负责人 + 安全两角色，如实标注为兼任确认，属于**非独立双人交叉确认**（不得写成独立双人交叉确认）。
- **确认稿**：`reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/WO-IQ21_NONPROD_CREDENTIALS_SIGNOFF_DRAFT.md`（SHA256 `830de209e9103fdc85239949699bf24f03f77d45ae3309a4c4671b5326c65f73`）。
- **登记后状态**：责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`；Owner 决定状态 `OWNER_DECIDED`；正式登记状态 `REGISTERED`（对象：IQ-21）；独立 Reviewer 验收 `PENDING`。

## 3. IQ-12：纳入 Q2a、Q2c 子项正式登记

- **纳入登记的子项**：
  - **Q2a**：Access Token TTL = `300s`（不适用于 `client_secret`）；
  - **Q2c**：禁用或撤销后，Token 失效时限 ≤ TTL（`300s`）。
- **继续 OPEN**：限流配额、环境区分、`Q2b` refresh token；**IQ-12 整体不得标 `CLOSED`**。
- **Q2c 历史实现假设**：`Q2c` 的“依靠 JWT 300s 自然过期、不需要撤销名单 S4”**仅作为条件性历史实现假设**保留，待 Q3a/Q10d 等架构决策衔接，**不是当前已批准机制**；不表示 JWT 架构、Q10c issuer、Q10d 验签方式/参数或 Q8c 验签实现已获批。
- **责任方确认口径**：2026-12-22 责任方确认为 `RESPONSIBLE_PARTY_CONFIRMED_PARTIAL`（仅 Q2a、Q2c 子项已获确认，其他子项仍开放）；`wuxiaoxian` 兼任 Ds Bit 负责人 + 运维。
- **确认稿**：`reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/WO-IQ12_TTL_300S_REGISTER_DRAFT.md`（SHA256 `44bfceeb4d34ec779e754e919199af7ad4838a629a7c89463a5eab6a0aed3d0c`）。
- **既有 Owner 决定依据**：2026-12-12 `OWNER_DECISION_P1-2_Q2a_TTL_20261212.md`、`OWNER_DECISION_P1-2_Q2c_Q5_20261212.md`。
- **登记后状态**：责任方确认 `RESPONSIBLE_PARTY_CONFIRMED_PARTIAL`；Owner 决定状态仅 Q2a、Q2c 子项为 `OWNER_DECIDED`（其他子项及完整 IQ-12 仍 `OPEN`）；正式登记状态仅 Q2a、Q2c 子项为 `REGISTERED`（2026-12-22），**IQ-12 整体仍为部分登记，不得表述为完整登记**；独立 Reviewer 验收 `PENDING`。

## 4. 不变授权边界

- `Q3a = D（暂缓）`
- `Q10c = OPEN`
- `Q10d = OPEN`
- `Q5` 无认证存储授权
- `Q8c` 无 JWT 验签授权

本文件仅固化 Owner 决定并作为正式登记依据，不构成 API 实施、AS/OAuth 实施、JWT 验签实现、凭据操作、认证存储或部署授权。`DECISION_REGISTER.md` 中 IQ-21 的签署列保持“待签署”，独立 Reviewer 验收保持 `PENDING`。