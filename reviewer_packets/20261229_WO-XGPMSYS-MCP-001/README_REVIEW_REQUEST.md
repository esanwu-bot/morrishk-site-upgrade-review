# WO-XGPMSYS-MCP-001 独立复核材料包

| 项 | 值 |
| --- | --- |
| 工单 | `WO-XGPMSYS-MCP-001` — xgPmSys Agent MCP 接入评估与开发 |
| 实现提交 | `213be8e90f234c97b31ffed93f98a4a9a7969bae` |
| 最终提交（含提交 SHA 与文件 SHA-256 清单） | `a515bb0dd40e15ad4283bde262e021b6ac497338` |
| 基线提交 | `713d3ac07078d93a1ff9f4dd5a391fb2719c770b` |
| xgPmSys 文档目录 | `E:\workspace\xgPmSys\docs\mcp\`（本包 `source/docs/mcp/` 为固定提交内容） |
| 本审查包提交 | 本分支 `review/20261229-wo-xgpmsys-mcp-001` 的提交（见审查仓库 log） |
| 当前状态 | 实施方交付材料；不构成 Reviewer 结论或 Owner 验收 |
| 远程推送边界 | **未推送 xgPmSys 源码仓库**；仅按本轮指示把只读复核材料提交到审核仓库 |

## 1. 复核包内容

| 路径 | 用途 |
| --- | --- |
| `source/` | 相对基线 `713d3ac` 变更/新增的 40 个文件，按 xgPmSys 原目录结构放置（含 `docs/mcp/`、`app/`、`mcp_server/`、`scripts/`、`tests/`、`sql/`、`README.md` 等） |
| `xgPmSys-main-a515bb0.bundle` | 完整 Git bundle（含基线、实现提交、最终提交历史），可用 `git clone` 离线取得固定提交，独立复算 tree 与文件哈希 |
| `xgPmSys-changes-713d3ac-to-a515bb0.patch` | 基线到最终提交的完整 unified diff（含 index SHA） |
| `GIT_COMMITS.txt` | 固定提交 SHA 与 `git log --oneline` |
| `REVIEW_NOTES_FIVE_ITEMS.md` | 对 Reviewer 点名五项复核事项的逐项事实说明、源码位置、证据与未关闭披露 |
| `evidence/db_boundary_snapshot.json` | 交付后即时只读查询：主库/隔离库计数、`xgpmsys_test` 状态、`.env` 安全字段、8011 端口未监听 |
| `SHA256SUMS.txt` | 本包全部文件 SHA-256（不含该清单自身） |

> 文档与证据中的测试账号密码均为占位符；工作区真实 `.env`、`.agents/mcp.json`、`logs/` 未纳入本包，也未进入 xgPmSys Git。
> 披露：`source/scripts/mcp_smoke_client.py` 为实现固定提交中的本地隔离 smoke 脚本，内含本地测试账号默认密码（仅用于 `xgpmsys_mcp_it` 隔离环境，不是生产凭据）；如交付环境要求源码也不出现测试口令，应另立后续工单改为从环境变量读取并重新固定提交。

## 2. 固定对象与核验方法

```powershell
# 1) 解包固定版本（离线也可）
git clone xgPmSys-main-a515bb0.bundle xgPmSys-review
cd xgPmSys-review
git log --oneline --decorate -3
# 预期：a515bb0 (HEAD) → 213be8e → 713d3ac

# 2) 核对本包 source/ 与固定提交内容一致（除 Git 元数据外）
# source/ 中每个文件均应等于：git show a515bb0:<原相对路径>

# 3) 运行测试（使用独立 xgpmsys_test；不会触碰主库历史业务数据）
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
# 预期：16 passed, 1 warning；日志见 source/tests/pytest_output.txt
```

本包 `source/` 由实施机执行 `git show a515bb0:<path>` 按字节导出，共 40 个相对基线有变更/新增的文件。

## 3. 工单范围与排除项（供复核授权边界）

- 工单目标：让 Zcode、Gemini 等 Agent 通过 MCP 安全访问 xgPmSys，并支持受控、幂等的同步导入；固定链路 `Agent → MCP Server → xgPmSys REST API → MySQL`，MCP 不直接操作 MySQL。
- 工单允许：盘点、判断、必要 API 补充、MCP Server 开发、配置与测试联调；不重构现有业务系统。
- 工单明确禁止：修改 Morrishk、Ds Bit 源代码或数据库；修改 xgPmSys 历史业务数据；自动改变 Owner 验收状态；自动创建其他业务开发工单；生产部署、公网开放或远程 Git Push（xgPmSys 仓库）。
- 本包不声称已获 Owner 验收，不代写 Reviewer 结论。

## 4. 请独立复核的五项（详见 `REVIEW_NOTES_FIVE_ITEMS.md`）

1. **主库变更授权范围**：主库 `xgpmsys` 新增 2 表、2 角色、2 服务账号、1 配置项，历史业务数据计数不变；是否属于本工单已授权本地实施内容，请 Reviewer 判定。
2. **写入开关双重保护**：确认 MCP 侧关闭 `XGPMS_MCP_ENABLE_WRITE` 时是否在发起 HTTP 前拒绝、读账号不可替代写账号；同时注意该开关未在 FastAPI 后端再次校验的边界。
3. **幂等键与批次事务**：确认规范化稳定性、唯一约束、事务回滚范围；并注意并发重复请求可能返回 500 而非回放、更新无乐观锁的边界。
4. **主库与隔离库测试边界**：确认 smoke/真实 Agent 联调只写 `xgpmsys_mcp_it`，主库同步表 0 条、8011 已停止、`.env` 默认写开关为 0；本包提供脚本与快照，可在同机复核。
5. **Agent 实测范围**：官方 SDK 客户端全工具联调通过；真实 Agent `opencode 1.18.25`（模型 `opencode/big-pickle`）调用 4 个只读工具；**ZCode 与 Gemini 自有模型未实测，不得写成已通过**。

## 5. 建议 Reviewer 输出

请给出 `PASS` / `PASS_WITH_DISCLOSURE` / `CHANGES_REQUIRED` / `NOT_ACCEPTED` 及未关闭问题；本材料中实施方主动披露的边界（见 `REVIEW_NOTES_FIVE_ITEMS.md` §6）不构成豁免，是否阻断由独立 Reviewer 判定。

本复核材料不代表 Owner 验收，也不构成生产部署、远程推送 xgPmSys 源码仓库、数据库权限扩大或公网开放授权。