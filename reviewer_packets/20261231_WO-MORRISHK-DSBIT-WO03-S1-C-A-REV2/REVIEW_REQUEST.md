# 针对性复核请求（REV2）：认证规则补充核查与文件数量对账

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01` |
| 前序审核提交 | `1138ca6a00d11b44ff602488207ef4c62ce348c2`（父提交 `8dd690f7d60d31149cd11a2281d612296d68b71d`，保留不变） |
| 本次补充包 | `S1_C_A_SUPPLEMENT_02/` |
| 拟推送审核分支 | `review/20261231-wo-morrishk-dsbit-wo03-s1-c-a-rev2`（直接基于 `1138ca6`） |
| 当前状态 | `S1-C-SIMPLIFIED-SCOPE: OWNER_CONFIRMED`；`S1-C-A` 等待 Owner 最终验收；`S1-C-B` `NOT_GRANTED / HELD_AUTH_PRECONDITION`；`S1-C-C`/`S1-C-D`/`S1-D`/`S2–S5` 均 `NOT_GRANTED` |

## 1. 本次仅请做两项针对性确认（不需要全面复核）

1. **认证前置核查**：核对 `00_s1c_auth_rule_readonly_check.py`、`01_pg_hba_auth_rule_readonly_check.json`、`02_pg_hba_auth_rule_readonly_report.md`：
   - 目标库连接为只读（`transaction_read_only=on`），未连接其他数据库；
   - 无 `PGPASSWORD`、无 `pgpass.conf`、连接串无嵌入密码的情况下成功连接；
   - `pg_hba.conf` 对 `127.0.0.1/32`、`::1/128`、本地 socket 的规则均为 `trust`，`postgresql.conf`/`postgresql.auto.conf` 无 `hba_file` 覆盖及 include；
   - 披露 `pg_hba_file_rules` 视图因权限不足不可读，但本地文件只读核对、配置加载时间与无密码连接实证一致；
   - 是否同意按复核建议暂缓创建 `LOGIN` 角色，等待 Owner 决定认证方案。
2. **文件数量对账**：核对 `04_file_count_reconciliation.md`：
   - commit `1138ca6` 实际为 **18 个新增文件、0 个修改文件**（`DELIVERY` 14 + 包根 4）；
   - 19 为错误口径，已统一修正为 18；未重新生成审核包、未改写既有提交。
3. **授权申请状态**：核对 `05_s1c_b_authorization_request_v1.2.md`：
   - v1.1 的列级 66 列、排除旧列、不做函数/全局/默认 ACL 清理、精确回滚等内容保持不变；
   - `S1-C-B` 当前 `NOT_GRANTED / HELD_AUTH_PRECONDITION`，不请求按 `LOGIN ... PASSWORD NULL` 直接执行；
   - 未创建/修改角色，未修改 `pg_hba`/凭据/连接配置/`dsbit_admin_local`，未执行任何写操作。

## 2. 请求结论

请仅给出上述两项的针对性确认结论（如 `CONFIRMED` / `CHANGES_REQUIRED`），并确认 `S1-C-B` 继续 `NOT_GRANTED`、等待 Owner 决定认证方案；无需重复评审 v1.1 已通过的授权范围、SQL 内容与回滚设计。

## 3. 边界声明

- 本补充包仅包含只读认证规则核查、文件数量对账与授权申请状态修订；不改写 v1.1 既有文件。
- 所有 SQL 仍为 `DRAFT / NOT_EXECUTED`；`dsbit_business_read` 仍不存在；未启动 S1-C-B/C/D 或后续阶段。
