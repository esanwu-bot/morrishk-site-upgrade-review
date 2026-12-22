# REGISTRATION_CHANGELOG

| 项 | 内容 |
|---|---|
| 工单 | `P1-2-IQ-OWNER-DECISION-20261222-01` 阶段 B（正式登记更新准备） |
| 执行日期 | `2026-12-22` |
| 执行现场 | 独立干净基线 worktree：`E:\workspace\.scratch\wo_iq_archive\repo` |
| 基线提交 | `77fe37499b9f867fcad1551f0516c8f2c10ea125` |
| Owner / 决策人 | `wuxiaoxian` |
| 依据 | `14_phase0_authority_adjudication/OWNER_DECISION_IQ11_IQ21_IQ12.md` |
| 状态口径 | 责任方确认 / Owner 决定 / 正式登记 / 独立 Reviewer 验收四类字段独立；旧 `DECIDED` 仅等同 `OWNER_DECIDED`，不等同 `REGISTERED` |
| 提交/推送 | **未执行 `git commit`、`git push`、分支切换**；主工作树未触碰 |

## 1. Owner 决定条款索引

| 条款 | 内容 |
|---|---|
| OD-1（IQ-11） | 接受 B：Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换；不含 JWT 签名密钥管理；轮换窗口/双活窗口/执行方式/审计记录/凭据保管要求继续 `OPEN`；不授权实际凭据操作 |
| OD-2（IQ-21） | 接受 A：允许本地/预发非生产凭证，严格隔离，禁止指向生产数据；逐项接受三项附加限制（仅非生产域名和非生产数据；`client_secret` 不进入 Git、文档或提交历史；测试结束后撤销凭证）；操作授权边界仅政策方向；兼任确认，非独立双人交叉确认 |
| OD-3（IQ-12） | 仅 Q2a（Access Token TTL=300s）与 Q2c（禁用或撤销后失效时限 ≤ TTL 300s）子项纳入正式登记；限流配额、环境区分、Q2b 继续 `OPEN`；IQ-12 整体不得标 `CLOSED`；Q2c 的 JWT 自然过期仅作为条件性历史实现假设 |
| OD-4（不变边界） | `Q3a = D（暂缓）`、`Q10c = OPEN`、`Q10d = OPEN`、`Q5` 无认证存储授权、`Q8c` 无 JWT 验签授权 |

## 2. 文件状态与哈希变更

### 2.1 `14_phase0_authority_adjudication/OWNER_DECISION_IQ11_IQ21_IQ12.md`（新增）

| 项 | 内容 |
|---|---|
| 修改前状态 | 不存在 |
| 修改后状态 | 文档性质：Owner 书面决定固化（正式登记依据）；固化 OD-1 ~ OD-4；签署列不代签；独立 Reviewer 验收 `PENDING` |
| 对应条款 | OD-1 / OD-2 / OD-3 / OD-4 |
| 修改前 SHA256 | —（新增） |
| 修改后 SHA256 | `ce4b0cb1a31d04a2f99e04cac3554cd2ab57e8121a08c349f9908a41eb8946c3` |

### 2.2 `14_phase0_authority_adjudication/DECISION_REGISTER.md`

| 项 | 内容 |
|---|---|
| 修改前状态 | v1.2（2026-11-17）；已登记 3 项（IQ-01/02/13）；IQ-21 行全部为空；状态 `待签署`、Reviewer 验收未完成 |
| 修改后状态 | v1.3（2026-12-22）；已登记 4 项（IQ-01/02/13/21）；IQ-21 行按 Owner 决定 A + 三项附加限制填写，标注兼任确认、非独立双人交叉确认；签署列保持 `待签署`；独立 Reviewer 验收 `PENDING`；已裁定 4/7，未裁定 3/7（IQ-05/09/15） |
| 对应条款 | OD-2、OD-4 |
| 改动位置 | 头部元数据；§2 登记表 IQ-21 行；§2 状态字段口径与登记说明；§2.4 签署与验收登记表（新增 IQ-21 行、Reviewer 列统一为 `PENDING`）；§2.5 收窄为剩余三项；新增 §2.6 IQ-21 裁定全文（转录）；§6 当前登记结果与结论 |
| 修改前 SHA256 | `68b6b259ac1d61ceab59f4bfa61849dae49097e68711d8c9a23e6af828b8daf0` |
| 修改后 SHA256 | `4f041b58f2a1bdf526f50ff9f2421797a02ebee5bf8b87276c6d9e3d178728db` |

