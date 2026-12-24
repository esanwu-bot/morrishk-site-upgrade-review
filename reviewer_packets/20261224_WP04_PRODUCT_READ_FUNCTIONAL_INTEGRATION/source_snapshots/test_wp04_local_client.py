"""WP-04 local-only product.read HTTP client unit tests."""

from __future__ import annotations

import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import httpx
import pytest

from tools.wp04_local_client import (
    ProductReadClient,
    ProductReadProtocolError,
    ProductReadTransportError,
)


class _ScriptedResponseServer:
    def __init__(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                path = self.path
                if path == "/product/read/doc-ok":
                    self._send(
                        200,
                        {
                            "uid": "uid-test",
                            "pbk1": "pbk1_test",
                            "brand": "brand-test",
                            "mpn": "mpn-test",
                            "identity_status": {
                                "brand_status": "CONFIRMED",
                                "mpn_status": "CONFIRMED",
                            },
                            "document_id": "doc-ok",
                            "document_version": "rev-1",
                            "normalizer_version": "normalizer-test",
                        },
                    )
                elif path == "/product/read/doc-forbidden":
                    self._send(
                        403,
                        {
                            "error": {
                                "code": "FORBIDDEN",
                                "message": "The caller is not authorized to access this resource.",
                                "correlation_id": "corr-test-1",
                            }
                        },
                        headers={
                            "WWW-Authenticate": (
                                'Bearer realm="dsbit-business-api", '
                                'error="insufficient_scope", '
                                'error_description="The access token lacks the required scope.", '
                                'scope="product.read"'
                            )
                        },
                    )
                elif path == "/product/read/doc-missing":
                    self._send(404, {"detail": "Not Found"})
                elif path == "/product/read/doc-empty500":
                    self._send_raw(500, b"")
                elif path == "/product/read/doc-extra":
                    payload = _ok_payload("doc-extra")
                    payload["lifecycle_status"] = "ACTIVE"
                    self._send(200, payload)
                elif path == "/product/read/doc-bad403":
                    self._send(
                        403,
                        {"error": {"code": "FORBIDDEN", "message": "x"}},
                    )
                else:
                    self._send(404, {"detail": "Not Found"})

            def _send(
                self,
                status: int,
                payload: dict[str, Any],
                headers: dict[str, str] | None = None,
            ) -> None:
                body = json.dumps(payload).encode("utf-8")
                self._send_raw(
                    status,
                    body,
                    {"Content-Type": "application/json", **(headers or {})},
                )

            def _send_raw(
                self,
                status: int,
                body: bytes,
                headers: dict[str, str] | None = None,
            ) -> None:
                self.send_response(status)
                for key, value in (headers or {}).items():
                    self.send_header(key, value)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if body:
                    self.wfile.write(body)

            def log_message(self, format, *args):  # noqa: A002
                return

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        self._thread = threading.Thread(
            target=self._server.serve_forever, daemon=True
        )
        self._thread.start()

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self._server.server_port}"

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()


def _ok_payload(document_id: str) -> dict[str, Any]:
    return {
        "uid": "uid-test",
        "pbk1": "pbk1_test",
        "brand": "brand-test",
        "mpn": "mpn-test",
        "identity_status": {
            "brand_status": "CONFIRMED",
            "mpn_status": "CONFIRMED",
        },
        "document_id": document_id,
        "document_version": "rev-1",
        "normalizer_version": "normalizer-test",
    }


@pytest.fixture()
def scripted_server():
    server = _ScriptedResponseServer()
    try:
        yield server
    finally:
        server.close()


def test_client_accepts_only_loopback_url_without_credentials_or_path() -> None:
    for bad in (
        "",
        "ftp://127.0.0.1:8000",
        "http://example.com:8000",
        "http://user:secret-pass@127.0.0.1:8000",
        "http://127.0.0.1",
        "http://127.0.0.1:8000/path",
        "http://127.0.0.1:8000/?x=1",
    ):
        with pytest.raises(ValueError) as excinfo:
            ProductReadClient(bad, token="token-value")
        assert "secret-pass" not in str(excinfo.value)
        assert "token-value" not in str(excinfo.value)

    with ProductReadClient("http://127.0.0.1:8000", token="token-value") as client:
        assert client.base_url == "http://127.0.0.1:8000"
        assert "token-value" not in repr(client)
        assert "<redacted>" in repr(client)

    with pytest.raises(ValueError):
        ProductReadClient("http://127.0.0.1:8000", token="")


