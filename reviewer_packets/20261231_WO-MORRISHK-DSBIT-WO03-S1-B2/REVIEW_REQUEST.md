# 独立复核请求：WO-MORRISHK-DSBIT-WO03-S1-B2（隔离测试库 PBK NOT NULL 强制约束实施）

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-B2/` |
| 审核分支 | `review/20261231-wo-morrishk-dsbit-wo03-s1-b2`（基于 `review/20261231-wo-morrishk-dsbit-wo03-s1-a-r3-manual-sync` 提交 `2715a21b9f5b111a6bffcc65cdca8a7073d1805b`） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-B2` |
| 授权依据 | Owner 2026-12-31 确认选项 A 并授予 `S1-B2 = GRANTED`；授权范围严格限于隔离测试库 `dsbit_wo03_s1b1_test` 的 `0004B_s1_pbk_enforce.sql` 执行、执行前检查、迁移后验证及证据整理 |
| 执行日期 | 2026-12-31 |
| 当前执行状态 | `COMPLETED_PENDING_OWNER_REVIEW`；Owner acceptance `PENDING`（执行侧不自行登记接受） |
| 前置状态 | `S1-A`、`S1-B1` 已 `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| 后续授权状态 | `S1-C`、`S1-D`、`S2～S5` 均 `NOT_GRANTED`；本次未启动 |
| 固定 SQL | `DELIVERY/0004B_s1_pbk_enforce.sql`，SHA-256 `582cb4f0f800164ac1e83b88b880ce82c5f465a5276e9d3944ba5f643103c665` |
| 执行目标 | `dsbit_wo03_s1b1_test` / `dsbit_wo03_s1b1_owner`（本机 PostgreSQL 16.10，`127.0.0.1:5432`） |

## 1. 审核包结构

```text
20261231_WO-MORRISHK-DSBIT-WO03-S1-B2/
├── .gitattributes
├── REVIEW_REQUEST.md
├── SHA256SUMS.txt                    # 本文件 + DELIVERY 51 个文件（共 52 项）
├── SHA256SUMS_VERIFICATION.txt       # 执行侧复算记录（52/52 OK，仅供参考）
└── DELIVERY/                         # S1-B2 交付目录原样文件（51 个）
    ├── WO-MORRISHK-DSBIT-WO03-S1-B2_EXECUTION_REPORT.md
    ├── 08_execution_boundary_report.md
    ├── 01_preflight_before_0004B.json
    ├── 02_target_database_role_check.txt
    ├── 03_0004B_execute_log.txt
    ├── 04_pbk_not_null_verification.json
    ├── 05_constraint_index_trigger_verification.json
    ├── 06_s1_post_b2_validation.json
    ├── 07_catalog_data_fingerprint.txt
    ├── 09_SHA256SUMS.txt
    ├── REVIEW_REQUEST.md
    └── （其余为快照、指纹、门禁、env/git、基线只读核对、SQL 与辅助脚本）
```

## 2. 请复核的最小项

1. **授权边界**：确认执行目标仅为 `dsbit_wo03_s1b1_test` / `dsbit_wo03_s1b1_owner`；确认未修改基线库 `dsbit_admin_local`（`10_baseline_untouched_readonly_check.txt`：`s1_columns_present=0`、基线迁移表仍为既有 2 行）；确认未创建/配置/测试 `dsbit_business_read` 或 ACL，未设置 `DSBIT_V1_READ_DATABASE_URL`。
2. **迁移登记边界**：确认 `dsbit_admin.schema_migrations` 执行前后均为 0 行，未执行任何 `INSERT`/`UPDATE`/`DELETE`；`0004A`/`0005`/`0004B` 的迁移登记按 Owner 选项 A 另立独立工单，本包不包含任何补登记操作。
3. **`0004B` 执行事实**：核对 `03_0004B_execute_log.txt` 中 `BEGIN` / `DO` / `ALTER TABLE` / `COMMENT` / `COMMIT` 与 `PSQL_EXIT_CODE=0`；核对 `04_pbk_not_null_verification.json` 中 `product_business_key` 的 `is_nullable=NO`、3 个合成产品 `0 NULL / 0 duplicate / 0 invalid`、既有 PBK 与旧 identity 未变。
4. **收紧后结构与回归**：核对 `05_constraint_index_trigger_verification.json` 中 PBK 不可变/INSERT 必填触发器、格式 CHECK、部分唯一索引、`products.data_version`、`document_versions` 五值 CHECK / `is_archived`、软 unlink 结构、active 部分唯一索引、RESTRICT 外键均保留有效；核对 `06_s1_post_b2_validation.json` 为 **48/48 通过**且无测试临时行残留。
5. **数据指纹与测试证据**：核对 `07_catalog_data_fingerprint.txt` 中 data 哈希前后一致（`7864917f…`）、catalog 哈希因 `NOT NULL` 与列注释变更而改变（`2efcbbb5…` → `ae05f1f7…`）；核对 `13_pytest_s1_suite.txt` 为 31 passed（仅 1 个第三方 Starlette/httpx 弃用 warning）。
6. **交付完整性**：请独立复算根 `SHA256SUMS.txt`（52 项）及 `DELIVERY/09_SHA256SUMS.txt`（50 个文件）；执行侧 `SHA256SUMS_VERIFICATION.txt` 仅供参考，不替代独立复核。
7. **授权边界与披露**：请核对 `08_execution_boundary_report.md` 与执行报告中的未执行项，特别是：未执行 rollback 脚本（本阶段无失败）；通用 Admin PostgreSQL 集成测试未执行（既有代码入口硬编码仅接受 `dsbit_admin_local`），以 48 项真实 PostgreSQL 专项验证覆盖 S1-B2 行为；该限制应继续保留为披露。

## 3. 请求结论

请据上述证据给出独立复核结论（如 `PASS` / `PASS_WITH_DISCLOSURE` / `CHANGES_REQUIRED` / `FAIL`），并说明是否建议 Owner 接受 S1-B2。本次复核不应自动改变：`S1-B2` 当前执行状态为 `COMPLETED_PENDING_OWNER_REVIEW`，Owner 接受状态由 Owner 决定；`S1-C`、`S1-D`、`S2～S5` 仍为 `NOT_GRANTED`。

## 4. 边界声明

- 本审核分支仅新增审核材料，未修改业务源码仓库，未执行任何新的数据库写入或迁移，未修改 `schema_migrations`，未修改基线/生产/预发库。
- 未修改审核仓库主工作树中的既有未提交文件；本次使用独立 worktree/审核分支。
- Owner 于 2026-12-31 已接受 `S1-B1`（`OWNER_ACCEPTED_WITH_DISCLOSURE`）；本包 `DELIVERY/ref_s1b1_backfill_report.json` 为 S1-B1 回填报告引用，S1-B2 复核重点是收紧阶段执行与证据。
- `S1-B2` 不构成 `S1-C` 只读角色/ACL 或任何后续阶段的授权。
