# 独立复核请求：WO-MORRISHK-DSBIT-WO03-S1-A（R3 小范围修正交付）

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-A-R3/` |
| 审核分支 | `review/20261231-wo-morrishk-dsbit-wo03-s1-a-r3`（基于前序 R2 审核提交 `3935eb23ddd4a2844283f6ac516c38ccbf6db2e4`） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-A`（Owner 授权 `GRANTED`，仅 S1-A 范围） |
| 实施基线 | Ds Bit Admin `a97fda181a38a502976a3ec544e56c78bbaff1d2` |
| R1 实施提交 | `a9ed788c1ea46af8f203140715a7cb58eb2de5a9` |
| R2 修正提交 | `69237f892211a1ed3936ebff4049fc19244018b3` |
| **R3 修正提交（本次送审）** | `d2602650246c0455ad6004159d7d78b5a7b511e4`（分支 `feat/wo-morrishk-dsbit-wo03-s1a`） |
| 前序复核结论 | R2 审核提交 `3935eb23ddd4a2844283f6ac516c38ccbf6db2e4` 复核为 `NEEDS_REVISION`：F-01 回滚脚本违反 v1.1 不可逆边界；F-02 嵌套事务回滚导致 `data_version` 漏增；另 `WO03_S1_RUNBOOK.md` §8 旧披露与 `S1-A_ROLLBACK_BOUNDARY_REVIEW.md` 旧结论需同步 |
| S1-A 执行状态 | `COMPLETED_PENDING_OWNER_REVIEW`（不自行宣称 Owner 接受） |
| S1-A Owner 接受 | `PENDING` |
| 后续授权 | `S1-B1`、`S1-B2`、`S1-C`、`S1-D`、`S2～S5` 全部 `NOT_GRANTED`；`WO-03` 保持 `PROPOSED_NOT_APPROVED`；`C-02` 保持待确认 |
| 合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`） |
| 技术方案基线 | S1 R1 @ `316bd8ecaea396646564a29e55ce8932a39ef7e1` |
| 审查性质 | 仅针对 F-01、F-02 及两处文档不一致的 R3 窄范围修正复核；不重开整套工单/技术方案，不新增治理文档 |

## 1. 审核包结构

```text
20261231_WO-MORRISHK-DSBIT-WO03-S1-A-R3/
├── .gitattributes                    # ** -text（保持文件字节不变）
├── REVIEW_REQUEST.md                 # 本请求
├── SHA256SUMS.txt                    # 根哈希：本文件 + DELIVERY/ 17 个文件（共 18 项）
├── SHA256SUMS_VERIFICATION.txt       # 执行侧复算记录
└── DELIVERY/
    ├── S1-A_IMPLEMENTATION_REPORT.md        # R3 实施报告（§1.1 R3 响应）
    ├── S1-A_CHANGE_MATRIX.md                # R3 更新变更矩阵
    ├── S1-A_SOURCE_DIFF.patch               # 基线 a97fda... → R3 d260265... 完整 diff
    ├── S1-A_MIGRATION_SQL_REVIEW.md         # R3 迁移 SQL 审查（forward 未变；rollback fail-closed）
    ├── S1-A_ROLLBACK_BOUNDARY_REVIEW.md     # R3 重写：撤回旧符合性结论，记录 fail-closed
    ├── S1-A_TEST_REPORT.md                  # R3 测试报告
    ├── S1-A_REMAINING_GAPS.md               # R3 剩余缺口
    ├── S1-A_REVIEW_REQUEST.md               # 交付包内复核请求
    ├── SHA256SUMS                           # DELIVERY 内 15 项 SHA-256（不含本清单与复算文件）
    ├── S1-A_SHA256_RECOMPUTE.txt            # DELIVERY 15/15 复算
    ├── S1-A_CHANGED_FILES.txt               # 基线→R3 变更文件列表
    ├── S1-A_COMMIT.txt                      # R3 HEAD 与分支
    ├── S1-A_GIT_STATUS.txt                  # 工作区状态（空=干净）
    ├── S1-A_TEST_RAW_PYTEST_NON_DB.txt      # 146 passed / 0 failed / 11 deselected
    ├── S1-A_TEST_RAW_PYTEST_NEW_TESTS.txt   # S1 专项 52 passed
    ├── S1-A_TEST_RAW_PYTEST_R3_TARGETED.txt # R3 定向 22 passed
    └── S1-A_TEST_COLLECTION_NON_DB.txt      # pytest collect-only 清单