def test_client_parses_200_403_404_and_empty_500(scripted_server) -> None:
    with ProductReadClient(scripted_server.base_url, token="token-value") as client:
        ok = client.read_product("doc-ok")
        forbidden = client.read_product("doc-forbidden")
        missing = client.read_product("doc-missing")
        empty500 = client.read_product("doc-empty500")

    assert ok.ok is True
    assert ok.status_code == 200
    assert ok.body == _ok_payload("doc-ok")
    assert ok.error_code is None
    assert ok.correlation_id is None

    assert forbidden.ok is False
    assert forbidden.status_code == 403
    assert forbidden.error_code == "FORBIDDEN"
    assert forbidden.correlation_id == "corr-test-1"
    assert forbidden.www_authenticate is not None
    assert "insufficient_scope" in forbidden.www_authenticate

    assert missing.ok is False
    assert missing.status_code == 404
    assert missing.error_code is None
    assert missing.body == {"detail": "Not Found"}

    assert empty500.ok is False
    assert empty500.status_code == 500
    assert empty500.body is None
    assert empty500.error_code is None
    assert empty500.correlation_id is None


def test_client_rejects_non_frozen_success_shape_and_malformed_error(
    scripted_server,
) -> None:
    token = "token-secret-value"
    with ProductReadClient(scripted_server.base_url, token=token) as client:
        with pytest.raises(ProductReadProtocolError) as exc_extra:
            client.read_product("doc-extra")
        assert token not in str(exc_extra.value)
        assert "doc-extra" not in str(exc_extra.value)

        with pytest.raises(ProductReadProtocolError) as exc_bad_error:
            client.read_product("doc-bad403")
        assert token not in str(exc_bad_error.value)
        assert "doc-bad403" not in str(exc_bad_error.value)


def test_client_timeout_is_sanitized_and_does_not_log_secrets(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    token = "token-secret-timeout"
    document_id = "doc-secret-timeout"

    def _raise_timeout(*_args, **_kwargs):
        raise httpx.ReadTimeout(f"raw detail {token} {document_id}")

    monkeypatch.setattr(httpx.Client, "get", _raise_timeout)
    with caplog.at_level(logging.INFO, logger="icpdf.wp04.client"):
        with ProductReadClient(
            "http://127.0.0.1:8000", token=token, timeout=0.1
        ) as client:
            with pytest.raises(ProductReadTransportError) as excinfo:
                client.read_product(document_id)
    message = str(excinfo.value)
    assert message == "product.read request timed out"
    assert token not in message
    assert document_id not in message
    log_text = "\n".join(record.getMessage() for record in caplog.records)
    assert "category=timeout" in log_text
    assert token not in log_text
    assert document_id not in log_text


def test_client_connection_failure_is_sanitized_and_does_not_log_secrets(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    token = "token-secret-connect"
    document_id = "doc-secret-connect"

    def _raise_connect(*_args, **_kwargs):
        raise httpx.ConnectError(f"raw detail {token} {document_id}")

    monkeypatch.setattr(httpx.Client, "get", _raise_connect)
    with caplog.at_level(logging.INFO, logger="icpdf.wp04.client"):
        with ProductReadClient(
            "http://127.0.0.1:8000", token=token, timeout=0.1
        ) as client:
            with pytest.raises(ProductReadTransportError) as excinfo:
                client.read_product(document_id)
    message = str(excinfo.value)
    assert message == "product.read service unavailable"
    assert token not in message
    assert document_id not in message
    log_text = "\n".join(record.getMessage() for record in caplog.records)
    assert "category=connection" in log_text
    assert token not in log_text
    assert document_id not in log_text