# S1-C-B 认证前置条件补充说明与授权影响（基于 S1-C-A-SUPPLEMENT-02）

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01` |
| 适用版本 | v1.1 草案 + 本补充说明（不改变 v1.1 已复核的列级授权、回滚与边界设计） |
| 日期 | 2026-12-31（Asia/Shanghai） |
| 当前状态 | `S1-C-B: NOT_GRANTED / HELD_AUTH_PRECONDITION` |
| 结论 | 已确认本机 `127.0.0.1/32` 及本地 socket 适用 `trust` 免密认证；按复核建议暂缓创建 `LOGIN` 角色，等待 Owner 决定认证方案 |

## 1. 对 v1.1 方案的影响

1. v1.1 的列级 `SELECT`（66 列）、排除 `product_identities.product_business_key`、不做函数/全局/默认 ACL 清理、精确回滚（无 `DROP OWNED`/无 `GRANT EXECUTE ON ALL FUNCTIONS`）等内容**保持不变**，不扩大范围。
2. v1.1 的 `CREATE ROLE dsbit_business_read LOGIN ... PASSWORD NULL` 与当前确认的 `trust` 规则组合，会形成无密码即可连接实例中所有具有 `CONNECT` 权限数据库的风险；因此 **`06_s1c_b_role_acl_DRAFT_v1.1_NOT_EXECUTED.sql` 当前暂停作为可执行授权标的**，不得在认证方案未定前执行。
3. 本次仅补充事实和影响说明，不擅自修改 SQL、不添加密码、不设置 `NOLOGIN`、不修改 `pg_hba`、不修改连接配置；认证方案由 Owner 另行决定。

## 2. Owner 需要决定的认证方案方向（不在本次范围）

- 方案 A：另行授权认证配置收敛（例如单独范围处理本机 `pg_hba` 规则、凭据/密码或其他认证方式）；完成后按新证据重新评估 S1-C-B。
- 方案 B：保持认证配置不变，由 Owner 明确决定是否接受本机 `trust` 免密连接风险并另行授权 S1-C-B；当前复核建议不直接按此推进。
- 方案 C：暂不推进 S1-C-B，保持 `NOT_GRANTED`（当前状态）。

## 3. 仍待明确的其他前置事项

- `postgres` 作为执行身份必须在授权时明确指定，不因草案已准备好而自动使用。
- 其他数据库 `PUBLIC CONNECT` 残余、列级 66 列清单、函数/全局/默认 ACL 保持现状及验证/回滚方案仍按 v1.1 授权申请披露，等待 Owner 决定。