```

## 2. R2 → R3 实际改动（10 files changed）

R3 提交 `d2602650246c0455ad6004159d7d78b5a7b511e4` 仅包含：

- `admin/migrations/0004A_s1_pbk_expand.rollback.sql`：重写为无条件 fail-closed，移除全部条件性 `DROP TRIGGER`/`DROP INDEX`/`ALTER TABLE`/`DROP COLUMN` 等破坏性语句。
- `admin/migrations/0005_s1_version_link_foundation.rollback.sql`：重写为无条件 fail-closed，移除全部 unlink/归档/旧约束重建相关 DROP/ALTER 语句。
- `admin/src/dsbit_admin/data_version.py`：`AggregateVersionTracker` 增加 `export_state()`/`restore_state()`。
- `admin/src/dsbit_admin/store.py`：`InMemoryAdminStore.transaction()` 进入时快照全部外层 tracker，异常回滚时恢复外层状态。
- `admin/src/dsbit_admin/postgres_store.py`：`PostgresAdminStore.transaction()` 同样在嵌套事务进入时快照外层 tracker，异常回滚时恢复。
- `admin/docs/WO03_S1_RUNBOOK.md` §8：删除 R1 旧披露“写响应 DTO 在事务退出 flush 前构造”，更新 R2/R3 事务语义与回滚 fail-closed 说明。
- `admin/tests/test_wo03_s1_data_version.py`：新增 2 项 R3 专项测试（InMemory 与假 PG store/假 connection），覆盖嵌套 flush → 内层回滚 → 外层提交、内层独有产品不泄漏、嵌套成功路径单次递增。
- `admin/tests/test_wo03_s1_migration.py`、`test_wo03_s1_product_key.py`、`test_wo03_s1_product_documents.py`：同步更新回滚静态断言为 fail-closed、无破坏性 DDL。

未修改任何 forward 迁移、合同、技术方案基线、0002/0003、`src/icpdf/api/`、Morrishk 源码、真实配置或数据库；未连接/执行数据库或回滚；未创建/配置 `dsbit_business_read`；未配置真实 Keycloak/OAuth/部署；未向业务源码仓库远程 Push。本审核分支推送仅为审核材料交付。

## 3. 请重点复核

### 3.1 F-01（回滚脚本与文档）

- `0004A`、`0005` rollback 是否全程无条件 `RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE...'`，且不含 `DROP TRIGGER`/`DROP INDEX`/`DROP COLUMN`/`ALTER TABLE`/`DELETE FROM`；是否保留 PBK 不可变/INSERT 必填触发器、格式 CHECK、唯一索引、`data_version` 约束/列、unlink 历史不可变触发器、active 唯一索引、unlink CHECK/字段、五值 CHECK 与 `is_archived`。
- `S1-A_ROLLBACK_BOUNDARY_REVIEW.md` 是否已撤回 R1/R2 旧结论并如实披露全部执行仍 `NOT_EXECUTED`；`WO03_S1_RUNBOOK.md` §8 是否已删除旧披露且不夸大真实 DB 验证。

### 3.2 F-02（嵌套事务回滚 data_version）

- `data_version.py` 外层 tracker 状态快照/恢复是否覆盖 pending/flushed 两集合，是否可能遗漏多个外层层次。
- `store.py` / `postgres_store.py` 异常路径是否在 `_restore(snapshot)` / DB 事务回滚前后正确恢复所有外层 tracker，同时弹出内层 tracker；成功路径合并是否保持现有语义。
- `test_wo03_s1_data_version.py` 两个专项测试是否确实验证：外层记录 A → 内层记录 B 并显式 flush（活跃栈同时 flush A/B）→ 内层抛异常回滚 → 外层捕获并正常提交 → A 恰好递增一次、B 不泄漏；以及嵌套成功路径不二次递增。请核实假 PG store 测试不建立真实连接，且仅证明 Python 层语义、不代表真实 PostgreSQL savepoint 行为。

### 3.3 范围与证据

- R2→R3 diff 是否严格为上述 10 个文件、无非授权改动。
- 测试日志是否为 R3 最终提交复跑：全量非 DB **146 passed / 0 failed / 11 deselected**；S1 专项 **52 passed**；R3 定向 **22 passed**；11 项既有数据库集成测试仍 `NOT_EXECUTED`。
- `S1-A_SOURCE_DIFF.patch`、`SHA256SUMS`、`S1-A_SHA256_RECOMPUTE.txt` 是否对应 R3 最终交付内容；请独立复算，不把执行侧 15/15 复算当作复核方独立验证。
- 维持边界确认：数据库/DDL/DML/回滚未执行；`dsbit_business_read`/ACL 未创建/未验证；真实 Keycloak/OIDC 未验证；S1-A Owner 接受 `PENDING`；后续授权组全部 `NOT_GRANTED`。

## 4. 请求复核输出

请给出对 R3 提交 `d2602650246c0455ad6004159d7d78b5a7b511e4` 与审核包的独立复核结论（PASS / PASS_WITH_DISCLOSURE / NEEDS_REVISION / FAIL），并明确：

- F-01、F-02 是否关闭；
- 运行手册 §8 与回滚边界审查文档是否一致通过；
- 是否建议 Owner 接受 S1-A 交付，以及是否建议准备后续授权（不代表已授权 S1-B1/B2/C/D/S2～S5）；
- 如仍有缺陷，请给出缺陷编号、对应文件/变更 ID 与最小修订范围。

## 5. 明确未改变的授权状态

- `S1-A`：`COMPLETED_PENDING_OWNER_REVIEW`
- Owner acceptance：`PENDING`
- `S1-B1` / `S1-B2` / `S1-C` / `S1-D` / `S2～S5`：`NOT_GRANTED`
- `WO-03`：`PROPOSED_NOT_APPROVED`
- `C-02`：待 Owner 确认
