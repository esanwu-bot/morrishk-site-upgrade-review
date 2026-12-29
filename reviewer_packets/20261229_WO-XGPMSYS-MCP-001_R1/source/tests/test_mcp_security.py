import json
from pathlib import Path

import pytest

from mcp_server.audit import AuditLogger, redact
from mcp_server.api_client import PermissionDenied, XgPmApiClient
from mcp_server.config import McpSettings


def test_redact_sensitive_fields_and_url_query():
    raw = {
        "password": "plain-password",
        "nested": {
            "access_token": "tok-123",
            "api_key": "key-456",
            "note": "safe",
        },
        "evidence": {"url": "https://example.invalid/report.md?token=secret&sig=abc"},
        "items": [{"function_code": "M-303", "secret": "x"}],
        "long_text": "a" * 700,
    }
    redacted = redact(raw)
    assert redacted["password"] == "***"
    assert redacted["nested"]["access_token"] == "***"
    assert redacted["nested"]["api_key"] == "***"
    assert redacted["nested"]["note"] == "safe"
    assert redacted["evidence"]["url"] == "https://example.invalid/report.md?[REDACTED]"
    assert redacted["items"][0]["secret"] == "***"
    assert redacted["items"][0]["function_code"] == "M-303"
    assert redacted["long_text"].endswith("...[truncated]")
    serialized = json.dumps(redacted, ensure_ascii=False)
    for secret in ("plain-password", "tok-123", "key-456", "token=secret", "sig=abc"):
        assert secret not in serialized


def test_audit_logger_writes_redacted_jsonl(tmp_path: Path):
    log_path = tmp_path / "audit.jsonl"
    logger = AuditLogger(log_path, "test-client")
    logger.log(
        tool="sync_import",
        mode="write",
        params={"source": "s", "password": "pw", "evidence": {"url": "http://x/y?token=abc"}},
        status="denied",
        request_id="req1",
        duration_ms=1.234,
        error="denied password=pw",
    )
    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    row = json.loads(lines[0])
    assert row["tool"] == "sync_import"
    assert row["status"] == "denied"
    assert row["params"]["password"] == "***"
    assert row["params"]["evidence"]["url"] == "http://x/y?[REDACTED]"
    assert "pw" not in json.dumps(row, ensure_ascii=False)
    assert "token=abc" not in json.dumps(row, ensure_ascii=False)


def _settings(**overrides):
    base = dict(
        api_base_url="http://127.0.0.1:8999",
        read_username="mcp_reader",
        read_password="read-pw",
        write_username="mcp_writer",
        write_password="write-pw",
        enable_write=True,
        client_id="test-client",
        audit_log_path=Path("logs/test_audit.jsonl"),
        http_timeout=1.0,
    )
    base.update(overrides)
    return McpSettings(**base)


def test_mcp_config_rejects_non_loopback_api(monkeypatch):
    monkeypatch.setenv("XGPMS_API_BASE_URL", "http://example.com:8000")
    with pytest.raises(ValueError, match="回环地址"):
        McpSettings.from_env()


def test_mcp_write_preflight_guards(monkeypatch):
    # 关闭写入开关：在发起任何 HTTP 请求前即拒绝
    client = XgPmApiClient(_settings(enable_write=False))
    with pytest.raises(PermissionDenied, match="未授权"):
        client.request("write", "POST", "/api/mcp/sync/import", json_body={})
    client.close()

    # 读写账号相同：拒绝写入
    client = XgPmApiClient(_settings(write_username="mcp_reader", enable_write=True))
    with pytest.raises(PermissionDenied, match="读写凭据未分离"):
        client.request("write", "POST", "/api/mcp/sync/import", json_body={})
    client.close()

    # 写账号密码为空：拒绝写入
    client = XgPmApiClient(_settings(write_password="", enable_write=True))
    with pytest.raises(PermissionDenied, match="未配置"):
        client.request("write", "POST", "/api/mcp/sync/import", json_body={})
    client.close()