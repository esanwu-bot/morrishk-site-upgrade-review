# 2. xgPmSys MCP 架构设计

## 2.1 总体架构

```text
┌────────────────────┐
│ Agent 运行时        │  ZCode / Gemini / opencode 等（MCP Client / Host）
└─────────┬──────────┘
          │ MCP over stdio（JSON-RPC）
┌─────────▼──────────┐
│ xgPmSys MCP Server │  mcp_server/server.py（FastMCP 1.30.0 / mcp>=1.9,<2）
│  - 8 个固定工具     │
│  - 本地脱敏审计      │
│  - 读写凭据分离      │
│  - 写入开关预检      │
└─────────┬──────────┘
          │ HTTPS 本地回环 HTTP（httpx）
┌─────────▼──────────┐
│ xgPmSys REST API   │  FastAPI
│  - 鉴权 / 角色      │
│  - 参数校验         │
│  - 事务 / 回滚      │
│  - 幂等 / 证据      │
└─────────┬──────────┘
          │ SQLAlchemy / PyMySQL
┌─────────▼──────────┐
│ MySQL 5.7 xgpmsys  │  业务表 + mcp_sync_batch + mcp_sync_item
└────────────────────┘
```

**硬约束**：MCP Server 不导入数据库驱动、不读取数据库连接串、不直接操作 MySQL；所有业务读写都经 REST API。

## 2.2 组件职责

| 组件 | 文件 | 职责 |
| --- | --- | --- |
| MCP Server | `mcp_server/server.py` | 暴露 8 个工具；统一审计包装 `_run_tool`；启动时读配置、禁止向 stdout 打印日志 |
| 配置 | `mcp_server/config.py` | 从环境变量/.env 读取配置；校验 API Base URL 仅允许 `127.0.0.1` / `localhost` / `::1` |
| API 客户端 | `mcp_server/api_client.py` | 读/写两个独立 `httpx.Client` 与会话；登录后清空 Cookie 并只用 Bearer；写操作前预检开关/账号/读写分离；401 自动重新登录一次；403 转为 `PermissionDenied` |
| 审计 | `mcp_server/audit.py` | 本地 JSONL，记录 `ts/request_id/client_id/tool/mode/status/duration_ms/params/error`；敏感键脱敏、URL 查询串遮蔽、错误文本中密码/token 等脱敏、长字符串截断 |
| 同步服务 | `app/mcp_sync.py` | 只读规划 `plan_sync`、幂等键计算、冲突检测、事务导入 `import_sync`、批次回放、证据保存、项目进度重算 |
| 同步路由 | `app/routers/mcp.py` | `POST /api/mcp/sync/preview`、`POST /api/mcp/sync/import`；分别绑定角色依赖；导入路由额外执行后端 `system_config.mcp_sync_enabled` 门禁 |
| 数据模型 | `app/models.py`、`app/schemas.py` | `McpSyncBatch`、`McpSyncItem` ORM；`McpSyncRequest` / `McpSyncItem` / `McpSyncEvidence` Pydantic 模型，`extra="forbid"` |

## 2.3 认证与权限设计

### 2.3.1 身份认证

- MCP Server 分别使用只读服务账号（`mcp_reader`）与写入服务账号（`mcp_writer`）调用 `/api/auth/login` 获取 Bearer Token；
- 读/写使用独立 `httpx.Client` 和独立 Cookie 容器，避免后端“Cookie 优先”造成身份串用；
- 登录响应返回后显式清空 Cookie，统一使用 `Authorization: Bearer`；
- 每次导入请求附带 `X-MCP-Client-Id`（来自 `XGPMS_MCP_CLIENT_ID`）与 `X-MCP-Tool`，批次记录 `client_id` 作为来源审计。

### 2.3.2 读写权限分离

| 能力 | 允许角色 | MCP 侧附加条件 |
| --- | --- | --- |
| 只读查询（项目/模块/功能点/工单） | 任意已登录账号 | 使用 `mcp_reader` 凭据 |
| `sync_preview` | `mcp_reader`、`mcp_writer`、`manager`、`admin` | 使用只读凭据调用 |
| `sync_import` | `mcp_writer`、`admin` | 双重保护：MCP 侧 `XGPMS_MCP_ENABLE_WRITE=1`、读写账号分离、写凭据非空且含 `mcp_writer`/`admin`；REST 后端独立检查 `system_config.mcp_sync_enabled` 为开启，否则 403 |

