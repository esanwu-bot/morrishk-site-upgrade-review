# WO-XGPMSYS-OWNER-REVIEW-WORKFLOW-001 实施交付报告

- 交付时间：2026-12-30 08:55（UTC+8）
- 设计基线：v1.0，五项决策 D-01~D-05 `OWNER_CONFIRMED`
- 当前状态：本地实施完成，提交独立复核；**主库迁移执行、Git commit/push、部署均 NOT_GRANTED，未执行**
- 实施范围：`E:\workspace\xgPmSys` 本地源码、迁移脚本、自动化测试、交付证据

## 1. 结论与边界

已按 v1.0 完成最小增量实现：

- 后端 Owner 审核状态机（8 个新状态 + 旧 `PENDING` 只读兼容）、三个专用 API。
- Owner（仅 `Project.owner_id` 对应启用用户，排除 MCP 账号，不看 `admin` 角色）、Reviewer（仅独立 `reviewer` 角色）、贡献者（admin/manager/developer，排除 MCP）权限校验。
- 两张只追加表：`work_order_review_record`、`work_order_review_history`。
- 通用 `POST/PATCH /api/work-orders` 禁止显式写入 Owner/Reviewer 字段（400）。
- 幂等增量迁移脚本 `scripts/migrate_owner_review_workflow.py`：不依赖 Alembic，不改 `work_order` 表结构/历史数据；固定 `owner_review_legacy_cutoff_id = MAX(work_order.id)`。
- 前端工单详情拆分为“开发进度 / Reviewer 审核 / Owner 决策”三个独立区域；列表、筛选、概览状态统计同步支持新状态；历史工单只读标识。
- 自动化测试 `25 passed`；其中新增 `tests/test_owner_review.py` 5 个测试覆盖权限、状态流转、通用接口拦截、并发终态决策、事务回滚、历史隔离、迁移幂等与指纹不变。

未执行：主库迁移、创建/授权 Reviewer 账号、修改项目 Owner、Git commit、Git push、部署/生产操作；未修改 Morrishk、Ds Bit。

## 2. 修改文件清单

### 2.1 本工作单核心修改/新增（详见 `evidence/worktree_git_status.json` 的 SHA-256）

| 文件 | 类型 | 说明 |
| --- | --- | --- |
| `app/constants.py` | 修改 | 8 个新 Owner 状态、legacy `PENDING`、Reviewer 结论与映射、Owner 决策映射、`reviewer` 角色与权限 |
| `app/models.py` | 修改 | 新增 `WorkOrderReviewRecord`、`WorkOrderReviewHistory` 及 `WorkOrder` 关系；未改动既有列 |
| `app/deps.py` | 修改 | 新增 `require_reviewer`，`admin` 不自动放行 Reviewer |
| `app/schemas.py` | 修改 | 新增提交/审核/决策请求模型；旧模型保留 Owner/Reviewer 字段用于识别并拒绝 |
| `app/services.py` | 修改 | 状态机、权限、legacy 边界（含缺失配置 fail-closed）、证据 JSON、审核/历史字典、行锁与同事务提交、详情三区域数据与操作权限 |
| `app/routers/work_orders.py` | 修改 | 通用创建/更新拒绝显式 Owner/Reviewer 字段；创建强制 `NOT_SUBMITTED`；移除旧 PATCH Owner 状态逻辑 |
| `app/routers/owner_review.py` | 新增 | 三个专用接口：`submit` / `reviews` / `decisions` |
| `app/main.py` | 修改 | 注册 `owner_review.router` |
| `app/routers/meta.py` | 修改 | 暴露新枚举/标签；dashboard 按固定 cutoff 统计历史工单数量 |
| `scripts/migrate_owner_review_workflow.py` | 新增 | MySQL 5.7 幂等增量迁移：建两张表、`INSERT IGNORE` 创建 reviewer 角色、仅缺失时写入 cutoff、迁移前后指纹校验 |
| `scripts/init_db.py` | 修改 | 仅在全新空库写入 `cutoff=0`；已有工单的旧库不写 0，由迁移脚本固定边界 |
| `app/static/app.js` | 修改 | 新状态/结论标签；概览卡片可点击跳转筛选；详情三区域与三个专用 API 弹窗；历史只读提示 |
| `app/static/app.css` | 修改 | 审核列表、历史记录、证据 chip、可点击状态 chip 样式 |
| `tests/conftest.py` | 修改 | 测试库模拟全新初始化 cutoff=0 |
| `tests/test_api.py` | 修改 | 旧生命周期测试改为验证通用 PATCH 写 Owner 字段返回 400 |
| `tests/test_mcp_sync.py` | 修改 | 旧 MCP 测试改为验证同步不改变 `NOT_SUBMITTED` Owner 状态 |
| `tests/test_owner_review.py` | 新增 | 5 个 Owner 审核工作流、权限、并发、回滚、历史隔离、迁移幂等测试 |
| `README.md` | 修改 | 补充新表、角色、状态、专用 API、迁移与 fail-closed 说明 |
| `docs/owner-review/` | 新增 | 本报告及 `evidence/` 证据文件 |

