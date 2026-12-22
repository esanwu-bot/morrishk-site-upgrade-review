# WO-IQ11 OAuth 客户端注册与 `client_secret` 轮换责任人确认单（已填）

| 字段 | 内容 |
|---|---|
| 工单编号 | WO-IQ11 |
| 文档状态 | **RESPONSIBLE_PARTY_CONFIRMED / PENDING_OFFICIAL_REGISTRATION** |
| 原状态 | `PROPOSED_NOT_APPROVED / AWAITING_SIGNOFF`（2026-12-22 经责任方确认并授权代填） |
| 文档性质 | 责任方确认稿（仓库外草稿）；待正式登记；**不构成实施授权** |
| 适用范围（硬边界） | **仅限 OAuth 客户端注册与 `client_secret` 的创建、轮换责任人及轮换窗口；不包含 JWT 签名密钥管理与轮换。** JWT 签名密钥管理与轮换归 `Q10d`（仍 OPEN，未找到书面裁定） |
| 责任方 | 安全 + 运维 |
| 确认人 | `wuxiaoxian`（兼任安全、运维责任角色） |
| 确认日期 | 2026-12-22 |
| 来源 commit | `b944df376c95c4b1c78ab00735ab1ed67eec1f03`（`review/20261212-p1-2-q2q5-p1-3-audit`） |
| 来源文件 | `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md` |
| 来源行号 | IQ-11 全文：478–517；关键选项：495–505；裁定记录表：511–515（为空） |
| 关联权威矩阵 | `14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md:29`（证据状态 `NOT_FOUND（无 OAuth）`，非裁定） |
| 填写依据 | 责任方 `wuxiaoxian` 于 2026-12-22 确认并授权代填，选定 **B** |

## 1. 范围声明（先读）

- 本单只处理 **OAuth 客户端（`morrishk-prod` / `morrishk-staging` / `morrishk-local`）注册责任、`client_secret` 轮换责任与轮换窗口**。
- **不处理** JWT 签名密钥的生成、保管、轮换责任人、轮换周期或重叠窗口。
  - `OWNER_DECISION_P1-2_Q3_Q4_20261212.md:27` 将“签名算法、密钥管理与轮换”归 `Q10d`；`OWNER_DECISION_P1-2_Q2c_Q5_20261212.md:33` 仍将 `Q10d` 列为 `OPEN`。
  - 原 IQ-11 的问题文本（下文第 2 节）具体指向 `client_secret`。
- 本单不改变 `Q3a`（AS 方向）状态，也不授权任何 AS 开发、部署、客户端创建或凭证签发。

## 2. 原问题（原样摘录）

来源：`b944df3:12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:480-482`

```text
**问题**

谁负责创建 `morrishk-prod` / `morrishk-staging` / `morrishk-local` 客户端？谁负责轮换 `client_secret`？轮换窗口多长？
```

## 3. 背景摘要（原样摘录）

来源同上，行 484–493、507–509：

```text
**现状证据**

- 当前无 OAuth2 实现，无客户端注册表。
- 主文档 §4.2 建议双活窗口 24 小时。
- 现有 Morrishk 配置存在明文凭据问题（本次不复述具体值）。

**为什么必须决定**

- 没有责任人就无法执行密钥生命周期管理。
- 轮换窗口影响可用性。
```

```text
**影响**

Phase 4 上线、安全审计、故障恢复。
```

## 4. 选项 A / B / C（原样摘录）

来源：`b944df3:12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:495-501`

```text
**选项**

| 选项 | 内容 |
|---|---|
| A | 安全团队注册与轮换，运维执行，双活 24h |
| B | Ds Bit 团队全权负责 |
| C | 客户 IT 负责，双方共管 |
```

> 说明：责任方已于 2026-12-22 选定 **B**；其余选项未选。

## 5. 原文档建议（原样摘录，仅供参考，不是裁定）

来源：`b944df3:12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:503-505`

```text
**建议**

A。注册与轮换必须留审计记录；secret 只存哈希，不入 Git、不入日志。
```

> 上述为原设计文档建议，**不是责任方裁定**；责任方本次实际选定为 **B**。

## 6. 确认栏（已填写，仅限 `client_secret`）

| 填写项 | 内容 |
|---|---|
| 最终选项 | ☑ B　　□ A　　□ C　　□ 其他：________ |
| 客户端注册责任人 | Ds Bit 团队（按选项 B 全权负责） |
| `client_secret` 轮换责任人 | Ds Bit 团队（按选项 B 全权负责） |
| 轮换执行人 / 执行方式 | 未提供（待责任方另行补充） |
| 轮换窗口 / 双活窗口 | 未提供（待责任方另行补充） |
| 审计记录要求 | 未提供（待责任方另行补充） |
| 凭据保管要求（是否只存哈希、不得入 Git/日志） | 未提供（待责任方另行补充） |
| 结论说明 | 选择 B：Ds Bit 团队全权负责 OAuth 客户端注册与 `client_secret` 轮换。轮换窗口等细节未提供，列入未决项。本单不包含 JWT 签名密钥轮换。 |
| 决策人（安全）签字 | `wuxiaoxian`（以安全角色确认）　日期：2026-12-22 |
| 决策人（运维）签字 | `wuxiaoxian`（以运维角色确认）　日期：2026-12-22 |
| 证据基线 | `b944df3:12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:478-517` |
| 前提 / 假设 | —（责任方未提供额外前提/假设） |
| 生效条件 | 经责任方确认并完成 `14_` 正式登记后生效（本稿未修改正式登记文件）。 |
| 未决项 / 备注 | 轮换窗口、执行方式、审计记录要求、凭据保管要求待另行补充；不包含 `Q10d` JWT 签名密钥轮换。 |

## 7. 未决项栏

| 序号 | 未决事项 | 责任方 | 期望完成时间 |
|---|---|---|---|
| 1 | 轮换窗口 / 双活窗口未提供，待另行确认 | 待责任方指定 | 待定 |
| 2 | 轮换执行方式、审计记录要求、凭据保管要求待补充 | 待责任方指定 | 待定 |
| 3 | —（责任方未提出其他未决项） | — | — |

## 8. 登记与生效说明

- `INTEGRATION_OPEN_QUESTIONS.md:511-515` 的“裁定记录（待填）”表仍为 `| — | — | — | — |`，本单不修改该文件。
- `PHASE0_OPEN_QUESTIONS_MATRIX.md:29` 将 IQ-11 证据状态标为 `NOT_FOUND（无 OAuth）`，并注“否，需组织决策”；本单不修改正式矩阵状态。
- 本单已由责任方 `wuxiaoxian` 于 2026-12-22 确认；是否及如何写入正式登记文件，仍由 Owner 或授权维护人按 `DECISION_REGISTER.md:18-23` 另行处理，本单本身不改写任何正式文件。
- 本单不覆盖 `Q10d`（JWT 签名密钥管理与轮换）；`Q10d` 仍为 `OPEN`，未找到书面裁定，不得以本单签署替代。

## 9. 声明

**本文件为责任方确认稿：责任方 `wuxiaoxian`（兼任安全、运维）于 2026-12-22 选定 B（仅限 `client_secret` 范围）并授权代填。仓库未改动，正式登记未修改；不构成实施授权。**