写入预检在发起 HTTP 请求前由 MCP 完成；即使调用方绕过 MCP Server 直接携带有效 `mcp_writer`/`admin` 凭据请求 REST，后端仍会检查 `mcp_sync_enabled`（缺失或非 `1/true/yes/on` 均 fail-closed，返回 403）。MCP 预检失败记录 `status=denied` 并直接抛错，不调用 REST API。

### 2.3.3 网络边界

- `XGPMS_API_BASE_URL` 仅允许 loopback 地址，配置非回环地址时 MCP Server 启动即失败；
- MCP Server 使用 stdio 传输，不监听端口；不得无保护暴露到公网；
- REST API 默认绑定 `127.0.0.1`。

## 2.4 同步接口设计

### 2.4.1 请求模型

`McpSyncRequest`：

- `source`（必填，非空字符串）
- `agent`（可选）
- `items`（1–500 条 `McpSyncItem`）

`McpSyncItem` 仅允许：

`entity`（仅 `function_point`）、`project_code`、`module_code`、`function_code`、可选 `name`、`description`、`priority`、`source_status`、`evaluation_status`、`acceptance_criteria`、`current_version`、`in_contract`、`source_file`、`source_section`、`remarks`、`evidence`。

`extra="forbid"`：传入 `owner_confirmed`、`owner_acceptance_status`、`owner_accepted_at` 等未知字段直接返回 422，无法通过同步修改 Owner 结论。

`evaluation_status` 允许值：`未实现` / `开发中` / `待测试` / `已实现` / `暂停`；显式传入 `已验收` 在预览阶段记为 `conflict`，导入返回 409。

### 2.4.2 预览：`POST /api/mcp/sync/preview`

- 只读：不写业务表、不写批次/条目表、不刷新任何时间戳；
- 先校验项目/模块/功能点定位及字段合法性；
- 返回：

```json
{
  "preview": true,
  "source": "…",
  "agent": "…",
  "idempotency_key": "…",
  "summary": {"total": 1, "insert": 0, "update": 0, "skip": 0, "conflict": 0},
  "items": [
    {"index": 0, "entity": "function_point", "project_code": "…", "module_code": "…", "function_code": "…", "action": "insert|update|skip|conflict", "function_point_id": null, "changes": {}, "conflict_reason": null}
  ]
}
```

### 2.4.3 导入：`POST /api/mcp/sync/import`

1. 后端先检查 `system_config.mcp_sync_enabled`；未开启或配置缺失返回 403，不进入后续写入流程；
2. 计算幂等键：`SHA-256(source + "\n" + agent + "\n" + canonical_json(items))`，其中 `items` 按规范化 JSON 排序，`source` 去空格；`source` 为空返回 400；
3. 查 `mcp_sync_batch.idempotency_key`：存在则直接返回原批次 `replayed=true`，不新增批次/证据，不再次写业务表；
4. 重新规划 `plan_sync`；若 `conflict > 0`，返回 HTTP 409，`detail` 包含 `message`、`summary`、`conflicts`，不写任何数据；
5. 创建批次 → 逐条插入/更新 `function_point`（跳过则不改）→ 写 `mcp_sync_item`（含前后快照与证据字段）→ 重算受影响项目进度 → 单事务 `commit()`；
6. 任一条目异常或 HTTPException：`rollback()` 整批回滚；
7. 并发相同幂等键：唯一约束竞争失败方由全局 `IntegrityError` 处理器返回 HTTP 409（不返回 500），整批回滚，不产生重复批次；失败方不会回放成功方批次，调用方可重试读取原批次；
8. 返回：`preview=false`、`batch_no`、`idempotency_key`、`source`、`agent`、`client_id`、`operator_name`、`replayed`、`summary`、`items`、`created_at`。

内容无变化但来源/证据不同：`action=skip`，仍按新请求幂等键创建批次并保留来源与证据，不改动业务字段。

### 2.4.4 匹配与定位规则

- 项目按 `project.code`，模块按 `(project_id, module.code)`，功能点按 `(project_id, function_code)` 匹配；
- 项目或模块不存在：冲突；
- 同一请求中重复功能点定位：冲突；
- 更新只处理请求中显式提供的字段；
- 新增功能点强制 `owner_confirmed=False`、`status/evaluation_status` 按请求校验、`sort_order` 自动排在模块末尾。

### 2.4.5 Owner 验收隔离

- 同步不修改工单表任何字段，包括 `owner_acceptance_status`、`owner_accepted_at`；
- 同步不修改 `function_point.owner_confirmed`；
- 同步禁止 `evaluation_status="已验收"`；
- 预览/导入不会自动创建工单。

