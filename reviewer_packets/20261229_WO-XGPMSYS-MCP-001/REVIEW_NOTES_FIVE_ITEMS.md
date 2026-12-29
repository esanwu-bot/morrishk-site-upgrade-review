# 五项复核事项事实说明 — WO-XGPMSYS-MCP-001

本文件由实施方整理，用于配合独立复核；结论由 Reviewer 独立判定。固定对象：
基线 `713d3ac07078d93a1ff9f4dd5a391fb2719c770b`、实现提交 `213be8e90f234c97b31ffed93f98a4a9a7969bae`、最终提交 `a515bb0dd40e15ad4283bde262e021b6ac497338`。

---

## 1. 主库变更是否在授权范围内

### 事实（可复核）

主库 `xgpmsys` 在本地执行 `scripts/init_db.py` 后发生以下 schema/账号变更：

1. 新增表：`mcp_sync_batch`、`mcp_sync_item`（`Base.metadata.create_all`，`scripts/init_db.py:98`；表定义见 `source/app/models.py:271` 起；完整 DDL 见 `source/sql/schema.sql`）。
2. 新增角色：`mcp_reader`、`mcp_writer`（`source/app/constants.py`；`source/scripts/init_db.py:59-60`）。
3. 新增服务账号：`mcp_reader`、`mcp_writer`（密码由本地 `.env` 提供，未进入仓库）。
4. 新增配置项：`mcp_sync_enabled`（`source/scripts/init_db.py:85`）。

未变的业务数据（`evidence/db_boundary_snapshot.json`）：

| 项 | 基线值 | 交付后主库 |
| --- | ---: | ---: |
| project | 1 | 1 |
| project_module | 3 | 3 |
| function_point | 128 | 128 |
| work_order | 38 | 38 |
| mcp_sync_batch / mcp_sync_item | 不存在 | 0 / 0 |
| sys_role / sys_user | 4 / 4 | 6 / 6 |
| tables | 12 | 14 |

### 授权判断所需信息（不代作结论）

- 工单目标要求 MCP 身份认证、读写权限分离、受控幂等同步与证据保留；明确禁止的是「修改 xgPmSys 历史业务数据」「重构现有业务系统」，未出现单独的“主库 schema/账号变更批准书”。
- 本轮新增仅限上述 2 表、2 角色、2 服务账号、1 配置项，未修改任何既有表结构、未更新/删除历史项目/模块/功能点/工单行。
- **请 Reviewer 判定**：这些变更是否属于“实现 MCP 安全接入与受控同步所必需的本地实施内容”，或是否应要求补充独立 Owner 授权。

---

## 2. 写入开关是否真正形成双重保护

### 2.1 MCP 侧：关闭开关在发起 HTTP 前拒绝（有代码与测试）

- 配置加载：`source/mcp_server/config.py:58` 读取 `XGPMS_MCP_ENABLE_WRITE`，默认 `False`。
- 写工具：`source/mcp_server/server.py:334-347` 的 `sync_import` 固定调用 `api.request("write", "POST", "/api/mcp/sync/import", ...)`。
- 预检：
  - `source/mcp_server/api_client.py:109-110`：`request(kind="write")` 入口先调用 `_preflight_write()`；
  - `source/mcp_server/api_client.py:62-63`：`_login("write")` 也先调用 `_preflight_write()`；
  - `source/mcp_server/api_client.py:89-95`：`enable_write=False`、写用户名/密码为空、`write_username == read_username` 任一成立即抛 `PermissionDenied`；
  - 以上均发生在登录 POST `/api/auth/login` 和任何同步 HTTP 请求之前。
- 登录后角色二次检查：`source/mcp_server/api_client.py:85-87` 要求写入账号角色包含 `mcp_writer` 或 `admin`，否则清空 token 并拒绝。
- 读/写凭据独立：`source/mcp_server/api_client.py:34-41` 使用两个独立 `httpx.Client` 与会话；登录后清空 Cookie 并使用 Bearer，避免后端“Cookie 优先”覆盖身份。
- 测试：
  - `tests/test_mcp_security.py::test_mcp_write_preflight_guards`：覆盖关闭开关、读写账号相同、写密码为空三种拒绝，且用假 URL `127.0.0.1:8999` 验证未发起 HTTP（若发起会连接失败而不是 `PermissionDenied`）。
  - smoke 联调：第二个关闭写入开关的 MCP Server 调用 `sync_import` 被拒绝，审计 `status=denied`，隔离库数据未变化（`source/docs/mcp/evidence/mcp_smoke_result.json` 与 `mcp_smoke_unauth_audit.sanitized.jsonl`）。

### 2.2 REST 侧：角色与凭据隔离

