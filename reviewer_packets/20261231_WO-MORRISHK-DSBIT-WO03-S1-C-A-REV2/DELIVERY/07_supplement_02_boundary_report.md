# S1-C-A-SUPPLEMENT-02 补充工作边界报告

| 字段 | 内容 |
|---|---|
| 阶段 | `S1-C-A-SUPPLEMENT-02`（认证规则只读核查 + 文件数量对账） |
| 日期 | 2026-12-31（Asia/Shanghai） |
| 状态 | `COMPLETED_PENDING_TARGETED_REVIEW`（未执行写操作） |

## 1. 已执行操作

1. 新增只读核查脚本 `00_s1c_auth_rule_readonly_check.py`，以 `default_transaction_read_only=on` 连接到目标库 `dsbit_wo03_s1b1_test`，校验 `transaction_read_only=on`、目标库和连接身份。
2. 只读查询目标库连接身份、`pg_conf_load_time()`、`pg_postmaster_start_time()`；未连接其他数据库。
3. 只读读取本地 PostgreSQL 配置文件 `pg_hba.conf`、`postgresql.conf`、`postgresql.auto.conf`，计算 `pg_hba.conf` SHA-256 并核对生效规则、include 和 `hba_file` 覆盖情况。
4. 生成 `01_pg_hba_auth_rule_readonly_check.json` 与 `02_pg_hba_auth_rule_readonly_report.md`：确认本机 `127.0.0.1/32`、`::1/128`、本地 socket 均为 `trust` 免密认证；依据复核建议暂缓 `LOGIN` 角色创建。
5. 生成文件数量对账文档 `04_file_count_reconciliation.md`：确认 commit `1138ca6` 为 18 个新增文件、0 个修改文件，修正 19 的错误口径。
6. 生成认证前置条件说明、授权申请 v1.2、针对性复核请求与本边界报告。

## 2. 未执行操作（边界）

- 未创建、修改、删除任何角色；`dsbit_business_read` 仍不存在。
- 未执行任何 `GRANT`、`REVOKE`、DDL、DML、迁移 SQL、回滚 SQL；`S1_C_A_SUPPLEMENT_01` 中 `06`/`07` 仍为 `DRAFT / NOT_EXECUTED`，且 `06` 当前暂不作为可执行授权标的。
- 未修改 `pg_hba.conf`、`postgresql.conf`、`postgresql.auto.conf`；未执行 reload/restart；未设置密码、未修改凭据或连接配置。
- 未连接其他数据库；未连接或修改 `dsbit_admin_local`。
- 未修改 Ds Bit 业务源码仓库；未修改既有 S1-C-A 审核包及 commit `1138ca6` 中任何文件。
- 未启动 S1-C-B、S1-C-C、S1-C-D、S1-D、S2–S5；未执行外部部署、网络开放或 OAuth/Keycloak/Scope/Client 操作。

## 3. 披露

- `pg_hba_file_rules` 系统视图因当前只读会话角色 `dsbit_wo03_s1b1_owner` 权限不足不可读；本报告基于本地配置文件只读核对、配置加载时间、无 `hba_file` 覆盖检查和“无密码来源成功连接目标库”的实证，不声称已通过系统视图读取运行中内存规则。
- 未对本地文件系统做写权限之外的完整性审计；`pg_hba.conf` 的 SHA-256 已记录于 JSON，后续可复算。
- 未核查其他数据库内部对象级 `PUBLIC` 权限；实例级 `PUBLIC CONNECT` 残余和本机 `trust` 风险已披露。

## 4. 状态

| 项目 | 状态 |
|---|---|
| `S1-C-SIMPLIFIED-SCOPE` | `OWNER_CONFIRMED` |
| S1-C-A 原始只读核查 | 等待 Owner 最终验收 |
| S1-C-A 补充 01（实例级 CONNECT 核查） | 已提交，复核 `PASS_WITH_DISCLOSURE` |
| S1-C-A 补充 02（认证规则核查 + 文件数量对账） | 已提交待针对性确认 |
| S1-C-B | `NOT_GRANTED / HELD_AUTH_PRECONDITION` |
| S1-C-C / S1-C-D | `NOT_GRANTED` |
| S1-D / S2–S5 | `NOT_GRANTED` |
