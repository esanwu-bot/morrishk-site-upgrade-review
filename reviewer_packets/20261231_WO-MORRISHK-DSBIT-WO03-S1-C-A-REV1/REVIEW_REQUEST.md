# 独立复核请求（修订版）：WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01（S1-C-A 补充核查与 S1-C-B v1.1 方案）

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.1 修订） |
| 基础审核包 | 既有 `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A/`（保留不变） |
| 本次补充范围记录 | `S1-C-SIMPLIFIED-SCOPE: OWNER_CONFIRMED` |
| 当前阶段 | S1-C-A 按最新 Owner 口径等待最终验收；S1-C-B `NOT_GRANTED`；S1-C-C / S1-C-D `NOT_GRANTED`；S1-D、S2–S5 `NOT_GRANTED` |
| 本次交付状态 | `COMPLETED_PENDING_OWNER_REVIEW`（只读核查、SQL 草案、验证清单、授权申请；均未执行） |
| 审核分支 | `review/20261231-wo-morrishk-dsbit-wo03-s1-c-a-rev1`（基于既有 S1-C-A 审核提交 `8dd690f7d60d31149cd11a2281d612296d68b71d`） |
| 补充包路径 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A-REV1/`（本包 DELIVERY 为本地 `S1_C_A_SUPPLEMENT_01/` 原样副本） |

## 1. 请复核的最小项

1. **补充只读核查真实性**：检查 `01_instance_database_connect_public_acl_inventory.json` 与 `02_instance_database_connect_public_acl_report.md`：10 个数据库、9 个生效 PUBLIC CONNECT（8 个非模板 + `template1`）、`template0` 因 `datallowconn=false` 不可连接；`dsbit_admin_local` 显式 ACL 仅多出 `dsbit_admin_app`/`dsbit_admin_ro` 的 `CONNECT`；目标库 `dsbit_admin_local` 未被连接或修改。
2. **Role 实例级作用范围评估**：核对 `03_role_instance_scope_assessment.md` 是否准确说明 PostgreSQL 角色 cluster-wide 属性、`ALTER ROLE ... SET`（cluster-wide）与 `IN DATABASE` 的区别、其他数据库 PUBLIC CONNECT 残余，以及本方案不做全局 ACL/pg_hba/凭据/连接配置清理的披露。
3. **S1-C-B 修订版范围收敛**：核对 `04` 工单、`05` 方案与 `06` SQL 草案：是否仅创建 `dsbit_business_read`（`LOGIN`、非 superuser、`NOINHERIT`、`CONNECTION LIMIT 5`、`PASSWORD NULL`）、仅目标库 CONNECT、仅 `dsbit_admin` schema USAGE、五张业务表**66 列列级 SELECT**，且明确排除 `product_identities.product_business_key`；是否无表级 SELECT、无写权限、无其他对象授权。
4. **严格未做项**：确认 `06`/`07` 中没有 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC`、没有函数权限清理、没有全局 PUBLIC ACL 清理、没有默认 ACL 改造、没有凭据/pg_hba/连接配置修改。
5. **回滚修订**：核对 `07_s1c_b_rollback_DRAFT_v1.1_NOT_EXECUTED.sql` 是否未使用 `DROP OWNED` 和 `GRANT EXECUTE ON ALL FUNCTIONS`；是否仅精确撤销目标库 CONNECT、schema USAGE、五表 66 列 SELECT 及五表表级权限，并在确认角色无对象后 `DROP ROLE`；是否如实说明 ACL 数组呈现的语义恢复边界。
6. **写入拒绝验证依据**：核对 `08_s1c_b_verification_checklist_v1.1.md`：保留 `default_transaction_read_only=on`，但将实际 ACL 拒绝写入（66 列白名单、旧列不可读、无表级 SELECT、无 INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER 权限、其他对象无授权、函数/全局/默认 ACL 不变）作为安全验证依据；凭据/实际只读功能测试留待 S1-C-C。
7. **授权申请与未执行状态**：核对 `09_s1c_b_authorization_request_v1.1.md` 是否明确待 Owner 决定的事项（执行授权、执行身份 `postgres`、实例级 PUBLIC CONNECT 残余、列级清单、函数/全局/默认 ACL 保持、凭据/auth 边界），是否所有阶段保持 `NOT_GRANTED` 且没有任何写操作宣称。
8. **边界与哈希**：核对 `10_supplement_boundary_report.md`、`12_SHA256SUMS.txt`（只读脚本、JSON、报告、SQL 草案与清单）；确认未修改既有 S1-C-A 审核包文件、未创建/修改角色、未执行 GRANT/REVOKE/DDL/DML、未修改 `dsbit_admin_local`、未修改凭据/连接配置。

## 2. 请求结论

请给出针对性独立复核结论（如 `PASS` / `PASS_WITH_DISCLOSURE` / `CHANGES_REQUIRED` / `FAIL`），并说明是否建议 Owner 授权按 v1.1 草案执行 S1-C-B，以及是否仍有阻断项。

本次复核不自动改变阶段状态：`S1-C-SIMPLIFIED-SCOPE` 仍为 `OWNER_CONFIRMED`；S1-C-A 等待 Owner 最终验收；S1-C-B、S1-C-C、S1-C-D、S1-D、S2–S5 均保持 `NOT_GRANTED`。

## 3. 边界声明

- 本补充包仅包含只读核查证据、v1.1 方案/SQL 草案/验证清单/授权申请与边界记录；全部 SQL 均为 `DRAFT / NOT_EXECUTED`。
- 未执行任何写操作，未修改既有 S1-C-A 审核包文件；目标角色 `dsbit_business_read` 仍未创建。
