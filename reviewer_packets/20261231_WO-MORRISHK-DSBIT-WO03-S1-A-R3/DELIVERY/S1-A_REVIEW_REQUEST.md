# WO-MORRISHK-DSBIT-WO03-S1-A 复核请求（R3）

## 1. 请求对象与状态

- 工单：`WO-MORRISHK-DSBIT-WO03-S1-A`（Owner 授权 `GRANTED`，仅 S1-A 范围）
- 实施基线：`a97fda181a38a502976a3ec544e56c78bbaff1d2`
- 本地提交：R1 `a9ed788c1ea46af8f203140715a7cb58eb2de5a9`；R2 `69237f892211a1ed3936ebff4049fc19244018b3`；**R3 当前提交 `d2602650246c0455ad6004159d7d78b5a7b511e4`**（分支 `feat/wo-morrishk-dsbit-wo03-s1a`，独立 worktree `E:\workspace\.scratch\dsbit-admin-wo03-s1a`）
- 前序 R2 审核包提交：`3935eb23ddd4a2844283f6ac516c38ccbf6db2e4`（独立复核结论 `NEEDS_REVISION`，指出 F-01、F-02 与文档不一致）
- 当前交付状态：`COMPLETED_PENDING_OWNER_REVIEW`（不自行宣称 Owner 接受）
- Owner 接受：`PENDING`
- R3 只处理 F-01、F-02 及两处文档不一致，不重开 S1-A 范围、不重开技术方案审核、不修改合同或基线。
- 本阶段没有连接/执行数据库、没有创建/配置 `dsbit_business_read`、没有修改真实配置/Keycloak/OAuth/部署；没有向业务源码仓库远程 Push/Merge/Deploy。
- `S1-B1`、`S1-B2`、`S1-C`、`S1-D`、`S2～S5` 保持 `NOT_GRANTED`；`WO-03` 保持 `PROPOSED_NOT_APPROVED`；`C-02` 保持待确认。

## 2. 交付包清单与 SHA-256

交付目录：`E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1a-delivery-r3`

必须审阅文件：

1. `S1-A_IMPLEMENTATION_REPORT.md`（含 §1.1 R3 复核意见响应）
2. `S1-A_CHANGE_MATRIX.md`（R3 更新）
3. `S1-A_SOURCE_DIFF.patch`（基线 `a97fda...` 到 R3 提交 `d260265...` 的完整差异）
4. `S1-A_MIGRATION_SQL_REVIEW.md`（R3 更新：forward 未变，回滚 fail-closed）
5. `S1-A_ROLLBACK_BOUNDARY_REVIEW.md`（R3 重写，撤回 R1/R2 旧符合性结论）
6. `S1-A_TEST_REPORT.md`（R3 复跑：146 non-DB passed / 0 failed；S1 专项 52 passed；R3 定向 22 passed）
7. `S1-A_REMAINING_GAPS.md`（R3 更新）
8. 本文件 `S1-A_REVIEW_REQUEST.md`
9. `SHA256SUMS`（R3 交付文件 SHA-256 清单）
10. `S1-A_SHA256_RECOMPUTE.txt`（SHA-256 复算结果）
11. 辅助证据：`S1-A_TEST_RAW_PYTEST_NON_DB.txt`、`S1-A_TEST_RAW_PYTEST_NEW_TESTS.txt`、`S1-A_TEST_RAW_PYTEST_R3_TARGETED.txt`、`S1-A_TEST_COLLECTION_NON_DB.txt`、`S1-A_GIT_STATUS.txt`、`S1-A_COMMIT.txt`、`S1-A_CHANGED_FILES.txt`

## 3. 复核重点（请优先核对 F-01 / F-02）

