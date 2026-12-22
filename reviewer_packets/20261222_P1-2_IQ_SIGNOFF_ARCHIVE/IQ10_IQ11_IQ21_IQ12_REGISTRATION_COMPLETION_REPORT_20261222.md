# IQ-10 / IQ-11 / IQ-21 / IQ-12 归档与登记准备完成报告（2026-12-22）

| 字段 | 内容 |
|---|---|
| 任务名称 | P1-2 上游责任方确认稿归档与权威登记准备（2026-12-22） |
| 报告性质 | 执行方归档与登记准备报告（**非正式登记，非 Owner 裁定，非实施授权**） |
| 编制日期 | 2026-12-22 |
| 归档基线 | `18afee9ecf5d8f924a01600e4af194abb649f65c` |
| 归档分支 | `review/20261222-p1-2-iq-signoff-archive` |
| 归档包 | `reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/` |
| 总体状态 | 责任方确认稿已归档；哈希自检完成；登记草案已准备；**独立 Reviewer 复核尚未执行；正式登记尚未写入** |

## 1. 完成度总览

| 事项 | 责任方确认 | 归档提交 | 哈希自检 | 独立 Reviewer 复核 | 正式登记 | 仍待决 |
|---|---|---|---|---|---|---|
| IQ-10 | 已确认 B（责任方） | 已归档 | 通过（与原件一致） | 待复核 | 未写入 | B 的语义核对（API Base URL vs OAuth issuer）；不得扩展为 Q10c 已冻结 |
| IQ-11 | 已确认 B（责任方，仅 `client_secret`） | 已归档 | 通过（与原件一致） | 待复核 | 未写入 | 轮换窗口 / 双活窗口、轮换执行方式、审计记录要求、凭据保管要求 |
| IQ-21 | 已确认 A（责任方标记双方一致；同一人兼任两角色） | 已归档 | 通过（与原件一致） | 待复核 | 未写入 | 适用范围与确认记录核对；原建议附加条件另行确认 |
| IQ-12 | 已确认 TTL 与失效时限子项 | 已归档 | 通过（与原件一致） | 待复核 | 未写入 | 限流配额与环境区分另行提交；IQ-12 不得整体关闭 |

## 2. 归档执行记录

1. 已将四份责任方确认稿原样复制到独立回收包，字节数及 SHA256 与原件一致：
   - `WO-IQ10_DOMAIN_TOPOLOGY_SIGNOFF_DRAFT.md` — 4,719 B — `a395b15c3288b2ba53955ea7a9ec6aaa56f1c01d72a2e8cd4acd239687e15d72`
   - `WO-IQ11_CLIENT_SECRET_ROTATION_SIGNOFF_DRAFT.md` — 6,465 B — `422ffc67c2210a001898e740bce4c9ffca483cb743c0c66f6dd9b7104b17dd0c`
   - `WO-IQ21_NONPROD_CREDENTIALS_SIGNOFF_DRAFT.md` — 6,271 B — `830de209e9103fdc85239949699bf24f03f77d45ae3309a4c4671b5326c65f73`
   - `WO-IQ12_TTL_300S_REGISTER_DRAFT.md` — 9,526 B — `44bfceeb4d34ec779e754e919199af7ad4838a629a7c89463a5eab6a0aed3d0c`
2. 四份确认稿保留原状态 `RESPONSIBLE_PARTY_CONFIRMED / PENDING_OFFICIAL_REGISTRATION`，未决项原样保留。
3. 已生成 `ARCHIVE_INDEX_20261222.md`、`REGISTRATION_DRAFT_IQ10_IQ11_IQ21_IQ12_20261222.md`、`INDEPENDENT_REVIEW_CHECKLIST_20261222.md` 与本报告；`SHA256SUMS.txt` 覆盖本包全部文件（不含其自身）。
4. 归档包为独立回收包，未覆盖任何既有决策文件或正式登记文件。
5. 归档分支仅从 `18afee9` 增加上述独立回收包；未修改 `src/`、API 代码、既有契约或设计文档。

