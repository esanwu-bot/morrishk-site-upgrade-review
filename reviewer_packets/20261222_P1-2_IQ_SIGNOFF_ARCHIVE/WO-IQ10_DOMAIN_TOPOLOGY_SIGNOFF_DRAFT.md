# WO-IQ10 API 域名与环境拓扑责任方确认单（已填）

| 字段 | 内容 |
|---|---|
| 工单编号 | WO-IQ10 |
| 文档状态 | **RESPONSIBLE_PARTY_CONFIRMED / PENDING_OFFICIAL_REGISTRATION** |
| 原状态 | `PROPOSED_NOT_APPROVED / AWAITING_SIGNOFF`（2026-12-22 经责任方确认并授权代填） |
| 文档性质 | 责任方确认稿（仓库外草稿）；待正式登记；**不构成实施授权** |
| 责任方 | 运维 + 安全 |
| 确认人 | `wuxiaoxian`（兼任运维、安全责任角色） |
| 确认日期 | 2026-12-22 |
| 来源 commit | `b944df376c95c4b1c78ab00735ab1ed67eec1f03`（`review/20261212-p1-2-q2q5-p1-3-audit`） |
| 来源文件 | `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md` |
| 来源行号 | IQ-10 全文：437–476；关键选项：454–464；当前裁定记录表：470–474（为空） |
| 关联权威矩阵 | `14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md:28`（证据状态 `PARTIALLY_CONFIRMED（G0 域名存在，非生产）`，非裁定） |
| 填写依据 | 责任方 `wuxiaoxian` 于 2026-12-22 确认并授权代填，选定 **B** |

## 1. 原问题（原样摘录）

来源：`b944df3:12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:439-441`

```text
**问题**

Business API 使用哪个域名？dev/staging/prod 如何隔离？是否与现有 `dsb.0668xgwl.com` 共用？
```

## 2. 背景摘要（原样摘录）

来源同上，行 443–452、466–468：

```text
**现状证据**

- `dsb.0668xgwl.com` 是 G0 冻结预备环境（`ALLOW_PARSE=0`），不是生产解析服务。
- 主文档 §5.1 使用占位域名。
- 现有部署有 Nginx IP 白名单。

**为什么必须决定**

- 域名进入配置、证书、白名单与文档；变更成本高。
- 共用 G0 域名会让"冻结环境"与"生产 API"混淆。
```

```text
**影响**

OAuth2 端点、证书、网络策略、监控。
```

## 3. 选项 A / B / C（原样摘录）

来源：`b944df3:12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:454-460`

```text
**选项**

| 选项 | 内容 |
|---|---|
| A | 新域名 `api-dsbit.<domain>`，按环境子域隔离 |
| B | 复用 `dsb.<domain>/api/v1` |
| C | 内网域名 + 专线，不公网暴露 |
```

> 说明：责任方已于 2026-12-22 选定 **B**；其余选项未选。

## 4. 原文档建议（原样摘录，仅供参考，不是裁定）

来源：`b944df3:12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:462-464`

```text
**建议**

A 或 C。**不建议** B，避免与 G0 冻结环境混用。最终由运维与安全确认。
```

> 上述为原设计文档建议，**不是责任方裁定**；责任方本次实际选定为 **B**。

## 5. 裁定栏（已填写）

| 填写项 | 内容 |
|---|---|
| 最终选项 | ☑ B　　□ A　　□ C　　□ 其他：________ |
| 结论说明 | 选择 B：复用 `dsb.<domain>/api/v1`。补充说明：无。 |
| 域名/环境拓扑具体口径 | 按选项 B：复用 `dsb.<domain>/api/v1`。 |
| 决策人（运维）签字 | `wuxiaoxian`（以运维角色确认）　日期：2026-12-22 |
| 决策人（安全）签字 | `wuxiaoxian`（以安全角色确认）　日期：2026-12-22 |
| 证据基线 | `b944df3:12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:437-476` |
| 前提 / 假设 | —（责任方未提供额外前提/假设） |
| 影响范围 | OAuth2 端点、证书、网络策略、监控。 |
| 生效条件 | 经责任方确认并完成 `14_` 正式登记后生效（本稿未修改正式登记文件）。 |
| 备注 | 原草稿状态为 `PROPOSED_NOT_APPROVED / AWAITING_SIGNOFF`；2026-12-22 经 `wuxiaoxian` 授权代填。 |

## 6. 未决项栏

| 序号 | 未决事项 | 责任方 | 期望完成时间 |
|---|---|---|---|
| 1 | —（责任方未提出其他未决项） | — | — |
| 2 | — | — | — |
| 3 | — | — | — |

## 7. 登记与生效说明

- `INTEGRATION_OPEN_QUESTIONS.md:470-474` 的“裁定记录（待填）”表仍为 `| — | — | — | — |`，本单不修改该文件。
- `PHASE0_OPEN_QUESTIONS_MATRIX.md:28` 将 IQ-10 证据状态标为 `PARTIALLY_CONFIRMED（G0 域名存在，非生产）`；本单不修改正式矩阵状态。
- 本单已由责任方 `wuxiaoxian` 于 2026-12-22 确认；是否及如何写入正式登记文件，仍由 Owner 或授权维护人按 `DECISION_REGISTER.md:18-23` 另行处理，本单本身不改写任何正式文件。

## 8. 声明

**本文件为责任方确认稿：责任方 `wuxiaoxian`（兼任运维、安全）于 2026-12-22 选定 B 并授权代填。仓库未改动，正式登记未修改；不构成实施授权。**