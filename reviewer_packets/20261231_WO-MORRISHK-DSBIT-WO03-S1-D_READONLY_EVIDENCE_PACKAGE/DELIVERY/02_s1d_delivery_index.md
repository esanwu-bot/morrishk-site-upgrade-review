# S1-D 交付物索引（已接受/待验收成果汇总）

| 阶段 | 交付位置 / 审核提交 | 核心交付证据 | 当前状态 |
|---|---|---|---|
| S1-A（R1–R3 + 手册同步） | 源码分支 `feat/wo-morrishk-dsbit-wo03-s1a`，最终 HEAD `35a8e8c6fe96869fb3b886d0abaa67945f903160`；审核包 R2 `3935eb23ddd4a2844283f6ac516c38ccbf6db2e4`、R3 `6bb43af78112d535c6e488dd9130abbb958e9a3f`、手册同步 `2715a21b9f5b111a6bffcc65cdca8a7073d1805b`；本地 `wo-morrishk-dsbit-wo03-s1a-delivery-r3` | 实施报告、测试报告、剩余缺口、变更矩阵、R3 回滚边界审查、fail-closed 回滚 SQL、146/52/22 测试日志 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-B1（隔离库迁移 0004A/0005 与 PBK 回填） | 本地 `wo-morrishk-dsbit-wo03-s1b1-delivery-01`；无单独审核分支提交（见 `03_s1d_commit_and_delivery_verification.md`） | 执行报告、68 项交付清单、0004A/0005 日志与对象检查、48/48 真实 PostgreSQL 验证、PBK 回填 3/0/0/0、rollback 拒绝指纹 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-B2（0004B PBK NOT NULL 收紧） | 审核包 `d973166fb448940b71e3f2f9d01a41dc813a2c10`（分支 `review/20261231-wo-morrishk-dsbit-wo03-s1-b2`）；本地 `wo-morrishk-dsbit-wo03-s1b2-delivery-01` | 执行报告、52 项审核包清单、50 项本地清单、9/9 PBK 终检、19/19 结构验证、48/48 真实 PostgreSQL 验证、31 passed 回归 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-B2-Ledger Registration（S1-LR-B/C） | LR-A 审核包 `7a7032223c16234a1f0dde0c7ab5bb3d63094254`；LR-B 审核包 `48b97db5c35a9e44265b95e74c2a85e0539f05cf`；本地 `wo-morrishk-dsbit-wo03-s1b2-ledger-registration-01` | 工单 v1.1、Owner 授权记录、事务日志、`schema_migrations` 0→3、LR-C 15/15 + 11/11、Owner 接受记录 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-C-A 原始只读核查 | 审核包 `8dd690f7d60d31149cd11a2281d612296d68b71d`（分支 `review/20261231-wo-morrishk-dsbit-wo03-s1-c-a`）；本地 `wo-morrishk-dsbit-wo03-s1c-readonly-role-acl-01\S1_C_A_EVIDENCE` | 实例/数据库/角色/权限清点、Business Read 对象依赖与白名单、PUBLIC/默认 ACL 报告、S1-C-B 未执行 SQL 草案 | `COMPLETED_PENDING_OWNER_ACCEPTANCE`（见状态说明） |
| S1-C-A 补充 01（实例级 PUBLIC CONNECT） | 审核包 `1138ca6a00d11b44ff602488207ef4c62ce348c2`（REV1）；本地 `S1_C_A_SUPPLEMENT_01` | 10 个数据库、9 个生效 PUBLIC CONNECT（8 非模板 + template1）、角色实例级作用范围评估、v1.1 工单/方案/SQL/验证/授权申请 | 复核 `PASS_WITH_DISCLOSURE`，合并等待 Owner 最终验收 |
| S1-C-A 补充 02（`pg_hba` `trust` 与文件数量） | 审核包 `e271510d32a8017589518cf423408b3b1628880a`（REV2）；本地 `S1_C_A_SUPPLEMENT_02` | `pg_hba.conf` 规则只读核查、`127.0.0.1/32 trust` 实证、18 文件对账、认证前置说明与最终授权申请 v1.2 | 复核 `PASS_WITH_DISCLOSURE`，合并等待 Owner 最终验收 |

## 状态总表（证据包口径）

| 阶段 | 状态 |
|---|---|
| `S1-C-SIMPLIFIED-SCOPE` | `OWNER_CONFIRMED` |
| S1-A | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-B1 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-B2 | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-B2-Ledger Registration | `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| S1-C-A（原始 + 补充 01/02） | `COMPLETED_PENDING_OWNER_ACCEPTANCE`（等待 Owner 最终验收） |
| S1-C-B | `NOT_GRANTED / HELD_AUTH_PRECONDITION` |
| S1-C-C / S1-C-D | `NOT_GRANTED` |
| S1-D | `NOT_GRANTED`（本包为只读证据整理准备，不构成阶段执行/验收） |
| S2–S5 | `NOT_GRANTED` |

## 说明

- S1-A/B1/B2/Ledger 的已接受状态依据 `OWNER_ACCEPTANCE_RECORD.md`（Ledger）及其列明的后续边界记录；原始交付包本身在执行时仍标注 `COMPLETED_PENDING_OWNER_REVIEW`，属于历史执行状态，不覆盖后续 Owner 接受决定。
- 本索引只做归档汇总，不对任何阶段补做数据库操作、测试或授权状态变更。
