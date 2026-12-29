# 6. 测试报告

- 工单：`WO-XGPMSYS-MCP-001`
- 测试日期：2026-12-29
- 环境：Windows（PC-20260409SKMJ）、Python 3.13 `.venv`、MySQL 5.7.26
- 测试数据库：`xgpmsys_test`（pytest）、隔离集成库 `xgpmsys_mcp_it`（MCP 写入联调）；主库 `xgpmsys` 未执行写入联调
- 修订轮次：R1（回应 Reviewer `CHANGES_REQUIRED（限 sync_import 写入链路）`，修正 F-01～F-03，保留 F-04 披露）

## 6.1 自动化测试

命令：

```powershell
cd E:\workspace\xgPmSys
.\.venv\Scripts\python.exe -m pytest -q
```

结果（R1 最终状态）：**`20 passed, 1 warning in 260.03s`**，输出保存于 `tests/pytest_output_r1.txt`（R1 运行）。原始交付测试记录保存在 `tests/pytest_output.txt`（16 passed，338.18s）。

| 测试文件 | 数量 | 覆盖内容 |
| --- | ---: | --- |
| `tests/test_api.py` | 8 | 既有系统：健康检查、认证、只读权限拒绝、项目/模块/功能点 CRUD 与进度、工单生命周期、Owner 验收与开发状态分离、日志/附件 SHA-256、种子解析 |
| `tests/test_mcp_sync.py` | 8 | `sync/preview` 只读与预览字段；角色边界（viewer 不能预览/导入、manager 可预览不能导入、mcp_reader 不能导入、mcp_writer 可导入）；重复导入幂等回放与不重复写入；冲突 409 整批回滚、禁止 `已验收`、禁止 Extra Owner 字段、Owner 验收状态不变；**F-01** 后端开关关闭时 mcp_writer/admin 直连 REST 导入均 403 且配置缺失 fail-closed；**F-02** 初始化脚本拒绝空/占位符/相同 MCP 密码；**F-03** 并发相同幂等键仅 1 批次成功、失败方 409（非 500）、无重复数据 |
| `tests/test_mcp_security.py` | 4 | 审计脱敏（敏感键、URL 查询串、错误文本、长字符串截断）；审计 JSONL 落盘不含明文密码；非回环 API 配置拒绝；关闭写入开关/读写账号相同/写密码为空在发起 HTTP 前即拒绝 |

唯一 warning 为既有依赖提示：`StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.`，不影响测试结果。

## 6.2 官方 MCP SDK 客户端端到端联调

- 客户端：`scripts/mcp_smoke_client.py`（官方 `mcp` Python SDK stdio 客户端，真实子进程启动 `mcp_server/server.py`，非直接函数调用）；R1 已改为从环境/.env 读取凭据并复跑通过
- 目标隔离 API：`http://127.0.0.1:8011`（数据库 `xgpmsys_mcp_it`）
- 结果文件（R1）：`docs/mcp/evidence/mcp_smoke_result_r1.json`（原始交付结果：`docs/mcp/evidence/mcp_smoke_result.json`）
- 结果：R1 重建隔离库并启用 `mcp_sync_enabled=true` 后复跑，`ok=true`，**30 项断言全部通过**；覆盖：