## 3. 已确认 / 已登记 / 仍待决 三层区分

### 3.1 已确认（责任方确认，尚未正式登记）

- **IQ-10**：B（复用 `dsb.<domain>/api/v1`）；确认人 `wuxiaoxian` 兼任运维 + 安全；2026-12-22。
- **IQ-11**：B（Ds Bit 团队全权负责，仅限 `client_secret`）；确认人 `wuxiaoxian` 兼任安全 + 运维；2026-12-22。
- **IQ-21**：A（允许本地/预发非生产凭证，严格隔离，禁止指向生产数据）；确认人 `wuxiaoxian` 兼任客户业务负责人 + 安全；2026-12-22；标记“双方一致”，但为同一人兼任两角色。
- **IQ-12**：同意登记 `Q2a=300s` / `Q2c=≤TTL（300s）`；确认人 `wuxiaoxian` 兼任 Ds Bit 负责人 + 运维；2026-12-22；限流配额与环境区分另行提交。

### 3.2 已登记（正式权威登记）

- **无**。本任务未修改 `DECISION_REGISTER.md`、`PHASE0_OPEN_QUESTIONS_MATRIX.md` 或 `INTEGRATION_OPEN_QUESTIONS.md`；正式登记仍待 Owner 或授权维护人执行。

### 3.3 仍待决 / 未完成

- IQ-10：正式登记前核对 B 的方案语义（`dsb.<domain>/api/v1` 是 API Base URL 还是 OAuth issuer 标识）；不得扩大为 Q10c 裁定。
- IQ-11：轮换窗口 / 双活窗口、轮换执行方式、审计记录要求、凭据保管要求待补充；不包含 JWT 签名密钥轮换。
- IQ-21：正式登记前核对适用范围与确认记录；原设计文档建议中的附加条件未在本次勾选中另行确认；不构成部署或生产授权。
- IQ-12：限流配额与环境区分另行提交；IQ-12 整体不得标记为 `CLOSED`；`DECISION_REGISTER.md`（`b944df3`）无 IQ-12 行。
- 独立 Reviewer 复核尚未执行（见 `INDEPENDENT_REVIEW_CHECKLIST_20261222.md`）。

## 4. 建议的后续顺序（供 Owner 参考）

1. **独立 Reviewer 复核**本归档包：核对四份确认稿 SHA256、内容与提交一致；确认责任方确认与正式登记未混写；确认 IQ-10 未被扩大为 Q10c 已冻结；确认 IQ-11 未混入 JWT 签名密钥轮换；确认 IQ-21 未扩大为部署/生产授权；确认 IQ-12 仅关闭已确认子项（且整体不 CLOSED）。
2. 复核通过后，由 **Owner 或授权维护人**按 `DECISION_REGISTER.md:18-23` 执行正式登记/状态更新；本包仅提供登记草案，不代替正式登记。
3. 形成正式登记记录后，再提交 Owner 作为下一轮决策输入；是否解除 Q3a 暂缓、是否启动 Q10c/Q10d 选型或实现，均需 Owner 另行决定。

## 5. 当前授权边界（保持不变）

| 事项 | 状态 |
|---|---|
| Q3a AS 方向 | **D · 暂缓** |
| Q10c issuer | **OPEN** |
| Q10d JWT Token 校验方式 | **OPEN** |
| Q5 认证存储 | **无授权** |
| Q8c JWT 验签实现 | **无授权** |

- 不解除 Q3a 暂缓。
- 不启动 Q10c / Q10d 选型或实现。
- 不改动 API 代码，不编写技术比较材料，不授权部署、生产凭证、认证存储或 AS。
- 本归档提交本身不构成任何实施授权。

## 6. 声明

本报告为执行方归档与登记准备报告，**不是独立 Reviewer 结论，不是正式权威登记，也不是 Owner 决策或实施授权**。正式登记以 Owner 或授权维护人实际写入并签署的登记文件为准。