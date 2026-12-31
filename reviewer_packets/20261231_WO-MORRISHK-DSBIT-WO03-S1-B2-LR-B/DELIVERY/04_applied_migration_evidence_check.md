# S1-LR-A 已应用迁移证据核验

- 核验时间：2026-12-31T00:57:35.026794+00:00
- 总体结论：`PASS`

## 1. S1-B1 交付文件重新计算

- 原始交付目录：`E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b1-delivery-01`
- `SHA256SUMS.txt` 文件自身 SHA-256：`1a49fb0dedf2b0025bd6c504713456963fd01ed8fb0f1452c37364ce005bfb9d`（与工单引用一致：True）
- 清单逐文件复算：**68/68 OK**，缺失 0，不一致 0
- `WO-MORRISHK-DSBIT-WO03-S1-B1_EXECUTION_REPORT.md` SHA-256：`56633697ac0cee73c5544108318eb8d9b4557cbd2813a0ad4b4fe2bd48a34edb`（与工单引用一致：True）
- 复算方式：读取原始交付目录中各文件实际字节重新计算 SHA-256，与 `SHA256SUMS.txt` 逐项比对，未仅复制工单摘要。

## 2. S1-B2 交付文件重新计算

- 原始交付目录：`E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b2-delivery-01`
- `09_SHA256SUMS.txt` 文件自身 SHA-256：`1eb03f6de72cd8cde2a8f4bf5c2fced5b171119265dcb1372fb1458421ec2370`（与工单引用一致：True）
- 清单逐文件复算：**50/50 OK**，缺失 0，不一致 0
- `WO-MORRISHK-DSBIT-WO03-S1-B2_EXECUTION_REPORT.md` SHA-256：`265ec40e1f6bc2908de645c11043621648f5ccf1f4a69575a4c94290b81e05d9`（与工单引用一致：True）

## 3. 迁移 SQL 实际执行版本哈希

| 迁移版本 | 执行阶段 | 历史执行依据哈希 | 固定 worktree 文件哈希 | 交付副本/证据核对 | 结论 |
|---|---|---|---|---|---|
| `0004A_s1_pbk_expand` | S1-B1 | `2c632719c5700a870a4a6b5e584d54805a5fca95613f06e8a8f3d701eafe45fa` | `2c632719c5700a870a4a6b5e584d54805a5fca95613f06e8a8f3d701eafe45fa` | True | PASS |
| `0005_s1_version_link_foundation` | S1-B1 | `56872d8fdb3e2f475f374ee48470715074e29c5b32e39d461ef2857594ffd076` | `56872d8fdb3e2f475f374ee48470715074e29c5b32e39d461ef2857594ffd076` | True | PASS |
| `0004B_s1_pbk_enforce` | S1-B2 | `582cb4f0f800164ac1e83b88b880ce82c5f465a5276e9d3944ba5f643103c665` | `582cb4f0f800164ac1e83b88b880ce82c5f465a5276e9d3944ba5f643103c665` | True | PASS |

- `0004A_s1_pbk_expand`、`0005_s1_version_link_foundation` 的执行哈希来自 S1-B1 原始 `MIGRATION_SQL_SHA256SUMS.txt` 与 S1-B1 执行报告，并与固定 worktree `35a8e8c…` 文件一致。
- `0004B_s1_pbk_enforce` 的执行哈希来自 S1-B2 执行前 `03_0004B_sql_hash_check.txt`，并与当时实际执行副本及固定 worktree 文件一致；交付副本的实际哈希已重新计算。
- 未使用当前分支上同名文件的哈希替代历史执行文件哈希；历史执行证据与交付副本双重核对。

## 4. 提交关系说明

- S1-A R3 实施提交：`d2602650246c0455ad6004159d7d78b5a7b511e4`（fix(wo03-s1a): R3 fail-closed rollbacks and nested flush rollback state）
- S1-A 最终已接受提交：`35a8e8c6fe96869fb3b886d0abaa67945f903160`（docs(wo03-s1a): sync runbook rollback boundary with fail-closed scripts）
- 父提交关系：`35a8e8c6fe96869fb3b886d0abaa67945f903160` 的直接父提交为 `d2602650246c0455ad6004159d7d78b5a7b511e4`；该提交仅修改 `['admin/docs/WO03_S1_RUNBOOK.md']`（4 insertions / 4 deletions）。
- 结论：`35a8e8c…` 是 runbook 同步提交，不是独立迁移执行提交；`0004A`/`0005` 结构实际执行证据以 S1-B1 执行日志、对象检查、指纹及交付清单为准；`0004B` 实际执行证据以 S1-B2 执行日志与对象检查为准。

## 5. 核验结论

- 总体：`PASS`。所有可复核哈希均由原始文件实际内容重新计算；若任一项不一致，S1-LR-A 应立即停止且不得进入登记写入。