| 测试要求 | 验证结果 |
| --- | --- |
| MCP 正常启动 | 通过；stdio 子进程启动成功，stderr 仅输出启动信息 |
| Agent 能发现工具 | 通过；`tools/list` 返回精确 8 个工具：`project_list`、`module_list`、`feature_list`、`feature_get`、`workorder_list`、`workorder_get`、`sync_preview`、`sync_import` |
| 项目/功能点/工单查询正确 | 通过；`project_list` 返回项目 id=1；`module_list` 返回 3 模块；`feature_list` 种子功能点 128；`feature_get` 按编号 `M-303` 和按 ID 查询一致；REST 创建隔离工单后 `workorder_list/get` 按 ID、编号均正确 |
| 同步预览正确且不写库 | 通过；`sync_preview` 返回 `insert=1`，预览后功能点总数仍 128 |
| 首次导入正确 | 通过；`sync_import` 新增 `MCP-IT-001`（id=129），批次号 `SYNC-20261229-0001`，状态 `待测试`，`owner_confirmed=false` |
| 重复导入不产生重复数据 | 通过；相同请求第二次调用 `replayed=true` 回放原批次 `SYNC-20261229-0001`，`MCP-IT-001` 数量保持 1 |
| 更新同步正确 | 通过；更新描述与状态为 `已实现` 后生成新批次，功能点状态同步为 `已实现` |
| 未授权写入被拒绝 | 通过；关闭 MCP 写开关的第二个 MCP Server 调用 `sync_import` 返回 `MCP 写入工具未授权：XGPMS_MCP_ENABLE_WRITE 未启用`，审计状态 `denied`，隔离库数据未变化；R1 增加 REST 后端 `mcp_sync_enabled` 独立门禁测试，关闭或缺失时有效 `mcp_writer`/`admin` 直连 REST 导入同样返回 403 |
| MCP 与 REST 数据一致 | 通过；`project_list` 对比 `GET /api/projects`、`feature_get` 对比 `GET /api/function-points/{id}`、`workorder_get` 对比 `GET /api/work-orders/{id}` 一致 |
| 故障/越权隔离 | 通过；测试通过 REST 创建隔离工单 `WO-20261229-0001` 时 Owner 验收状态保持 `PENDING`，MCP 未修改该状态 |
| 审计脱敏 | 通过；记录 20 条 `ok` + 1 条 `denied`；URL 查询串中的敏感标记未出现在日志；服务账号密码未出现在日志；8 个工具均有调用记录 |

证据：

- `evidence/mcp_smoke_result_r1.json`（R1 复跑，30 断言，ok=true）
- `evidence/mcp_smoke_r1_audit.sanitized.jsonl`（R1 20 条 `ok` 调用审计）
- `evidence/mcp_smoke_r1_unauth_audit.sanitized.jsonl`（R1 1 条 `denied` 审计）
- 原始交付证据仍保留：`evidence/mcp_smoke_result.json`、`evidence/mcp_smoke_audit.sanitized.jsonl`、`evidence/mcp_smoke_unauth_audit.sanitized.jsonl`

## 6.3 真实 Agent 连接与工具调用联调

### 已完成：真实 Agent 运行时 opencode

- 运行时：`opencode 1.18.25`（真实 LLM Agent CLI，非仅协议脚本）
- 模型：`opencode/big-pickle`
- MCP 连接方式：本地 `opencode` 配置（临时 `OPENCODE_CONFIG` 文件，位于被忽略的 `logs/` 下）以 stdio 启动 `mcp_server/server.py`，`opencode mcp list` 显示 `✓ xgpmsys connected`
- 真实调用（只读，未开启写入）：`project_list`、`module_list(project_id=1)`、`feature_get(function_code="M-303")`、`workorder_list(project_id=1)`
- 结果：4 个工具全部 `status=completed`；Agent 输出的汇总结论与 REST/MCP 数据一致：
  - 项目：`Morrishk + Ds Bit 产品数据系统`（`MORRISHK_DSBIT`，id=1）
  - 模块数量：3
  - `M-303`：`产品新增`，状态 `已实现`
  - 项目 1 工单数量：1（隔离库中的 `WO-20261229-0001`）
- 审计：`evidence/opencode_agent_audit.sanitized.jsonl` 记录 5 条 `ok`（含前一次单工具探测 `project_list` + 本轮 4 个工具），`client_id=opencode-agent-test`
- 证据：`evidence/real_agent_opencode_result.json`

### 未完成：ZCode / Gemini 自有模型实测（如实披露）

