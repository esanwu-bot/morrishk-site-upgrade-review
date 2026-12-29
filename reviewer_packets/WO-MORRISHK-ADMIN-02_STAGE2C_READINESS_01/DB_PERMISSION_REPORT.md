# 数据库权限报告

**工作单：** WO-MORRISHK-ADMIN-02-STAGE2C-READINESS-01  
**日期：** 2026-12-29  
**结论：** R16 最小权限检查 22 passed / 0 failed，状态 **PASS_WITH_DISCLOSURE**。现有应用凭据仅具备隔离库四表 SELECT；测试写入使用了本机既有 root 管理凭据，仅限 `morrishk_admin_test` 合成行，未执行任何账号或权限变更。

## 1. 数据库环境

| 项目 | 实际值 |
| --- | --- |
| 引擎 | MySQL 5.7.26（`D:\phpstudy_pro\Extensions\MySQL5.7.26\bin\mysql.exe`） |
| 目标库 | `morrishk_admin_test`（隔离测试库） |
| 连接主机 | `127.0.0.1` / `localhost`，仅本机回环 |
| InnoDB 配置 | `innodb_lock_wait_timeout=120`、`innodb_deadlock_detect=1` |
| 表引擎 | `snsii_manage`、`snsii_product`、`snsii_product_search`、`snsii_product_category` 均为 InnoDB |
| 实际行数（应用只读账号查询） | `snsii_manage`=5、`snsii_product`=5000、`snsii_product_search`=5000、`snsii_product_category`=3 |
| 未访问的数据库 | 生产/共享 `morris` 未连接、未读取、未修改 |

环境日志：`logs/mysql_environment.log`。

## 2. 现有应用账号权限

应用只读账号为 `morrishk_admin_test@127.0.0.1` 与 `morrishk_admin_test@localhost`，通过 `SHOW GRANTS` 实测授权完全一致（不含密码信息）：

```text
GRANT USAGE ON *.* TO 'morrishk_admin_test'@'127.0.0.1'
GRANT SELECT ON `morrishk_admin_test`.`snsii_manage` TO 'morrishk_admin_test'@'127.0.0.1'
GRANT SELECT ON `morrishk_admin_test`.`snsii_product` TO 'morrishk_admin_test'@'127.0.0.1'
GRANT SELECT ON `morrishk_admin_test`.`snsii_product_category` TO 'morrishk_admin_test'@'127.0.0.1'
GRANT SELECT ON `morrishk_admin_test`.`snsii_product_search` TO 'morrishk_admin_test'@'127.0.0.1'
```

`@localhost` 同样为 `USAGE` + 上述四表 `SELECT`。`information_schema.TABLE_PRIVILEGES` 中对两个账号的可见授权也仅有这四张表的 SELECT。

## 3. 权限需求与边界矩阵

| 权限类别 | 应用账号现状 | 本工作单要求/判定 |
| --- | --- | --- |
| 必需读取权限 | 四张隔离测试表 SELECT | 满足 Stage 2-B 只读集成及 R15 搜索表只读前置条件 |
| 测试写入权限 | 无（UPDATE/INSERT 均被 MySQL 拒绝） | 未向应用账号新增写权限；测试写入使用本机既有 root 管理凭据，仅写入 `morrishk_admin_test` 合成行 |
| 测试专用写入范围 | root 仅经临时环境变量提供给测试脚本 | 仅用于 R06、R11–R15 合成行及恢复/回滚验证；测试结束合成产品已恢复基线 |
| Schema/DDL 权限 | 应用账号无 CREATE/ALTER/DROP/INDEX 等 | 禁止；本轮未执行任何 DDL、Migration、建表、加索引 |
| 账号管理权限 | 未授予 | 禁止；未执行 CREATE USER、ALTER USER、GRANT、REVOKE、密码重置 |
| 生产/共享 `morris` 权限 | 无且未访问 | 禁止；本轮无连接、读取或修改 |
| GRANT OPTION / ALL PRIVILEGES | 无 | 禁止 |

R16 实测项（摘要）：两个回环主机账号存在；授权仅四表 SELECT；无 INSERT/UPDATE/DELETE/CREATE/DROP/ALTER/ALL/GRANT OPTION；无 `morris` 授权；无 schema 级权限；应用账号可 SELECT 四表并得到预期行数；应用账号 UPDATE 与 INSERT 被拒且数据未变化；明确记录写入测试凭据为既有本机 root 的披露。

## 4. 未执行的账号和权限变更

以下操作本轮**全部未执行**：

- `CREATE USER` / `DROP USER`
- `ALTER USER` / 密码重置或修改认证插件
- `GRANT` / `REVOKE`（包括任何新增 SELECT、INSERT、UPDATE、DELETE、DDL 或 schema 级权限）
- 创建、修改或删除数据库角色
- 生产/共享数据库账号或权限查询与修改

授权边界：数据库账号与权限变更属于 `NOT_GRANTED`；上述状态保持到 Owner 另行明确授权。

## 5. 披露与遗留事项

1. **R16 披露（必须保留）：** 应用凭据是只读的；为验证真实事务提交/恢复/并发路径，测试脚本使用了本机既有 root 管理凭据对 `morrishk_admin_test` 合成行执行写入。该凭据未写入交付包，未用于测试库以外任何对象。
2. **未创建最小权限写账号：** 因账号/权限变更未获授权，Stage 2-C 实际实施所需的最小权限写账号模型（仅特定表所需 DML、无 DDL、无 schema 级权限、无账号管理权限）尚未创建、未验证；应在后续阶段另行设计与授权。
3. **F-12 保持未关闭：** Stage 2-B Fixture 脚本涉及的数据库账号及权限操作追溯性授权问题未在本工作单解决；本轮仅确认未新增任何权限变更。
4. **相关测试与证据：** `logs/R16_permission.log`、`logs/mysql_environment.log`、`evidence/db_baseline_snapshot.json`。