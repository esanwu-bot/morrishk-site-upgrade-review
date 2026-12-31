# Owner 针对性复核跟进记录（S1-C-A-SUPPLEMENT-02）

- 记录日期：2026-12-31（Asia/Shanghai）
- 工单：`WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`
- 目标环境：`dsbit_wo03_s1b1_test`

## 1. Owner/复核方给出的针对性复核结论

- 对 S1-C-A 补充包（commit `1138ca6a00d11b44ff602488207ef4c62ce348c2`，父提交 `8dd690f7d60d31149cd11a2281d612296d68b71d`）的针对性复核结论：`PASS_WITH_DISCLOSURE`。
- 建议在决定是否授权 S1-C-B 前先处理两个小问题：
  1. **LOGIN + PASSWORD NULL 认证风险**：补充一项必要的只读核查，确认当前适用的 `pg_hba` 认证规则，特别是本机连接是否允许免密认证；不需要修改 `pg_hba`，不需要做全实例安全审计；若确认免密连接存在，暂缓创建 `LOGIN` 角色，等 Owner 决定认证方案。
  2. **审核包文件数量不一致**：核实 Git 提交显示新增 18 个文件与报告/复核中提到的 19 个新文件的差异；对照本地文件、Git 提交和 SHA 清单核实一次并统一数量，不必重新生成整套审核包。
- 复核方明确：保留 v1.1 的其他内容，不再扩大范围；`S1-C-B` 实际执行仍为 `NOT_GRANTED`；`postgres` 执行身份必须在授权时明确指定。

## 2. 本次跟进授权与边界

本次仅授权并执行以下两项补充工作：

1. 对目标库 `dsbit_wo03_s1b1_test` 做只读认证规则核查（仅连接该目标库；`default_transaction_read_only=on`；只读数据库元数据/状态与本地 PostgreSQL 配置文件；不连接其他数据库；不修改 `pg_hba`、不 reload/restart、不创建/修改角色、不执行 GRANT/REVOKE/DDL/DML）。
2. 对审核包做文件数量对账与文档记录修正；不重新生成整套审核包、不修改既有 commit `1138ca6`。

状态保持：
- `S1-C-SIMPLIFIED-SCOPE: OWNER_CONFIRMED`
- `S1-C-A` 按最新 Owner 口径等待最终验收
- `S1-C-B` `NOT_GRANTED`（且因已确认本机 `trust` 免密规则，当前 `LOGIN ... PASSWORD NULL` 草案 **HELD / DEFERRED**，不应急于授权执行）
- `S1-C-C` / `S1-C-D` / `S1-D` / `S2–S5` 均 `NOT_GRANTED`