1. 本机安装 ZCode CLI `0.18.3`（`C:\Users\Administrator\AppData\Local\Programs\ZCode\resources\glm\zcode.cjs`）；已创建项目本地 `.agents/mcp.json`（标准 `mcpServers`，指向隔离 API 8011，含本地测试账号密码，已 gitignore）。
2. 直接运行 ZCode CLI headless 报 `Select a model before sending a message`；尝试用临时 provider config 注入 `defaultModelSelection`（未改用户原始配置）仍被 CLI 忽略；本机 ZCode coding plan 缓存显示 `coding_plan_not_entitled` / `coding_plan_not_connected`。**因此未完成 ZCode 自有模型发起的 MCP 工具调用**，不能声称 ZCode 实测通过。
3. opencode 的 Google Gemini provider 因本机 `GEMINI_API_KEY` 被 Google 判定无效（`API key not valid`），**未完成 Gemini 模型调用**；opencode 的 `opencode-go` / `kimi-for-coding` 凭据也已过期/无效，最终以免费模型 `opencode/big-pickle` 完成真实 Agent 联调。
4. 结论：MCP 协议层（官方 SDK 客户端）与真实 Agent 运行时（opencode + 模型）均完成真实连接与工具调用；ZCode、Gemini 的连接配置已给出，但两者自有模型实测需在本机完成可用登录/API Key 配置后再验证。

## 6.4 数据库与权限边界验证

| 库 | 表数 | 项目 | 模块 | 功能点 | 工单 | 角色 | 用户 | 同步批次 | 同步条目 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 主库 `xgpmsys` | 14 | 1 | 3 | 128 | 38 | 6 | 6 | 0 | 0 |
| 隔离 `xgpmsys_mcp_it` | 14 | 1 | 3 | 129 | 1 | 6 | 6 | 2 | 2 |

- 主库 `xgpmsys`：此前交付由 `init_db.py` 幂等新增 2 张表、2 个角色、2 个服务账号、`mcp_sync_enabled` 配置；项目/模块/功能点/工单计数与初始化前一致（1 / 3 / 128 / 38）；未执行任何导入或工单写入；**R1 不修改主库数据**，主库变更缺少单独明确授权记录的事项保留 Owner 判断（见 6.6）；
- 新建数据库时 `init_db.py` 将 `mcp_sync_enabled` 默认写为 `false`；此前主库已有值 `true` 未在 R1 修改，R1 重建隔离库后为 smoke 联调显式设为 `true`；测试 fixture 按正常导入场景将其置为 `true`，关闭/缺失门禁测试显式改为 `false`/删除；
- 隔离库 `xgpmsys_mcp_it`：R1 重建后初始 1 项目/3 模块/128 功能点/0 工单；smoke 联调后新增 `MCP-IT-001`（129）、测试工单 `WO-20261229-0001`（Owner 验收 `PENDING`）、2 个同步批次/2 个同步条目；R1 快照见 `evidence/r1_db_snapshot.json`（主库计数未变，`port_8011_listening=false`）；
- 未修改 Morrishk、Ds Bit 源码或数据库；未修改 xgPmSys 既有业务路由的鉴权实现；未改动历史项目/功能点/工单数据。

## 6.5 安全要求逐项核对

| 要求 | 落实与证据 |
| --- | --- |
| MCP 身份认证 | MCP API 客户端以服务账号登录获取 Bearer；401 重登一次；审计记录 client_id；测试覆盖身份认证失败拒绝 |
| 写入权限分离 | 读/写独立 httpx Client 与会话；写操作要求两个账号不同、写账号含 `mcp_writer`/`admin`；测试 `test_mcp_security.py` 覆盖未分离拒绝；R1 增加 REST 后端 `system_config.mcp_sync_enabled` 开关（默认关闭、缺失/非法 fail-closed），绕过 MCP 直连 REST 也受后端拒绝 |
| 写入参数校验与幂等保护 | `McpSyncRequest` `extra=forbid`；只允许 `function_point`；重复定位/缺失项目模块/置为 `已验收` 均为冲突；相同幂等键回放原批次；冲突 409 整批回滚；并发相同幂等键仅 1 成功、失败方 409（全局 `IntegrityError` 处理）且整批回滚；`test_mcp_sync.py` + smoke 断言覆盖 |
| 凭据管理 | R1 移除 `scripts/mcp_smoke_client.py` 硬编码密码（改为进程环境/.env 读取，缺失即报错）；`app/config.py` MCP 密码默认空；`scripts/init_db.py` 拒绝空值、占位符、读写同密码 |
| 记录调用日志并脱敏 | `mcp_server/audit.py` JSONL；敏感键/查询串/错误文本脱敏、截断；`test_mcp_security.py` 与 smoke 脱敏断言覆盖；证据文件已脱敏归档 |
| 保留来源、原始状态、评估状态与证据 | `mcp_sync_batch` 记录 source/agent/client_id/operator/请求 SHA；`mcp_sync_item` 记录 source/source_status/evaluation_status/evidence_url/sha256/note/captured_at 及前后快照 |
| 不允许 Agent 自动改变 Owner 验收结论 | 请求模型 forbid Owner 字段；同步只处理 `function_point` 且不写 `owner_confirmed`；禁止 `evaluation_status=已验收`；工单验收字段不触碰；测试覆盖 Owner 验收不变 |
| 不得无保护暴露公网 | `XGPMS_API_BASE_URL` 强制回环；MCP stdio 无网络监听；测试 `test_mcp_config_rejects_non_loopback_api`；服务仅绑定 `127.0.0.1` |

