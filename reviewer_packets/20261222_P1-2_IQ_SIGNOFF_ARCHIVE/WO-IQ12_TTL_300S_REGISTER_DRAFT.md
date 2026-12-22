# WO-IQ12 Access Token TTL 300s 登记确认单（已填）

| 字段 | 内容 |
|---|---|
| 工单编号 | WO-IQ12 |
| 文档状态 | **RESPONSIBLE_PARTY_CONFIRMED / PENDING_OFFICIAL_REGISTRATION** |
| 原状态 | `PROPOSED_NOT_APPROVED / AWAITING_SIGNOFF`（2026-12-22 经责任方确认并授权代填） |
| 文档性质 | 责任方登记确认稿（仓库外草稿）；待正式登记；**不构成实施授权** |
| 责任方 / 确认人 | **Ds Bit 负责人 + 运维**（依据 `OWNER_DECISION_P1-2_Q2a_TTL_20261212.md:20`）；确认人：`wuxiaoxian`（兼任 Ds Bit 负责人、运维责任角色） |
| 确认日期 | 2026-12-22 |
| 来源 commit | `b944df376c95c4b1c78ab00735ab1ed67eec1f03`（`review/20261212-p1-2-q2q5-p1-3-audit`） |
| 来源文件 1 | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q2a_TTL_20261212.md`（2026-12-12 11:29，Owner 决定转录：Q2a=300s） |
| 来源文件 2 | `reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q2c_Q5_20261212.md`（2026-12-12 11:34，Owner 决定转录：Q2c=≤TTL(300s)） |
| 来源文件 3 | `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:519-556`（IQ-12 原始问题与待填裁定表） |
| 目标登记行位 | `14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md:30`（IQ-12 总矩阵行）；处理批次：同文件 `:125` 第 6 批（Phase 1）。注意：`DECISION_REGISTER.md`（b944df3）仅含 Phase 0 七项，**无 IQ-12 行** |
| 填写依据 | 责任方 `wuxiaoxian` 于 2026-12-22 确认并授权代填：同意登记；限流配额另行提交 |

## 1. 本单用途与独立于 Q3a 的说明

**用途**：按 `OWNER_DECISION_P1-2_Q2a_TTL_20261212.md:20` 的要求，为 Owner 已选定的 `Q2a=300s` 与 `Q2c=≤TTL（300s）` 补办写入 `14_` 权威登记所需的书面确认记录。本单不修改任何正式文件，仅作为责任方确认稿。

**独立于 Q3a（依据原文）**：

- `Q2a` 记录第 10 行：`**Q2a = 300 秒**。适用于 Access Token，不适用于 client_secret。`；第 20 行要求补书面记录；第 21–22 行只说明 TTL 不等于撤销机制、不授权认证实现/AS/凭证/存储/部署。
- `Q2c` 记录第 12、16–17 行：`Q2c = ≤ TTL（300s）`，依靠 JWT 300s 自然过期，不需要撤销名单（S4），RS 侧不需要认证存储，只需取得验签公钥；若将来要求短于 300s，需重新裁定 Q2c 并补 S4 存储。
- 上述 `Q2a` / `Q2c` 记录均**未设置 Q3a 前置条件**；`Q5` 才写明“在 Q3a 确定之后提出”（`OWNER_DECISION_P1-2_Q2c_Q5_20261212.md:13`），且同记录第 28 行载明 `Q3a AS | D 暂不决定（待 IQ-10 / 11 / 21）`。
- 因此：本登记单仅补办 `Q2a=300s` 与 `Q2c=≤TTL（300s）` 的书面记录，**不以 Q3a 裁定或 AS 选型为前置条件**；本单不处理 Q3a，也不授权 AS、凭证、认证存储或认证代码。

## 2. IQ-12 原问题（原样摘录）

来源：`b944df3:12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md:519-523`

```text
## IQ-12 Token TTL 与限流配额

**问题**

