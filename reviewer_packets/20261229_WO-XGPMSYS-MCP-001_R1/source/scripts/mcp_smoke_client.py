"""使用官方 MCP Python SDK 作为真实 stdio 客户端，对 xgPmSys MCP Server 做端到端联调。

前置：
1. xgPmSys REST API 已启动（XGPMS_API_BASE_URL 指向该服务）；
2. 使用隔离集成数据库（例如 xgpmsys_mcp_it），不要对生产/历史主库执行写入联调。

运行：
    .venv\\Scripts\\python.exe scripts\\mcp_smoke_client.py --api-base-url http://127.0.0.1:8011 \
        --output docs/mcp/evidence/mcp_smoke_result.json
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import uuid
from datetime import datetime
from pathlib import Path

import httpx
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"
SERVER = ROOT / "mcp_server" / "server.py"
READ_USER = os.getenv("XGPMS_MCP_READ_USERNAME", "mcp_reader")
READ_PW = os.getenv("XGPMS_MCP_READ_PASSWORD", "")
WRITE_USER = os.getenv("XGPMS_MCP_WRITE_USERNAME", "mcp_writer")
WRITE_PW = os.getenv("XGPMS_MCP_WRITE_PASSWORD", "")
MANAGER_USER = os.getenv("XGPMS_MCP_MANAGER_USERNAME", "manager")
MANAGER_PW = os.getenv("XGPMS_DEFAULT_PASSWORD", "")

EXPECTED_TOOLS = [
    "project_list",
    "module_list",
    "feature_list",
    "feature_get",
    "workorder_list",
    "workorder_get",
    "sync_preview",
    "sync_import",
]


def _parse_tool_result(result) -> dict:
    if getattr(result, "structuredContent", None):
        data = result.structuredContent
        if isinstance(data, dict) and set(data.keys()) == {"result"} and isinstance(data["result"], dict):
            return data["result"]
        return data
    texts = []
    for item in getattr(result, "content", []) or []:
        text = getattr(item, "text", None)
        if text:
            texts.append(text)
    if not texts:
        raise AssertionError("工具结果为空")
    return json.loads(texts[0])


async def call_tool(session: ClientSession, name: str, args: dict | None = None) -> dict:
    result = await session.call_tool(name, args or {})
    if result.isError:
        text = " ".join(getattr(c, "text", "") for c in result.content)
        raise AssertionError(f"MCP 工具 {name} 返回错误：{text}")
    return _parse_tool_result(result)


async def call_tool_expect_error(session: ClientSession, name: str, args: dict | None = None) -> str:
    result = await session.call_tool(name, args or {})
    text = " ".join(getattr(c, "text", "") for c in result.content)
    if not result.isError:
        raise AssertionError(f"期望 MCP 工具 {name} 被拒绝，但调用成功：{text[:300]}")
    return text


def _server_params(api_base_url: str, *, enable_write: bool, client_id: str, audit_log: Path) -> StdioServerParameters:
    env = os.environ.copy()
    env.update(
        {
            "XGPMS_API_BASE_URL": api_base_url,
            "XGPMS_MCP_READ_USERNAME": READ_USER,
            "XGPMS_MCP_READ_PASSWORD": READ_PW,
            "XGPMS_MCP_WRITE_USERNAME": WRITE_USER,
            "XGPMS_MCP_WRITE_PASSWORD": WRITE_PW,
            "XGPMS_MCP_ENABLE_WRITE": "1" if enable_write else "0",
            "XGPMS_MCP_CLIENT_ID": client_id,
            "XGPMS_MCP_AUDIT_LOG": str(audit_log),
            "PYTHONIOENCODING": "utf-8",
        }
    )
    return StdioServerParameters(
        command=str(PYTHON),
        args=[str(SERVER)],
        env=env,
        cwd=str(ROOT),
    )


def _rest_login(http: httpx.Client, username: str, password: str) -> str:
    r = http.post("/api/auth/login", json={"username": username, "password": password})
    http.cookies.clear()
    if r.status_code != 200:
        raise AssertionError(f"REST 登录失败 {username}: {r.status_code} {r.text}")
    return r.json()["access_token"]


def _sync_payload(source: str, agent: str, *, description: str, evaluation_status: str, include_evidence: bool = True) -> dict:
    item = {
        "project_code": "MORRISHK_DSBIT",
        "module_code": "MORRISHK_SITE",
        "function_code": "MCP-IT-001",
        "name": "MCP 联调验证功能点",
        "description": description,
        "priority": "P1",
        "evaluation_status": evaluation_status,
        "source_status": "MCP 端到端联调评估状态",
        "acceptance_criteria": "可通过 MCP 查询，重复导入不产生重复数据",
        "in_contract": True,
    }
    if include_evidence:
        item["evidence"] = {
            "url": "https://example.invalid/evidence/mcp-it-report.md?token=SHOULD_BE_REDACTED",
            "sha256": "b" * 64,
            "note": "MCP 端到端联调证据",
            "captured_at": "2026-12-29T12:00:00+08:00",
        }
    return {"source": source, "agent": agent, "items": [item]}


async def run(args) -> dict:
    missing = [
        name
        for name, value in (
            ("XGPMS_MCP_READ_PASSWORD", READ_PW),
            ("XGPMS_MCP_WRITE_PASSWORD", WRITE_PW),
            ("XGPMS_DEFAULT_PASSWORD", MANAGER_PW),
        )
        if not value
    ]
    if missing:
        raise RuntimeError(f"缺少环境变量或 .env 配置（禁止硬编码默认密码）: {', '.join(missing)}")
    api_base_url = args.api_base_url.rstrip("/")
    audit_log = Path(args.audit_log or (ROOT / "logs" / "mcp_smoke_audit.jsonl"))
    if audit_log.exists():
        audit_log.unlink()
    unauth_audit_log = Path(args.unauth_audit_log or (ROOT / "logs" / "mcp_smoke_unauth_audit.jsonl"))
    if unauth_audit_log.exists():
        unauth_audit_log.unlink()

    http = httpx.Client(base_url=api_base_url, timeout=20.0)
    manager_token = _rest_login(http, MANAGER_USER, MANAGER_PW)
    reader_token = _rest_login(http, READ_USER, READ_PW)
    manager_headers = {"Authorization": f"Bearer {manager_token}"}
    reader_headers = {"Authorization": f"Bearer {reader_token}"}

    report: dict = {
        "started_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "api_base_url": api_base_url,
        "steps": [],
        "assertions": [],
        "tools": [],
        "audit": {},
    }

    def record(name: str, detail):
        report["steps"].append({"name": name, "detail": detail})

    def check(name: str, condition: bool, detail=None):
        report["assertions"].append({"name": name, "passed": bool(condition), "detail": detail})
        if not condition:
            raise AssertionError(f"断言失败：{name} detail={detail}")

    smry = _sync_payload("mcp-it-source-v1", "mcp-smoke-agent", description="首次通过 MCP 导入", evaluation_status="待测试")
    updated = _sync_payload("mcp-it-source-v2", "mcp-smoke-agent", description="通过 MCP 更新描述", evaluation_status="已实现")

    async with stdio_client(
        _server_params(api_base_url, enable_write=True, client_id="mcp-smoke-client", audit_log=audit_log)
    ) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            init = await session.initialize()
            report["server_info"] = {
                "name": getattr(init.serverInfo, "name", None),
                "version": getattr(init.serverInfo, "version", None),
                "protocolVersion": getattr(init, "protocolVersion", None),
            }
            tools_result = await session.list_tools()
            tools = [t.name for t in tools_result.tools]
            report["tools"] = tools
            check("MCP 启动并列出 8 个工具", tools == EXPECTED_TOOLS, tools)
            record("list_tools", tools)

            # 1. 只读工具：项目 / 模块 / 功能点
            projects = await call_tool(session, "project_list")
            check("project_list 返回项目", projects.get("total") == 1 and projects["items"][0]["code"] == "MORRISHK_DSBIT", projects.get("total"))
            project_id = projects["items"][0]["id"]
            report["project_id"] = project_id

            modules = await call_tool(session, "module_list", {"project_id": project_id})
            check("module_list 返回 3 个模块", modules.get("total") == 3, modules.get("total"))
            all_modules = await call_tool(session, "module_list")
            check("module_list 不传 project_id 汇总所有模块", all_modules.get("total") == 3, all_modules.get("total"))

            features = await call_tool(session, "feature_list", {"project_id": project_id, "limit": 5})
            check("feature_list 种子功能点总数 128", features.get("total") == 128 and len(features["items"]) == 5, {"total": features.get("total"), "len": len(features["items"])})

            m303 = await call_tool(session, "feature_get", {"function_code": "M-303", "project_id": project_id})
            check("feature_get 按编号查询 M-303", m303.get("function_code") == "M-303", m303.get("id"))
            m303_by_id = await call_tool(session, "feature_get", {"function_point_id": m303["id"]})
            check("feature_get 按 ID 查询一致", m303_by_id.get("id") == m303["id"])

            # 2. 同步预览（只读）
            preview = await call_tool(session, "sync_preview", {"payload": smry})
            check("sync_preview 预览新增 MCP-IT-001", preview["summary"] == {"total": 1, "insert": 1, "update": 0, "skip": 0, "conflict": 0}, preview["summary"])
            check("sync_preview 不写入", (await call_tool(session, "feature_list", {"keyword": "MCP-IT-001"})).get("total") == 0)
            record("sync_preview", preview["summary"])

            # 3. 幂等导入
            imported = await call_tool(session, "sync_import", {"payload": smry})
            check("sync_import 首次写入新增", imported["summary"]["insert"] == 1 and imported["replayed"] is False, imported["summary"])
            fp_id = imported["items"][0]["function_point_id"]
            check("sync_import 返回功能点 ID", bool(fp_id), fp_id)
            batch_no = imported["batch_no"]
            record("sync_import_first", {"batch_no": batch_no, "summary": imported["summary"], "function_point_id": fp_id})

            replayed = await call_tool(session, "sync_import", {"payload": smry})
            check("重复 sync_import 回放原批次", replayed["replayed"] is True and replayed["batch_no"] == batch_no, replayed.get("batch_no"))
            fp_after_insert = await call_tool(session, "feature_get", {"function_point_id": fp_id})
            check("新增功能点落库且状态正确", fp_after_insert["status"] == "待测试" and fp_after_insert["description"] == "首次通过 MCP 导入" and fp_after_insert["owner_confirmed"] is False, fp_after_insert.get("status"))
            listed = await call_tool(session, "feature_list", {"keyword": "MCP-IT-001"})
            check("重复导入不产生重复功能点", listed.get("total") == 1, listed.get("total"))

            # 4. 更新同步
            preview_update = await call_tool(session, "sync_preview", {"payload": updated})
            check("sync_preview 预览更新", preview_update["summary"]["update"] == 1, preview_update["summary"])
            imported_update = await call_tool(session, "sync_import", {"payload": updated})
            check("sync_import 更新成功且为新批次", imported_update["summary"]["update"] == 1 and imported_update["batch_no"] != batch_no, imported_update["summary"])
            fp_after_update = await call_tool(session, "feature_get", {"function_point_id": fp_id})
            check("更新后功能点状态同步", fp_after_update["status"] == "已实现" and fp_after_update["description"] == "通过 MCP 更新描述", fp_after_update.get("status"))
            record("sync_import_update", {"batch_no": imported_update["batch_no"], "summary": imported_update["summary"]})

            # 5. 工单查询：通过 REST 创建一条隔离测试工单（Owner 待验收），再用 MCP 查询
            wo_resp = http.post(
                "/api/work-orders",
                headers=manager_headers,
                json={
                    "project_id": project_id,
                    "module_id": fp_after_update["module_id"],
                    "title": "MCP 联调隔离测试工单",
                    "description": "仅用于隔离集成库 MCP 查询验证",
                    "type": "测试",
                    "priority": "P2",
                    "status": "待验收",
                    "owner_acceptance_status": "PENDING",
                    "function_ids": [fp_id],
                },
            )
            check("REST 创建隔离测试工单", wo_resp.status_code == 200, wo_resp.text[:300])
            wo = wo_resp.json()
            wo_id = wo["id"]
            wo_no = wo["work_order_no"]

            wo_list = await call_tool(session, "workorder_list", {"function_id": fp_id})
            check("workorder_list 关联功能点查询正确", wo_list.get("total") == 1 and wo_list["items"][0]["id"] == wo_id, wo_list.get("total"))
            wo_detail = await call_tool(session, "workorder_get", {"work_order_id": wo_id})
            check("workorder_get 按 ID 查询正确", wo_detail.get("work_order_no") == wo_no and wo_detail.get("owner_acceptance_status") == "PENDING", wo_detail.get("work_order_no"))
            wo_by_no = await call_tool(session, "workorder_get", {"work_order_no": wo_no})
            check("workorder_get 按编号查询正确", wo_by_no.get("id") == wo_id, wo_by_no.get("id"))
            report["work_order"] = {"id": wo_id, "work_order_no": wo_no, "owner_acceptance_status": wo_detail["owner_acceptance_status"]}

            # 6. MCP 与 REST 数据一致（在工单创建/关联后重新读取，确保同一时点）
            projects_now = await call_tool(session, "project_list")
            rest_projects = http.get("/api/projects", headers=reader_headers).json()
            check("MCP project_list 与 REST /api/projects 一致", projects_now == rest_projects)
            fp_now = await call_tool(session, "feature_get", {"function_point_id": fp_id})
            rest_fp = http.get(f"/api/function-points/{fp_id}", headers=reader_headers).json()
            check("MCP feature_get 与 REST /api/function-points/{id} 一致", fp_now == rest_fp)
            rest_wo = http.get(f"/api/work-orders/{wo_id}", headers=reader_headers).json()
            check("MCP workorder_get 与 REST /api/work-orders/{id} 一致", wo_detail == rest_wo)
            record("consistency", "project_list / feature_get / workorder_get 与 REST API 完全一致")

    # 7. 未授权写入被拒绝：关闭写入开关的 MCP Server 调用 sync_import
    async with stdio_client(
        _server_params(api_base_url, enable_write=False, client_id="mcp-smoke-unauth-client", audit_log=unauth_audit_log)
    ) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            err_text = await call_tool_expect_error(
                session,
                "sync_import",
                {
                    "payload": _sync_payload(
                        "mcp-it-should-not-write",
                        "mcp-smoke-unauth-agent",
                        description="不应写入",
                        evaluation_status="待测试",
                    )
                },
            )
            check("未授权 sync_import 被拒绝", "未授权" in err_text or "未启用" in err_text, err_text[:300])
            report["unauthorized_write_error"] = err_text[:300]

    fp_final = http.get(f"/api/function-points/{fp_id}", headers=reader_headers).json()
    check("未授权写入后数据未变化", fp_final["description"] == "通过 MCP 更新描述" and fp_final["status"] == "已实现")

    # 8. 审计日志与脱敏检查
    audit_lines = [json.loads(line) for line in audit_log.read_text(encoding="utf-8").splitlines() if line.strip()]
    audit_tools = [row["tool"] for row in audit_lines]
    check("审计日志记录工具调用", all(t in audit_tools for t in ("project_list", "feature_get", "sync_preview", "sync_import", "workorder_list", "workorder_get")), sorted(set(audit_tools)))
    raw_audit = audit_log.read_text(encoding="utf-8")
    check("审计日志 URL 查询串已脱敏", "SHOULD_BE_REDACTED" not in raw_audit)
    check("审计日志不包含服务账号密码", READ_PW not in raw_audit and WRITE_PW not in raw_audit)
    unauth_raw = unauth_audit_log.read_text(encoding="utf-8")
    unauth_lines = [json.loads(line) for line in unauth_raw.splitlines() if line.strip()]
    check("未授权写入审计状态 denied", any(row["tool"] == "sync_import" and row["status"] == "denied" for row in unauth_lines), [row["status"] for row in unauth_lines])
    report["audit"] = {
        "calls": len(audit_lines),
        "statuses": {s: sum(1 for row in audit_lines if row["status"] == s) for s in sorted({row["status"] for row in audit_lines})},
        "unauthorized_status": [row["status"] for row in unauth_lines],
        "redaction_checked": True,
    }

    report["finished_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    report["ok"] = True
    http.close()
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--api-base-url", default="http://127.0.0.1:8011")
    parser.add_argument("--output", default=str(ROOT / "docs" / "mcp" / "evidence" / "mcp_smoke_result.json"))
    parser.add_argument("--audit-log", default=None)
    parser.add_argument("--unauth-audit-log", default=None)
    args = parser.parse_args()
    try:
        report = asyncio.run(run(args))
    except Exception as exc:
        print(f"[mcp-smoke] FAILED: {exc}", file=sys.stderr)
        raise
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "assertions": len(report["assertions"]), "tools": report["tools"], "output": str(out)}, ensure_ascii=False))


if __name__ == "__main__":
    main()