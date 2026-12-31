# S1-D 证据包与前序阶段引用关系对账

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-D-OWNER-ACCEPTANCE-01` |
| 对账日期 | 2026-12-31（Asia/Shanghai） |
| 审核仓库 | `esanwu-bot/morrishk-site-upgrade-review` |
| 本工单分支基线 | `cd160fac4a1141f55d6acc83a8fed9492168db8d` |
| 结构化核验结果 | `01_s1d_acceptance_verification.json` |

## 1. 审核仓库提交链核对

从技术方案 R1 基线提交 `316bd8ecaea396646564a29e55ce8932a39ef7e1` 到 S1-D 证据包提交 `cd160fac4a1141f55d6acc83a8fed9492168db8d`，逐段验证父子关系、diff 文件状态和包根 `SHA256SUMS.txt`：

| 阶段/包 | 提交 | 父提交 | diff（新增/修改/删除） | 包文件数 | 包根清单 | 父提交匹配 |
|---|---|---|---|---:|---|---|
| S1-A R2 | `3935eb23ddd4a2844283f6ac516c38ccbf6db2e4` | `316bd8ecaea396646564a29e55ce8932a39ef7e1` | 20 / 0 / 0 | 20 | 17/17 OK | 是 |
| S1-A R3 | `6bb43af78112d535c6e488dd9130abbb958e9a3f` | `3935eb23ddd4a2844283f6ac516c38ccbf6db2e4` | 21 / 0 / 0 | 21 | 18/18 OK | 是 |
| S1-A R3 手册同步 | `2715a21b9f5b111a6bffcc65cdca8a7073d1805b` | `6bb43af78112d535c6e488dd9130abbb958e9a3f` | 7 / 0 / 0 | 7 | 4/4 OK | 是 |
| S1-B2 | `d973166fb448940b71e3f2f9d01a41dc813a2c10` | `2715a21b9f5b111a6bffcc65cdca8a7073d1805b` | 55 / 0 / 0 | 55 | 52/52 OK | 是 |
| S1-B2 LR-A | `7a7032223c16234a1f0dde0c7ab5bb3d63094254` | `d973166fb448940b71e3f2f9d01a41dc813a2c10` | 16 / 0 / 0 | 16 | 13/13 OK | 是 |
| S1-B2 LR-B | `48b97db5c35a9e44265b95e74c2a85e0539f05cf` | `7a7032223c16234a1f0dde0c7ab5bb3d63094254` | 27 / 0 / 0 | 27 | 24/24 OK | 是 |
| S1-C-A 原始 | `8dd690f7d60d31149cd11a2281d612296d68b71d` | `48b97db5c35a9e44265b95e74c2a85e0539f05cf` | 19 / 0 / 0 | 19 | 16/16 OK | 是 |
| S1-C-A REV1 | `1138ca6a00d11b44ff602488207ef4c62ce348c2` | `8dd690f7d60d31149cd11a2281d612296d68b71d` | 18 / 0 / 0 | 18 | 15/15 OK | 是 |
| S1-C-A REV2 | `e271510d32a8017589518cf423408b3b1628880a` | `1138ca6a00d11b44ff602488207ef4c62ce348c2` | 14 / 0 / 0 | 14 | 11/11 OK | 是 |
| S1-D 证据包 | `cd160fac4a1141f55d6acc83a8fed9492168db8d` | `e271510d32a8017589518cf423408b3b1628880a` | 15 / 0 / 0 | 15 | 12/12 OK | 是 |

**结论**：共 10 个父子关系（9 个前序包 + S1-D），均为单提交线性前进、仅新增文件；所有包根清单均为全量 OK。S1-C-A REV1 文件数为 18（14 个 `DELIVERY/` + 4 个包根），与文件数量对账记录一致。

## 2. S1-D 证据包路径对账

| 项 | 内容 |
|---|---|
| 工单引用路径 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-D-EVIDENCE-01/` |
| 该路径是否存在 | **不存在** |
| 实际提交内路径 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-D_READONLY_EVIDENCE_PACKAGE/` |
| 该路径是否存在 | **存在**，含 15 个文件 |
| 对应提交 | `cd160fac4a1141f55d6acc83a8fed9492168db8d`（父 `e271510`） |
| 清单复算 | 包根 `SHA256SUMS.txt` 12/12 OK；`DELIVERY/08_SHA256SUMS.txt` 10/10 OK |
| 结论与影响 | 工单引用的目录名与实际上游提交包名不一致，属于工单引用名称偏差；因提交 SHA、父提交、分支和实际路径唯一可识别且证据完整，**不构成阻断项**。建议 Owner 验收决定引用实际路径，不修改既有 S1-D 证据包。 |

## 3. 前序阶段引用关系核对

| 阶段 | 引用证据 | 核验结果 | 当前状态 |
|---|---|---|---|
| S1-A | 源码最终 HEAD `35a8e8c6fe96869fb3b886d0abaa67945f903160`；审核包 `3935eb2`/`6bb43af`/`2715a21`；本地交付 `wo-morrishk-dsbit-wo03-s1a-delivery-r3` | 提交链通过；本地清单 15/15 OK；源码工作树干净 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-B1 | 本地交付 `wo-morrishk-dsbit-wo03-s1b1-delivery-01`；无独立审核分支/包 | 本地清单 68/68 OK；证据链观察项已披露，未补造审核提交 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-B2 | 审核包 `d973166fb448940b71e3f2f9d01a41dc813a2c10`；本地交付 `wo-morrishk-dsbit-wo03-s1b2-delivery-01` | 提交链与包根清单 52/52 OK；本地清单 50/50 OK | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-B2 Ledger Registration | LR-A `7a70322`；LR-B `48b97db`；本地 `wo-morrishk-dsbit-wo03-s1b2-ledger-registration-01`（含 `OWNER_ACCEPTANCE_RECORD.md`、`INDEPENDENT_REVIEW_RECORD.md`、`EXECUTION_01`） | 提交链与包根清单通过；`EXECUTION_01` 清单 22/22 OK；Owner 接受记录在本地 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-C-A 原始 + 补充 01/02 | 审核包 `8dd690f`、`1138ca6`、`e271510`；本地 `S1_C_A_EVIDENCE`、`S1_C_A_SUPPLEMENT_01`、`S1_C_A_SUPPLEMENT_02` | 提交链与包根清单通过；本地清单 12/12、13/13、9/9 OK | `OWNER_ACCEPTED_WITH_DISCLOSURE`（见 §4） |
| S1-D | 审核包 `cd160fac`（实际路径见 §2） | 相对父提交 15 新增/0 修改/0 删除；根 12/12 OK；交付 10/10 OK | 待 Owner 阶段验收决定（`COMPLETED_PENDING_OWNER_ACCEPTANCE`） |

## 4. S1-C-A 已接受与 S1-D 待验收的状态区分

1. **S1-D 证据包归档时点**：S1-D 证据包（`cd160fac`）由 `cd160fac` 的 `DELIVERY/00_S1C_A_ACCEPTANCE_STATUS_NOTE.md` 记录 S1-C-A 为 `COMPLETED_PENDING_OWNER_ACCEPTANCE`；`DELIVERY/02_s1d_delivery_index.md` 与 `DELIVERY/05_s1d_open_items_and_disclosures.md` 同步保留该待验收状态。该记录是当时状态的真实快照，且明确未自行登记 Owner 接受。
2. **后续 Owner 接受**：之后 Owner 已明确接受 S1-C-A（原始 + 补充 01/02）为 `OWNER_ACCEPTED_WITH_DISCLOSURE`，并归档于本地 `E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1c-readonly-role-acl-01\OWNER_ACCEPTANCE_RECORD.md`（SHA-256 `663b33e76ceb375a8cb082e7d611224f524a231d8dd14d98f72ea69bb7c8ae74`）。该记录保留全部披露并明确不授权 `S1-C-B`。
3. **当前状态**：以最新 Owner 接受记录为准，S1-C-A 为 `OWNER_ACCEPTED_WITH_DISCLOSURE`；旧 S1-D 证据包内的“待验收”记录仅属于历史快照，不回写修改既有证据包，也不与新接受记录矛盾。
4. **S1-D 状态**：S1-D 证据包复核虽为 `PASS_WITH_DISCLOSURE`，但复核不等于阶段验收；本工单仅整理验收材料，S1-D 阶段验收仍为待 Owner 决定，Agent 不自行登记接受。

## 5. 复核记录可追溯性说明

- S1-D 既有包内未包含单独的独立复核记录文件；其复核结论 `PASS_WITH_DISCLOSURE` 来自 Owner 前序复核通知（已作为本工单已知基准注明），且前序复核明确限制：未访问本地工作树，本地七组证据的 SHA-256 复算属于执行侧报告结果；S1-D 汇总既有报告不代表重新执行 PostgreSQL 测试或数据库验证。
- 本工单将上述限制保留于 `S1_D_DISCLOSURES_AND_OPEN_ITEMS.md` 与审核报告；不补造独立复核文件。