`expires_in` 取多少？每客户端/每端点的限流配额是多少？是否需要按环境区分？
```

> 边界提示：Q2a/Q2c 记录只覆盖 Access Token TTL 与禁用/撤销后的失效时限；IQ-12 原问题中的限流配额、是否按环境区分等，在 Q2a/Q2c 记录中**没有书面裁定**，本次确认按“另行提交”处理（见第 6、7 节）。

## 3. Q2a = 300s 原文摘录

来源：`b944df3:reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q2a_TTL_20261212.md`

```text
10	- **Q2a = 300 秒**。适用于 Access Token，不适用于 `client_secret`。
11	- 取舍：缩短 Token 泄露后的自然有效时间；代价是 Morrishk 取 Token 更频繁，对 Authorization Server 的可用性要求更高。
...
20	- IQ-12 在 14_ 权威登记中的决策责任方是"Ds Bit 负责人 + 运维"。300s 是本轮选定的 TTL 方向，**写入 14_ 权威登记前，仍需按登记规则取得相应的书面记录**。
21	- 选定 TTL 不等于撤销机制已经确定（K1 约束仍有效）。
22	- 本决定不授权认证实现（Q8）、AS、凭证、存储或部署。
```

> 说明：`Q2a` 记录系 Owner 2026-12-12 11:29 对话决定的转录；`Local Handler（AWS Quick）` 在原记录中标注“只转录 Owner 原话，不另作裁定”（原文件第 7 行）。上述“本轮选定的 TTL 方向”不等于已完成 `14_` 权威登记。

## 4. Q2c = ≤TTL（300s）原文摘录

来源：`b944df3:reviewer_packets/20261212_P1-2_Q2-Q5_AND_P1-3_AUDIT/OWNER_DECISION_P1-2_Q2c_Q5_20261212.md`

```text
12	| Q2c 禁用或撤销后的失效时限 | **≤ TTL（300s）** | 依靠 JWT 300s 自然过期失效；**不需要撤销名单（S4）**，RS 侧不需要认证存储，只需取得验签公钥 |
...
16	1. Q2c 的含义是：client 被禁用或撤销后，已签发的 Token **最长还能用 300s**。这个风险窗口由 Owner 接受。
17	2. 如果以后要求的失效时间短于 300s，需要重新裁定 Q2c，同时补上撤销名单的存储（S4）。
18	3. Q5 只确定了申请路径，**目前没有任何认证存储授权**。存储授权仍然只有阶段 A（`1b1a7aa`），而且只覆盖产品身份对象。
19	4. 不授权 AS 开发或部署、密钥生成、客户端注册、凭证签发，也不授权编写认证代码（Q8）。
```

> 说明：`Q2c` 记录系 Owner 2026-12-12 11:34 对话决定的转录；原文件第 7 行标注“只转录，不另作裁定”。

## 5. `14_` 目标登记表行位（原样摘录）

来源：`b944df3:14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md`

- 行 30（IQ-12 总矩阵行，当前证据状态为 `PROPOSED`）：

```text
30	| IQ-12 | Token TTL 与限流配额 | Phase 1 | `BLOCKER_PHASE1` | Ds Bit + 运维 | `PROPOSED`（数值为设计建议） | 部分 | IQ-10 |
```

- 行 125（处理顺序，第 6 批 Phase 1）：

```text
125	| 第 6 批（Phase 1） | IQ-03、IQ-04、IQ-06、IQ-12、IQ-16、IQ-20 | 实现前参数；依赖第 1–3 批结果 |
```

- 目标登记说明：
  1. 在 `b944df3` 的 `14_phase0_authority_adjudication/` 中，IQ-12 仅出现在 `PHASE0_OPEN_QUESTIONS_MATRIX.md:30` 与 `:125`；`DECISION_REGISTER.md` 只包含 Phase 0 七项（IQ-01/02/05/09/13/15/21），**没有 IQ-12 行**。
  2. 本单将 `PHASE0_OPEN_QUESTIONS_MATRIX.md:30` 列为目标登记行位；是否以及如何更新该行状态、是否新建 Phase 1 登记行，由 Owner 或授权维护人按 `DECISION_REGISTER.md:18-23` 的记录规则另行处理，本单不修改任何正式文件。
  3. 按 `DECISION_REGISTER.md:18-23`：只有书面裁定才进入登记；本单仅作为责任方确认稿，不自行改写正式登记。

## 6. 确认栏（已填写，Ds Bit 负责人 + 运维）

| 填写项 | 内容 |
|---|---|
| 确认事项一：Q2a Access Token TTL | 确认 `Q2a = 300 秒`（适用于 Access Token，不适用于 `client_secret`）：<br>☑ 同意登记　□ 不同意　□ 其他：________ |
| 确认事项二：Q2c 失效时限 | 确认 `Q2c = ≤ TTL（300s）`（依靠 JWT 300s 自然过期；不需要撤销名单 S4；RS 侧只需验签公钥）：<br>☑ 同意登记　□ 不同意　□ 其他：________ |
| `14_` 目标行位确认 | `PHASE0_OPEN_QUESTIONS_MATRIX.md:30`（IQ-12 行）：<br>☑ 确认　□ 不确认，理由：________ |
| 登记状态更新意见（如适用） | 确认登记；正式状态字段是否/如何更新由授权维护人按 `14_` 规则处理。 |
| 限流配额 / 环境区分是否另行处理 | ☑ 另行提交　□ 本次一并说明：________ |
| 前提 / 假设 | 独立于 Q3a（`Q3a = D：暂不决定`，不构成本登记前置条件）。 |
| 影响范围 | `Q2a=300s` 与 `Q2c=≤TTL（300s）` 的 `14_` 登记确认；不授权认证实现、AS、凭证、存储或部署。 |
| 生效条件 | 经责任方确认并完成 `14_` 正式登记后生效（本稿未修改正式登记文件）。 |
| Ds Bit 负责人签字 | `wuxiaoxian`（以 Ds Bit 负责人角色确认）　日期：2026-12-22 |
| 运维签字 | `wuxiaoxian`（以运维角色确认）　日期：2026-12-22 |
| 备注 | 原草稿状态为 `PROPOSED_NOT_APPROVED / AWAITING_SIGNOFF`；2026-12-22 经 `wuxiaoxian` 授权代填。本单不改变 `Q3a/Q10c/Q10d/Q5/Q8c` 当前状态。 |

## 7. 未决项栏

| 序号 | 未决事项 | 责任方 | 期望完成时间 |
|---|---|---|---|
| 1 | 限流配额与环境区分另行提交 | 待责任方指定 | 待定 |
| 2 | —（责任方未提出其他未决项） | — | — |
| 3 | — | — | — |

## 8. 登记与生效说明

- 本单不修改 `DECISION_REGISTER.md`、`PHASE0_OPEN_QUESTIONS_MATRIX.md`、`INTEGRATION_OPEN_QUESTIONS.md` 或任何 `OWNER_DECISION_*` 文件。
- `PHASE0_OPEN_QUESTIONS_MATRIX.md:30` 当前证据状态仍为 `PROPOSED（数值为设计建议）`；本单不改变该正式状态。
- 本单已由责任方 `wuxiaoxian` 于 2026-12-22 确认；是否及如何写入正式登记，由 Owner 或授权维护人另行处理。

## 9. 声明

**本文件为责任方确认稿：责任方 `wuxiaoxian`（兼任 Ds Bit 负责人、运维）于 2026-12-22 确认同意登记 `Q2a=300s` / `Q2c=≤TTL（300s）`，限流配额另行提交，并授权代填。仓库未改动，正式登记未修改；不构成实施授权，不改变 Q3a/Q10c/Q10d/Q5/Q8c 当前状态。**