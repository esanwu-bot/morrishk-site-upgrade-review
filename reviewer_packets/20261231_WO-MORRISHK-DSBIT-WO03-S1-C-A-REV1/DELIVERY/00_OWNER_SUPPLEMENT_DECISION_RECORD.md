# Owner 补充决定与简化范围确认记录（S1-C）

- 记录日期：2026-12-31（Asia/Shanghai）
- 工单：`WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`
- 目标环境：`dsbit_wo03_s1b1_test`

## 1. 最新 Owner 状态确认

| 项目 | 状态 |
|---|---|
| `S1-C-SIMPLIFIED-SCOPE` | `OWNER_CONFIRMED` |
| `S1-C-A` 只读核查 | 等待 Owner 最终验收（按最新确认口径） |
| `S1-C-A` 补充实例级 CONNECT 核查及方案修订 | 可安排；仅限只读核查、SQL 草案与证据文档修订 |
| `S1-C-B` 创建专用角色和配置最小 ACL | `NOT_GRANTED` |
| `S1-C-C` 实际权限测试 | `NOT_GRANTED` |
| `S1-C-D` 证据交付 | `NOT_GRANTED` |
| S1-D、S2–S5 | `NOT_GRANTED` |

## 2. 本次补充授权范围

1. 在现有 S1-C-A 审核包基础上补充必要的实例级数据库 `CONNECT`/`PUBLIC` ACL 只读核查；保留现有 S1-C-A 审核包，不重复已完成核查。
2. 修订 S1-C-B 工单、方案、最终执行 SQL 草案、验证清单和授权申请；全部保持未执行状态。
3. 本次工作不扩展为 PostgreSQL 全面权限治理；不做函数权限清理、全局 ACL 清理、默认 ACL 改造；不修改凭据、`pg_hba` 或连接配置。
4. 不创建或修改角色，不执行 `GRANT`/`REVOKE`/DDL/DML；不修改 `dsbit_admin_local`。
5. 本次确认不是数据库写操作授权；实际执行必须等待 Owner 后续另行授权。

## 3. 方案修订要求（已落实至 v1.1 草案）

- 评估 PostgreSQL Role 的实例级作用范围及其他数据库的 `PUBLIC CONNECT`。
- 默认采用五张业务表的**列级 `SELECT`**，排除 `product_identities.product_business_key`。
- 不执行 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC`；不清理函数权限。
- 重写回滚方案，不使用未经限定的 `DROP OWNED` 和 `GRANT EXECUTE ON ALL FUNCTIONS`。
- 保留 `default_transaction_read_only=on`，但以实际 ACL 拒绝写入作为安全验证依据。
- 凭据、`pg_hba`、连接配置不在本次补充工作范围。
- 修订版提交后，等待一次针对性复核，再由 Owner 决定是否授权实际执行。
