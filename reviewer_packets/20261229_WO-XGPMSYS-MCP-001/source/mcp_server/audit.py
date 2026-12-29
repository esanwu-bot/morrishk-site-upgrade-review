"""MCP 调用审计日志：写入本地 JSONL，并对敏感字段做脱敏。"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SENSITIVE_KEY_RE = re.compile(
    r"(password|passwd|pwd|token|secret|authorization|cookie|credential|api[_-]?key|private[_-]?key|access[_-]?key)",
    re.IGNORECASE,
)
URL_KEY_RE = re.compile(r"(url|uri)$", re.IGNORECASE)
QUERY_RE = re.compile(r"\?[^\s\"'<>]+")
SECRET_PAIR_RE = re.compile(
    r"(?i)\b(password|passwd|pwd|token|secret|authorization|cookie|credential|api[_-]?key|private[_-]?key|access[_-]?key)\s*[=:]\s*[^\s,;\"'}]+"
)


def _redact_string(value: str, *, url_field: bool = False, max_len: int = 600) -> str:
    if url_field and "?" in value:
        base, _query = value.split("?", 1)
        value = f"{base}?[REDACTED]"
    value = SECRET_PAIR_RE.sub(lambda m: f"{m.group(1)}=***", value)
    value = QUERY_RE.sub("?[REDACTED]", value)
    if len(value) > max_len:
        value = value[:max_len] + "...[truncated]"
    return value


def redact(value: Any, *, key: str | None = None, depth: int = 0) -> Any:
    """递归脱敏；密码/令牌/密钥替换为 ***，URL 查询串整体遮蔽，长字符串截断。"""
    if key and SENSITIVE_KEY_RE.search(key):
        return "***"
    if depth > 8:
        return "[truncated-depth]"
    if isinstance(value, dict):
        return {str(k): redact(v, key=str(k), depth=depth + 1) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        items = list(value)
        if len(items) > 80:
            items = items[:80] + ["...[truncated-items]"]
        return [redact(v, key=key, depth=depth + 1) for v in items]
    if isinstance(value, str):
        return _redact_string(value, url_field=bool(key and URL_KEY_RE.search(key)))
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return _redact_string(str(value))


class AuditLogger:
    def __init__(self, path: Path, client_id: str):
        self.path = Path(path)
        self.client_id = client_id

    def log(
        self,
        *,
        tool: str,
        mode: str,
        params: Any,
        status: str,
        request_id: str,
        duration_ms: float,
        error: str | None = None,
    ) -> None:
        entry = {
            "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
            "request_id": request_id,
            "client_id": self.client_id,
            "tool": tool,
            "mode": mode,
            "status": status,
            "duration_ms": round(duration_ms, 2),
            "params": redact(params),
            "error": _redact_string(str(error)) if error else None,
        }
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except Exception as exc:  # 审计日志写入失败时输出到 stderr，绝不污染 MCP stdout
            print(f"[xgPmSys MCP] audit log write failed: {exc}", file=sys.stderr)