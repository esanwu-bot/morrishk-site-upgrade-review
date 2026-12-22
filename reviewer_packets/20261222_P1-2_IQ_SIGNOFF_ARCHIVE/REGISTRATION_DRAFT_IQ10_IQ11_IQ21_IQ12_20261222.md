# IQ-10 / IQ-11 / IQ-21 / IQ-12 权威登记草案（2026-12-22）

| 字段 | 内容 |
|---|---|
| 文档性质 | **权威登记草案（DRAFT / NOT_REGISTERED）** |
| 状态 | `DRAFT_PREPARED / NOT_ENTERED_IN_OFFICIAL_REGISTER` |
| 编制日期 | 2026-12-22 |
| 依据 | `reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/` 四份责任方确认稿 |
| 边界 | 本文件仅供 Owner 或授权维护人核对与正式登记使用；**不修改** `DECISION_REGISTER.md`、`PHASE0_OPEN_QUESTIONS_MATRIX.md`、`INTEGRATION_OPEN_QUESTIONS.md`，不构成实施授权 |

> 依据 `14_phase0_authority_adjudication/DECISION_REGISTER.md:18-23`：只有书面裁定才进入正式登记表；执行 Agent 不得代填正式登记表的“决策人”“结论”“日期”三列。本草案明确区分 **已确认（责任方） / 已登记（正式） / 仍待决** 三种口径。

## 1. 状态口径总表

| 事项 | 责任方确认（已确认） | 正式登记（已登记） | 仍待决 / 未完成 | 当前归类 |
|---|---|---|---|---|
| IQ-10 | 责任方 `wuxiaoxian`（兼任运维 + 安全）于 2026-12-22 确认 **B**：复用 `dsb.<domain>/api/v1` | **未登记**（正式文件未修改） | 正式登记前需核对 B 的方案语义（API Base URL 还是 OAuth issuer 标识）；不得扩大为 Q10c 裁定 | **已确认，待语义核对及正式登记** |
| IQ-11 | 责任方 `wuxiaoxian`（兼任安全 + 运维）于 2026-12-22 确认 **B**：Ds Bit 团队全权负责（仅 `client_secret`） | **未登记**（正式文件未修改） | 轮换窗口 / 双活窗口、轮换执行方式、审计记录要求、凭据保管要求待补充；不涉及 JWT 签名密钥轮换（Q10d OPEN） | **部分确认，细节仍待决** |
| IQ-21 | 责任方 `wuxiaoxian`（兼任客户业务负责人 + 安全）于 2026-12-22 确认 **A（双方一致）**：允许本地/预发非生产凭证，严格隔离，禁止指向生产数据 | **未登记**（正式文件未修改） | 正式登记前核对适用范围与确认记录；原设计文档建议中的附加条件未在本次勾选中另行确认；非生产凭证，不构成部署或生产授权 | **已确认，待核对及正式登记** |
| IQ-12 | 责任方 `wuxiaoxian`（兼任 Ds Bit 负责人 + 运维）于 2026-12-22 **同意登记** `Q2a=300s` / `Q2c=≤TTL（300s）`；限流配额与环境区分另行提交 | **未登记**（正式文件未修改；`DECISION_REGISTER.md` 无 IQ-12 行） | 限流配额与环境区分另行提交；**不得整体关闭 IQ-12** | **TTL 子项已确认，其他仍待决** |

## 2. 拟登记内容（供 Owner / 授权维护人采用或修改）

### 2.1 IQ-10

| 字段 | 拟登记内容 |
|---|---|
| 问题编号 | IQ-10 |
| 责任方 | 运维 + 安全 |
| 确认记录 | `WO-IQ10_DOMAIN_TOPOLOGY_SIGNOFF_DRAFT.md`（SHA256 `a395b15c3288b2ba53955ea7a9ec6aaa56f1c01d72a2e8cd4acd239687e15d72`） |
| 责任方确认结果 | B：复用 `dsb.<domain>/api/v1`；确认人 `wuxiaoxian`（兼任运维、安全）；确认日期 2026-12-22 |
| 拟登记目标 | `INTEGRATION_OPEN_QUESTIONS.md:470-474` 裁定记录表；`PHASE0_OPEN_QUESTIONS_MATRIX.md:28` 证据/状态列由授权维护人处理 |
| 登记前必须核对 | 核对 IQ-10 原问题（API 域名与环境拓扑）及 B 的方案语义：`dsb.<domain>/api/v1` 究竟是 API Base URL 还是 OAuth issuer 标识；不得直接等同于 Q10c issuer 值 |
| 边界 | **不构成 Q10c（issuer）已正式选定**；`Q10c = OPEN`、`Q10d = OPEN` 保持不变 |

建议登记文案（草案，未写入正式文件）：

> 责任方确认（2026-12-22，运维 + 安全，确认人 `wuxiaoxian` 兼任）：IQ-10 选择 B（复用 `dsb.<domain>/api/v1`）。正式登记前须核对 `dsb.<domain>/api/v1` 属于 API Base URL 还是 OAuth issuer 标识；本项不构成对 Q10c issuer 的裁定，Q10c 仍为 OPEN。

### 2.2 IQ-11

