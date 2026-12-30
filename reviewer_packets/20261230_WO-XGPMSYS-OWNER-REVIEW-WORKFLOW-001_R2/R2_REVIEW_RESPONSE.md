# WO-XGPMSYS-OWNER-REVIEW-WORKFLOW-001 R2 源码复核整改说明

- 回应 R1 复核结论：`REVIEW_CHANGES_REQUIRED`（仅剩迁移结构预检边界）
- 整改范围：仅修改迁移脚本结构预检与对应回归测试；不重新设计状态机、不扩大功能范围
- 新测试结果：`26 passed, 1 warning in 315.28s`（日志 `evidence/pytest_owner_review_workflow.txt`，退出码 0；原 26 个测试用例，迁移测试内新增断言与错误结构场景）
- 源仓库基线仍为 `HEAD=8b6e17e4943f2521aaff36b5ef973b524106bf97`（`main`，未 commit/push）

## 整改内容

### 迁移结构预检提前到任何 DDL 之前

`scripts/migrate_owner_review_workflow.py::migrate` 在 `engine.begin()` 执行 `CREATE TABLE IF NOT EXISTS` 之前，先枚举已存在的审核表并对每一张已有表调用 `_validate_review_schema(conn, existing_review_tables)`。任何已有表不合格立即抛 `RuntimeError` 停止，不会补建另一张缺失表，也不会创建 `reviewer` 角色或 cutoff，避免 MySQL 5.7 DDL 隐式提交留下半套结构。DDL 完成后再执行一次完整结构校验。

### 结构校验补强

- 列集合必须与预期完全一致（不允许缺列/多列）。
- 主键必须为 `PRIMARY(id)`，非预期主键拒绝。
- 必要索引（`ix_wo_review_record_work_order` / `ix_wo_review_history_work_order`）缺失拒绝。
- 外键集合必须与预期完全一致：除删除规则（`work_order_id -> work_order(id) ON DELETE RESTRICT/NO ACTION`、`reviewer_id/operator_id -> sys_user(id) ON DELETE SET NULL`）外，额外或缺失外键均拒绝。

## 新增回归场景（`tests/test_owner_review.py::test_migration_idempotent_and_preserves_legacy_data`）

- 错误结构旧表 `work_order_review_record` + 缺失 `work_order_review_history`：迁移报错“列结构不符合预期”，失败后 `work_order_review_history` 仍不存在，`reviewer` 角色数为 0，cutoff 未写入，旧表不被删除或改动。
- 结构完整但额外追加非预期外键 `reviewer_id -> project(id)`：迁移报错“外键集合不符合预期”，缺失表、Reviewer 角色、cutoff 均未创建。
- 列/外键正确但主键为 `PRIMARY(id, work_order_id)`：迁移报错“主键不符合预期”，缺失表未创建。

## 边界与披露

- 本次仍未执行主库迁移、源仓库 commit/push 或部署；主库 `xgpmsys` 当前仍是“已有两张审核表（旧 CASCADE 结构）和 reviewer 角色（用户数 0），但缺少 cutoff”的部分结构状态。
- 新迁移脚本对已有表执行严格结构预检，当前主库旧 `CASCADE` 外键与旧表索引结构会被拒绝，不能直接用于主库；需 Owner 单独制定并授权旧表结构修复/迁移方案。
- 主库 38 张历史工单、76 条日志、`mcp_sync_enabled=false` 未改动。
- 前端仍无浏览器手工点击验收证据；`projects.py`、`users.py`、`index.html` 的先前分页/资源版本改动仍保留在工作区补丁中。
- 本 R2 修订不构成 Owner 验收或主库迁移授权。