### 2.2 工作区中保留的其他既有未提交修改（不计入本工作单设计）

- `docs/seed/import_report.json`：实施前已存在的未提交修改，本工作单未触碰、未恢复；已从 `evidence/worktree_code.patch` 中排除，SHA-256 `8a74fd349d05007bdec9659e3c871e86b982ac2522932f121d5acfd140a437bf`。
- `app/routers/projects.py`、`app/routers/users.py`、`app/static/index.html`：工作区中存在列表分页参数（`limit/offset`）与静态资源版本号修改，属先前列表分页相关工作，非 Owner 审核状态机核心改动；已保留并在补丁中如实体现，提交复核时请确认是否随本工作单纳入。
- `start.ps1`：工作区清洁，未修改；SHA-256 `132c09b2171bd14419f7d0c3391896cab6f89c09ce758b64f7fd6c14e2ab1768`。

## 3. 数据库迁移脚本与验证

脚本：`scripts/migrate_owner_review_workflow.py`（可重复执行，支持 `--database-url`）。

- 前置检查：目标库必须已有 `work_order`、`work_order_log`、`sys_role`、`sys_user`、`system_config`。
- DDL：`CREATE TABLE IF NOT EXISTS` 创建 `work_order_review_record`、`work_order_review_history`（InnoDB/utf8mb4，外键与索引与 ORM 一致）。
- 角色：`INSERT IGNORE INTO sys_role ... ('reviewer', '独立审核员', ...)`；**不创建、不分配任何 Reviewer 账号**。
- 历史边界：仅当 `system_config` 不存在 `owner_review_legacy_cutoff_id` 时，写入迁移时 `MAX(work_order.id)`；已存在时绝不移动边界。
- 指纹校验：迁移前后对全部 `work_order`（id、owner 状态、备注、reviewer_result、owner_accepted_at）与 `work_order_log`（全字段）计算 SHA-256，不一致则报错停止。

在隔离测试库（`xgpmsys_test`，SQLAlchemy 驱动，非主库）由 `tests/test_owner_review.py::test_migration_idempotent_and_preserves_legacy_data` 验证：

1. 模拟旧库：删除两张审核表与 `reviewer` 角色、删除 cutoff 配置并保留 2 张历史工单。
2. 配置缺失且库内已有工单时服务 fail-closed：`/api/dashboard` 返回 cutoff `-1`、legacy count 2，工单 `owner_review_legacy=true`、提交接口返回 409。
3. 首次执行迁移：`ok=true`，两表创建，reviewer 角色创建，cutoff=2（即 `MAX(id)`），历史指纹不变。
4. 第二次执行：`legacy_cutoff_created=false`、`reviewer_role_created=false`、cutoff 不变，历史指纹不变。
5. 迁移后新建工单 `id > cutoff`，`owner_review_legacy=false`；再次迁移 cutoff 不移动；原历史工单字段与日志逐字段一致，审核记录/历史表均为 0 行。

