# 独立复核请求：WO-MORRISHK-DSBIT-WO03-S1-A（R2 修正交付）

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-A/` |
| 审核分支 | `review/20261231-wo-morrishk-dsbit-wo03-s1-a`（基于前序 S1 R1 审核提交 `316bd8ecaea396646564a29e55ce8932a39ef7e1`） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-A`（Owner 授权 `GRANTED`，仅 S1-A 范围） |
| 实施基线 | Ds Bit Admin `a97fda181a38a502976a3ec544e56c78bbaff1d2` |
| R1 实施提交 | `a9ed788c1ea46af8f203140715a7cb58eb2de5a9` |
| R2 修正提交 | `69237f892211a1ed3936ebff4049fc19244018b3`（分支 `feat/wo-morrishk-dsbit-wo03-s1a`） |
| S1-A 执行状态 | `COMPLETED_PENDING_OWNER_REVIEW`（不自行宣称 Owner 接受） |
| S1-A Owner 接受 | `PENDING` |
| 后续授权 | `S1-B1`、`S1-B2`、`S1-C`、`S1-D`、`S2～S5` 全部 `NOT_GRANTED`；`WO-03` 保持 `PROPOSED_NOT_APPROVED`；`C-02` 保持待确认 |
| 合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`） |
| 技术方案基线 | S1 R1 @ `316bd8ecaea396646564a29e55ce8932a39ef7e1` |
| 审查性质 | 针对 Owner 复核意见的 R2 小范围修正源码复核；不是新治理文档或 R3 |

## 1. 审核包结构

```text
20261231_WO-MORRISHK-DSBIT-WO03-S1-A/
├── .gitattributes                    # ** -text（保持文件字节不变）
├── REVIEW_REQUEST.md                 # 本请求
├── SHA256SUMS.txt                    # 根哈希：本文件 + DELIVERY/ 16 个文件（共 17 项）
├── SHA256SUMS_VERIFICATION.txt       # 根哈希复算记录
└── DELIVERY/
    ├── S1-A_IMPLEMENTATION_REPORT.md
    ├── S1-A_CHANGE_MATRIX.md
    ├── S1-A_SOURCE_DIFF.patch        # 基线 a97fda... 到 R2 69237f... 的完整差异
    ├── S1-A_MIGRATION_SQL_REVIEW.md
    ├── S1-A_ROLLBACK_BOUNDARY_REVIEW.md
    ├── S1-A_TEST_REPORT.md
    ├── S1-A_REMAINING_GAPS.md
    ├── S1-A_REVIEW_REQUEST.md
    ├── SHA256SUMS                    # R2 交付包 14 项哈希清单
    ├── S1-A_SHA256_RECOMPUTE.txt
    └── 辅助证据（原始测试日志、收集清单、提交/状态/变更文件）
```

## 2. 请重点复核

1. **R1→R2 实际 diff 是否只涉及授权范围**：核对 `S1-A_SOURCE_DIFF.patch` 与 `S1-A_CHANGED_FILES.txt`；R2 仅涉及 `data_version.py`、`store.py`、`postgres_store.py`、`service.py`、`business_read/repository.py`、新增 `business_read/postgres_reader.py`、`test_wo03_s1_data_version.py`、新增 `test_readonly_catalog_reader.py` 及对应报告；无数据库连接、DDL/DML/回滚执行、角色/ACL、真实配置/部署或远程推送业务源码。
2. **flush 是否真正幂等、事务回滚与嵌套事务是否正确**：核对 `AggregateVersionTracker` pending/flushed 状态、`InMemoryAdminStore.flush_data_versions()`/`PostgresAdminStore.flush_data_versions()`、活跃 tracker 栈并集去重、最外层退出跳过已 flush、异常回滚 `_restore`/PG 事务回滚及嵌套 `merge_from`。
3. **写响应与后续 GET 的一致性测试是否覆盖关键路径**：核对 `test_write_response_dto_matches_following_get_version_fields` 是否覆盖 PATCH 产品、身份提交/确认、关联、解除、重链与生命周期动作；核对 `product_detail()` 与文档/任务写响应投影前 flush 调用点。
4. **PostgreSQL Reader 是否使用显式列、参数化查询及同一只读事务**：核对 `postgres_reader.py` 的 `PRODUCT_COLUMNS`/`IDENTITY_COLUMNS`/`LINK_COLUMNS`/`DOCUMENT_COLUMNS`/`VERSION_COLUMNS` 白名单、无通配符、身份不读取旧 `product_business_key`、参数化 WHERE、`SET TRANSACTION READ ONLY` 首语句、文档与版本共用同一连接/只读事务及模型投影；确认其真实数据库行为仍为 `NOT_EXECUTED`，不得被视为真实验证通过。
5. **六个迁移/回滚 SQL 是否遵守 PBK 不可逆约束**：确认 R2 未修改 `0004A_s1_pbk_expand.sql`、`0005_s1_version_link_foundation.sql`、`0004B_s1_pbk_enforce.sql` 及各自 `.rollback.sql`；确认静态报告中 PBK 不可变、禁止恢复为可空旧状态、不得删除/覆盖审计证据、无法安全回滚时保留现场并停止等规则。
6. **测试和哈希清单是否对应 R2 最终提交**：核对 `S1-A_TEST_REPORT.md` 的 144 passed（非 PostgreSQL，11 deselected）/ 50 passed（S1 专项）、原始日志与 `S1-A_COMMIT.txt` 的 `69237f892211a1ed3936ebff4049fc19244018b3`；独立复算 `DELIVERY/SHA256SUMS`（14 项）与根 `SHA256SUMS.txt`（17 项）。

## 3. 边界与披露

- 本审核包仅将 S1-A R2 本地交付文件原样纳入审核仓库分支；未修改 Ds Bit/Morrishk 业务源码、已验收迁移、R03 合同或前序审核分支及审核包。
- 全部真实 PostgreSQL、数据库角色/ACL、真实 Keycloak/OIDC、DDL/DML、迁移/回滚执行测试均为 `NOT_EXECUTED`。
- 当前不要求 R3；本包不构成 Owner 接受，亦不构成 `S1-B1`、`S1-B2`、`S1-C`、`S1-D` 或 `S2～S5` 授权。
