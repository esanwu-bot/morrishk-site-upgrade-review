# WO-XGPMSYS-MCP-001 交付文档索引

工单：`WO-XGPMSYS-MCP-001` — xgPmSys Agent MCP 接入评估与开发
架构：`Agent（ZCode / Gemini / opencode 等）→ MCP Server（stdio）→ xgPmSys REST API → MySQL`
MCP Server 不直接访问 MySQL；业务校验、权限、事务、幂等与数据写入均由 xgPmSys REST API 完成。

## 交付物清单

| 交付物 | 文件 |
| --- | --- |
| 现状评估报告 | [`01-current-state-assessment.md`](01-current-state-assessment.md) |
| MCP 架构设计文档 | [`02-architecture.md`](02-architecture.md) |
| MCP 工具说明 | [`03-tools.md`](03-tools.md) |
| 安装和启动说明 | [`04-install-and-run.md`](04-install-and-run.md) |
| Agent 连接配置说明与示例 | [`05-agent-config.md`](05-agent-config.md)、[`agent-config.example.json`](agent-config.example.json)、[`examples/opencode-mcp.example.json`](examples/opencode-mcp.example.json) |
| 同步 payload 示例 | [`examples/sync-payload.example.json`](examples/sync-payload.example.json) |
| 测试报告 | [`06-test-report.md`](06-test-report.md) |
| 测试与联调证据 | [`evidence/mcp_smoke_result_r1.json`](evidence/mcp_smoke_result_r1.json)、[`evidence/r1_db_snapshot.json`](evidence/r1_db_snapshot.json)、[`evidence/real_agent_opencode_result.json`](evidence/real_agent_opencode_result.json)、`evidence/*.sanitized.jsonl`（含原始交付证据） |
| MCP Server 源码 | `mcp_server/server.py`、`config.py`、`audit.py`、`api_client.py`、`__init__.py` |
| 后端同步实现源码 | `app/mcp_sync.py`、`app/routers/mcp.py`、`app/models.py`、`app/schemas.py`、`app/constants.py`、`app/config.py`、`app/main.py` |
| 数据库结构 | [`../../sql/schema.sql`](../../sql/schema.sql)（14 表，含 `mcp_sync_batch`、`mcp_sync_item`） |
| SHA-256 清单 | [`SHA256SUMS.txt`](SHA256SUMS.txt) |
| 固定提交 SHA | [`COMMIT.txt`](COMMIT.txt) |

## 结果摘要

- 自动化测试（R1）：`20 passed`（含既有 API 测试 8 项、MCP 同步测试 8 项、MCP 安全单元测试 4 项），日志见 `../../tests/pytest_output_r1.txt`（原始交付 16 passed 日志保存在 `../../tests/pytest_output.txt`）。
- 官方 MCP Python SDK stdio 客户端端到端联调：8 个工具全部发现并调用，`30` 项断言通过，`ok=true`；覆盖查询、预览不写库、首次导入、重复导入幂等回放、更新、REST/MCP 一致性、关闭写入开关时拒绝写入、审计脱敏。
- 真实第三方 Agent 联调：`opencode 1.18.25` 以 `opencode/big-pickle` 模型通过 stdio 连接 MCP，真实调用 `project_list`、`module_list`、`feature_get`、`workorder_list` 四个只读工具并得到一致结果；审计日志 5 条 `ok`（见 `evidence/real_agent_opencode_result.json`）。
- 写入联调只在隔离数据库 `xgpmsys_mcp_it` 执行；主库 `xgpmsys` 此前新增 2 张同步表、2 个角色和 2 个服务账号，项目/模块/功能点/工单计数保持 `1 / 3 / 128 / 38`，未修改历史业务数据；主库变更缺少单独明确授权记录的事项保留 Owner 判断（详见 `06-test-report.md` 6.6）。
- **R1 修订**：按 Reviewer `CHANGES_REQUIRED（限 sync_import 写入链路）` 修正 F-01（REST 后端 `system_config.mcp_sync_enabled` 独立门禁）、F-02（移除硬编码/可预测 MCP 密码并强制显式配置）、F-03（并发失败响应更正为 409 并补并发重复请求测试）；F-04 并发更新无乐观锁/行锁保留为单写入方限制披露；只读查询与预览保持现状。

## 必须披露的边界

1. ZCode CLI 0.18.3 已识别并加载本地 `.agents/mcp.json` 的配置格式，但其 headless 模式在本机因未选择可用模型（`Select a model before sending a message`）且无可用编码套餐授权，未能由 ZCode 自有模型发起工具调用；Gemini 环境变量中的 API Key 被上游判定无效。因此「ZCode/Gemini 自有模型实测调用」未完成；由真实 Agent 运行时 `opencode` 完成真实工具调用联调，并由官方 MCP SDK 客户端完成全工具协议联调。
2. 本地 `.agents/mcp.json`、`logs/opencode.xgpmsys.mcp.json` 包含本地测试账号密码，均已由 `.gitignore` 忽略，不进入 Git；文档中只使用占位符。
3. 临时隔离 API 服务 `127.0.0.1:8011` 在交付前停止；本地 `.env` 默认 `XGPMS_MCP_ENABLE_WRITE=0`；REST 后端 `system_config.mcp_sync_enabled` 新建库默认 `false`，主库已有旧值未在 R1 修改，R1 重建隔离库后为冒烟联调显式开启为 `true`。
4. 本工单只做本地 Git 提交，未执行远程 Push、生产部署或公网开放。