### 2.3 `14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md`

| 项 | 内容 |
|---|---|
| 修改前状态 | v1.2（2026-11-17）；IQ-11 / IQ-12 / IQ-21 均 `OPEN`；Phase 0 完成度 3/7 |
| 修改后状态 | v1.3（2026-12-22）。IQ-11：责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`、Owner `OWNER_DECIDED`（B，不含 JWT 签名密钥，其余细节 `OPEN`）、正式登记 `REGISTERED`（对象：IQ-11）、Reviewer `PENDING`。IQ-12：责任方确认 `RESPONSIBLE_PARTY_CONFIRMED_PARTIAL`（仅 Q2a/Q2c）、Owner 仅 Q2a/Q2c `OWNER_DECIDED`（其他与整体 `OPEN`）、正式登记仅 Q2a/Q2c `REGISTERED`（整体仍部分登记、不得 `CLOSED`）、Reviewer `PENDING`。IQ-21：责任方确认 `RESPONSIBLE_PARTY_CONFIRMED`、Owner `OWNER_DECIDED`（A + 三项附加限制；兼任确认）、正式登记 `REGISTERED`（对象：IQ-21）、Reviewer `PENDING`。完成度 4/7（IQ-01/02/13/21 已登记；IQ-05/09/15 未裁） |
| 对应条款 | OD-1 / OD-2 / OD-3 / OD-4 |
| 改动位置 | 头部版本/日期/状态规则/证据标签/裁定依据；§1 总矩阵 IQ-11（行 29）、IQ-12（行 30）、IQ-21（行 39）及责任方确认/状态术语说明；§2 各 IQ 明细（IQ-21 更新为完整裁定内容，IQ-05/09/15 保持 OPEN）；状态索引说明；§4 阶段冻结门槛与完成度；§5 与原始台账一致性（改为已同步 v1.4） |
| 修改前 SHA256 | `fa245e6121f5e8a9ebb2dadda4a3f99fc7611e19aa094be61a7886bf7ff54339` |
| 修改后 SHA256 | `6f423e4f240e2ae20a55e52bd85d65df5e82ee582568c96227252fe362253d47` |

### 2.4 `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md`

| 项 | 内容 |
|---|---|
| 修改前状态 | v1.3（2026-11-17）；IQ-01/02/13 `DECIDED`；其余 19 项 `OPEN`；IQ-11/12/21 裁定记录均为空 |
| 修改后状态 | v1.4（2026-12-22）。IQ-01/02/13/11/21 正式 `REGISTERED`；IQ-12 仅 Q2a/Q2c 子项 `REGISTERED` 且整体仍部分登记、不得 `CLOSED`；其余 16 项仍 `OPEN`（合计 17 项未完全关闭，含 IQ-12）；独立 Reviewer 验收均 `PENDING`；新增四类状态说明及旧 `DECIDED` 映射 |
| 对应条款 | OD-1 / OD-2 / OD-3 / OD-4 |
| 改动位置 | 头部元数据/状态/裁定依据；v1.4 状态说明；§0 总览 IQ-11（行 46）、IQ-12（行 47）、IQ-21（行 56）及 `DECIDED` 注释；IQ-11 选项 B 与裁定记录（含范围、排除 JWT 签名密钥、细节 OPEN、不授权凭据操作）；IQ-12 裁定记录（仅 Q2a/Q2c、部分登记、Q2c 条件性历史假设及不变边界）；IQ-21 裁定记录（责任方政策方向、Owner 三项附加限制、操作授权边界、兼任口径）；附录裁定记录表追加 IQ-11/12/21 三行 |
| 修改前 SHA256 | `28abef441a819c33160503929e3204f49a3e695091c4da693f966c913cf2037a` |
| 修改后 SHA256 | `f2b3ca05c46952295965015382f0ec73f9c615af9c58788fa06f7149eea9f75d` |

### 2.5 目录索引 README（最小状态同步）

| 文件 | 修改前状态 | 修改后状态 | 对应条款 | 旧 SHA256 | 新 SHA256 |
|---|---|---|---|---|---|
| `14_phase0_authority_adjudication/README.md` | v1.2（2026-11-17）；写“IQ-01/02/13 已 DECIDED，其余 19 项 OPEN”，§8 写 IQ-21 仍 OPEN | v1.3（2026-12-22）；同步五项目正式登记与 IQ-12 部分登记；文件清单加入 `OWNER_DECISION_IQ11_IQ21_IQ12.md`；新增 §9 登记状态与不变边界；§3 加历史调查文本注记 | OD-1 / OD-2 / OD-3 / OD-4 | `42b6b0b9f75503568cf0f10d4ae72af0e7b89814d6f8f1200fc53fb671d382ad` | `0d184147e15b6adf4d7cf7ffac0e99fc8d0bb0b04c03eb9a1b03a064618c64af` |
| `12_dsbit_business_api_integration_design/README.md` | v1.4（2026-11-17）；复核方法写“IQ-01/02/13 已登记，其余 19 项”；冻结阻断仍含 IQ-21 | v1.5（2026-12-22）；仅同步正式登记状态与正文引用：IQ-01/02/13/11/21 已 `REGISTERED`，IQ-12 仅 Q2a/Q2c 子项登记（整体部分登记），IQ-21 已登记；未改动主设计与契约候选稿 | OD-1 / OD-2 / OD-3 / OD-4 | `e1438a28a95f10414cbc5bf7d6ce488be4dbd1ccc10bea5a322a389582c0abab` | `520ca336c2853be544980a40bfcecb5abe9a67cc06ea5122bd0c3eec150d67a5` |

### 2.6 `SHA256SUMS.txt` 更新

| 文件 | 修改前状态 | 修改后状态 | 新 SHA256 |
|---|---|---|---|
| `14_phase0_authority_adjudication/SHA256SUMS.txt` | 3 个旧哈希（README / MATRIX / DECISION_REGISTER） | 更新 README、MATRIX、DECISION_REGISTER 哈希，新增 `OWNER_DECISION_IQ11_IQ21_IQ12.md` 行；其余条目不变 | `7b1720eaa2af1d1a2b632ff7f8cf3b9cb797a43710ec33812d603fda03f1c691` |
| `12_dsbit_business_api_integration_design/SHA256SUMS.txt` | 1 个旧哈希（README / INTEGRATION 两项旧值） | 更新 README、INTEGRATION_OPEN_QUESTIONS.md 哈希；其余条目不变 | `b2f95fc1659024b3d19c33e49ca52d12c12ce095072adfde27eeb6f39913398a` |

> 校验方式：逐项以实测 `Get-FileHash -Algorithm SHA256` 核对清单；两目录清单校验结果均为 `ALL OK`。

## 3. 未修改范围

- 未修改 `icpdf-extractor` 任何代码、测试或配置。
- 未修改主设计文档、契约候选稿、OpenAPI 示例、Ds Bit 权威基线、IQ-01/02/05/09/15 专项证据/简报、EVIDENCE_INDEX。
- 未修改 IQ-10 相关确认稿或 Reviewer 补充结论；IQ-10 仍为部分确认，不纳入本次登记。
- 未修改其他目录或其他无关决策记录。
- 未创建、签发、存储、分发或使用任何凭据；未实施 OAuth/AS、JWT 验签、密钥管理、DDL/迁移或部署。
- 未执行 `git commit`、`git push`、分支切换或工作树清理；主工作树 `E:\workspace\独立站\morrishk-site-upgrade-review` 保持原现场。

## 4. Reviewer 验收状态

IQ-11、IQ-12（Q2a/Q2c 子项）、IQ-21 的独立 Reviewer 验收均为 `PENDING`。本次仅完成 Owner 决定的正式登记文本更新与哈希同步，不等同签署、独立验收、契约冻结或实现授权。