# S1-C-A 补充只读核查报告：适用 `pg_hba` 认证规则

| 字段 | 内容 |
|---|---|
| 阶段 | `S1-C-A-SUPPLEMENT-02`（专项只读认证规则核查） |
| 日期 | 2026-12-31（Asia/Shanghai） |
| 核查时间（UTC） | `2026-12-31T01:33:13.457177+00:00` |
| 目标连接 | `dsbit_wo03_s1b1_test` @ `127.0.0.1:5432`，`current_user=dsbit_wo03_s1b1_owner`，`session_user=dsbit_wo03_s1b1_owner` |
| 会话只读状态 | `transaction_read_only=on`（`default_transaction_read_only=on`） |
| 结论 | **确认本机 TCP/Unix 本地连接存在 `trust` 免密认证规则；当前 `LOGIN ... PASSWORD NULL` 的 S1-C-B 草案暂缓执行，等待 Owner 决定认证方案** |

## 1. 关键事实

1. 目标库只读会话成功建立，连接身份为 `dsbit_wo03_s1b1_owner`，`server_addr=127.0.0.1/32`，`port=5432`。
2. 本次连接未在连接串中嵌入密码，且检查结果为：
   - `PGPASSWORD` 环境变量未设置；
   - `%APPDATA%\postgresql\pgpass.conf` 不存在；
   - URL 中无嵌入密码。
   即该连接是**无密码来源成功连接**，实证当前适用的本机 TCP 回环规则接受免密认证。
3. 本地 PostgreSQL 配置文件（`D:\Program Files (x86)\PostgreSQL\16\data\pg_hba.conf`）只读核对结果：
   - 文件大小：`5837` 字节；
   - SHA-256：`26ea6ac3fda1f9c542b2858643a854a716d488fe7eab3c9969d96e0baf0a0658`；
   - 修改时间（UTC）：`2026-10-11T14:16:37.365563+00:00`；
   - 无 `include`/`include_if_exists`/`include_dir` 指令；
   - 生效规则共 6 条，全部为 `trust`：
     - 第 117 行：`local all all trust`
     - 第 119 行：`host all all 127.0.0.1/32 trust`
     - 第 121 行：`host all all ::1/128 trust`
     - 第 124 行：`local replication all trust`
     - 第 125 行：`host replication all 127.0.0.1/32 trust`
     - 第 126 行：`host replication all ::1/128 trust`
4. 针对目标角色 `dsbit_business_read`、目标库 `dsbit_wo03_s1b1_test` 的首个匹配规则：
   - 本机 IPv4 TCP（`127.0.0.1/32`）：`host all all 127.0.0.1/32 trust`（第 119 行）；
   - 本机 IPv6 TCP（`::1/128`）：`host all all ::1/128 trust`（第 121 行）；
   - 本机 Unix socket：`local all all trust`（第 117 行）。
5. `postgresql.conf` 与 `postgresql.auto.conf` 中未发现生效的 `hba_file` 覆盖项或 `include` 指令；服务进程命令行数据目录为 `D:\Program Files (x86)\PostgreSQL\16\data`。数据库 `pg_conf_load_time=2026-12-31 07:35:52.334594+08`，`pg_postmaster_start_time=2026-12-31 07:35:54.997687+08`，`pg_hba.conf` 修改时间早于配置加载时间。
6. 披露：`dsbit_wo03_s1b1_owner` 读取 `pg_hba_file_rules` 系统视图被拒绝（`permission denied for view pg_hba_file_rules`，`InsufficientPrivilege`），因此未以该视图作为证据来源；本报告依据本地配置文件只读核对、配置加载时间、无覆盖项检查及无密码来源连接成功实证相互印证。

## 2. 风险评估结论

- `dsbit_business_read` 若按 v1.1 草案以 `LOGIN ... PASSWORD NULL` 创建，将匹配 `host all all 127.0.0.1/32 trust`，**可在无密码情况下连接其具有 `CONNECT` 权限的任何数据库**。
- 结合 S1-C-A-SUPPLEMENT-01 的实例级核查：8 个非模板数据库全部存在生效 `PUBLIC CONNECT`，因此新 `LOGIN` 角色即使只被显式授予目标库 `CONNECT`，仍可经由 `PUBLIC CONNECT` 免密连接其余 7 个非模板数据库（以及目标库本身）。
- 其他数据库内部对象级 `PUBLIC` 权限未在本次核查范围内，不能据此断言其他数据库不可访问；这进一步说明当前 `PASSWORD NULL + LOGIN` 草案不应直接执行。
- 按针对性复核建议：**暂缓创建 `LOGIN` 角色，等待 Owner 决定认证方案**；本次不修改 `pg_hba`、不设置密码、不修改凭据或连接配置。

## 3. 本次未执行操作

- 未连接其他数据库；未修改 `pg_hba.conf`、`postgresql.conf`、`postgresql.auto.conf`；未执行 reload/restart。
- 未创建、修改或删除任何角色；`dsbit_business_read` 仍不存在。
- 未执行任何 `GRANT`、`REVOKE`、DDL、DML、迁移、回滚或凭据/连接配置修改。
- 未执行 `REVOKE EXECUTE ON ALL FUNCTIONS ...`、全局 ACL 清理、默认 ACL 改造。
- 未连接或修改 `dsbit_admin_local`。

## 4. 对应证据

- `00_s1c_auth_rule_readonly_check.py`：本次专项只读核查脚本。
- `01_pg_hba_auth_rule_readonly_check.json`：脚本输出的结构化只读核查证据。
