# 独立复核请求：WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01（S1-C-A 只读现状核查）

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.0） |
| 授权依据 | Owner 明确决定 `S1-C-A：GRANTED`；`S1-C-B：NOT_GRANTED`；`S1-C-C / S1-C-D：NOT_GRANTED / NOT_STARTED` |
| 目标环境 | `dsbit_wo03_s1b1_test` / `dsbit_admin` / 当前连接角色 `dsbit_wo03_s1b1_owner`（PostgreSQL 16.10，`127.0.0.1:5432`） |
| 目标角色（规划，当前不存在） | `dsbit_business_read` |
| 审核分支 | `review/20261231-wo-morrishk-dsbit-wo03-s1-c-a`（基于 S1-B2-LR-B 审核提交 `48b97db5c35a9e44265b95e74c2a85e0539f05cf`） |
| 审核包路径 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A/` |
| S1-C-A 执行状态 | `COMPLETED_PENDING_OWNER_REVIEW` |
| Owner 最终验收 | `PENDING`（Agent 不自行接受） |
| 后续阶段 | S1-C-B `NOT_GRANTED`；S1-C-C/D `NOT_GRANTED / NOT_STARTED`；S1-D、S2–S5 `NOT_GRANTED` |

## 1. 审核包结构

```text
20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A/
├── REVIEW_REQUEST.md
├── SHA256SUMS.txt
├── SHA256SUMS_VERIFICATION.txt
└── DELIVERY/
    ├── 00_OWNER_DECISION_RECORD.md
    ├── WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01_WORK_ORDER.md
    ├── 00_s1c_readonly_inventory.py
    ├── 01_instance_database_role_inventory.json
    ├── 02_business_read_objects_dependencies.json
    ├── 03_public_role_acl_default_acl_inventory.json
    ├── 04_instance_database_role_inventory_report.md
    ├── 05_business_read_objects_dependencies_report.md
    ├── 06_existing_role_public_inheritance_default_acl_report.md
    ├── 07_dsbit_business_read_role_acl_proposal.md
    ├── 08_s1c_b_role_acl_DRAFT_NOT_EXECUTED.sql
    ├── 09_s1c_b_rollback_DRAFT_NOT_EXECUTED.sql
    ├── 10_s1c_a_precheck_report.md
    ├── 11_s1c_a_boundary_report.md
    └── 12_SHA256SUMS.txt
```

## 2. 请复核的最小项

1. **授权边界**：确认 S1-C-A 仅进行了只读数据库清点和文件编制；未创建/修改/删除角色，未执行 GRANT/REVOKE/DDL/DML，未修改连接配置/凭据，未修改 `dsbit_admin_local`，未启动 S1-C-B/C/D 或后续阶段。
2. **只读执行证据**：检查 `00_s1c_readonly_inventory.py` 中 `options=-c default_transaction_read_only=on`、`SHOW transaction_read_only` 断言、目标库与连接身份断言，以及全部 SQL 是否仅为 `SHOW`/`SELECT`/catalog 查询。
3. **清点数据一致性**：核对 `01`～`03` JSON 与 `04`～`06` 报告：`dsbit_business_read` 不存在；`dsbit_admin` 17 表/3 视图/0 sequence/3 函数；`schema_migrations` 3 行；五张业务表行数与列白名单匹配；`product_read` schema 不存在；无默认 ACL；无自定义角色成员链。
4. **PUBLIC/ACL 发现**：核对数据库 `PUBLIC CONNECT/TEMPORARY`、`public` schema PUBLIC `USAGE`、`dsbit_admin` 及全部关系无 PUBLIC 权限、3 个触发器函数默认 `PUBLIC EXECUTE`；确认这些残余项已在方案中如实披露。
5. **方案与 SQL 草案**：核对 `07` 中角色精确属性、五表 SELECT、schema USAGE、显式 REVOKE、凭据管理、执行前后验证、回滚/停止方案及待 Owner 决策项（执行身份、PUBLIC 函数撤销、凭据/认证、连接数、表级/列级选择、全局 PUBLIC 收敛）。
6. **前置阻断项与未执行声明**：确认方案未把 `S1-C-B` 写成已授权/已执行；确认已识别 `dsbit_wo03_s1b1_owner` 无 `CREATEROLE`/`SUPERUSER`，S1-C-B 执行身份需 Owner 另行决定；确认 `08`/`09` SQL 仅为 `DRAFT_NOT_EXECUTED`。
7. **交付完整性**：独立复算 `DELIVERY/12_SHA256SUMS.txt` 及包根 `SHA256SUMS.txt`（如提供执行侧复算记录，仅供参考）。

## 3. 请求结论

请给出独立复核结论（如 `PASS` / `PASS_WITH_DISCLOSURE` / `CHANGES_REQUIRED` / `FAIL`），并说明是否建议 Owner 接受本次 S1-C-A 只读清点交付，以及在批准 S1-C-B 前是否还需补充事项。

本次复核不自动改变：S1-C-A 保持 `COMPLETED_PENDING_OWNER_REVIEW`；Owner 最终验收由 Owner 决定；S1-C-B 及后续阶段仍为 `NOT_GRANTED`。

## 4. 边界声明

- 本审核包仅新增 S1-C-A 只读清点证据、方案和未执行 SQL 草案；未修改 Ds Bit 业务源码仓库或数据库对象。
- 未执行任何角色/ACL/DDL/DML/凭据/连接配置修改；`dsbit_business_read` 仍未创建。
- 数据库 `dsbit_admin.schema_migrations` 保持 3 行；基线库 `dsbit_admin_local` 未被本阶段触碰。
