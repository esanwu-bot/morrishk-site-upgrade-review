"""MCP Server 本地配置。"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class McpSettings:
    api_base_url: str
    read_username: str
    read_password: str
    write_username: str
    write_password: str
    enable_write: bool
    client_id: str
    audit_log_path: Path
    http_timeout: float = 20.0

    @classmethod
    def from_env(cls) -> "McpSettings":
        base_url = os.getenv("XGPMS_API_BASE_URL", "http://127.0.0.1:8000").strip().rstrip("/")
        parsed = urlparse(base_url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError(f"XGPMS_API_BASE_URL 非法：{base_url}")
        if parsed.hostname not in LOOPBACK_HOSTS:
            raise ValueError(
                "XGPMS_API_BASE_URL 仅允许本机回环地址（127.0.0.1 / localhost / ::1）；"
                "禁止将本机 xgPmSys 服务无保护暴露到公网"
            )

        audit_path_raw = os.getenv("XGPMS_MCP_AUDIT_LOG", "logs/mcp_audit.jsonl").strip()
        audit_path = Path(audit_path_raw)
        if not audit_path.is_absolute():
            audit_path = ROOT / audit_path

        return cls(
            api_base_url=base_url,
            read_username=os.getenv("XGPMS_MCP_READ_USERNAME", "mcp_reader").strip(),
            read_password=os.getenv("XGPMS_MCP_READ_PASSWORD", ""),
            write_username=os.getenv("XGPMS_MCP_WRITE_USERNAME", "mcp_writer").strip(),
            write_password=os.getenv("XGPMS_MCP_WRITE_PASSWORD", ""),
            enable_write=_as_bool(os.getenv("XGPMS_MCP_ENABLE_WRITE"), False),
            client_id=os.getenv("XGPMS_MCP_CLIENT_ID", "xgpmsys-local-agent").strip() or "xgpmsys-local-agent",
            audit_log_path=audit_path,
            http_timeout=float(os.getenv("XGPMS_MCP_HTTP_TIMEOUT", "20")),
        )