# WO-XGPMSYS-OWNER-REVIEW-WORKFLOW-001 R1 源码复核整改审核包

- 工单：`WO-XGPMSYS-OWNER-REVIEW-WORKFLOW-001`
- 复核轮次：R1（回应上一轮 `REVIEW_CHANGES_REQUIRED`：2 项 P0 + 3 项 P1）
- 原审核包（保留未修改）：`reviewer_packets/20261230_WO-XGPMSYS-OWNER-REVIEW-WORKFLOW-001/`（提交 `32f2981`）
- 源仓库基线：`HEAD=8b6e17e4943f2521aaff36b5ef973b524106bf97`（分支 `main`，本轮仍未 commit、未 push、未部署）
- 新测试结果：`26 passed, 1 warning in 314.60s`（日志见 `evidence/pytest_owner_review_workflow.txt`）
- 新工作区补丁：`worktree_code.patch`，SHA-256 `bbc55fe8c7a556813b1b4b528f656be3eedbc67920a2288aa6a378c5381c68b9`

## 本包文件

| 路径 | 用途 |
| --- | --- |
| `R1_REVIEW_RESPONSE.md` | 逐项整改说明与新增测试列表 |
| `worktree_code.patch` | 源仓库最新未提交补丁（排除既有 `docs/seed/import_report.json`） |
| `source/app/services.py` | cutoff fail-closed 修复与 `can_review_work_order` MCP 排除 |
| `source/app/deps.py` | `require_reviewer` 排除 MCP 账号 |
| `source/app/models.py` | 审核表外键改 `RESTRICT`、关系去级联 |
| `source/app/routers/work_orders.py` | 删除工单前的审核流水检查与 409 |
| `source/app/routers/owner_review.py` | 三个专用 API 路由（未改动，复核留存） |
| `source/scripts/init_db.py` | 已有库普通启动跳过 `create_all`、不写 reviewer/cutoff；仅全新空库初始化 |
| `source/scripts/migrate_owner_review_workflow.py` | 非法 cutoff 拒绝、实际持久化 cutoff 回读、列/索引/外键结构校验、`RESTRICT` DDL |
| `source/tests/test_owner_review.py` | 补充负数/非法/空 cutoff、MCP 双角色、删除 409、`init_db` 已有库、迁移结构/非法配置测试 |
| `evidence/pytest_owner_review_workflow.txt` | 最新实际 pytest 输出（26 passed） |
| `evidence/main_db_readonly_check.json` | 主库只读快照（未变化） |
| `evidence/worktree_git_status.json` | 最新 Git 状态、文件 SHA-256、补丁校验信息 |
| `SHA256SUMS.txt` | 本 R1 包全部文件（除自身）SHA-256 |

`worktree_code.patch` 只包含已跟踪文件差异；未跟踪新增文件 `app/routers/owner_review.py`、`scripts/migrate_owner_review_workflow.py`、`tests/test_owner_review.py` 以完整源码副本放入 `source/`。包内 `.gitattributes` 设置 `* -text` 冻结字节，确保 SHA256SUMS 在仓库检出后仍一致。

## 对应复核问题

1. **P0-1 负数 cutoff 绕过 fail-closed**：`get_owner_review_legacy_cutoff` 对负数、空值、非法字符串一律返回 `-1`；迁移脚本对既有非法 cutoff 在 DDL 前报错停止；新增 5 类非法值回归测试。
2. **P0-2 `init_db.py` 启动隐式建表/写角色**：已有任意表的数据库普通启动不执行 `Base.metadata.create_all`，`seed_rbac_and_config(include_reviewer=False)` 不创建 `reviewer`；全新空库才完整初始化 16 表/角色/cutoff=0。新增已有库测试验证审核表、reviewer 角色、cutoff 均未产生。
3. **P1-3 审核记录被级联删除**：外键改 `ON DELETE RESTRICT`、关系去 `delete-orphan`/`passive_deletes=True`，删除接口存在审核记录/历史返回 409；迁移脚本校验旧表实际外键删除规则，旧 CASCADE 结构会被拒绝。
4. **P1-4 Reviewer 未排除 MCP**：`require_reviewer` 与 `can_review_work_order` 均拒绝 `mcp_reader`/`mcp_writer`；新增 `reviewer + mcp_writer` 双角色测试返回 403。
5. **P1-5 迁移异常配置/并发/结构校验**：新增 `_parse_cutoff_value`、`_validate_review_schema`；迁移结束后回读数据库实际 cutoff 作为返回值和计数依据；新增错误同名表与非法 cutoff 迁移测试。

## 边界声明

- 本轮仍未执行主库迁移、源仓库 commit/push、服务重启或部署；仅在本地工作区与隔离测试库完成整改验证。
- 主库 `xgpmsys` 仍处于部分结构状态（旧 CASCADE 审核表 + reviewer 角色、缺 cutoff）；迁移脚本的新结构校验会拒绝该旧结构，需 Owner 单独决定后续修复/迁移处置。
- 主库 38 张历史工单、76 条日志、`mcp_sync_enabled=false` 未改变。
- 前端尚无浏览器手工点击验收证据；`projects.py`、`users.py`、`index.html` 先前分页/资源版本修改仍在补丁中，归属待确认。