## 2.5 审计与日志

- MCP Server 侧：本地 JSONL，路径由 `XGPMS_MCP_AUDIT_LOG` 指定（默认 `logs/mcp_audit.jsonl`）；
- 字段：时间戳、请求 ID、客户端 ID、工具名、读/写模式、状态（`ok`/`denied`/`error`）、耗时、参数摘要、错误；
- 脱敏规则：
  - 键名命中 `password/passwd/pwd/token/secret/authorization/cookie/credential/api_key/private_key/access_key` → `***`；
  - URL 字段查询串整体替换为 `?[REDACTED]`；
  - 错误文本中的 `password=…` 等键值对遮蔽，任意 `?…` 查询串遮蔽；
  - 字符串超过 600 字符截断；数组超过 80 项截断；对象深度超过 8 截断；
  - 同步导入的审计参数只记录 `source`、`agent`、条数与条目前 50 项的定位字段，不记录完整 payload；
- 审计写入失败只输出到 stderr，绝不污染 MCP stdout 协议流；
- 服务端侧：导入批次与条目表持久化来源、评估状态、证据与前后快照。

## 2.6 错误与状态码

| 场景 | REST 返回 | MCP 表现 |
| --- | --- | --- |
| 未登录/Token 失效 | 401 | API 客户端重新登录一次后重试 |
| 角色不足 | 403 | 抛 `PermissionDenied`，审计 `denied` |
| 请求模型非法（含携带 Owner 字段） | 422 | 工具抛校验错误，审计 `error` |
| `source` 空白 | 400 | 工具报错，审计 `error` |
| 同步冲突 / 设置 `已验收` | 409 | 工具报错，整批未写入，审计 `error` |
| 并发相同幂等键竞争失败 | 409（全局 `IntegrityError` 处理） | 工具报错，不重复写入；不会返回 500，也不回放原批次 |
| 后端 `mcp_sync_enabled` 未开启/缺失 | 403 | 工具报错，整批未写入；即使持有有效 `mcp_writer` 凭据直连 REST 也被拒绝 |
| MCP 写入开关关闭/读写未分离 | 未发起 HTTP | 抛 `PermissionDenied`，审计 `denied` |
| 非回环 API 地址 | 启动失败 | 进程启动即报错，不提供服务 |

## 2.7 与现有系统的关系

- 未改动 Morrishk、Ds Bit 的任何源码或数据库；
- 未改动 xgPmSys 既有业务路由的鉴权实现 `app/deps.py`；
- 仅新增 MCP 同步路由、模型、服务、角色/账号、两张审计表、独立 `mcp_server/` 包与测试；
- `scripts/init_db.py` 幂等扩展，可安全在已有主库执行（只新增 MCP 表/角色/账号/配置，不动历史业务数据）；新建数据库时 `mcp_sync_enabled` 默认写入 `false`，需显式开启；
- **主库授权记录说明（R1 更正）**：此前交付在主库 `xgpmsys` 新增 2 表、2 角色、2 服务账号和 `mcp_sync_enabled` 配置；在 `WO-XGPMSYS-MCP-001` 已见授权文字中**没有单独明确列出的主库 schema/服务账号变更批准记录**。该事项保留为 Owner 授权范围判断，不视为已获单独批准，也不由实施方或 Reviewer 补签；本轮不新增或修改主库数据。

## 2.8 已知限制与后续建议

1. 仅实现 stdio 传输，适合本机 Agent；未提供公网/远程传输（符合工单安全边界）。
2. 同步范围仅 `function_point`，不含项目、模块、工单创建（符合工单边界）。
3. 每个 MCP Server 进程内读/写 Token 各自缓存，401 时自动重登一次；无外部会话存储。
4. 审计日志为本地文件，不提供集中日志采集与轮转；生产化需另行设计（本工单禁止生产部署）。
5. 幂等键只由 `source + agent + canonical(items)` 决定：相同内容与来源返回原批次，即使服务器状态已变化也不重新应用；调用方需变更 `source`/`agent` 或内容才能生成新批次（符合“重复导入不产生重复数据”的要求）。
6. **并发写入限制（F-04，保留披露）**：更新规划与提交之间没有 revision/乐观锁或 `SELECT ... FOR UPDATE` 行锁保护；当前仅支持单写入方、本地受控使用，不保证多个 Agent/多个写入方并发更新同一功能点时保留最新值。并发相同幂等键导入不会产生重复批次，但竞争失败方返回 409 且不能回放原批次；在允许多写入方并发前需另行设计并测试并发更新保护。
