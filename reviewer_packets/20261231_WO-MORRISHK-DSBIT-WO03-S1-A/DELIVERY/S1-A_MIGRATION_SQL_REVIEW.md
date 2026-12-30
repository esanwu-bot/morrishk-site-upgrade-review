# WO-MORRISHK-DSBIT-WO03-S1-A 迁移 SQL 审查报告

> R2 说明（2026-12-30）：本次 R2 小范围修正未修改任何迁移或回滚 SQL；本报告内容沿用 R1 静态审查结论。6 个 SQL 仍从未执行，全部真实数据库解析/执行验证保持 `NOT_EXECUTED`。

## 1. 审查范围与限制

- 审查对象：
  - `admin/migrations/0004A_s1_pbk_expand.sql` / `0004A_s1_pbk_expand.rollback.sql`
  - `admin/migrations/0005_s1_version_link_foundation.sql` / `0005_s1_version_link_foundation.rollback.sql`
  - `admin/migrations/0004B_s1_pbk_enforce.sql` / `0004B_s1_pbk_enforce.rollback.sql`
- 审查方式：逐文件人工审阅 + `admin/tests/test_wo03_s1_migration.py` 静态结构/关键字/门禁/不可逆边界测试（5 passed）。
- **限制（必须披露）**：本工单禁止连接任何数据库；全部 SQL **未在 PostgreSQL 上解析、执行、试迁移或试回滚（`NOT_EXECUTED`）**。SQL 对真实库 schema/列名/约束名/权限的适配性尚未经过数据库验证，执行前必须在 `S1-B1` 隔离库授权内复核与验证。
- 未修改已验收的 `0002/0003` 迁移；本组 SQL 未包含 `CREATE ROLE`/`GRANT`/`ALTER ROLE`、未使用 `session_replication_role`、未禁用触发器绕过。

## 2. 逐文件审查

### 2.1 `0004A_s1_pbk_expand.sql`（扩展阶段）

