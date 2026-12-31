# WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01
## S1-C 独立只读角色与最小 ACL 核查/方案工单

| 字段 | 内容 |
|---|---|
| 工单日期 | 2026-12-31 |
| 工单版本 | v1.0 |
| 工单状态 | `OWNER_AUTHORIZED`（仅 S1-C-A 只读现状核查） |
| 目标环境 | `dsbit_wo03_s1b1_test` |
| 目标角色 | `dsbit_business_read`（规划中，当前未创建） |
| S1-C-A | `GRANTED` |
| S1-C-B | `NOT_GRANTED` |
| S1-C-C / S1-C-D | `NOT_GRANTED / NOT_STARTED` |
| Owner 决定日期 | 2026-12-31（Asia/Shanghai） |
| 前置阶段 | S1-A、S1-B1、S1-B2、S1-B2-Ledger Registration 均已 `OWNER_ACCEPTED_WITH_DISCLOSURE` |

## 决定一：S1-C-A 只读现状核查（GRANTED）

Owner 授权 Agent 在目标隔离测试环境执行只读核查，包括：

- PostgreSQL 实例、数据库、schema、角色和权限清点。
- Business Read 实际读取对象及依赖清点。
- 现有角色、PUBLIC 权限、继承关系和默认 ACL 核查。
- 形成专用只读角色和精确对象授权方案。
- 生成待审核 SQL 草案、前置检查报告及 SHA-256 证据清单。

限制：

- 仅允许只读数据库操作。
- 不得创建、修改、删除角色。
- 不得执行 GRANT、REVOKE 或任何 DDL/DML。
- 不得修改任何连接配置或凭据。
- 不得修改 `dsbit_admin_local`。
- 不得启动 S1-C-B、S1-C-C 或后续阶段。

## 决定二：S1-C-B 创建角色与 ACL 配置（NOT_GRANTED）

当前状态：`NOT_GRANTED`。

S1-C-A 完成并经 Owner 审阅后，Agent 必须提交：

- 精确角色属性；
- 精确 schema/table/view/function 授权清单；
- 所有 GRANT/REVOKE SQL；
- 凭据管理方式；
- 执行前后验证方案；
- 回滚与停止方案。

Owner 另行明确授权后方可执行。

## 决定三：S1-C-C / S1-C-D（NOT_GRANTED / NOT_STARTED）

S1-C-B 获准执行并完成后，Agent 提交实际 ACL 和角色状态，再由 Owner 决定是否允许验证及证据交付阶段。

## 总体边界

本次授权不构成：

- S1-D 授权；
- S2–S5 授权；
- OAuth/Keycloak/Scope/Client 授权；
- Morrishk 业务代码修改授权；
- 生产或预生产环境操作授权；
- 任何外部部署或网络开放授权。

Owner 接受此前 S1 阶段交付，不代表自动授权本工单的任何写操作。
