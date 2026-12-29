"""xgPmSys MCP Server（stdio）。

启动方式：
    E:\\workspace\\xgPmSys\\.venv\\Scripts\\python.exe E:\\workspace\\xgPmSys\\mcp_server\\server.py

协议：Zcode / Gemini 等 Agent -> MCP Server (stdio) -> xgPmSys REST API -> MySQL
MCP Server 不直接连接或操作 MySQL；只通过 REST API 完成鉴权、校验、事务和写入。
"""
from __future__ import annotations

import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mcp.server.fastmcp import FastMCP  # noqa: E402

from app.schemas import McpSyncRequest  # noqa: E402
from mcp_server.api_client import PermissionDenied, XgPmApiClient  # noqa: E402
from mcp_server.audit import AuditLogger  # noqa: E402
from mcp_server.config import McpSettings  # noqa: E402

settings = McpSettings.from_env()
api = XgPmApiClient(settings)
audit = AuditLogger(settings.audit_log_path, settings.client_id)

mcp = FastMCP(
    "xgPmSys",
    instructions=(
        "贤戈项目管理系统 xgPmSys 的受控 MCP 接入。只读工具查询项目/模块/功能点/工单；"
        "同步工具仅做受控预览与幂等导入。所有工具通过 xgPmSys REST API 访问数据，"
        "不提供任意 SQL、任意文件读写、代码执行、Owner 验收状态修改或自动创建业务开发工单。"
    ),
    log_level="WARNING",
)


async def _run_tool(tool: str, mode: str, params: dict, func):
    request_id = uuid.uuid4().hex[:16]
    started = time.perf_counter()
    try:
        result = func()
        audit.log(
            tool=tool,
            mode=mode,
            params=params,
            status="ok",
            request_id=request_id,
            duration_ms=(time.perf_counter() - started) * 1000,
        )
        return result
    except PermissionDenied as exc:
        audit.log(
            tool=tool,
            mode=mode,
            params=params,
            status="denied",
            request_id=request_id,
            duration_ms=(time.perf_counter() - started) * 1000,
            error=str(exc),
        )
        raise
    except Exception as exc:
        audit.log(
            tool=tool,
            mode=mode,
            params=params,
            status="error",
            request_id=request_id,
            duration_ms=(time.perf_counter() - started) * 1000,
            error=str(exc),
        )
        raise


def _sync_audit_summary(payload: McpSyncRequest) -> dict:
    return {
        "source": payload.source,
        "agent": payload.agent,
        "item_count": len(payload.items),
        "items": [
            {
                "project_code": i.project_code,
                "module_code": i.module_code,
                "function_code": i.function_code,
            }
            for i in payload.items[:50]
        ],
    }


@mcp.tool(description="查询项目列表（只读）。返回项目编号、名称、状态、进度、模块数、功能点数与工单数。")
async def project_list() -> dict:
    return await _run_tool(
        "project_list",
        "read",
        {},
        lambda: api.request("read", "GET", "/api/projects", tool="project_list"),
    )


@mcp.tool(description="查询模块列表（只读）。可选 project_id；不传时汇总所有项目的模块。")
async def module_list(project_id: int | None = None) -> dict:
    if project_id is not None and project_id < 1:
        raise ValueError("project_id 必须为正整数")

    def fetch():
        if project_id is not None:
            return api.request(
                "read", "GET", f"/api/projects/{project_id}/modules", tool="module_list"
            )
        projects = api.request("read", "GET", "/api/projects", tool="module_list").get("items", [])
        items = []
        for project in projects:
            data = api.request(
                "read", "GET", f"/api/projects/{project['id']}/modules", tool="module_list"
            )
            items.extend(data.get("items", []))
        return {"items": items, "total": len(items)}

    return await _run_tool("module_list", "read", {"project_id": project_id}, fetch)


@mcp.tool(
    description=(
        "查询功能点列表（只读）。支持 project_id、module_id、status、priority、"
        "in_contract(true/false/unknown)、keyword、limit、offset 过滤。"
    )
)
async def feature_list(
    project_id: int | None = None,
    module_id: int | None = None,
    status: str | None = None,
    priority: str | None = None,
    in_contract: str | None = None,
    keyword: str | None = None,
    limit: int = 200,
    offset: int = 0,
) -> dict:
    params = {
        k: v
        for k, v in {
            "project_id": project_id,
            "module_id": module_id,
            "status": status,
            "priority": priority,
            "in_contract": in_contract,
            "keyword": keyword,
            "limit": limit,
            "offset": offset,
        }.items()
        if v is not None
    }
    return await _run_tool(
        "feature_list",
        "read",
        params,
        lambda: api.request(
            "read", "GET", "/api/function-points", params=params, tool="feature_list"
        ),
    )