## 6.6 遗留与披露

1. **ZCode / Gemini 自有模型未实测**：如上；不影响 MCP 服务可被发现、可被标准客户端调用的事实，但如验收要求必须由 ZCode/Gemini 本身调用，需要本机提供可用模型/API Key 后补测。
2. **主库表/账号变更授权记录**：主库新增 2 表（`mcp_sync_batch`、`mcp_sync_item`）、2 角色、2 服务账号、1 配置项；历史业务数据未变。现有工单授权文字中没有单独明确列出的主库 schema/服务账号变更批准记录；该事项保留为 Owner 授权范围判断，不由实施方或 Reviewer 补签（R1 更正表述）。
3. **隔离服务清理**：交付前停止临时隔离 Uvicorn（`127.0.0.1:8011`，PID 记录于 `logs/uvicorn_it.pid`）；隔离库 `xgpmsys_mcp_it` 保留联调状态用于复核。
4. **未执行远程 Push、生产部署、公网开放**：仅本地 Git 提交（见 `COMMIT.txt`）；R1 修订提交后同样不 Push 源仓库。
5. **并发更新限制（F-04，保留披露）**：更新规划与提交之间没有 revision/乐观锁或 `SELECT ... FOR UPDATE` 行锁；当前仅支持单写入方、本地受控使用，多写入方并发更新可能覆盖较新数据。R1 已补并发相同幂等键的重复请求测试，但不将并发更新保护视为已实现；在允许多写前需另行授权与补测。

## 6.7 R1 修订内容与复核回应

| 发现/事项 | 处理 |
| --- | --- |
| F-01 REST 后端未执行 MCP 写入开关 | `app/mcp_sync.py` 新增 `ensure_mcp_sync_enabled` 读取 `system_config.mcp_sync_enabled`（`1/true/yes/on` 开启，其余/缺失为关闭）；`app/routers/mcp.py` 导入路由在进入导入前调用，关闭/缺失返回 403；`scripts/init_db.py` 新建库默认写 `false`；新增后端关闭与配置缺失 fail-closed 测试（含 `mcp_writer` 与 `admin` 角色） |
| F-02 smoke 脚本硬编码密码 / 可预测默认密码 | `scripts/mcp_smoke_client.py` 改为从进程环境或 `.env` 读取，缺失即报错，不保留固定密码；`app/config.py` MCP 读写密码默认值改为空；`scripts/init_db.py` 初始化前校验密码非空、非占位符、读写不同，否则失败退出；新增校验单元测试 |
| F-03 并发幂等失败响应描述不准确 | 更正为 HTTP 409（`app/main.py` 全局 `IntegrityError` 处理），不是 500；竞争失败方不回放原批次，整批回滚；新增双线程并发相同幂等键测试断言 `[200, 409]`、仅 1 批次/1 条目、功能点无重复 |
| F-04 并发更新可能覆盖新数据 | 保留为明确并发限制披露，不扩大范围实现乐观锁/行锁；见 6.6 第 5 项与 `02-architecture.md` 2.8 |
| 主库变更授权判断 | 更正文档表述：无单独明确授权记录，保留 Owner 判断，不补签；R1 不改主库 |