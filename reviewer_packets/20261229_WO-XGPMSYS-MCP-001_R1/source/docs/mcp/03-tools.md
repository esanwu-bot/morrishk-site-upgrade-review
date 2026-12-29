# 3. MCP 工具说明

MCP Server 名称：`xgPmSys`；传输：`stdio`；协议版本：`2025-11-25`；SDK：`mcp==1.30.0`（`requirements.txt` 约束 `mcp>=1.9,<2`）。

工具名称精确如下（共 8 个），**不提供任意 SQL、任意文件读写、任意代码执行、Owner 验收修改或自动创建业务开发工单工具**。

| 工具 | 模式 | 底层 REST | 权限/前置条件 |
| --- | --- | --- | --- |
| `project_list` | 只读 | `GET /api/projects` | `mcp_reader` 登录 |
| `module_list` | 只读 | `GET /api/projects/{id}/modules`（不传 `project_id` 时逐项目汇总） | `mcp_reader` |
| `feature_list` | 只读 | `GET /api/function-points` | `mcp_reader` |
| `feature_get` | 只读 | `GET /api/function-points/{id}` 或列表精确匹配编号 | `mcp_reader` |
| `workorder_list` | 只读 | `GET /api/work-orders` | `mcp_reader` |
| `workorder_get` | 只读 | `GET /api/work-orders/{id}` 或列表精确匹配工单号 | `mcp_reader` |
| `sync_preview` | 只读（不写库） | `POST /api/mcp/sync/preview` | `mcp_reader`；REST 允许 `mcp_reader/mcp_writer/manager/admin` |
| `sync_import` | 写入 | `POST /api/mcp/sync/import` | MCP 侧 `XGPMS_MCP_ENABLE_WRITE=1`、写入账号≠只读账号、写入账号角色含 `mcp_writer` 或 `admin`；REST 侧角色 `mcp_writer/admin` 且 `system_config.mcp_sync_enabled` 开启，否则 403 |

---

## 3.1 `project_list`

- 参数：无。
- 返回：项目列表（含项目编号、名称、状态、进度、模块数、功能点数、工单数等；由 REST `/api/projects` 返回）。
- 典型调用：`project_list()`

## 3.2 `module_list`

- 参数：
  - `project_id: int | null`（可选，正整数；不传时汇总所有项目模块）
- 返回：`{items: [...], total: N}`；传 `project_id` 时返回该项目模块列表。
- 校验：`project_id < 1` 抛 `ValueError`。

## 3.3 `feature_list`

- 参数：
  - `project_id: int | null`
  - `module_id: int | null`
  - `status: str | null`（`未实现/开发中/待测试/已实现/已验收/暂停`）
  - `priority: str | null`（`P0–P3`）
  - `in_contract: str | null`（`true/false/unknown`）
  - `keyword: str | null`
  - `limit: int = 200`
  - `offset: int = 0`
- 返回：功能点分页列表；仅传递非空参数给 REST。

## 3.4 `feature_get`

- 参数（二选一）：
  - `function_point_id: int | null`
  - `function_code: str | null`，可搭配 `project_id: int | null`
- 行为：
  - 提供 ID：直接调用详情接口；`<1` 报错；
  - 仅提供编号：先按关键字查询（`limit=1000`），再按 `function_code == 编号` 精确过滤；无匹配报错；匹配多个项目时报错并要求提供 `project_id` 或改用 ID。
- 返回：功能点详情（含关联工单摘要）。

## 3.5 `workorder_list`

- 参数：
  - `project_id`、`module_id`（int）
  - `status`（待处理/进行中/待审核/待验收/已完成/阻塞/取消）
  - `type`（开发/修复/优化/测试/部署）
  - `priority`（P0–P3）
  - `owner_acceptance_status`（NOT_SUBMITTED/PENDING/OWNER_ACCEPTED/OWNER_ACCEPTED_WITH_DISCLOSURE/OWNER_REJECTED）
  - `function_id`（int）
  - `keyword`、`limit=100`、`offset=0`
- 返回：工单分页列表（含 Owner 验收状态字段，只读）。

## 3.6 `workorder_get`

- 参数（二选一）：
  - `work_order_id: int | null`
  - `work_order_no: str | null`（精确匹配 `WO-YYYYMMDD-0001`）
- 行为：按 ID 直接查询；按编号时先 `keyword` 搜索（`limit=500`）再精确匹配 `work_order_no`，未找到报错。
- 返回：工单详情（关联功能点、处理日志、附件记录）。

## 3.7 `sync_preview`

- 输入：`McpSyncRequest` 对象（见下）。
- 行为：只读调用 `POST /api/mcp/sync/preview`；不写业务表、批次表、证据表。
- 返回：`preview=true`、`source`、`agent`、`idempotency_key`、`summary{total,insert,update,skip,conflict}`、`items[]`（含 `action`、`changes`、`conflict_reason`）。