@mcp.tool(
    description=(
        "查询功能点详情（只读）。提供 function_point_id，或提供 function_code（可搭配 project_id 精确匹配）。"
        "详情包含关联工单摘要。"
    )
)
async def feature_get(
    function_point_id: int | None = None,
    function_code: str | None = None,
    project_id: int | None = None,
) -> dict:
    audit_params = {
        "function_point_id": function_point_id,
        "function_code": function_code,
        "project_id": project_id,
    }
    if function_point_id is None and not (function_code and function_code.strip()):
        raise ValueError("必须提供 function_point_id 或 function_code")

    def fetch():
        if function_point_id is not None:
            if function_point_id < 1:
                raise ValueError("function_point_id 必须为正整数")
            return api.request(
                "read",
                "GET",
                f"/api/function-points/{function_point_id}",
                tool="feature_get",
            )
        code = function_code.strip()
        params = {"keyword": code, "limit": 1000}
        if project_id is not None:
            params["project_id"] = project_id
        data = api.request(
            "read", "GET", "/api/function-points", params=params, tool="feature_get"
        )
        matches = [
            item
            for item in data.get("items", [])
            if item.get("function_code") == code and (project_id is None or item.get("project_id") == project_id)
        ]
        if not matches:
            raise ValueError(f"未找到功能点：{code}")
        if len(matches) > 1:
            raise ValueError(f"功能编号 {code} 匹配到多个项目，请提供 project_id 或改用 function_point_id")
        fp_id = matches[0]["id"]
        return api.request(
            "read", "GET", f"/api/function-points/{fp_id}", tool="feature_get"
        )

    return await _run_tool("feature_get", "read", audit_params, fetch)


@mcp.tool(
    description=(
        "查询工单列表（只读）。支持 project_id、module_id、status、type、priority、"
        "owner_acceptance_status、function_id、keyword、limit、offset 过滤。"
    )
)
async def workorder_list(
    project_id: int | None = None,
    module_id: int | None = None,
    status: str | None = None,
    type: str | None = None,
    priority: str | None = None,
    owner_acceptance_status: str | None = None,
    function_id: int | None = None,
    keyword: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> dict:
    params = {
        k: v
        for k, v in {
            "project_id": project_id,
            "module_id": module_id,
            "status": status,
            "type": type,
            "priority": priority,
            "owner_acceptance_status": owner_acceptance_status,
            "function_id": function_id,
            "keyword": keyword,
            "limit": limit,
            "offset": offset,
        }.items()
        if v is not None
    }
    return await _run_tool(
        "workorder_list",
        "read",
        params,
        lambda: api.request(
            "read", "GET", "/api/work-orders", params=params, tool="workorder_list"
        ),
    )


@mcp.tool(
    description=(
        "查询工单详情（只读）。提供 work_order_id，或提供 work_order_no 精确查询；"
        "详情包含关联功能点、处理日志与附件记录。"
    )
)
async def workorder_get(
    work_order_id: int | None = None,
    work_order_no: str | None = None,
) -> dict:
    audit_params = {"work_order_id": work_order_id, "work_order_no": work_order_no}
    if work_order_id is None and not (work_order_no and work_order_no.strip()):
        raise ValueError("必须提供 work_order_id 或 work_order_no")

    def fetch():
        if work_order_id is not None:
            if work_order_id < 1:
                raise ValueError("work_order_id 必须为正整数")
            return api.request(
                "read", "GET", f"/api/work-orders/{work_order_id}", tool="workorder_get"
            )
        no = work_order_no.strip()
        data = api.request(
            "read",
            "GET",
            "/api/work-orders",
            params={"keyword": no, "limit": 500},
            tool="workorder_get",
        )
        matches = [item for item in data.get("items", []) if item.get("work_order_no") == no]
        if not matches:
            raise ValueError(f"未找到工单：{no}")
        return api.request(
            "read", "GET", f"/api/work-orders/{matches[0]['id']}", tool="workorder_get"
        )

    return await _run_tool("workorder_get", "read", audit_params, fetch)


@mcp.tool(
    description=(
        "预览功能点同步（只读，不写入任何数据）。请求体包含 source、可选 agent 与 items；"
        "items 每项包含 project_code、module_code、function_code 及要同步的字段，可选 evidence。"
        "返回 insert/update/skip/conflict 计划。禁止设置 evaluation_status=已验收，禁止携带 Owner 验收字段。"
    )
)
async def sync_preview(payload: McpSyncRequest) -> dict:
    body = payload.model_dump(mode="json", exclude_unset=True)
    return await _run_tool(
        "sync_preview",
        "read",
        _sync_audit_summary(payload),
        lambda: api.request(
            "read",
            "POST",
            "/api/mcp/sync/preview",
            json_body=body,
            tool="sync_preview",
        ),
    )


@mcp.tool(
    description=(
        "幂等导入功能点同步数据（写入）。需要独立 mcp_writer 凭据与 XGPMS_MCP_ENABLE_WRITE=1；"
        "相同请求重复调用返回原批次 replayed=true。请求体格式与 sync_preview 相同。"
        "只允许新增/更新功能点元数据与证据，不修改工单 Owner 验收结论，不允许置为已验收。"
    )
)
async def sync_import(payload: McpSyncRequest) -> dict:
    body = payload.model_dump(mode="json", exclude_unset=True)
    return await _run_tool(
        "sync_import",
        "write",
        _sync_audit_summary(payload),
        lambda: api.request(
            "write",
            "POST",
            "/api/mcp/sync/import",
            json_body=body,
            tool="sync_import",
        ),
    )


def main() -> None:
    import sys as _sys

    print(
        f"[xgPmSys MCP] stdio server starting; api={settings.api_base_url}; "
        f"read_user={settings.read_username}; write_enabled={settings.enable_write}",
        file=_sys.stderr,
    )
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()