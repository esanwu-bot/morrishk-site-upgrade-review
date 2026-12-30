# WO-XGPMSYS-OWNER-REVIEW-WORKFLOW-001 源码复核审核包

- 工单：`WO-XGPMSYS-OWNER-REVIEW-WORKFLOW-001`
- 阶段：本地实施已完成，提交独立源码复核；不是 Owner 最终验收
- 源项目：`E:\workspace\xgPmSys`
- 源仓库基线：`HEAD = 8b6e17e4943f2521aaff36b5ef973b524106bf97`（分支 `main`，本轮未 commit、未 push、未部署）
- 设计基线：v1.0，D-01~D-05 `OWNER_CONFIRMED`
- 自动化测试：`25 passed, 1 warning in 283.79s`（完整日志见 `evidence/pytest_owner_review_workflow.txt`）
- 审核包分支：`review/20261230-wo-xgpmsys-owner-review-workflow-001`
- 审核包基线：`origin/main = acab047`

## 本包提供的文件

| 路径 | 用途 |
| --- | --- |
| `OWNER_REVIEW_WORKFLOW_DELIVERY.md` | 执行方交付报告（此前已提供，随包留存） |
| `worktree_code.patch` | 源仓库已跟踪文件未提交补丁（排除既有 `docs/seed/import_report.json`），SHA-256 `bea022aeff430d9fe5e4aa68c0b6a16026c42bfd74a7b8dea6d9b9f873132145` |
| `source/app/services.py` | fail-closed cutoff、状态机、权限检查、事务与审计服务源码 |
| `source/app/routers/owner_review.py` | 三个专用 API 路由源码 |
| `source/scripts/migrate_owner_review_workflow.py` | 幂等增量迁移脚本源码 |
| `source/tests/test_owner_review.py` | 新增 Owner 审核工作流测试源码 |
| `evidence/pytest_owner_review_workflow.txt` | 实际 pytest 输出（25 passed） |
| `evidence/main_db_readonly_check.json` | 主库只读核验快照（此前已提供） |
| `evidence/worktree_git_status.json` | Git 状态、文件 SHA-256、补丁校验信息（此前已提供） |
| `SHA256SUMS.txt` | 本审核包除自身外全部文件的 SHA-256 |

`worktree_code.patch` 只包含已跟踪文件的差异；未跟踪新增文件 `app/routers/owner_review.py`、`scripts/migrate_owner_review_workflow.py`、`tests/test_owner_review.py` 已分别以完整源码副本放入 `source/`，SHA-256 与 `evidence/worktree_git_status.json` 中一致。

## 建议源码复核重点

### P0

1. `app/services.py` 的 `get_owner_review_legacy_cutoff` / `is_owner_review_legacy`：
   - 配置缺失且库内已有工单时返回 `-1`，`is_owner_review_legacy` 对所有工单返回 true；
   - 提交、Reviewer 审核、Owner 决策三个入口均先检查 legacy 边界并返回 409。
2. `app/routers/owner_review.py`：每个接口的身份依赖（`require_contributor` / `require_reviewer` / `get_current_user`）与状态/legacy 校验。
3. `assert_owner_can_decide`：只认项目 `Project.owner_id` 对应的启用用户，排除 `mcp_reader` / `mcp_writer`，不因 `admin` 角色自动放行。
4. `app/deps.py` 的 `require_reviewer`：仅 `reviewer` 角色可审核，`admin` 不自动获得 Reviewer 权限；没有实际 Reviewer 账号时审核功能不可操作。
5. 通用 `POST /api/work-orders`、`PATCH /api/work-orders/{id}`（见 `worktree_code.patch` 中 `app/routers/work_orders.py`）：显式传入 Owner/Reviewer 字段返回 400；无法通过其他字段绕过。

### P1

6. `app/services.py` 中三个服务函数的 `with_for_update()` 行锁、状态检查、状态更新、审核记录/历史写入与统一事务提交/回滚。
7. `scripts/migrate_owner_review_workflow.py`：cutoff 仅在缺失时写入 `MAX(work_order.id)`，重复执行不移动边界；迁移前后历史字段/日志指纹 SHA-256 一致。
8. `scripts/init_db.py`（见 `worktree_code.patch`）：仅全新空库写入 cutoff=0，已有工单旧库不写 0。
9. 前端（见 `worktree_code.patch` 中 `app/static/app.js`、`app/static/app.css`）：三区域展示、权限显隐、历史只读标识。

### P2

10. 工作区中 `app/routers/projects.py`、`app/routers/users.py`、`app/static/index.html` 的列表分页参数与静态资源版本修改属先前相关工作，非本工作单状态机核心改动，已在补丁中如实体现，请确认是否纳入本工作单提交。

## 当前边界与披露（不因推送本审核包而改变）

- 主库迁移：`NOT_GRANTED`，本工作单未执行；主库当前已有两张审核表与 `reviewer` 角色，但 `owner_review_legacy_cutoff_id` 缺失，处于部分结构变更状态，不能视为已完成迁移或启用新流程；代码侧已实现 fail-closed，具体处置待 Owner 单独决定。
- 源仓库 Git commit / push：未执行；本审核包仅推送到独立审核仓库分支，不包含源仓库推送。
- 部署/生产操作：未执行。
- 未创建或授权任何 Reviewer 账号；未修改 Morrishk、Ds Bit 源码或数据库。
- 主库历史工单 38 张、MAX(id)=40、日志 76 条保持不变；`mcp_sync_enabled=false`，MCP 同步批次/明细为 0。
- 测试 warning 为 Starlette 对 `httpx` 与 `TestClient` 使用方式的弃用提示，不影响测试通过。