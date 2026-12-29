# 5. Agent 连接配置说明与示例

MCP Server 统一入口：

```text
程序：E:\workspace\xgPmSys\.venv\Scripts\python.exe
参数：E:\workspace\xgPmSys\mcp_server\server.py
传输：stdio
```

> 下列所有示例中的密码均为占位符 `REPLACE_WITH_...`；请从本机 `.env` 读取对应变量后填入 Agent 宿主的本地配置。含真实密码的本地配置文件（如 `.agents/mcp.json`、`logs/opencode.xgpmsys.mcp.json`）已加入 `.gitignore`，不得提交到 Git。

## 5.1 ZCode 配置

ZCode 支持标准 `mcpServers` 映射，可从项目 `.zcode/config.json` 或 fallback `.agents/mcp.json` 读取。最小示例（占位符）：

```json
{
  "mcpServers": {
    "xgpmsys": {
      "command": "E:\\workspace\\xgPmSys\\.venv\\Scripts\\python.exe",
      "args": ["E:\\workspace\\xgPmSys\\mcp_server\\server.py"],
      "env": {
        "XGPMS_API_BASE_URL": "http://127.0.0.1:8000",
        "XGPMS_MCP_READ_USERNAME": "mcp_reader",
        "XGPMS_MCP_READ_PASSWORD": "REPLACE_WITH_XGPMS_MCP_READ_PASSWORD",
        "XGPMS_MCP_WRITE_USERNAME": "mcp_writer",
        "XGPMS_MCP_WRITE_PASSWORD": "REPLACE_WITH_XGPMS_MCP_WRITE_PASSWORD",
        "XGPMS_MCP_ENABLE_WRITE": "0",
        "XGPMS_MCP_CLIENT_ID": "zcode-local-agent",
        "XGPMS_MCP_AUDIT_LOG": "E:\\workspace\\xgPmSys\\logs\\mcp_zcode_audit.jsonl"
      }
    }
  }
}
```

要点：

- 建议只读使用时设 `XGPMS_MCP_ENABLE_WRITE=0`；需要导入时再改 `1` 并重启 ZCode/重新加载 MCP；
- 同机联调时本项目创建过 `.agents/mcp.json`（指向隔离 API `8011`、写入开启），该文件仅在本地有效且被忽略；
- 本机实测限制：ZCode CLI 0.18.3 已能读取该格式配置，但 headless 模式在本机因没有可用模型选择（`Select a model before sending a message`）和编码套餐授权，未完成 ZCode 自有模型调用；见测试报告第 5 节披露。

## 5.2 opencode 配置（本轮真实 Agent 联调已验证）

`opencode` 1.18.25 使用项目配置或 `OPENCODE_CONFIG` 指向的 JSON。示例：

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "xgpmsys": {
      "type": "local",
      "command": [
        "E:\\workspace\\xgPmSys\\.venv\\Scripts\\python.exe",
        "E:\\workspace\\xgPmSys\\mcp_server\\server.py"
      ],
      "environment": {
        "XGPMS_API_BASE_URL": "http://127.0.0.1:8000",
        "XGPMS_MCP_READ_USERNAME": "mcp_reader",
        "XGPMS_MCP_READ_PASSWORD": "REPLACE_WITH_XGPMS_MCP_READ_PASSWORD",
        "XGPMS_MCP_WRITE_USERNAME": "mcp_writer",
        "XGPMS_MCP_WRITE_PASSWORD": "REPLACE_WITH_XGPMS_MCP_WRITE_PASSWORD",
        "XGPMS_MCP_ENABLE_WRITE": "0",
        "XGPMS_MCP_CLIENT_ID": "opencode-local-agent",
        "XGPMS_MCP_AUDIT_LOG": "E:\\workspace\\xgPmSys\\logs\\mcp_opencode_audit.jsonl"
      },
      "enabled": true
    }
  }
}
```

本机设置 `OPENCODE_CONFIG` 指向该文件后，`opencode mcp list` 应显示：

```text
✓ xgpmsys connected
```

本轮真实联调使用的模型为 `opencode/big-pickle`，示例命令：

```powershell
$env:OPENCODE_CONFIG = "E:\workspace\xgPmSys\logs\opencode.xgpmsys.mcp.json"
opencode run --model "opencode/big-pickle" --auto `
  "仅调用 xgpmsys MCP 工具查询项目列表与功能点 M-303，不要修改数据"
```

实际结果见 `evidence/real_agent_opencode_result.json`。

完整示例文件：[`examples/opencode-mcp.example.json`](examples/opencode-mcp.example.json)。

## 5.3 Gemini / 其他 MCP 客户端

Gemini 侧需要使用支持 MCP 的宿主/客户端（如 Gemini CLI 或 opencode 的 Google provider），将 MCP Server 配置为本地 stdio 进程，参数同上：

- command：`E:\workspace\xgPmSys\.venv\Scripts\python.exe`
- args：`["E:\workspace\xgPmSys\mcp_server\server.py"]`
- env：`XGPMS_API_BASE_URL`、读写账号与密码、`XGPMS_MCP_ENABLE_WRITE`、`XGPMS_MCP_CLIENT_ID`、`XGPMS_MCP_AUDIT_LOG`

注意：

- 若使用 opencode 的 Google provider，其环境变量名通常为 `GOOGLE_GENERATIVE_AI_API_KEY`；本机现有 `GEMINI_API_KEY` 被 Google 上游判定无效，因此本轮未完成 Gemini 模型调用；
- 通用原则：任何 MCP Host 均通过子进程 stdin/stdout 与 MCP Server 通信；不要把服务暴露为公网 HTTP/SSE。

## 5.4 Agent 使用建议

1. 只读查询优先：`project_list` → `module_list` → `feature_list` / `feature_get`，工单用 `workorder_list` / `workorder_get`；
2. 同步前必须先调用 `sync_preview`，检查 `summary.conflict=0` 后再调用 `sync_import`；
3. 不要伪造 Owner 验收结论：同步不能传 `owner_confirmed` / `owner_acceptance_*` / `evaluation_status=已验收`；
4. 导入请求保持 `source`、`agent` 和 `items` 稳定以获得幂等回放；需要产生新批次时再修改 `source`、`agent` 或内容；
5. 查看审计日志（脱敏后）可确认调用记录与拒绝记录：`logs/mcp_audit.jsonl`（或按 `XGPMS_MCP_AUDIT_LOG` 配置）。