**披露**：MySQL 5.7 DDL 会隐式提交，无法对建表 DDL 做真正事务回滚；脚本通过先校验基础表、全量 `IF NOT EXISTS`/`INSERT IGNORE` 幂等与迁移前后指纹校验降低风险；业务状态流转的事务回滚已由测试验证。

## 4. 自动化测试报告

- 命令：`.venv\Scripts\python.exe -m pytest -q`
- 结果：`25 passed, 1 warning in 283.79s`（日志 `logs/pytest_owner_review_workflow.txt`）
- 唯一 warning：`StarletteDeprecationWarning: httpx with starlette.testclient is deprecated`（既有依赖告警，不影响结果）。
- 新增 `tests/test_owner_review.py` 5 个测试：
  1. `test_meta_and_generic_api_guard`：meta 枚举/角色权限/无 reviewer 账号；通用创建与 PATCH 写入 Owner/Reviewer 字段返回 400；普通开发状态更新仍可用。
  2. `test_owner_review_full_flow_and_permissions`：贡献者提交、非 reviewer（含 admin/manager/developer）审核 403、viewer/MCP 提交拒绝、独立 reviewer 登记 `PASS_WITH_DISCLOSURE` 只推进至 `PENDING_OWNER_DECISION`、非项目 Owner（含 admin2）决策 403、附披露接受缺披露 400、真正项目 Owner 决策成功并保存操作者快照/时间/历史、终态不可重复操作。
  3. `test_owner_review_state_machine_legacy_and_rollback`：FAIL/CHANGES_REQUIRED→重新提交→PASS、`OWNER_DEFERRED` 继续决策、`OWNER_REJECTED` 终态、历史 `PENDING` 只读隔离（三入口 409、不补造审核记录）、cutoff 后新工单非历史、模拟历史写入异常后审核记录/状态/历史整体回滚。
  4. `test_owner_review_transaction_concurrency`：两个客户端并发行锁串行化执行终态决策（ACCEPT vs REJECT），恰好 `[200, 409]`，仅一条 `owner_decided` 历史。
  5. `test_migration_idempotent_and_preserves_legacy_data`：见第 3 节。
- 既有 20 个测试全部通过；其中 `tests/test_api.py`、`tests/test_mcp_sync.py` 已按 D-05 适配。

## 5. 38 张历史工单迁移前后对比证据

主库 `xgpmsys` 只读复核见 `evidence/main_db_readonly_check.json`：

| 检查项 | 实施前只读基线 | 交付时只读复核 | 结论 |
| --- | ---: | ---: | --- |
| 工单数量 / MAX(id) | 38 / 40 | 38 / 40 | 一致 |
| Owner 状态分布 | NOT_SUBMITTED 6、PENDING 20、OWNER_ACCEPTED 8、OWNER_ACCEPTED_WITH_DISCLOSURE 4 | 相同 | 一致 |
| `work_order_log` 数量 | 76 | 76 | 一致 |
| `owner_acceptance_note` 非空 | 38 | 38 | 一致 |
| `reviewer_result` 非空 | 38 | 38 | 一致 |
| `owner_accepted_at` 非空 | 12 | 12 | 一致 |
| `mcp_sync_enabled` | false | false | 一致 |
| `mcp_sync_batch` / `mcp_sync_item` | 0 / 0 | 0 / 0 | 一致 |

**重要异常披露（见第 7 节）**：交付时主库已出现 `work_order_review_record`、`work_order_review_history` 两张表与 `reviewer` 角色（但 `owner_review_legacy_cutoff_id` 缺失），历史工单数据本身未变化；本工作单未执行主库迁移，已在代码侧加入 fail-closed 兜底并建议 Owner 决定处置。

## 6. 工作区与 Git 状态 / 本地代码校验信息

