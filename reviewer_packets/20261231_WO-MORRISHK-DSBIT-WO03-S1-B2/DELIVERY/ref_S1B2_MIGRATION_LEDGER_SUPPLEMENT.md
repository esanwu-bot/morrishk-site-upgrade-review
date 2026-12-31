# WO-MORRISHK-DSBIT-WO03-S1-B2
## Owner 决策补充（草案）：`schema_migrations` 登记机制

| 字段 | 内容 |
|---|---|
| 日期 | 2026-12-31 |
| 状态 | `PROPOSED_PENDING_OWNER_CONFIRMATION`（待 Owner 确认的建议，不构成正式授权或已生效决定） |
| 适用申请 | `WO-MORRISHK-DSBIT-WO03-S1-B2_PBK_NOT_NULL_AUTHORIZATION_REQUEST.md` |
| S1-B2 当前状态 | `PROPOSED_NOT_APPROVED` / `NOT_GRANTED`（未改变） |

## 补充内容（待确认）

Owner 建议选择：**选项 A**。

若本条经 Owner 正式确认，S1-B2 的授权范围按以下内容限定：

1. **S1-B2 仅授权范围**：在隔离测试库 `dsbit_wo03_s1b1_test` 执行 `0004B_s1_pbk_enforce.sql`，以及对应的 preflight、迁移后验证和证据整理。
2. **禁止写入迁移登记表**：本次 S1-B2 不授权对 `dsbit_admin.schema_migrations` 执行任何 `INSERT`、`UPDATE`、`DELETE` 或其他写操作。
3. **独立登记工单**：`0004A_s1_pbk_expand`、`0005_s1_version_link_foundation` 和 `0004B_s1_pbk_enforce` 的迁移登记，另行建立独立小工单处理。
4. **独立登记工单前置条件**：必须先核对实际数据库结构、数据和迁移脚本版本，确认对应迁移确已成功应用后，才可申请登记；不得通过重新执行迁移 SQL 补登记，不得倒填 `applied_at`。
5. **现场保持**：在独立登记工单获得授权并完成前，隔离库 `schema_migrations` 保持现状，不得将 0 行解释为迁移尚未执行。
6. **边界不变**：本条不授权修改基线库 `dsbit_admin_local`，也不改变 S1-B2 的其他授权边界。

## 当前效力声明

本条为待 Owner 确认的建议，不自动改变 S1-B2 的 `PROPOSED_NOT_APPROVED` / `NOT_GRANTED` 状态。当前未执行 `0004B`，未对 `schema_migrations` 执行任何写操作，也未修改基线库。