| 项 | 审查结果 |
|---|---|
| 事务边界 | 全文 `BEGIN; ... COMMIT;`，失败不提交半套 |
| `products.product_business_key` | `ADD COLUMN IF NOT EXISTS text`，可空以兼容扩展阶段 |
| 格式约束 | `products_pbk_format_chk`：`NULL` 或 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`（`prd_` + 首字符 0-7 + 25 位 Crockford 大写字符），直接对应 128-bit 高 2 零位 + MSB-first 固定宽度 |
| 唯一性 | `products_product_business_key_uq` 部分唯一索引 `WHERE product_business_key IS NOT NULL` |
| 不可变约束（F-01） | `products_pbk_immutable_fn` + `BEFORE UPDATE ... products_pbk_immutable_trg`：`OLD.product_business_key IS NOT NULL AND NEW IS DISTINCT FROM OLD` 即 `RAISE ERRCODE 23514`；只允许 `NULL → 合法 PBK`；新值格式由 CHECK 约束验证 |
| 旧路径阻断（F-02） | `products_pbk_required_on_insert_fn` + `BEFORE INSERT ... products_pbk_required_on_insert_trg`：`NEW.product_business_key IS NULL` 即 `RAISE ERRCODE 23502`，阻断旧版无 PBK 创建路径 |
| `data_version`（F-06） | `ADD COLUMN IF NOT EXISTS data_version bigint NOT NULL DEFAULT 1` + `CHECK (data_version >= 1)`；不自动递增（由服务层 tracker 在事务内执行一次） |
| 兼容性 | 旧 `product_identities.product_business_key` 列不动，仅加 `COMMENT` 标记历史废弃（F-11）；不把旧 identity 值复制到 canonical 列 |
| 幂等性 | 列/索引/函数使用 `IF NOT EXISTS`/`CREATE OR REPLACE`；约束/触发器以存在性/`DROP IF EXISTS` 保护 |
| 已知未验证 | 真实 `products` 表是否存在同名约束/列冲突、`products` 表触发器命名、真实 DDL 权限 `NOT_EXECUTED` |

### 2.2 `0005_s1_version_link_foundation.sql`（版本与关联基础阶段）

| 项 | 审查结果 |
|---|---|
| 事务边界 | 全文单事务 `BEGIN; ... COMMIT;`；任一预检/恢复冲突 `RAISE EXCEPTION` 回滚整个迁移 |
| 当前指针预检（F-03/DATA-05） | 检查所有非空 `documents.current_version_id` 必须能匹配同 `document_id` 的 `document_versions` 且 `version_state='VALID'`；不合法（含指向 `ARCHIVED`）即失败停止，不自动修复 |
| 关联冲突预检（F-12/DATA-04） | 任一产品多 `PRIMARY` 即失败；`product_documents` 对 `products`/`documents` 的 FK 若 `confdeltype` 非 `r`/`a`（RESTRICT/NO ACTION）即失败 |
| 复合 FK 保证（F-03） | 若不存在 `(document_id, version_id)` 唯一约束/主键则补建；若不存在 `(document_id,current_version_id) → document_versions(document_id,version_id) ON DELETE RESTRICT` 则补建 `documents_current_version_fk` |
| 归档表示（F-08/D-13） | 新增 `document_versions.is_archived boolean NOT NULL DEFAULT false`；删除包含 `version_state` 的旧 CHECK（含六值/`ARCHIVED`），改为五值 CHECK `document_versions_version_state_check` |
| `ARCHIVED` 确定性恢复（P1） | 对每个 `version_state='ARCHIVED'` 行：优先按审计事件（`AUD-ADM-004`、`object_type='document'`、`object_id=document_id`、标签匹配、`after_values->>'version_state'='ARCHIVED'`、前态属于五值）中 `COALESCE(after_values->>'version_id', before_values->>'version_id') = rec.version_id` 精确匹配；存在带 `version_id` 事件时必须恰好 1 条且前态唯一属于 `{WITHDRAWN, INVALIDATED}`，否则 `RAISE` 停止（`VERSION_ID_MATCH_COUNT_*`/`PRIOR_STATE_*`）；无带 `version_id` 的旧审计时要求同文档同标签唯一、候选事件恰好 1、前态唯一且属于 `{WITHDRAWN, INVALIDATED}`，否则 `RAISE` 停止（`DUPLICATE_DOCUMENT_VERSION_LABEL`/`LEGACY_CANDIDATE_*`）；成功后置 `version_state=前态`、`is_archived=true` 并写恢复审计；最后检查无残留 `ARCHIVED` |
| 软 unlink（F-07/F-12） | `product_documents` 增加 `unlinked_at timestamptz NULL`、`unlinked_by text NULL`、`unlink_reason text NULL`；CHECK 要求三字段全 NULL 或全非 NULL 且 `unlinked_by`/`unlink_reason` 去空白非空 |
| 历史关联不可变 | `product_documents_unlink_immutable_fn` + `BEFORE UPDATE` 触发器：`OLD.unlinked_at IS NOT NULL` 时任何更新均 `RAISE 23514`（已解除行不可修改、不可清空、不可恢复） |
| active 唯一性 | 删除旧的 `(product_id, document_id, relation_role)` 全量唯一约束/非主唯一索引；新增 `product_documents_active_triple_uq`（`WHERE unlinked_at IS NULL`）、`product_documents_active_primary_uq`（`product_id WHERE relation_role='PRIMARY' AND unlinked_at IS NULL`）、排序部分索引 `product_documents_active_order_idx` |
| 审计与历史保护 | 恢复过程写 `AUD-ADM-004` 审计，不删除/覆盖任何既有审计事件；不物理删除历史关联 |
| 已知未验证 | 审计表必填列/约束与 `audit_id` 生成规则是否满足真实库；真实 `documents`/`document_versions` 旧约束名称与复合 FK 是否如 S0 证据假设；`product_documents` 旧唯一索引名；真实 DDL/锁/事务执行 `NOT_EXECUTED` |

### 2.3 `0004B_s1_pbk_enforce.sql`（收紧阶段）

| 项 | 审查结果 |
|---|---|
| 前置门禁（F-02） | 事务内检查 `NULL count=0`、重复 PBK 组数=0、格式非法=0，并检查 `products_pbk_immutable_trg` 与 `products_pbk_required_on_insert_trg` 存在；任一不满足 `RAISE` 停止 |
| 收紧动作 | 仅 `ALTER TABLE dsbit_admin.products ALTER COLUMN product_business_key SET NOT NULL`，并更新列注释；不修改数据、不删除约束/触发器 |
| 事务 | 单事务 `BEGIN/COMMIT`，失败不提交 |
| 已知未验证 | 真实执行（需在 S1-B1 0004-A + DATA-01 + 验证完成后由 S1-B2 授权执行）；门禁准确性与真实表锁定影响 `NOT_EXECUTED` |

## 3. 与 R1/工单约束的符合性核对

- 未包含角色创建或 ACL 语句（`S1-DB-05` 属 S1-C，本组 SQL 未提前实施）。
- 未触碰 `0002/0003`；未使用绕过触发器的设置。
- 0004-A → DATA-01 → 0004-B 顺序在脚本门禁与 `wo03_s1_migration_gate.py`、运行手册中一致。
- P1 归档恢复严格区分 `version_id` 精确定位与旧审计唯一性证明；无法证明唯一即停止。
- F-12 关联历史保护：物理 DELETE 禁止、已解除行不可变、FK 必须 RESTRICT/NO ACTION。

## 4. 结论

SQL 已按 R1/F-01～F-12 与 P1/P2 规则完成编制并通过静态结构检查；**不代表已在 PostgreSQL 验证或可无条件执行**。任何实际迁移/回滚必须在 `S1-B1`/`S1-B2` 独立授权下，在不触碰基线/生产数据的隔离库中先行验证。