- 分支：`main`；`HEAD = 8b6e17e4943f2521aaff36b5ef973b524106bf97`（未 commit，未 push）。
- 工作区：已跟踪修改 19 个文件（含既有 `docs/seed/import_report.json`），未跟踪新增 `app/routers/owner_review.py`、`scripts/migrate_owner_review_workflow.py`、`tests/test_owner_review.py`、`docs/owner-review/`。
- 未提交补丁：`docs/owner-review/evidence/worktree_code.patch`，SHA-256 `bea022aeff430d9fe5e4aa68c0b6a16026c42bfd74a7b8dea6d9b9f873132145`（115013 bytes，排除 `docs/seed/import_report.json`；新增未跟踪文件不在 `git diff` 中，SHA-256 见 `evidence/worktree_git_status.json`）。
- 文件 SHA-256 清单：`docs/owner-review/evidence/worktree_git_status.json`。
- 前端 JS 语法：`node --check app/static/app.js` 通过（无输出，退出码 0）。

## 7. 披露、风险与待 Owner 决策事项

1. **主库出现未授权/非本工作单执行的半升级状态（需优先处置）**
   - 交付时只读发现主库 `xgpmsys` 已于 `2026-12-30 08:33:54` 出现 `work_order_review_record`、`work_order_review_history` 两表，`sys_role` 于 `08:33:56` 新增 `reviewer` 角色；但 `owner_review_legacy_cutoff_id` 未创建。另发现本地 `uvicorn app.main:app --host 127.0.0.1 --port 8000` 进程存在（启动时间 `08:37:15`）。
   - 该现象与执行 `start.ps1`/`scripts/init_db.py`（`Base.metadata.create_all` + `seed_rbac_and_config`）相符，但**不是本工作单执行的迁移**；本工作单仅执行了隔离测试库操作和主库只读查询，未对主库执行任何写入、DDL 或迁移脚本。
   - 风险：旧代码在缺少 cutoff 配置时把边界视为 0，会把 38 张历史工单当作新流程可操作；本次已修改 `app/services.py` 为 fail-closed（缺失配置且已有工单时 `cutoff=-1`，全部只读隔离），但正在运行的 uvicorn 进程未必加载最新代码。
   - 建议：暂停/重启该本地服务后，由 Owner 单独决定是否授权执行迁移脚本。若授权迁移主库，脚本会检测已有表和角色、补齐 `owner_review_legacy_cutoff_id=40`，并通过迁移前后指纹校验；在此之前不要在主库上使用新流程入口。
2. 主库迁移仅在隔离测试库以 2 张历史工单模拟验证，未对主库 38 张历史数据执行迁移脚本；主库当前状态见 `evidence/main_db_readonly_check.json`。
3. 前端仅通过 `node --check` 语法校验与后端 API 测试覆盖，未做浏览器手工/端到端点击验收；需在授权启动环境后手工核对三区域展示、弹窗、按钮显隐与历史只读标识。
4. `sql/schema.sql` 未同步更新为 16 表（主库迁移尚未授权），请以 `scripts/migrate_owner_review_workflow.py` 与 ORM 为准；后续授权迁移后可重新导出。
5. 没有创建或授权任何 Reviewer 账号；测试中仅在隔离测试库创建临时 `reviewer1`。主库 `reviewer` 角色 0 用户，没有实际 Reviewer 时审核入口保持不可操作。
6. 工作区中 `app/routers/projects.py`、`app/routers/users.py`、`app/static/index.html` 含先前分页/资源版本相关未提交修改，非本工作单核心状态机改动，请复核时确认是否纳入后续提交。
7. 未执行任何源码推送或部署；主库 `mcp_sync_enabled=false` 保持不变。

## 8. 证据文件索引

- `docs/owner-review/evidence/main_db_readonly_check.json`：主库只读基线复核。
- `docs/owner-review/evidence/worktree_git_status.json`：Git 状态、修改文件清单、SHA-256、补丁校验值。
- `docs/owner-review/evidence/worktree_code.patch`：已跟踪文件未提交差异补丁（不含 `docs/seed/import_report.json`）。
- `logs/pytest_owner_review_workflow.txt`：最终全量 pytest 日志（`25 passed`）。