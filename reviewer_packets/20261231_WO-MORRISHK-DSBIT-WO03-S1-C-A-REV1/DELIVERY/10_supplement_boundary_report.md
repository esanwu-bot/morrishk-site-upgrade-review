# S1-C-A 补充工作边界报告（实例级 CONNECT 核查与方案修订）

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01` |
| 阶段 | `S1-C-A-SUPPLEMENT-01`（只读核查、SQL 草案与证据文档修订） |
| 日期 | 2026-12-31（Asia/Shanghai） |
| 补充核查时间（Asia/Shanghai） | 2026-12-31 09:23:02（UTC `2026-12-31T01:23:02.785190+00:00`） |
| 连接 | `dsbit_wo03_s1b1_test` @ `127.0.0.1:5432`，`current_user=dsbit_wo03_s1b1_owner`，`transaction_read_only=on` |
| 状态 | `COMPLETED_PENDING_OWNER_REVIEW`（未执行写操作） |

## 1. 本次已执行操作

1. 保留既有 S1-C-A 审核包及其文件不变（未重跑已完成核查、未覆盖原证据）。
2. 新建补充只读脚本 `00_s1c_supplement_instance_public_connect.py`，以 `default_transaction_read_only=on` 连接目标库，校验 `transaction_read_only=on`、目标库与连接身份后，仅查询 `pg_database` 及 `aclexplode` 元数据，生成 `01_instance_database_connect_public_acl_inventory.json`。
3. 编写补充文档：实例级 CONNECT/PUBLIC ACL 报告、Role 实例作用范围评估、v1.1 工单修订、v1.1 方案、未执行 SQL 草案（执行/回滚）、验证清单、授权申请、复核请求与 SHA-256 清单。

## 2. 本次未执行操作（边界）

- 未创建、修改、删除任何角色；`dsbit_business_read` 仍不存在。
- 未执行任何 `GRANT`、`REVOKE`、DDL、DML、迁移 SQL、回滚 SQL；`06`/`07` 仅为 `DRAFT / NOT_EXECUTED`。
- 未修改任何 `PUBLIC` ACL、函数 ACL、其他数据库 ACL、`public` schema ACL、`pg_default_acl`。
- 未执行 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC`；未做函数权限清理。
- 未修改任何凭据、`pg_hba`、连接配置、`DSBIT_V1_READ_DATABASE_URL`。
- 未连接或修改基线库 `dsbit_admin_local`；仅从 `pg_database` 实例目录读取其 ACL 元数据。
- 未修改 Ds Bit 业务源码仓库或现有 S1-C-A 审核包内既有文件。
- 未启动 S1-C-B、S1-C-C、S1-C-D、S1-D、S2–S5；未执行任何外部部署、网络开放或 OAuth/Keycloak/Scope/Client 操作。

## 3. 只读失败/限制披露

- 本次补充仅读取 `pg_database` 的实例级数据库 ACL；未连接其他数据库，因此未清点其他数据库内部 schema/对象级 PUBLIC 权限（超出“必要实例级 CONNECT/PUBLIC ACL 检查”范围）。
- 既有 S1-C-A 已披露无法读取 `pg_hba_file_rules`（权限不足）；按 Owner 简化范围，凭据、`pg_hba`、连接配置不在本次补充范围，未尝试修改或推断。
- 未重复既有 S1-C-A 角色/对象/函数/默认 ACL 全量核查；相关事实引用既有审核包证据，未改写既有文件。

## 4. 交付状态

| 文件 | 状态 |
|---|---|
| `01_instance_database_connect_public_acl_inventory.json` | 已生成（只读核查） |
| `02_instance_database_connect_public_acl_report.md` | 已生成 |
| `03_role_instance_scope_assessment.md` | 已生成 |
| `04_WO-..._WORK_ORDER_v1.1.md` | 已生成（修订版） |
| `05_dsbit_business_read_role_acl_proposal_v1.1.md` | 已生成（修订版） |
| `06_s1c_b_role_acl_DRAFT_v1.1_NOT_EXECUTED.sql` | 未执行草案 |
| `07_s1c_b_rollback_DRAFT_v1.1_NOT_EXECUTED.sql` | 未执行草案 |
| `08_s1c_b_verification_checklist_v1.1.md` | 未执行验证清单 |
| `09_s1c_b_authorization_request_v1.1.md` | 待 Owner 决定（未授权） |
| `12_SHA256SUMS.txt` | 本补充包 SHA-256 清单 |

## 5. 授权状态

| 阶段/记录 | 状态 |
|---|---|
| `S1-C-SIMPLIFIED-SCOPE` | `OWNER_CONFIRMED` |
| S1-C-A 只读核查 | 按最新 Owner 口径等待最终验收 |
| S1-C-A 补充核查与方案修订 | 已完成待审（`COMPLETED_PENDING_OWNER_REVIEW`） |
| S1-C-B | `NOT_GRANTED` |
| S1-C-C / S1-C-D | `NOT_GRANTED` |
| S1-D / S2–S5 | `NOT_GRANTED` |