| 字段 | 拟登记内容 |
|---|---|
| 问题编号 | IQ-11 |
| 责任方 | 安全 + 运维 |
| 确认记录 | `WO-IQ11_CLIENT_SECRET_ROTATION_SIGNOFF_DRAFT.md`（SHA256 `422ffc67c2210a001898e740bce4c9ffca483cb743c0c66f6dd9b7104b17dd0c`） |
| 责任方确认结果 | B：Ds Bit 团队全权负责（仅限 OAuth 客户端注册与 `client_secret` 轮换）；确认人 `wuxiaoxian`（兼任安全、运维）；确认日期 2026-12-22 |
| 拟登记目标 | `INTEGRATION_OPEN_QUESTIONS.md:511-515` 裁定记录表；`PHASE0_OPEN_QUESTIONS_MATRIX.md:29` 证据/状态列由授权维护人处理 |
| 仍待决 | 轮换窗口 / 双活窗口、轮换执行方式、审计记录要求、凭据保管要求（待责任方另行补充） |
| 边界 | **不包含 Q10d 的 JWT 签名密钥管理与轮换**；`Q10d = OPEN` |

建议登记文案（草案，未写入正式文件）：

> 责任方确认（2026-12-22，安全 + 运维，确认人 `wuxiaoxian` 兼任）：IQ-11 选择 B（Ds Bit 团队全权负责），仅限 OAuth 客户端注册与 `client_secret` 轮换；不包含 JWT 签名密钥轮换。轮换窗口、执行方式、审计记录及凭据保管要求仍待责任方补充确认。

### 2.3 IQ-21

| 字段 | 拟登记内容 |
|---|---|
| 问题编号 | IQ-21 |
| 责任方 | 客户业务负责人 + 安全 |
| 确认记录 | `WO-IQ21_NONPROD_CREDENTIALS_SIGNOFF_DRAFT.md`（SHA256 `830de209e9103fdc85239949699bf24f03f77d45ae3309a4c4671b5326c65f73`） |
| 责任方确认结果 | A：允许本地/预发非生产凭证，严格隔离，禁止指向生产数据；确认人 `wuxiaoxian` 同时以客户业务负责人、安全两个角色确认；确认日期 2026-12-22 |
| 一致性记录 | 责任方标记“双方一致”；**实际为同一人兼任两个签字角色，不是两个独立人员交叉确认** |
| 拟登记目标 | `DECISION_REGISTER.md:37`（IQ-21 行）；`INTEGRATION_OPEN_QUESTIONS.md:918-922` 裁定记录表 |
| 登记前核对 | 核对适用范围与确认记录；原设计文档建议中的附加条件（非生产域名、非生产数据、secret 不进入 Git、测试结束即撤销等）未在本次勾选中另行确认 |
| 边界 | 仅限非生产凭证许可；**不构成部署授权、生产凭证授权或生产数据访问授权**；生产凭证仍明确禁止 |

建议登记文案（草案，未写入正式文件）：

> 责任方确认（2026-12-22，客户业务负责人 + 安全；确认人 `wuxiaoxian` 兼任两角色并标记双方一致，非两名独立人员交叉确认）：IQ-21 选择 A（允许本地/预发非生产凭证，严格隔离，禁止指向生产数据）。本项仅限非生产凭证许可，不构成部署或生产授权；原设计文档建议中的附加条件未在本次勾选中另行确认。

### 2.4 IQ-12

| 字段 | 拟登记内容 |
|---|---|
| 问题编号 | IQ-12 |
| 责任方 | Ds Bit 负责人 + 运维 |
| 确认记录 | `WO-IQ12_TTL_300S_REGISTER_DRAFT.md`（SHA256 `44bfceeb4d34ec779e754e919199af7ad4838a629a7c89463a5eab6a0aed3d0c`） |
| 责任方确认结果 | 同意登记 `Q2a=300s`（Access Token TTL，不适用于 `client_secret`）与 `Q2c=≤TTL（300s）`（依靠 JWT 300s 自然过期，不需要撤销名单 S4，RS 侧只需验签公钥）；确认人 `wuxiaoxian`（兼任 Ds Bit 负责人、运维）；确认日期 2026-12-22 |
| 限流配额 / 环境区分 | 另行提交（本次未确认） |
| 拟登记目标 | `PHASE0_OPEN_QUESTIONS_MATRIX.md:30`（IQ-12 总矩阵行）；同文件 `:125` 第 6 批（Phase 1）。`DECISION_REGISTER.md`（`b944df3`）没有 IQ-12 行，是否新增行由授权维护人按规则处理 |
| 边界 | **只登记已确认的 TTL 与失效时限子项**；**不得把整个 IQ-12 标记为 `CLOSED`**；限流配额与环境区分仍待决 |
| 独立性 | 依据 `OWNER_DECISION_P1-2_Q2a_TTL_20261212.md:10,20` 与 `OWNER_DECISION_P1-2_Q2c_Q5_20261212.md:12,16-17`，本登记不以 Q3a 为前置；`Q3a = D（暂缓）` 不变 |

建议登记文案（草案，未写入正式文件）：

> 责任方确认（2026-12-22，Ds Bit 负责人 + 运维；确认人 `wuxiaoxian` 兼任）：同意登记 `Q2a=300s` 与 `Q2c=≤TTL（300s）`，独立于 Q3a。限流配额与环境区分另行提交；本登记仅覆盖 TTL 及失效时限子项，不将 IQ-12 整体标记为 CLOSED。

## 3. 未执行的正式登记动作（明确记录）

- 未修改 `14_phase0_authority_adjudication/DECISION_REGISTER.md`。
- 未修改 `14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md`。
- 未修改 `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md`。
- 未修改任何既有 `OWNER_DECISION_*` 文件、设计文档或契约正文。
- 本草案须经独立 Reviewer 核对，并由 Owner 或授权维护人正式登记后方可作为权威登记记录。