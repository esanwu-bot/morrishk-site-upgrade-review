# 独立复核请求：WO-MORRISHK-DSBIT-WO03-S1-B2-LEDGER-REGISTRATION-01（S1-LR-A 只读前置核验）

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-B2-LR-A/` |
| 审核分支 | `review/20261231-wo-morrishk-dsbit-wo03-s1-b2-lr-a`（基于 `review/20261231-wo-morrishk-dsbit-wo03-s1-b2` 提交 `d973166fb448940b71e3f2f9d01a41dc813a2c10`） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-B2-LEDGER-REGISTRATION-01`（v1.1） |
| 工单 SHA-256 | `927efa6a8b77c80e9e6f66143242d2f611444f45b2f8b8c587e1d7be510c1458` |
| 本次阶段 | `S1-LR-A`（只读前置核验） |
| 工单状态 | `PROPOSED_NOT_APPROVED` |
| 执行授权 | `NOT_GRANTED` |
| 执行状态 | `NOT_STARTED`（仅完成只读预检；`S1-LR-B` 登记写入未开始） |
| 预检结论 | `PASS` |
| 目标环境 | `dsbit_wo03_s1b1_test` / `dsbit_wo03_s1b1_owner`（本机 PostgreSQL 16.10，`127.0.0.1:5432`） |
| 数据库写入 | **未执行**；`dsbit_admin.schema_migrations` 保持 0 行；基线库 `dsbit_admin_local` 未修改 |

## 1. 审核包结构

```text
20261231_WO-MORRISHK-DSBIT-WO03-S1-B2-LR-A/
├── .gitattributes
├── REVIEW_REQUEST.md
├── SHA256SUMS.txt                    # 本文件 + DELIVERY 12 个文件（共 13 项）
├── SHA256SUMS_VERIFICATION.txt       # 执行侧复算记录（13/13 OK，仅供参考）
└── DELIVERY/                         # S1-LR-A 预检目录原样文件（12 个）
    ├── S1_LR_A_PRECHECK_REPORT.md
    ├── S1_LR_A_REVIEW_REQUEST.md
    ├── 01_target_database_role_check.txt
    ├── 02_schema_migrations_before.json
    ├── 03_migration_sql_hash_verification.json
    ├── 04_applied_migration_evidence_check.md
    ├── 05_pre_registration_schema_verification.json
    ├── 06_baseline_untouched_readonly_check.txt
    ├── 07_post_precheck_state_unchanged.txt
    ├── SHA256SUMS.txt
    ├── s1_lr_a_db_precheck.py
    └── s1_lr_a_evidence_check.py
```

## 2. 请复核的最小项

1. **目标与边界**：确认预检目标仅为 `dsbit_wo03_s1b1_test` / `dsbit_wo03_s1b1_owner`，`schema_migrations` 列结构符合预期且当前为 **0 行**，三个目标版本均不存在；确认本次未执行任何数据库写入。
2. **S1-B1 原始文件重新计算**：请独立复算 S1-B1 原始交付目录 `SHA256SUMS.txt` 的 **68/68** 条目、清单自身 SHA-256 `1a49fb0dedf2b0025bd6c504713456963fd01ed8fb0f1452c37364ce005bfb9d`，以及执行报告 SHA-256 `56633697ac0cee73c5544108318eb8d9b4557cbd2813a0ad4b4fe2bd48a34edb`；确认不是仅复制工单摘要。
3. **迁移 SQL 实际执行版本哈希**：核对三个迁移 SQL 哈希均对应历史执行证据与实际执行副本，而非当前分支同名文件替代：
   - `0004A_s1_pbk_expand`：`2c632719c5700a870a4a6b5e584d54805a5fca95613f06e8a8f3d701eafe45fa`
   - `0005_s1_version_link_foundation`：`56872d8fdb3e2f475f374ee48470715074e29c5b32e39d461ef2857594ffd076`
   - `0004B_s1_pbk_enforce`：`582cb4f0f800164ac1e83b88b880ce82c5f465a5276e9d3944ba5f643103c665`
4. **提交关系澄清**：确认证据清单已明确说明 `35a8e8c6fe96869fb3b886d0abaa67945f903160` 是 `d2602650246c0455ad6004159d7d78b5a7b511e4`（S1-A R3 实施提交）的 runbook 同步子提交，仅修改 `admin/docs/WO03_S1_RUNBOOK.md`，不是独立迁移执行提交。
5. **当前库结构与数据不变量**：核对 `05_pre_registration_schema_verification.json` **22/22** 通过，包括 PBK `NOT NULL`、格式 CHECK、部分唯一索引、不可变/必填触发器、`document_versions` 五值 CHECK 与 `is_archived`、active 部分索引、软 unlink 结构、RESTRICT 外键及 `3/0/3` PBK 数据统计；核对表计数与已接受状态一致。
6. **基线库与预检后状态**：核对 `06_baseline_untouched_readonly_check.txt` 显示基线库 S1 列存在数为 0、迁移表仍为既有 0002/0003 两行；核对 `07_post_precheck_state_unchanged.txt` 显示预检后 `schema_migrations` 仍为 0、PBK 与表计数未变。
7. **交付完整性**：请独立复算根 `SHA256SUMS.txt`（13 项）与 `DELIVERY/SHA256SUMS.txt`（11 个文件）；执行侧 `SHA256SUMS_VERIFICATION.txt` 仅供参考，不替代独立复核。

## 3. 请求结论

请据上述证据给出 `S1-LR-A` 独立复核结论（如 `PASS` / `PASS_WITH_DISCLOSURE` / `CHANGES_REQUIRED` / `FAIL`），并说明预检是否满足进入 Owner 授权决定的前置条件。本次复核**不授权** `S1-LR-B` 登记写入；Owner 仍须单独明确回复 `S1-B2-LEDGER-REGISTRATION：GRANTED` 后，才可执行三条登记记录的单事务写入。

## 4. 边界声明

- 本审核分支仅新增 S1-LR-A 只读预检审核材料，未修改 Ds Bit 业务源码仓库，未执行任何数据库写入、迁移重跑或回滚脚本，未修改 `schema_migrations`，未创建或配置 `dsbit_business_read`，未修改基线/生产/预发库。
- 未修改审核仓库主工作树中的既有未提交内容；本次使用独立 worktree 与独立审核分支。
- `S1-C`、`S1-D`、`S2～S5` 继续 `NOT_GRANTED`。