- `source/app/routers/mcp.py:12-13`：预览允许 `mcp_reader/mcp_writer/manager`，导入仅允许 `mcp_writer`（`require_roles` 对 `admin` 自动放行）。
- `tests/test_mcp_sync.py::test_sync_permissions_conflicts_and_owner_acceptance_untouched` 验证：viewer 不能 preview/import；manager 可 preview 不能 import；mcp_reader 不能 import；mcp_writer 可 preview/import。
- 只读账号 `mcp_reader` 无 `mcp_writer` 角色，无法调用 `POST /api/mcp/sync/import`（403）。

### 2.3 必须披露的边界：不是“两端都检查开关”

- `XGPMS_MCP_ENABLE_WRITE` **只在 MCP Server 进程中检查，FastAPI 后端不读取该开关**。
- 因此，如果调用方绕过 MCP Server，直接用有效 `mcp_writer` 凭据调用 REST `POST /api/mcp/sync/import`，即使 MCP 的 `XGPMS_MCP_ENABLE_WRITE=0`，后端仍会按 `mcp_writer` 角色接受导入。
- 现有“双重保护”准确表述应为：**MCP 本地写入开关 + REST 角色/读写账号分离**；不是独立的进程间双开关。是否需要在 REST 侧也增加开关，请 Reviewer 判定（本次固定提交未改动）。

---

## 3. 幂等键与批次事务是否覆盖边界情况

### 3.1 规范化与幂等键（已实现）

`source/app/mcp_sync.py:99-132`：

1. 对每个 item 使用 `model_dump(mode="json", exclude_unset=True)`（仅显式提供字段参与）；
2. `project_code`、`module_code` 去空格并转大写；`function_code` 去空格（保留大小写）；`source` 去空格，`agent` 去空格（可空）；
3. items 按 `(project_code, module_code, function_code, canonical_json)` 排序，因此 item 顺序不影响幂等键；
4. 最终 `json.dumps({"source", "agent", "items"}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))` 取 SHA-256。

边界说明：

- 显式传 `null` 与省略字段产生的 canonical JSON 不同，会得到不同幂等键（这是当前 `exclude_unset=True` 的直接结果；未做“省略/null 归一”）。
- `evidence.sha256` 在落库时 `_evidence_dict` 会 `.lower()`（`app/mcp_sync.py:91`），但幂等键规范化使用原始 `model_dump` 值，未先 lower；大小写不同的 SHA 会得到不同幂等键。
- `function_code` 大小写敏感；`source`/`agent` 前后空格会被 trim。

### 3.2 重复请求与唯一约束

- `source/app/models.py:282`：`mcp_sync_batch.idempotency_key` 有数据库唯一约束。
- `source/app/mcp_sync.py:500-502`：导入开始时按幂等键查已有批次；命中则直接返回 `batch_to_dict(..., replayed=True)`，不写业务表、不建新批次/条目。
- **并发边界（未解决/未测试）**：当前是“先查后插”，未对幂等键加 `SELECT ... FOR UPDATE`、未先抢占插入幂等占位行。若两个完全相同的请求并发到达且同时通过第 500 行查询，只有一个能提交；另一个会在提交时因唯一约束抛 `IntegrityError`，进入 `except Exception: rollback(); raise`，向调用方返回 500，而不是回放原批次。**不会产生重复批次或重复功能点，但并发重复请求的响应不是幂等回放**；固定提交中没有并发测试。
- 既有测试（`tests/test_mcp_sync.py`）只覆盖串行重复请求与批次回放，不覆盖并发。

### 3.3 批次事务回滚范围

`source/app/mcp_sync.py:516-603`：

- 同一 SQLAlchemy Session 内依次：创建 `McpSyncBatch` → flush → 逐条插入/更新 `FunctionPoint` → flush → 写 `McpSyncItem` → `recalculate_project_progress`（只改 ORM 字段，内部不 commit）→ 最后 `db.commit()`；
- 遇到 `HTTPException` 或任意 `Exception` 均执行 `db.rollback()` 再抛出；
- 因此批次头、同步条目证据、功能点变更、项目进度在同一事务内，异常时一起回滚；
- 测试 `test_sync_permissions_conflicts_and_owner_acceptance_untouched` 验证冲突（409）时整批未写入、无残留批次；`test_mcp_sync.py` 未注入数据库提交中途故障来验证异常回滚路径（仅代码审查与冲突回滚测试覆盖）。

### 3.4 更新是否可能覆盖较新数据（未解决/未测试）

- `source/app/mcp_sync.py:333-403` 在 `plan_sync` 阶段读取当前 `FunctionPoint` 生成 `update_map`；
- `source/app/mcp_sync.py:558-566` 在导入阶段按主键重新 `db.get(FunctionPoint, id)` 后设置 `update_map` 中的字段，没有 revision/版本号、`updated_at` 比较或行锁（`with_for_update`）；
- 若在“预览/规划”和“导入提交”之间，或其他并发请求同时更新同一功能点，后提交者可能覆盖先提交者的字段（lost update）；
- 固定提交未实现乐观锁，也无并发更新测试。请 Reviewer 判定该风险是否构成阻断或记入未关闭问题。

---

## 4. 主库与隔离库测试边界

