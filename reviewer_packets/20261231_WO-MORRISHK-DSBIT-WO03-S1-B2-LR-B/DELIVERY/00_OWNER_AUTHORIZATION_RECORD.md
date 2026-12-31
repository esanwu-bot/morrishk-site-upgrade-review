# Owner 授权记录：S1-B2-LEDGER-REGISTRATION

- 记录日期：2026-12-31（Asia/Shanghai）
- 工单：`WO-MORRISHK-DSBIT-WO03-S1-B2-LEDGER-REGISTRATION-01`（v1.1）
- 工单 SHA-256：`927efa6a8b77c80e9e6f66143242d2f611444f45b2f8b8c587e1d7be510c1458`
- 预检审核包推送提交：`7a7032223c16234a1f0dde0c7ab5bb3d63094254`
- 审核分支：`review/20261231-wo-morrishk-dsbit-wo03-s1-b2-lr-a`

## Owner 明确授权

Owner 已明确确认：

`S1-B2-LEDGER-REGISTRATION：GRANTED`

授权范围严格限于：

- 目标数据库：`dsbit_wo03_s1b1_test`
- Schema / 表：`dsbit_admin.schema_migrations`
- 执行角色：`dsbit_wo03_s1b1_owner`
- 仅登记三个已执行迁移：
  - `0004A_s1_pbk_expand`
  - `0005_s1_version_link_foundation`
  - `0004B_s1_pbk_enforce`

执行要求：

- 事务内加锁，重新确认数据库、角色、表行数及三个版本均不存在。
- 仅插入上述三条记录，`applied_at=now()`、`applied_by=CURRENT_USER`。
- 提交前验证恰好新增三条记录。
- 任一前置断言或写入失败，整笔事务回滚并停止。
- 提交后只读复验，确认总计 3 行、描述及登记身份正确，数据库其他结构和数据未变化。
- 继续禁止重跑迁移 SQL、修改其他表、修改基线库 `dsbit_admin_local`、调整 ACL/角色、配置 `dsbit_business_read`、设置 `DSBIT_V1_READ_DATABASE_URL`，以及执行 `S1-C`、`S1-D`、`S2～S5`。

## 授权时状态（Owner 提供）

| 项目 | 状态 |
|---|---|
| 工单 | `OWNER_AUTHORIZED` |
| S1-LR-A | `PASS_WITH_DISCLOSURE` |
| S1-LR-B | `GRANTED / READY_TO_EXECUTE` |
| 实际登记写入（授权时） | `NOT_STARTED` |
| Owner 最终验收 | `PENDING` |
| S1-C、S1-D、S2～S5 | `NOT_GRANTED` |

说明：本记录仅登记 Owner 授权事实；执行结果、提交后证据与最终状态以本目录执行证据及复核请求为准。Agent 不自行登记 Owner 接受或最终验收。