### 同步 payload 字段

```json
{
  "source": "string（必填，非空）",
  "agent": "string（可选）",
  "items": [
    {
      "entity": "function_point",
      "project_code": "必须已存在",
      "module_code": "必须已存在且属于该项目",
      "function_code": "项目内匹配键；新增时作为新编号",
      "name": "可选",
      "description": "可选",
      "priority": "可选 P0/P1/P2/P3",
      "source_status": "可选，原始状态文本",
      "evaluation_status": "可选：未实现/开发中/待测试/已实现/暂停（禁止已验收）",
      "acceptance_criteria": "可选",
      "current_version": "可选",
      "in_contract": "可选 bool",
      "source_file": "可选",
      "source_section": "可选",
      "remarks": "可选",
      "evidence": {
        "url": "可选",
        "sha256": "可选",
        "note": "可选",
        "captured_at": "可选"
      }
    }
  ]
}
```

- `extra="forbid"`：`owner_confirmed`、`owner_acceptance_status`、`owner_accepted_at` 等字段会被 422 拒绝；
- `source` 只有空白时 REST 返回 400；
- 请求中重复功能点定位、项目/模块不存在、`evaluation_status="已验收"` 均为 `conflict`；
- 更新仅修改请求显式给出的字段；不触碰 `owner_confirmed`；
- 完整示例见 [`examples/sync-payload.example.json`](examples/sync-payload.example.json)。

## 3.8 `sync_import`

- 输入：与 `sync_preview` 相同的 `McpSyncRequest`。
- 前置条件（MCP 侧）：`XGPMS_MCP_ENABLE_WRITE=1`；写入用户名与只读用户名不同；写入密码非空；登录后角色含 `mcp_writer`/`admin`。
- 前置条件（REST 后端）：`system_config.mcp_sync_enabled` 为开启值（`1/true/yes/on`）；关闭、缺失或非法值返回 403 `MCP 同步写入未启用：system_config.mcp_sync_enabled 未开启`，即使持有有效 `mcp_writer`/`admin` 凭据直接调用 REST 也会被拒绝。
- 行为：
  - 相同幂等键（`SHA-256(source + agent + 规范化 items)`）已存在 → 直接返回原批次，`replayed=true`，不新增/不重复写入；
  - 并发相同幂等键：只有一个批次事务成功，竞争失败方由全局 `IntegrityError` 处理器返回 409，整批回滚，不产生重复数据；失败方不回放原批次，可重试查询/导入获得回放；
  - 无变化但来源/证据不同 → `skip`，记录新批次来源与证据；
  - 任一冲突 → REST 返回 409，整批不写入；
  - 成功 → 批次 + 条目证据 + 功能点更新在同一事务提交，然后重算项目进度。
  - 并发更新限制：当前无 revision/乐观锁或行锁，按单写入方、本地受控使用；允许多写入方前需另行设计并发更新保护。
- 返回：`preview=false`、`batch_no`、`idempotency_key`、`source`、`agent`、`client_id`、`operator_name`、`replayed`、`summary`、`items`、`created_at`。

## 3.9 错误信息约定

- MCP 工具异常会以 `Error executing tool <tool>: <message>` 形式返回给 Agent；
- 常见消息：
  - `MCP 写入工具未授权：XGPMS_MCP_ENABLE_WRITE 未启用`
  - `MCP 同步写入未启用：system_config.mcp_sync_enabled 未开启`（REST 返回 HTTP 403）
  - `MCP 读写凭据未分离：写入账号不能与只读账号相同`
  - `MCP 写入账号缺少 mcp_writer 权限（当前角色：[...]）`
  - `REST API 返回错误（HTTP 409）：{...冲突详情...}`
  - `必须提供 function_point_id 或 function_code` / `必须提供 work_order_id 或 work_order_no`

## 3.10 调用示例（MCP 客户端视角）

```json
{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}
```

工具调用参数示例：

```json
{"name":"feature_get","arguments":{"function_code":"M-303"}}
```

```json
{"name":"sync_preview","arguments":{"payload":{"source":"manual-sync","agent":"demo-agent","items":[{"entity":"function_point","project_code":"MORRISHK_DSBIT","module_code":"MORRISHK_SITE","function_code":"MCP-EXAMPLE-001","name":"示例功能点","evaluation_status":"待测试"}]}}}
```

> 注意：实际 MCP 工具参数结构由 SDK 根据 `sync_preview(payload: McpSyncRequest)` 生成，参数名为 `payload`；请以 `tools/list` 返回的 `inputSchema` 为准。