1. **F-01 回滚脚本（R3 已修正）**：
   - `0004A_s1_pbk_expand.rollback.sql`、`0005_s1_version_link_foundation.rollback.sql` 是否已重写为无条件 fail-closed（`BEGIN; DO $$ BEGIN RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE...'; END $$; COMMIT;`），全文是否不再包含 `DROP TRIGGER`、`DROP INDEX`、`DROP COLUMN`、`ALTER TABLE`、`DELETE FROM` 等破坏性语句。
   - 是否保留 PBK 不可变/必填触发器、PBK 格式 CHECK、PBK 唯一索引、`data_version` 约束与列、unlink 历史不可变触发器、active 唯一索引、unlink CHECK 与字段、归档五值 CHECK 与 `is_archived` 列。
   - `S1-A_ROLLBACK_BOUNDARY_REVIEW.md` 是否已撤回旧结论并准确说明所有回滚实际执行仍为 `NOT_EXECUTED`。
   - `test_wo03_s1_migration.py`、`test_wo03_s1_product_key.py`、`test_wo03_s1_product_documents.py` 是否已更新静态断言，不再期望旧 DROP 语句。
2. **F-02 嵌套事务回滚 data_version 漏增（R3 已修正）**：
   - `data_version.py`：`AggregateVersionTracker.export_state()`/`restore_state()` 是否保存/恢复 pending 与 flushed 集合快照。
   - `store.py` / `postgres_store.py`：每层 `transaction()` 进入时是否保存所有外层 tracker 状态，异常回滚时是否恢复所有外层 tracker（包括被内层 flush 加入的 flushed 标记）；内层独有 pending 产品是否在内层回滚后丢弃；成功提交路径是否仍正常合并与单次递增。
   - `test_wo03_s1_data_version.py` 的两个 R3 专项测试（InMemory 与假 PG store/假 connection）是否覆盖：外层记录 A → 内层记录 B 并显式 flush（活跃栈 flush 同时递增 A、B）→ 内层抛异常回滚 → 外层捕获并提交 → A 恰好递增一次、B 不泄漏；并覆盖嵌套成功路径不二次递增。请复核测试是否明确未建立真实数据库连接。
3. **文档一致性**：`admin/docs/WO03_S1_RUNBOOK.md` §8 是否已删除 R1 旧披露“写响应 DTO 在事务退出 flush 前构造”，并与 R2/R3 实现和 `NOT_EXECUTED` 披露一致；`S1-A_ROLLBACK_BOUNDARY_REVIEW.md` 是否同步重写。
4. **范围边界**：确认 R3 仅修改 `admin/docs/WO03_S1_RUNBOOK.md`、两个 rollback SQL、`data_version.py`、`store.py`、`postgres_store.py`、4 个 S1 测试文件（10 files changed），无数据库连接、无 DDL/DML/回滚执行、无 `dsbit_business_read` 配置、无真实配置/认证/部署变更、无业务源仓库远程 Push。
5. **前序状态保持**：R2 已修正的 DTO 响应投影顺序与 `PostgresCatalogReader` 代码未被回退；真实 PostgreSQL 解析/执行、只读角色/ACL、真实 Keycloak/OIDC 等仍为 `NOT_EXECUTED`；`S1-A_CHANGE_MATRIX.md`/`S1-A_REMAINING_GAPS.md` 未过度宣称 PASS。
6. **SHA-256**：请独立复算 `SHA256SUMS` 与 `S1-A_SHA256_RECOMPUTE.txt`；本交付仅提供执行侧 15/15 复算结果，不代表复核方独立验证通过。

## 4. 请求的复核输出（建议）

请复核方给出：

- 对 R3 提交 `d2602650246c0455ad6004159d7d78b5a7b511e4` 与交付包的独立复核结论（PASS / PASS_WITH_DISCLOSURE / FAIL）；
- 对 **F-01**、**F-02** 及运行手册 §8/回滚边界审查文档一致性的明确关闭意见或剩余阻断项；
- 是否建议 Owner 接受 S1-A 交付，以及是否建议进入 S1-B1 授权准备（不代表已授权）；
- 如需修订，请明确缺陷编号、关联工单/变更 ID 与复核范围。

## 5. 明确未完成的后续授权

- 数据库扩展阶段 `S1-B1`、收紧阶段 `S1-B2`：`NOT_GRANTED`；
- 只读角色/ACL `S1-C`：`NOT_GRANTED`（S2 前置门禁）；
- 证据归档 `S1-D`：`NOT_GRANTED`（需 Owner 单独批准）；
- 生产部署/真实 Keycloak/真实数据启用/业务源码远程 Push/Merge：均未授权且未执行。
