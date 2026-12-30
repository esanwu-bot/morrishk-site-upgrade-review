# WO-MORRISHK-DSBIT-WO03-S1-A 复核请求（R2）

## 1. 请求对象与状态

- 工单：`WO-MORRISHK-DSBIT-WO03-S1-A`（Owner 授权 `GRANTED`，仅 S1-A 范围）
- 实施基线：`a97fda181a38a502976a3ec544e56c78bbaff1d2`
- 本地提交：R1 `a9ed788c1ea46af8f203140715a7cb58eb2de5a9`；R2 `69237f892211a1ed3936ebff4049fc19244018b3`（分支 `feat/wo-morrishk-dsbit-wo03-s1a`，独立 worktree `E:\workspace\.scratch\dsbit-admin-wo03-s1a`）
- 当前交付状态：`COMPLETED_PENDING_OWNER_REVIEW`（不自行宣称 Owner 接受）
- R2 仅处理 Owner 复核意见：写响应 DTO 事务时序修正、`S1-SRC-07` 只读仓储代码完成边界澄清并补齐 PostgreSQL 显式列 SELECT/READ ONLY 查询代码；不重开 S1-A 范围，不重开技术方案审核。
- 本阶段没有修改任何审核文件、业务基线、数据库或认证配置；没有远程 Push/Merge/Deploy。
- `S1-B1`、`S1-B2`、`S1-C`、`S1-D`、`S2～S5` 保持 `NOT_GRANTED`；`WO-03` 保持 `PROPOSED_NOT_APPROVED`；`C-02` 保持待确认。

## 2. 交付包清单与 SHA-256

交付目录：`E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1a-delivery-01`

必须审阅文件：

1. `S1-A_IMPLEMENTATION_REPORT.md`（含 §1.1 R2 意见响应）
2. `S1-A_CHANGE_MATRIX.md`（R2 更新）
3. `S1-A_SOURCE_DIFF.patch`（基线 `a97fda...` 到 R2 提交 `69237f8...` 的完整差异）
4. `S1-A_MIGRATION_SQL_REVIEW.md`（R2 未改 SQL；仅风险说明）
5. `S1-A_ROLLBACK_BOUNDARY_REVIEW.md`（R2 未改 SQL；仅风险说明）
6. `S1-A_TEST_REPORT.md`（R2 复跑：144 non-DB passed / 0 failed；S1 专项 50 passed）
7. `S1-A_REMAINING_GAPS.md`（R2 更新剩余缺口）
8. 本文件 `S1-A_REVIEW_REQUEST.md`
9. `SHA256SUMS`（R2 交付文件 SHA-256 清单）
10. `S1-A_SHA256_RECOMPUTE.txt`（SHA-256 复算结果）
11. 辅助证据：`S1-A_TEST_RAW_PYTEST_NON_DB.txt`、`S1-A_TEST_RAW_PYTEST_NEW_TESTS.txt`、`S1-A_TEST_COLLECTION_NON_DB.txt`、`S1-A_GIT_STATUS.txt`、`S1-A_COMMIT.txt`、`S1-A_CHANGED_FILES.txt`

## 3. 复核重点（请优先核对 R2 两项）

1. **写响应 DTO 事务时序（R2 已修正）**：
   - `data_version.py`：`AggregateVersionTracker` pending/flushed 双集合、`record` 对已 flush 产品忽略、`flush` 幂等且排序、`merge_from`/`mark_flushed` 正确归并。
   - `store.py`/`postgres_store.py`：`flush_data_versions()` 在事务内对活跃 tracker 栈取 pending 并集减 flushed 并集，每产品调用一次 `bump_product_data_version` 并标记所有 tracker；最外层退出复用该逻辑不再二次递增；异常 `_restore(snapshot)` 或 PG 事务回滚。
   - `service.py`：`_flush_pending_data_versions()` 在 `product_detail()` 开头及文档/任务写响应投影前调用，确保响应 DTO 来自最终状态；`test_wo03_s1_data_version.py` 内存 flush/回滚测试与 HTTP 写响应/紧随 GET 的 `data_version/updated_at` 一致性测试是否足以覆盖。
2. **`S1-SRC-07` 只读仓储边界（R2 补齐代码）**：
   - `business_read/postgres_reader.py`：显式列白名单（无通配符）、身份查询不读取旧 `product_identities.product_business_key`、`SET TRANSACTION READ ONLY` 为首语句、参数化 where、文档/版本同一连接、模型投影；`repository.py` 边界声明 `postgres_reader_code_compiled=true / postgres_reader_db_verified=false`。
   - `test_readonly_catalog_reader.py` 仅假连接验证；真实 PostgreSQL 解析/执行、只读角色权限、schema 兼容性和连接行为仍 `NOT_EXECUTED`（归 S1-B1/S1-C）。请核对此边界表述是否准确、无过度宣称 PASS。
3. **范围边界**：确认仅修改 Ds Bit Admin 本地代码/测试/报告（R2 涉及 `data_version.py`、`store.py`、`postgres_store.py`、`service.py`、`business_read/repository.py`、新增 `business_read/postgres_reader.py`、`test_wo03_s1_data_version.py`、新增 `test_readonly_catalog_reader.py`）；无数据库连接、无 DDL/DML/回滚执行、无 `dsbit_business_read` 创建/配置/测试、无真实 Keycloak/OAuth/配置/部署/远程 Push。
4. **R1 变更映射与缺口诚实性**：核对 `S1-A_CHANGE_MATRIX.md` 中每个 R1 变更 ID；数据库依赖测试标记 `NOT_EXECUTED`，`S1-CFG-05` 的 `PARTIAL`（真实 OIDC 未接）和 `S1-SRC-07` 的真实 DB 验证未执行仍如实披露。
5. **领域规则落实**：PBK 编码/不可变/不派生/旧 identity PBK 隔离；`data_version` 每事务每产品一次/回滚不产生虚假递增；五值状态 + 独立 `is_archived`、当前指针 fail-closed 503、失效/归档清空指针不自动提升；P1/P2 规则；三闸门 403(b) 与隐藏对象；C-02 仅 CONFIRMED active 映射。
6. **迁移/回滚边界**：静态审阅 6 个 SQL 与文档，确认 PBK/审计证据/unlink 历史不可逆保护与顺序 `0004-A → DATA-01 → 0004-B`；R2 未改 SQL，脚本未执行，需在 S1-B1/S1-B2 前复核。
7. **SHA-256**：请独立复算 `SHA256SUMS` 与 `S1-A_SHA256_RECOMPUTE.txt`；本交付仅提供执行侧复算结果，不代表复核方独立验证通过。

## 4. 请求的复核输出（建议）

请复核方给出：

- 对 R2 提交 `69237f892211a1ed3936ebff4049fc19244018b3` 与交付包的独立复核结论（PASS / PASS_WITH_DISCLOSURE / FAIL）；
- 对 DTO 时序与 `S1-SRC-07` 两项的明确关闭意见或剩余阻断项；
- 是否建议 Owner 接受 S1-A 交付，以及是否建议进入 S1-B1 授权准备（不代表已授权）；
- 如需修订，请明确缺陷编号、关联工单/变更 ID 与复核范围。

## 5. 明确未完成的后续授权

- 数据库扩展阶段 `S1-B1`、收紧阶段 `S1-B2`：`NOT_GRANTED`；
- 只读角色/ACL `S1-C`：`NOT_GRANTED`（S2 前置门禁）；
- 证据归档 `S1-D`：`NOT_GRANTED`（需 Owner 单独批准）；
- 生产部署/真实 Keycloak/真实数据启用/远程 Push/Merge：均未授权且未执行。