### 4.1 代码与配置证据

| 对象 | 证据 |
| --- | --- |
| pytest | `source/tests/conftest.py:14` 强制 `XGPMS_DATABASE_URL` 指向 `xgpmsys_test`；测试库不是主库 |
| 主库配置 | `evidence/db_boundary_snapshot.json` 的 `local_env_safe`：`XGPMS_DATABASE_URL` 指向 `xgpmsys`，`XGPMS_MCP_ENABLE_WRITE=0`，`XGPMS_API_BASE_URL=http://127.0.0.1:8000` |
| 隔离库 | `xgpmsys_mcp_it`；smoke 客户端通过 `--api-base-url http://127.0.0.1:8011` 访问绑定隔离库的临时 Uvicorn 进程 |
| smoke 脚本 | `source/scripts/mcp_smoke_client.py` 不自行连接数据库；只通过指定 API 地址调用，所有写入由该 API 的 `XGPMS_DATABASE_URL` 决定 |
| 8011 临时服务 | 已在交付前停止；快照 `port_8011_listening=false` |

### 4.2 交付后即时只读查询（快照）

来自 `evidence/db_boundary_snapshot.json`（`captured_at` 见文件）：

| 库 | 表数 | 项目 | 模块 | 功能点 | 工单 | 角色 | 用户 | mcp_sync_batch | mcp_sync_item |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `xgpmsys`（主库） | 14 | 1 | 3 | 128 | 38 | 6 | 6 | **0** | **0** |
| `xgpmsys_mcp_it`（隔离） | 14 | 1 | 3 | 129 | 1 | 6 | 6 | 2 | 2 |

### 4.3 证据强度边界

- 以上计数是**交付后**的一次只读快照；它证明主库当前同步批次为 0、隔离库有 smoke 写入。
- 历史联调当时的目标 API 为 `127.0.0.1:8011`（隔离库），有联调日志与 smoke 结果作证；但 Reviewer 若要求独立复现，可在隔离库 `xgpmsys_mcp_it` 外新建专用副本或重置隔离库后重跑 smoke（**不得对主库重跑 smoke**，脚本会写入测试功能点与测试工单）。
- `xgpmsys_test` 当前无表（测试库由测试夹具按需初始化/清理）；快照中为 `tables=0`，不是主库。

---

## 5. Agent 实测范围（不得扩大表述）

| 连接方式 | 是否实测 | 证据 | 准确表述 |
| --- | --- | --- | --- |
| 官方 MCP Python SDK stdio 客户端 | 是 | `source/docs/mcp/evidence/mcp_smoke_result.json`（`ok=true`，30 项断言，8 工具） | 真实 stdio MCP 协议客户端完成全工具发现与调用，包括隔离库写入、重复导入回放、拒绝写入与审计脱敏 |
| opencode 1.18.25（模型 `opencode/big-pickle`） | 是（仅只读工具） | `source/docs/mcp/evidence/real_agent_opencode_result.json`（4 个工具 completed）、`opencode_agent_audit.sanitized.jsonl`（5 条 ok） | 真实 LLM Agent 运行时成功连接并调用 `project_list`、`module_list`、`feature_get`、`workorder_list`；**未通过真实 Agent 调用 `sync_import`** |
| ZCode CLI 0.18.3 自有模型 | 否 | `source/docs/mcp/06-test-report.md` §6.3 | 已配置并识别 `.agents/mcp.json` 格式，但 headless 报 `Select a model before sending a message`，本机无可用编码套餐授权；**未完成 ZCode 模型调用，不能记为通过** |
| Gemini 自有模型 | 否 | 同上 | 本机 `GEMINI_API_KEY` 被 Google 判定无效（`API key not valid`）；**未完成 Gemini 模型调用，不能记为通过** |

---

## 6. 实施方主动披露清单（供 Reviewer 判定是否阻断）

1. **主库 schema/账号变更无单独书面审批**：2 表、2 角色、2 服务账号、1 配置项，历史业务数据未变；授权范围由 Reviewer 判定。
2. **写开关不是后端双保险**：`XGPMS_MCP_ENABLE_WRITE` 仅在 MCP Server 进程检查；拥有 `mcp_writer` 凭据可直接调用 REST 导入。
3. **并发重复导入**：唯一约束可防止重复批次，但并发竞争失败方可能返回 500 而非回放；无并发测试。
4. **更新并发覆盖**：同步更新无乐观锁/revision 校验，理论上可覆盖较新的并发修改。
5. **异常回滚路径未故障注入**：事务结构为单 Session 单 commit，但测试仅覆盖冲突回滚，未注入中途 DB 异常。
6. **ZCode / Gemini 自有模型未实测**：由官方 SDK 客户端 + opencode 真实 Agent 只读调用替代验证；真实 Agent 未调用写工具。
7. **交付材料中主库/隔离库边界**依赖脚本与环境配置 + 交付后快照；历史写入目标由 smoke 日志与启动命令佐证，无数据库审计插件级证明。