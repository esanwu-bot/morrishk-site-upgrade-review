# S1-C-B 最终授权申请（v1.2，当前暂缓/未授权）

| 字段 | 内容 |
|---|---|
| 申请日期 | 2026-12-31（Asia/Shanghai） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01` |
| 申请版本 | v1.2（在 v1.1 基础上仅补充认证前置核查与文件数量对账；v1.1 其他内容保持不变） |
| 申请阶段 | `S1-C-B`：在目标隔离库创建 `dsbit_business_read` 并配置最小 ACL |
| 当前状态 | `NOT_GRANTED / HELD_AUTH_PRECONDITION`（当前不请求按 v1.1 `LOGIN ... PASSWORD NULL` 草案直接执行） |
| 关联状态 | `S1-C-SIMPLIFIED-SCOPE: OWNER_CONFIRMED`；`S1-C-A` 等待 Owner 最终验收；`S1-C-C`/`S1-C-D`/`S1-D`/`S2–S5` 均 `NOT_GRANTED` |
| 目标环境 | `dsbit_wo03_s1b1_test` @ `127.0.0.1:5432`（PostgreSQL 16.10） |
| 目标角色 | `dsbit_business_read`（当前不存在） |
| v1.1 执行 SQL（未执行，当前暂停作为可执行标的） | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A-REV1/DELIVERY/06_s1c_b_role_acl_DRAFT_v1.1_NOT_EXECUTED.sql`（commit `1138ca6`，保留不变） |
| v1.1 回滚 SQL（未执行） | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A-REV1/DELIVERY/07_s1c_b_rollback_DRAFT_v1.1_NOT_EXECUTED.sql` |
| v1.1 验证清单 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A-REV1/DELIVERY/08_s1c_b_verification_checklist_v1.1.md` |

## 1. 本次新增结论（相对 v1.1 授权申请）

1. **已确认本机适用 `trust` 免密认证**：目标连接 `127.0.0.1:5432` 在无 `PGPASSWORD`、无 `pgpass.conf`、URL 无嵌入密码的情况下无密码成功连接；`pg_hba.conf` 对 `127.0.0.1/32`、`::1/128` 和本地 socket 的首个匹配规则均为 `trust`。详见 `02_pg_hba_auth_rule_readonly_report.md` 与 `01_pg_hba_auth_rule_readonly_check.json`。
2. **影响**：v1.1 草案的 `LOGIN ... PASSWORD NULL` 新角色将可免密连接所有具有 `CONNECT` 权限的数据库；实例 8 个非模板数据库全部存在生效 `PUBLIC CONNECT`。因此按针对性复核建议，**暂缓创建 `LOGIN` 角色，等待 Owner 决定认证方案**；`06` 草案当前不应急于授权执行。
3. **文件数量已对账**：commit `1138ca6a00d11b44ff602488207ef4c62ce348c2` 实际新增 **18** 个文件（`DELIVERY` 14 个 + 包根 4 个）、修改 0 个文件；此前“19 个”为错误口径，已统一修正为 18。详见 `04_file_count_reconciliation.md`。不重新生成审核包，不改写既有提交。

## 2. 请 Owner 决定的事项

| 编号 | 决定事项 | 当前申请/说明 |
|---|---|---|
| AUTH-01 | 是否授权执行 S1-C-B | 当前 `NOT_GRANTED` 且 **HELD**；不建议在认证方案未决定前授权按 v1.1 `LOGIN ... PASSWORD NULL` 直接执行 |
| AUTH-02 | 认证方案 | 请 Owner 另行决定：是单独授权处理本地 `pg_hba` 规则/凭据/密码等认证配置，还是明确接受当前 `trust` 免密连接风险，或暂不推进。认证配置修改不在本次补充范围；未修改 `pg_hba`、未设置密码、未修改凭据/连接配置 |
| AUTH-03 | S1-C-B 执行身份 | `dsbit_wo03_s1b1_owner` 无 `CREATEROLE`/`SUPERUSER`；如后续授权执行，必须明确指定执行身份（例如 `postgres`）并记录 `current_user`，不能自动使用 |
| AUTH-04 | 实例级角色 + 其他数据库 PUBLIC CONNECT 残余 | 仍请 Owner 知悉：实例 10 个数据库中有 9 个存在生效 `PUBLIC CONNECT`（8 个非模板数据库 + `template1`）；当前认证核查进一步确认本机 `trust` 使该残余在免密条件下可达 |
| AUTH-05 | 列级授权清单 | v1.1 保持不变：五表 66 列列级 `SELECT`；排除 `product_identities.product_business_key`；不授予表级 `SELECT`；其他 12 表/3 视图/0 sequence 不授权 |
| AUTH-06 | 函数/全局/默认 ACL 保持现状 | v1.1 保持不变：3 个触发器函数保留 `PUBLIC EXECUTE`；不执行 `REVOKE EXECUTE ON ALL FUNCTIONS ... FROM PUBLIC`；其他数据库/`public` schema/`pg_default_acl` 不改动 |
| AUTH-07 | 验证与回滚方案 | v1.1 保持不变：实际 ACL 拒绝写入为验证依据；回滚仅精确撤销并 `DROP ROLE`，不使用 `DROP OWNED`、不使用 `GRANT EXECUTE ON ALL FUNCTIONS` |
| AUTH-08 | 文件数量记录修正 | 已核实为 18 个新增文件、0 个修改；请确认该对账结果，无需重新生成审核包 |

## 3. 申请状态声明

- 本申请提交时 S1-C-B 仍为 `NOT_GRANTED`，且因已确认本机 `trust` 免密认证，当前 `LOGIN ... PASSWORD NULL` 草案暂缓执行；Agent 未创建/修改角色，未执行 `GRANT`/`REVOKE`/DDL/DML，未修改 `pg_hba`/凭据/连接配置/`dsbit_admin_local`。
- `S1-C-A` 按最新 Owner 口径等待最终验收；本次仅完成针对性复核要求的只读认证规则核查和文件数量对账。
- `S1-C-C`（实际权限测试）、`S1-C-D`（证据交付）、`S1-D`、`S2–S5` 均保持 `NOT_GRANTED`。
- 如 Owner 后续决定认证方案并拟推进 S1-C-B，建议先针对认证前置条件和可能涉及的 SQL 调整做一次窄范围确认，再另行明确授权；不得将本申请视为已授权。
