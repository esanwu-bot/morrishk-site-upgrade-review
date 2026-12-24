#!/usr/bin/env python3
"""WP-03 local synthetic end-to-end integration verification for product.read.

This runner uses only local loopback resources: a synthetic RSA/JWKS HTTP
server, the standalone `python -m icpdf.api.server` process bound to
127.0.0.1, the isolated local PostgreSQL synthetic database
`icpdf_wp02_test`, and a local JSONL audit file. No production services,
credentials, Keycloak, or real data are used.

Run from the repository root:

    python tools/wp03_local_e2e.py --output-dir <directory>
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import sys
import threading
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
for _path in (str(REPO_ROOT), str(SRC_DIR)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import httpx  # noqa: E402
import psycopg  # noqa: E402

from icpdf.api.auth import (  # noqa: E402
    CHALLENGE_INSUFFICIENT_SCOPE,
    CHALLENGE_INVALID_REQUEST,
    CHALLENGE_INVALID_TOKEN,
    CHALLENGE_MISSING_CREDENTIALS,
    MESSAGE_FORBIDDEN,
    MESSAGE_INVALID_REQUEST,
    MESSAGE_INVALID_TOKEN,
    MESSAGE_MISSING_CREDENTIALS,
    TokenInvalidError,
)
from icpdf.api.jwt_verifier import (  # noqa: E402
    HttpJwksFetcher,
    JwtTokenVerifier,
    JwksUnavailableError,
    derive_jwks_url,
)
from icpdf.api.models import BrandStatus, MpnStatus  # noqa: E402
from icpdf.api.postgres_repository import (  # noqa: E402
    PostgresProductReadRepository,
    validate_database_url,
)
from icpdf.api.repository import ProductNotFoundError  # noqa: E402
from tests.wp02_jwt_fixtures import (  # noqa: E402
    jwks_bytes,
    make_rsa_keypair,
    public_jwk,
    sign_token,
)
from tests.wp02_pg_fixtures import (  # noqa: E402
    resolve_test_db_url,
    reset_and_migrate,
    seed_synthetic_data,
)

REALM_PATH = "/realms/dsbit-business-api"
JWKS_PATH = REALM_PATH + "/protocol/openid-connect/certs"
DOC_CONFIRMED = "doc-synthetic-confirmed-001"
DOC_PENDING = "doc-synthetic-pending-001"
DOC_MISSING = "doc-does-not-exist-synthetic"
ALLOWED_AUDIT_KEYS = {
    "operation",
    "correlation_id",
    "outcome",
    "reason",
    "status_code",
    "timestamp",
    "caller_client_id",
    "client_ip",
    "request_parameter_names",
}
EXPECTED_REQUEST_PARAMETER_NAMES = ["document_id"]
SYNTHETIC_CLIENT_ID = "synthetic-client-01"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_for_port(port: int, process: subprocess.Popen, timeout: float = 15.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            stdout, stderr = process.communicate(timeout=5)
            raise AssertionError(
                f"server exited early rc={process.returncode}\nstdout={stdout}\nstderr={stderr}"
            )
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                pass
        except OSError:
            time.sleep(0.05)
        else:
            # The readiness probe may cause one harmless empty request; the
            # server ignores it. Give uvicorn a moment to enter serve loop.
            time.sleep(0.1)
            return
    raise AssertionError("timed out waiting for local product.read server")


class JwksServer:
    """Threaded loopback JWKS HTTP server with mutable keys and modes."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.jwks_body = b'{"keys": []}'
        self.fetch_count = 0
        self.mode = "ok"
        state = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                if self.path != JWKS_PATH:
                    self.send_response(404)
                    self.end_headers()
                    return
                with state.lock:
                    state.fetch_count += 1
                    mode = state.mode
                    body = state.jwks_body
                if mode == "503":
                    self.send_response(503)
                    self.end_headers()
                    return
                if mode == "slow":
                    time.sleep(5.0)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):  # noqa: A002
                return

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        self._thread = threading.Thread(
            target=self._server.serve_forever, name="wp03-jwks", daemon=True
        )

    @property
    def port(self) -> int:
        return int(self._server.server_port)

    @property
    def issuer(self) -> str:
        return f"http://127.0.0.1:{self.port}{REALM_PATH}"

    def set_keys(self, *keys: dict[str, Any]) -> None:
        with self.lock:
            self.jwks_body = jwks_bytes(*keys)

    def set_mode(self, mode: str) -> None:
        with self.lock:
            self.mode = mode

    def count(self) -> int:
        with self.lock:
            return self.fetch_count

    def start(self) -> "JwksServer":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


class TcpProbeServer:
    """Loopback TCP listener used to detect repository connection attempts."""

    def __init__(self) -> None:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(16)
        self._sock.settimeout(0.2)
        self.port = int(self._sock.getsockname()[1])
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self.connections = 0
        self._thread = threading.Thread(
            target=self._accept_loop, name="wp03-db-probe", daemon=True
        )

    @property
    def database_url(self) -> str:
        return f"postgresql://icpdf_wp02_test_role@127.0.0.1:{self.port}/icpdf_wp02_test"

    def count(self) -> int:
        with self._lock:
            return self.connections

    def _accept_loop(self) -> None:
        while not self._stop.is_set():
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with self._lock:
                self.connections += 1
            try:
                conn.close()
            except OSError:
                pass

    def start(self) -> "TcpProbeServer":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        try:
            self._sock.close()
        except OSError:
            pass
        self._thread.join(timeout=2.0)


class ServerProcess:
    """Own the standalone loopback product.read server subprocess."""

    def __init__(
        self,
        *,
        issuer: str,
        database_url: str,
        audit_path: Path,
        port: int | None = None,
    ) -> None:
        self.port = port or _free_port()
        self.issuer = issuer
        self.database_url = database_url
        self.audit_path = audit_path
        self.process: subprocess.Popen[str] | None = None
        self.stderr = ""

    def start(self) -> "ServerProcess":
        env = os.environ.copy()
        for name in list(env):
            if name.startswith("ICPDF_PRODUCT_READ_"):
                env.pop(name)
        env.update(
            {
                "PYTHONPATH": str(SRC_DIR),
                "ICPDF_PRODUCT_READ_ISSUER": self.issuer,
                "ICPDF_PRODUCT_READ_DATABASE_URL": self.database_url,
                "ICPDF_PRODUCT_READ_AUDIT_LOG": str(self.audit_path),
                "ICPDF_PRODUCT_READ_HOST": "127.0.0.1",
                "ICPDF_PRODUCT_READ_PORT": str(self.port),
            }
        )
        self.process = subprocess.Popen(
            [sys.executable, "-m", "icpdf.api.server"],
            cwd=str(REPO_ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        _wait_for_port(self.port, self.process)
        return self

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def stop(self) -> None:
        if self.process is None:
            return
        self.process.terminate()
        try:
            _, err = self.process.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            self.process.kill()
            _, err = self.process.communicate(timeout=5)
        self.stderr = err or ""


def _read_audit(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def _wait_audit_count(path: Path, expected: int, timeout: float = 2.0) -> list[dict[str, Any]]:
    deadline = time.monotonic() + timeout
    entries: list[dict[str, Any]] = []
    while time.monotonic() < deadline:
        entries = _read_audit(path)
        if len(entries) >= expected:
            return entries
        time.sleep(0.05)
    return entries


def _assert_error_body(
    response: httpx.Response,
    *,
    code: str,
    message: str,
    challenge: str | None,
) -> dict[str, str]:
    assert set(response.json().keys()) == {"error"}, response.text
    error = response.json()["error"]
    assert set(error.keys()) == {"code", "message", "correlation_id"}, response.text
    assert error["code"] == code
    assert error["message"] == message
    assert isinstance(error["correlation_id"], str) and error["correlation_id"]
    if challenge is None:
        assert "www-authenticate" not in response.headers
    else:
        assert response.headers.get("www-authenticate") == challenge
    return error


def _assert_product_body(response: httpx.Response, *, pending: bool) -> None:
    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == {
        "uid",
        "pbk1",
        "brand",
        "mpn",
        "identity_status",
        "document_id",
        "document_version",
        "normalizer_version",
    }
    assert set(body["identity_status"].keys()) == {"brand_status", "mpn_status"}
    assert "lifecycle_status" not in body
    if pending:
        assert body["uid"] is None and body["pbk1"] is None
        assert body["document_id"] == DOC_PENDING
        assert body["document_version"] is None
        assert body["identity_status"] == {
            "brand_status": "PENDING_BRAND",
            "mpn_status": "PENDING",
        }
    else:
        assert body["document_id"] == DOC_CONFIRMED
        assert body["uid"] == "uid-synthetic-0001"
        assert body["pbk1"].startswith("pbk1_synthetic")
        assert body["identity_status"] == {
            "brand_status": "CONFIRMED",
            "mpn_status": "CONFIRMED",
        }


def _no_secrets(text: str, secrets: list[str]) -> bool:
    return all(secret not in text for secret in secrets if secret)


def _scenario_result(
    *,
    scenario_id: str,
    name: str,
    request_condition: str,
    status_code: int,
    expected_status: int,
    body_shape: str,
    contract_ok: bool,
    repository_access: str,
    audit_expected: str,
    audit_actual: dict[str, Any] | None,
    audit_ok: bool,
    sensitive_leak: bool,
    notes: str = "",
) -> dict[str, Any]:
    passed = (
        status_code == expected_status
        and contract_ok
        and audit_ok
        and not sensitive_leak
    )
    return {
        "scenario_id": scenario_id,
        "name": name,
        "request_condition": request_condition,
        "status_code": status_code,
        "expected_status": expected_status,
        "body_shape": body_shape,
        "contract_ok": contract_ok,
        "repository_access": repository_access,
        "audit_expected": audit_expected,
        "audit_actual": audit_actual,
        "audit_ok": audit_ok,
        "sensitive_leak": sensitive_leak,
        "pass": passed,
        "notes": notes,
    }


def _audit_snapshot(event: dict[str, Any] | None) -> dict[str, Any] | None:
    if event is None:
        return None
    return {
        "operation": event.get("operation"),
        "outcome": event.get("outcome"),
        "reason": event.get("reason"),
        "status_code": event.get("status_code"),
        "caller_client_id": event.get("caller_client_id"),
        "client_ip": event.get("client_ip"),
        "request_parameter_names": event.get("request_parameter_names"),
        "has_correlation_id": bool(event.get("correlation_id")),
        "has_timestamp": bool(event.get("timestamp")),
    }


def _check_audit_event(
    event: dict[str, Any] | None,
    *,
    outcome: str,
    reason: str,
    status_code: int,
    caller: str | None,
    correlation_id: str | None = None,
) -> bool:
    if event is None:
        return False
    if set(event.keys()) - ALLOWED_AUDIT_KEYS:
        return False
    if event.get("operation") != "product.read":
        return False
    if event.get("outcome") != outcome or event.get("reason") != reason:
        return False
    if event.get("status_code") != status_code:
        return False
    if event.get("client_ip") != "127.0.0.1":
        return False
    if event.get("request_parameter_names") != EXPECTED_REQUEST_PARAMETER_NAMES:
        return False
    if caller is None:
        if "caller_client_id" in event:
            return False
    elif event.get("caller_client_id") != caller:
        return False
    if correlation_id is not None and event.get("correlation_id") != correlation_id:
        return False
    return True


def _run_primary_http_scenarios(
    *,
    server: ServerProcess,
    jwks_server: JwksServer,
    private_key,
    other_private_key,
    tokens: dict[str, str],
    token_secrets: list[str],
    forbidden_data_secrets: list[str],
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    audit_path = server.audit_path

    def run_case(
        *,
        scenario_id: str,
        name: str,
        request_condition: str,
        path: str,
        token: str | None,
        headers: dict[str, str] | None,
        expected_status: int,
        expected_code: str | None,
        expected_message: str | None,
        expected_challenge: str | None,
        expected_audit: tuple[str, str, int, str | None] | None,
        expected_repo: str,
        body_kind: str,
    ) -> None:
        before = len(_read_audit(audit_path))
        request_headers = {"Authorization": f"Bearer {token}"} if token is not None else headers
        with httpx.Client(base_url=server.base_url, timeout=10.0, trust_env=False) as client:
            response = client.get(path, headers=request_headers)
        if expected_audit is not None:
            entries = _wait_audit_count(audit_path, before + 1)
            new_events = entries[before:]
            event = new_events[-1] if new_events else None
            correlation_id = None
            if expected_code is not None:
                error = _assert_error_body(
                    response,
                    code=expected_code,
                    message=expected_message or "",
                    challenge=expected_challenge,
                )
                correlation_id = error["correlation_id"]
            elif body_kind == "product_confirmed":
                _assert_product_body(response, pending=False)
            elif body_kind == "product_pending":
                _assert_product_body(response, pending=True)
            elif body_kind == "internal_500_empty":
                assert response.status_code == 500
                assert response.content == b""
            else:
                raise AssertionError(f"unknown body_kind={body_kind}")
            outcome, reason, audit_status, caller = expected_audit
            audit_ok = _check_audit_event(
                event,
                outcome=outcome,
                reason=reason,
                status_code=audit_status,
                caller=caller,
                correlation_id=correlation_id,
            )
            if expected_code is not None:
                assert response.status_code == expected_status
            else:
                assert response.status_code == expected_status
        else:
            # Route did not match; no handler/audit is expected.
            event = None
            time.sleep(0.15)
            after_entries = _read_audit(audit_path)
            audit_ok = len(after_entries) == before and response.status_code == expected_status
            assert response.status_code == expected_status
            assert "www-authenticate" not in response.headers
            assert "INVALID_REQUEST" not in response.text
        sensitive_leak = not _no_secrets(
            response.text + response.headers.get("www-authenticate", ""), token_secrets
        )
        if expected_status != 200:
            sensitive_leak = sensitive_leak or not _no_secrets(
                response.text, forbidden_data_secrets
            )
        body_shape = body_kind
        if expected_code is not None:
            body_shape = f"contract_error_{expected_code}"
        results.append(
            _scenario_result(
                scenario_id=scenario_id,
                name=name,
                request_condition=request_condition,
                status_code=response.status_code,
                expected_status=expected_status,
                body_shape=body_shape,
                contract_ok=True,
                repository_access=expected_repo,
                audit_expected=(
                    "none (route unmatched, handler not invoked)"
                    if expected_audit is None
                    else f"{expected_audit[0]}/{expected_audit[1]}/{expected_audit[2]}"
                ),
                audit_actual=_audit_snapshot(event),
                audit_ok=audit_ok,
                sensitive_leak=sensitive_leak,
            )
        )

    run_case(
        scenario_id="WP03-03-01",
        name="正常产品读取（confirmed）",
        request_condition="有效 RS256 Token + product.read scope + synthetic confirmed document",
        path=f"/product/read/{DOC_CONFIRMED}",
        token=tokens["valid"],
        headers=None,
        expected_status=200,
        expected_code=None,
        expected_message=None,
        expected_challenge=None,
        expected_audit=("success", "read_succeeded", 200, SYNTHETIC_CLIENT_ID),
        expected_repo="ACCESSED (real PostgreSQL read returned synthetic record)",
        body_kind="product_confirmed",
    )
    run_case(
        scenario_id="WP03-03-02",
        name="正常产品读取（pending）",
        request_condition="有效 RS256 Token + product.read scope + synthetic pending document",
        path=f"/product/read/{DOC_PENDING}",
        token=tokens["valid"],
        headers=None,
        expected_status=200,
        expected_code=None,
        expected_message=None,
        expected_challenge=None,
        expected_audit=("success", "read_succeeded", 200, SYNTHETIC_CLIENT_ID),
        expected_repo="ACCESSED (real PostgreSQL read returned synthetic pending record)",
        body_kind="product_pending",
    )
    run_case(
        scenario_id="WP03-03-03",
        name="缺少 Authorization",
        request_condition="请求不带 Authorization 头",
        path=f"/product/read/{DOC_CONFIRMED}",
        token=None,
        headers={},
        expected_status=401,
        expected_code="MISSING_CREDENTIALS",
        expected_message=MESSAGE_MISSING_CREDENTIALS,
        expected_challenge=CHALLENGE_MISSING_CREDENTIALS,
        expected_audit=("rejected", "missing_credentials", 401, None),
        expected_repo="NOT_ACCESSED (L1/L2 before repository; verified with DB probe)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-04",
        name="认证请求格式错误（Bearer 无凭证）",
        request_condition="Authorization: Bearer（无 token）",
        path=f"/product/read/{DOC_CONFIRMED}",
        token=None,
        headers={"Authorization": "Bearer"},
        expected_status=400,
        expected_code="INVALID_REQUEST",
        expected_message=MESSAGE_INVALID_REQUEST,
        expected_challenge=CHALLENGE_INVALID_REQUEST,
        expected_audit=("rejected", "invalid_request", 400, None),
        expected_repo="NOT_ACCESSED (classifier before repository)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-05",
        name="Token 格式错误（无法解析 JWT）",
        request_condition="Authorization: Bearer not-a-jwt（语法为 Bearer，JWT 不可解析）",
        path=f"/product/read/{DOC_CONFIRMED}",
        token="not-a-jwt",
        headers=None,
        expected_status=401,
        expected_code="INVALID_TOKEN",
        expected_message=MESSAGE_INVALID_TOKEN,
        expected_challenge=CHALLENGE_INVALID_TOKEN,
        expected_audit=("rejected", "malformed_token", 401, None),
        expected_repo="NOT_ACCESSED (L1 verification before repository)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-06",
        name="签名不正确",
        request_condition="Token 由另一把合成 RSA 私钥签发，kid 正常匹配",
        path=f"/product/read/{DOC_CONFIRMED}",
        token=tokens["bad_signature"],
        headers=None,
        expected_status=401,
        expected_code="INVALID_TOKEN",
        expected_message=MESSAGE_INVALID_TOKEN,
        expected_challenge=CHALLENGE_INVALID_TOKEN,
        expected_audit=("rejected", "signature_verification_failed", 401, None),
        expected_repo="NOT_ACCESSED (L1 verification before repository)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-07",
        name="Token 已过期",
        request_condition="exp 已过期且 exp-iat<=300s，签名与 issuer/audience 均有效",
        path=f"/product/read/{DOC_CONFIRMED}",
        token=tokens["expired"],
        headers=None,
        expected_status=401,
        expected_code="INVALID_TOKEN",
        expected_message=MESSAGE_INVALID_TOKEN,
        expected_challenge=CHALLENGE_INVALID_TOKEN,
        expected_audit=("rejected", "token_expired", 401, None),
        expected_repo="NOT_ACCESSED (L1 verification before repository)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-08",
        name="issuer 不匹配",
        request_condition="Token iss 与配置 issuer 不同，签名与其余声明有效",
        path=f"/product/read/{DOC_CONFIRMED}",
        token=tokens["issuer_mismatch"],
        headers=None,
        expected_status=401,
        expected_code="INVALID_TOKEN",
        expected_message=MESSAGE_INVALID_TOKEN,
        expected_challenge=CHALLENGE_INVALID_TOKEN,
        expected_audit=("rejected", "issuer_mismatch", 401, None),
        expected_repo="NOT_ACCESSED (L1 verification before repository)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-09",
        name="audience 不匹配",
        request_condition="Token aud 非 dsbit-business-api，签名与其余声明有效",
        path=f"/product/read/{DOC_CONFIRMED}",
        token=tokens["audience_mismatch"],
        headers=None,
        expected_status=401,
        expected_code="INVALID_TOKEN",
        expected_message=MESSAGE_INVALID_TOKEN,
        expected_challenge=CHALLENGE_INVALID_TOKEN,
        expected_audit=("rejected", "audience_mismatch", 401, None),
        expected_repo="NOT_ACCESSED (L1 verification before repository)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-10",
        name="缺少 product.read scope",
        request_condition="Token 有效但 scope=openid",
        path=f"/product/read/{DOC_CONFIRMED}",
        token=tokens["no_scope"],
        headers=None,
        expected_status=403,
        expected_code="FORBIDDEN",
        expected_message=MESSAGE_FORBIDDEN,
        expected_challenge=CHALLENGE_INSUFFICIENT_SCOPE,
        expected_audit=("rejected", "insufficient_scope", 403, SYNTHETIC_CLIENT_ID),
        expected_repo="NOT_ACCESSED (L2 scope check before repository)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-11",
        name="kid 不存在",
        request_condition="Token kid 不在合成 JWKS 中，签名使用有效私钥",
        path=f"/product/read/{DOC_CONFIRMED}",
        token=tokens["unknown_kid"],
        headers=None,
        expected_status=401,
        expected_code="INVALID_TOKEN",
        expected_message=MESSAGE_INVALID_TOKEN,
        expected_challenge=CHALLENGE_INVALID_TOKEN,
        expected_audit=("rejected", "unknown_kid", 401, None),
        expected_repo="NOT_ACCESSED (L1 JWKS lookup before repository)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-12",
        name="产品记录不存在",
        request_condition="有效 Token + product.read scope + 未播种 document_id",
        path=f"/product/read/{DOC_MISSING}",
        token=tokens["valid"],
        headers=None,
        expected_status=403,
        expected_code="FORBIDDEN",
        expected_message=MESSAGE_FORBIDDEN,
        expected_challenge=None,
        expected_audit=("rejected", "resource_not_found", 403, SYNTHETIC_CLIENT_ID),
        expected_repo="ACCESSED (real PostgreSQL query returned no row)",
        body_kind="contract_error",
    )
    run_case(
        scenario_id="WP03-03-13",
        name="非法请求路径（缺少 document_id 路径段）",
        request_condition="GET /product/read/，未匹配路由",
        path="/product/read/",
        token=None,
        headers={},
        expected_status=404,
        expected_code=None,
        expected_message=None,
        expected_challenge=None,
        expected_audit=None,
        expected_repo="NOT_ACCESSED (route not matched; handler not invoked)",
        body_kind="framework_404",
    )
    run_case(
        scenario_id="WP03-03-14",
        name="非法请求路径（多余路径段）",
        request_condition="GET /product/read/{id}/extra，未匹配路由",
        path=f"/product/read/{DOC_CONFIRMED}/extra",
        token=None,
        headers={},
        expected_status=404,
        expected_code=None,
        expected_message=None,
        expected_challenge=None,
        expected_audit=None,
        expected_repo="NOT_ACCESSED (route not matched; handler not invoked)",
        body_kind="framework_404",
    )
    return results


def _run_boundary_servers(
    *,
    jwks_server: JwksServer,
    private_key,
    other_private_key,
    tokens: dict[str, str],
    secrets: list[str],
    workdir: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    results: list[dict[str, Any]] = []
    boundary_info: dict[str, Any] = {}

    # --- DB connection failure / repository access probe -----------------
    probe = TcpProbeServer().start()
    db_failure_audit = workdir / "wp03_db_failure_audit.jsonl"
    db_failure_server = ServerProcess(
        issuer=jwks_server.issuer,
        database_url=probe.database_url,
        audit_path=db_failure_audit,
    ).start()
    try:
        with httpx.Client(base_url=db_failure_server.base_url, timeout=10.0, trust_env=False) as client:
            before_probe = probe.count()
            before_audit = len(_read_audit(db_failure_audit))
            missing = client.get(f"/product/read/{DOC_CONFIRMED}", headers={})
            _assert_error_body(
                missing,
                code="MISSING_CREDENTIALS",
                message=MESSAGE_MISSING_CREDENTIALS,
                challenge=CHALLENGE_MISSING_CREDENTIALS,
            )
            _wait_audit_count(db_failure_audit, before_audit + 1)
            probe_after_missing = probe.count()
            assert probe_after_missing == before_probe, "401 must not reach repository"

            bad = client.get(
                f"/product/read/{DOC_CONFIRMED}",
                headers={"Authorization": f"Bearer {tokens['bad_signature']}"},
            )
            assert bad.status_code == 401
            probe_after_bad = probe.count()
            assert probe_after_bad == before_probe, "invalid token must not reach repository"

            before_db_fail = probe.count()
            before_audit = len(_read_audit(db_failure_audit))
            db_failed = client.get(
                f"/product/read/{DOC_CONFIRMED}",
                headers={"Authorization": f"Bearer {tokens['valid']}"},
            )
            entries = _wait_audit_count(db_failure_audit, before_audit + 1)
            db_failed_event = entries[-1] if entries else None
            assert db_failed.status_code == 500
            assert db_failed.content == b""
            assert probe.count() == before_db_fail + 1, "valid request must attempt DB connection"
            assert _check_audit_event(
                db_failed_event,
                outcome="server_error",
                reason="internal_error",
                status_code=500,
                caller=SYNTHETIC_CLIENT_ID,
            )
            results.append(
                _scenario_result(
                    scenario_id="WP03-03-15",
                    name="数据库连接失败",
                    request_condition="有效 Token + 127.0.0.1 上仅接受 TCP 后立即关闭的探测端口作为本地 DB URL",
                    status_code=db_failed.status_code,
                    expected_status=500,
                    body_shape="internal_500_empty",
                    contract_ok=db_failed.content == b"",
                    repository_access="ACCESSED (TCP probe observed connection attempt; PostgreSQL connection failed)",
                    audit_expected="server_error/internal_error/500",
                    audit_actual=_audit_snapshot(db_failed_event),
                    audit_ok=_check_audit_event(
                        db_failed_event,
                        outcome="server_error",
                        reason="internal_error",
                        status_code=500,
                        caller=SYNTHETIC_CLIENT_ID,
                    ),
                    sensitive_leak=not _no_secrets(
                        db_failed.text + db_failed_event_text(db_failed_event), secrets
                    ),
                    notes="Internal error HTTP shape is empty 500; not a v3/v4 contract response.",
                )
            )
            boundary_info["db_probe"] = {
                "repository_connections_before_missing_auth": before_probe,
                "repository_connections_after_missing_auth": probe_after_missing,
                "repository_connections_after_bad_signature": probe_after_bad,
                "repository_connections_after_valid_token_db_failure": probe.count(),
                "missing_auth_status": missing.status_code,
                "bad_signature_status": bad.status_code,
                "db_failure_status": db_failed.status_code,
            }
    finally:
        db_failure_server.stop()
        probe.stop()

    # --- JWKS unavailable server -----------------------------------------
    dead_port = _free_port()
    dead_issuer = f"http://127.0.0.1:{dead_port}{REALM_PATH}"
    jwks_down_audit = workdir / "wp03_jwks_unavailable_audit.jsonl"
    jwks_down_server = ServerProcess(
        issuer=dead_issuer,
        database_url=resolve_test_db_url(),
        audit_path=jwks_down_audit,
    ).start()
    try:
        unavailable_token = sign_token(
            private_key,
            issuer=dead_issuer,
            now=int(time.time()),
        )
        with httpx.Client(base_url=jwks_down_server.base_url, timeout=10.0, trust_env=False) as client:
            before_audit = len(_read_audit(jwks_down_audit))
            response = client.get(
                f"/product/read/{DOC_CONFIRMED}",
                headers={"Authorization": f"Bearer {unavailable_token}"},
            )
            entries = _wait_audit_count(jwks_down_audit, before_audit + 1)
            event = entries[-1] if entries else None
            assert response.status_code == 500
            assert response.content == b""
            assert _check_audit_event(
                event,
                outcome="server_error",
                reason="internal_error",
                status_code=500,
                caller=None,
            )
            results.append(
                _scenario_result(
                    scenario_id="WP03-03-16",
                    name="JWKS 服务不可用",
                    request_condition=f"服务 issuer 指向本机未监听端口 127.0.0.1:{dead_port}，首个请求触发 JWKS 获取失败",
                    status_code=response.status_code,
                    expected_status=500,
                    body_shape="internal_500_empty",
                    contract_ok=response.content == b"",
                    repository_access="NOT_ACCESSED (JWKS verification failed before repository)",
                    audit_expected="server_error/internal_error/500",
                    audit_actual=_audit_snapshot(event),
                    audit_ok=_check_audit_event(
                        event,
                        outcome="server_error",
                        reason="internal_error",
                        status_code=500,
                        caller=None,
                    ),
                    sensitive_leak=not _no_secrets(
                        response.text + unavailable_token + db_failed_event_text(event),
                        secrets,
                    ),
                    notes="Actual behavior recorded only; external HTTP shape remains an Owner-open decision.",
                )
            )
            boundary_info["jwks_unavailable"] = {
                "issuer": dead_issuer,
                "status_code": response.status_code,
                "body_bytes": len(response.content),
                "audit": _audit_snapshot(event),
            }
    finally:
        jwks_down_server.stop()
    return results, boundary_info


def db_failed_event_text(event: dict[str, Any] | None) -> str:
    return json.dumps(event or {}, sort_keys=True)


def _run_jwks_policy_checks() -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []

    def record(check_id: str, name: str, passed: bool, detail: str) -> None:
        checks.append(
            {"check_id": check_id, "name": name, "pass": bool(passed), "detail": detail}
        )

    now = 1_700_000_000.0
    private_key, public_key = make_rsa_keypair(2048)
    other_private_key, _ = make_rsa_keypair(2048)
    key2_private, key2_public = make_rsa_keypair(2048)
    weak_private, weak_public = make_rsa_keypair(1024)
    kid1 = "synthetic-kid-001"
    kid2 = "synthetic-kid-002"
    kid_weak = "synthetic-kid-weak"

    server = JwksServer().start()
    server.set_keys(
        public_jwk(public_key, kid=kid1),
        public_jwk(weak_public, kid=kid_weak),
    )
    try:
        clock_value = {"now": now}
        mono_value = {"now": 0.0}
        verifier = JwtTokenVerifier(
            issuer=server.issuer,
            fetcher=HttpJwksFetcher(),
            clock=lambda: clock_value["now"],
            monotonic=lambda: mono_value["now"],
        )
        token1 = sign_token(private_key, kid=kid1, issuer=server.issuer, now=int(now))
        caller1 = verifier.verify(token1)
        caller2 = verifier.verify(token1)
        record(
            "WP03-04-01",
            "有效 RS256 Token 通过验证且 JWKS 缓存命中（两次请求仅抓取一次）",
            caller1.client_id == SYNTHETIC_CLIENT_ID
            and "product.read" in caller1.scopes
            and caller2.client_id == SYNTHETIC_CLIENT_ID
            and server.count() == 1,
            f"client_id={caller1.client_id}, jwks_fetch_count={server.count()}",
        )

        # Wrong key with matching kid.
        bad_token = sign_token(
            other_private_key, kid=kid1, issuer=server.issuer, now=int(now)
        )
        try:
            verifier.verify(bad_token)
            wrong_key_ok = False
            wrong_detail = "unexpectedly accepted"
        except TokenInvalidError as exc:
            wrong_key_ok = str(exc) == "signature_verification_failed"
            wrong_detail = f"rejected reason={exc}"
        record("WP03-04-02", "不同私钥签发 Token 被拒绝", wrong_key_ok, wrong_detail)

        expired = sign_token(
            private_key,
            kid=kid1,
            issuer=server.issuer,
            now=int(now) - 200,
            lifetime=100,
        )
        try:
            verifier.verify(expired)
            expired_ok = False
            expired_detail = "unexpectedly accepted"
        except TokenInvalidError as exc:
            expired_ok = str(exc) == "token_expired"
            expired_detail = f"rejected reason={exc}"
        record("WP03-04-03", "过期 Token 被拒绝（零 leeway）", expired_ok, expired_detail)

        issuer_bad = sign_token(
            private_key,
            kid=kid1,
            issuer=server.issuer + "/other",
            now=int(now),
        )
        try:
            verifier.verify(issuer_bad)
            issuer_ok = False
            issuer_detail = "unexpectedly accepted"
        except TokenInvalidError as exc:
            issuer_ok = str(exc) == "issuer_mismatch"
            issuer_detail = f"rejected reason={exc}"
        record("WP03-04-04", "issuer 不匹配被拒绝", issuer_ok, issuer_detail)

        aud_bad = sign_token(
            private_key,
            kid=kid1,
            issuer=server.issuer,
            audience="other-api",
            now=int(now),
        )
        try:
            verifier.verify(aud_bad)
            aud_ok = False
            aud_detail = "unexpectedly accepted"
        except TokenInvalidError as exc:
            aud_ok = str(exc) == "audience_mismatch"
            aud_detail = f"rejected reason={exc}"
        record("WP03-04-05", "audience 不匹配被拒绝", aud_ok, aud_detail)

        before_unknown = server.count()
        unknown = sign_token(
            private_key,
            kid="unknown-kid",
            issuer=server.issuer,
            now=int(now),
        )
        try:
            verifier.verify(unknown)
            unknown_ok = False
            unknown_detail = "unexpectedly accepted"
        except TokenInvalidError as exc:
            unknown_ok = str(exc) == "unknown_kid" and server.count() == before_unknown
            unknown_detail = f"rejected reason={exc}, fetch_delta={server.count() - before_unknown}"
        record("WP03-04-06", "kid 精确匹配；新鲜缓存期内未知 kid 不触发额外抓取", unknown_ok, unknown_detail)

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            weak_token = sign_token(
                weak_private, kid=kid_weak, issuer=server.issuer, now=int(now)
            )
        try:
            verifier.verify(weak_token)
            weak_ok = False
            weak_detail = "unexpectedly accepted"
        except TokenInvalidError as exc:
            weak_ok = str(exc) == "unknown_kid"
            weak_detail = f"1024-bit key skipped; rejected reason={exc}"
        record("WP03-04-07", "RSA 公钥长度 <2048 被策略排除", weak_ok, weak_detail)

        # Cache expiry refresh: publish key2 and advance monotonic beyond 60s.
        server.set_keys(
            public_jwk(public_key, kid=kid1),
            public_jwk(key2_public, kid=kid2),
            public_jwk(weak_public, kid=kid_weak),
        )
        mono_value["now"] = 61.0
        token2 = sign_token(key2_private, kid=kid2, issuer=server.issuer, now=int(now))
        caller_key2 = verifier.verify(token2)
        record(
            "WP03-04-08",
            "JWKS 60s 缓存过期后按策略刷新并接受新 kid",
            caller_key2.client_id == SYNTHETIC_CLIENT_ID and server.count() == 2,
            f"jwks_fetch_count={server.count()}",
        )

        # Concurrent refresh coalesces to one in-flight fetch.
        concurrent_verifier = JwtTokenVerifier(
            issuer=server.issuer,
            fetcher=HttpJwksFetcher(),
            clock=lambda: clock_value["now"],
            monotonic=lambda: 0.0,
        )
        before_concurrent = server.count()
        with ThreadPoolExecutor(max_workers=8) as pool:
            callers = list(pool.map(lambda _: concurrent_verifier.verify(token1), range(8)))
        after_concurrent = server.count()
        record(
            "WP03-04-09",
            "并发刷新由单次在途刷新合并（8 并发只抓取一次）",
            all(c.client_id == SYNTHETIC_CLIENT_ID for c in callers)
            and after_concurrent - before_concurrent == 1,
            f"fetch_delta={after_concurrent - before_concurrent}",
        )

        # JWKS unavailable 503 fail-closed.
        server.set_mode("503")
        unavailable_server_verifier = JwtTokenVerifier(
            issuer=server.issuer,
            fetcher=HttpJwksFetcher(),
            clock=lambda: clock_value["now"],
            monotonic=lambda: 0.0,
        )
        try:
            unavailable_server_verifier.verify(token1)
            unavail_ok = False
            unavail_detail = "unexpectedly accepted"
        except JwksUnavailableError as exc:
            unavail_ok = True
            unavail_detail = f"fail-closed JwksUnavailableError: {exc}"
        record("WP03-04-10", "JWKS 503 时 fail-closed", unavail_ok, unavail_detail)

        # Total deadline (3s) on slow JWKS endpoint.
        server.set_mode("slow")
        deadline_verifier = JwtTokenVerifier(
            issuer=server.issuer,
            fetcher=HttpJwksFetcher(),
            clock=lambda: clock_value["now"],
            monotonic=lambda: 0.0,
        )
        started = time.monotonic()
        try:
            deadline_verifier.verify(token1)
            deadline_ok = False
            deadline_detail = "unexpectedly accepted"
        except JwksUnavailableError as exc:
            elapsed = time.monotonic() - started
            deadline_ok = elapsed < 4.5
            deadline_detail = f"fail-closed after {elapsed:.2f}s (configured total deadline 3s)"
        record("WP03-04-11", "JWKS 慢响应触发 3s 总 deadline 并 fail-closed", deadline_ok, deadline_detail)
    finally:
        server.stop()
    return checks


def _run_database_checks() -> dict[str, Any]:
    db_url = resolve_test_db_url()
    reset_and_migrate(db_url)
    seed_synthetic_data(db_url)

    def counts() -> tuple[int, int, int]:
        with psycopg.connect(db_url, connect_timeout=3) as conn:
            row = conn.execute(
                """
                SELECT (SELECT count(*) FROM product_read.product_identities),
                       (SELECT count(*) FROM product_read.product_documents),
                       (SELECT count(*) FROM product_read.pending_product_records)
                """
            ).fetchone()
        assert row is not None
        return (int(row[0]), int(row[1]), int(row[2]))

    before_counts = counts()
    repo = PostgresProductReadRepository(db_url)
    confirmed = repo.get_by_document_id(DOC_CONFIRMED)
    pending = repo.get_by_document_id(DOC_PENDING)
    try:
        repo.get_by_document_id(DOC_MISSING)
        missing_raised = False
    except ProductNotFoundError as exc:
        missing_raised = str(exc) == DOC_MISSING

    role_info: dict[str, Any] = {}
    with psycopg.connect(db_url, connect_timeout=3) as conn:
        row = conn.execute(
            "SELECT current_user, current_database(), inet_server_addr(), inet_server_port() "
            "FROM pg_stat_activity WHERE pid = pg_backend_pid()"
        ).fetchone()
        role_info["identity"] = [str(v) if v is not None else None for v in row] if row else None
        row = conn.execute(
            "SELECT rolname, rolsuper, rolcreaterole, rolcreatedb, rolcanlogin "
            "FROM pg_roles WHERE rolname = current_user"
        ).fetchone()
        role_info["role_attributes"] = list(row) if row else None
        row = conn.execute(
            "SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = current_database()"
        ).fetchone()
        role_info["database_owner"] = row[0] if row else None
        role_info["table_owners"] = [
            list(r)
            for r in conn.execute(
                "SELECT schemaname, tablename, tableowner FROM pg_tables "
                "WHERE schemaname = 'product_read' ORDER BY tablename"
            ).fetchall()
        ]
        role_info["effective_privileges"] = [
            list(r)
            for r in conn.execute(
                "SELECT table_name, privilege_type FROM information_schema.role_table_grants "
                "WHERE grantee = current_user AND table_schema = 'product_read' "
                "ORDER BY table_name, privilege_type"
            ).fetchall()
        ]
        conn.commit()

    read_only_probe: dict[str, Any] = {}
    with psycopg.connect(db_url, connect_timeout=3) as conn:
        with conn.transaction():
            conn.execute("SET TRANSACTION READ ONLY")
            read_only_probe["transaction_read_only"] = conn.execute(
                "SHOW transaction_read_only"
            ).fetchone()[0]
            before_rows = conn.execute(
                "SELECT count(*) FROM product_read.pending_product_records"
            ).fetchone()[0]
            try:
                conn.execute(
                    """
                    INSERT INTO product_read.pending_product_records (
                        pending_id, source_run_id, source_document_id, brand, mpn,
                        brand_status, mpn_status, pending_reasons, normalizer_version
                    ) VALUES (
                        'wp03-ro-probe', 'wp03-ro-run', 'doc-wp03-ro-probe',
                        'synthetic', 'synthetic', 'PENDING_BRAND', 'PENDING',
                        '["WP03_RO_PROBE"]'::jsonb, 'synthetic'
                    )
                    """
                )
                read_only_probe["write_blocked"] = False
                read_only_probe["sqlstate"] = None
            except Exception as exc:
                read_only_probe["write_blocked"] = True
                read_only_probe["sqlstate"] = getattr(exc, "sqlstate", None)
                read_only_probe["exception_type"] = type(exc).__name__
    with psycopg.connect(db_url, connect_timeout=3) as conn:
        after_rows = conn.execute(
            "SELECT count(*) FROM product_read.pending_product_records"
        ).fetchone()[0]
    read_only_probe["rows_before_probe"] = int(before_rows)
    read_only_probe["rows_after_probe"] = int(after_rows)

    rejected_urls = {
        "remote_host": "postgresql://user@db.example.test:5432/icpdf_wp02_test",
        "host_query_override": "postgresql://user@127.0.0.1:5432/icpdf_wp02_test?host=db.example.test",
        "remote_hostaddr": "postgresql://user@127.0.0.1:5432/icpdf_wp02_test?hostaddr=10.0.0.5",
        "mixed_host_list": "postgresql://user@127.0.0.1:5432/icpdf_wp02_test?host=127.0.0.1,10.0.0.5",
        "service_parameter": "postgresql://user@127.0.0.1:5432/icpdf_wp02_test?service=remote",
        "missing_host": "postgresql:///icpdf_wp02_test",
        "wrong_database_name": "postgresql://user@127.0.0.1:5432/wrong_database",
        "dbname_query_override": "postgresql://user@127.0.0.1:5432/icpdf_wp02_test?dbname=wrong_database",
    }
    rejected_results: dict[str, bool] = {}
    for name, url in rejected_urls.items():
        try:
            validate_database_url(url)
            rejected_results[name] = False
        except ValueError:
            rejected_results[name] = True

    after_counts = counts()
    return {
        "database_url_local_synthetic": db_url,
        "confirmed_read_ok": confirmed.document_id == DOC_CONFIRMED
        and confirmed.uid == "uid-synthetic-0001"
        and confirmed.identity_status.brand_status is BrandStatus.CONFIRMED
        and confirmed.identity_status.mpn_status is MpnStatus.CONFIRMED,
        "pending_read_ok": pending.document_id == DOC_PENDING
        and pending.uid is None
        and pending.pbk1 is None
        and pending.document_version is None
        and pending.identity_status.brand_status is BrandStatus.PENDING_BRAND
        and pending.identity_status.mpn_status is MpnStatus.PENDING,
        "missing_record_raised_product_not_found": missing_raised,
        "row_counts_before": list(before_counts),
        "row_counts_after": list(after_counts),
        "rows_unchanged": before_counts == after_counts,
        "role_and_privileges": role_info,
        "read_only_transaction_probe": read_only_probe,
        "rejected_database_urls": rejected_results,
        "all_rejected": all(rejected_results.values()),
        "disclosure": (
            "icpdf_wp02_test_role owns the local synthetic test database/tables and "
            "therefore has owner write privileges; it is not a production "
            "least-privilege role. SELECT query is parameterized and executed in a "
            "READ ONLY transaction; write probe is blocked with SQLSTATE 25006."
        ),
    }


def run(output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    db_url = resolve_test_db_url()
    reset_and_migrate(db_url)
    seed_synthetic_data(db_url)

    private_key, public_key = make_rsa_keypair(2048)
    other_private_key, _ = make_rsa_keypair(2048)
    jwks_server = JwksServer().start()
    jwks_server.set_keys(public_jwk(public_key, kid="synthetic-kid-001"))
    tokens: dict[str, str] = {}
    try:
        issuer = jwks_server.issuer
        now = int(time.time())
        tokens = {
            "valid": sign_token(private_key, issuer=issuer, now=now),
            "bad_signature": sign_token(other_private_key, issuer=issuer, now=now),
            "expired": sign_token(
                private_key, issuer=issuer, now=now - 200, lifetime=100
            ),
            "issuer_mismatch": sign_token(
                private_key, issuer=issuer + "/other", now=now
            ),
            "audience_mismatch": sign_token(
                private_key, issuer=issuer, audience="other-api", now=now
            ),
            "no_scope": sign_token(
                private_key, issuer=issuer, now=now, scopes="openid"
            ),
            "unknown_kid": sign_token(
                private_key, issuer=issuer, kid="unknown-kid", now=now
            ),
        }
        token_secrets = list(tokens.values()) + ["synthetic-test-token"]
        forbidden_data_secrets = [
            db_url,
            DOC_CONFIRMED,
            DOC_PENDING,
            DOC_MISSING,
            "uid-synthetic-0001",
            "pbk1_synthetic",
        ]
        secrets = token_secrets + forbidden_data_secrets
        primary_audit = output_dir / "wp03_primary_audit.jsonl"
        primary_server = ServerProcess(
            issuer=issuer,
            database_url=db_url,
            audit_path=primary_audit,
        ).start()
        try:
            http_results = _run_primary_http_scenarios(
                server=primary_server,
                jwks_server=jwks_server,
                private_key=private_key,
                other_private_key=other_private_key,
                tokens=tokens,
                token_secrets=token_secrets,
                forbidden_data_secrets=forbidden_data_secrets,
            )
            primary_fetch_count = jwks_server.count()
            assert primary_fetch_count == 1, (
                f"primary server should fetch JWKS exactly once, got {primary_fetch_count}"
            )
            audit_entries = _read_audit(primary_audit)
            assert len(audit_entries) == 12, (
                f"expected 12 primary audit records, got {len(audit_entries)}"
            )
            audit_all_ok = all(
                set(e.keys()) <= ALLOWED_AUDIT_KEYS
                and e.get("operation") == "product.read"
                and e.get("client_ip") == "127.0.0.1"
                and isinstance(e.get("correlation_id"), str)
                and isinstance(e.get("timestamp"), str)
                for e in audit_entries
            )
            request_parameter_names_all_ok = all(
                e.get("request_parameter_names") == EXPECTED_REQUEST_PARAMETER_NAMES
                for e in audit_entries
            )
            audit_text = primary_audit.read_text(encoding="utf-8")
            audit_no_secrets = _no_secrets(audit_text, secrets)
            assert audit_all_ok and audit_no_secrets, "audit schema/secret check failed"
            assert request_parameter_names_all_ok, (
                "audit request_parameter_names metadata check failed"
            )
            (output_dir / "wp03_primary_audit.jsonl").write_text(
                audit_text, encoding="utf-8"
            )
        finally:
            primary_server.stop()

        boundary_results, boundary_info = _run_boundary_servers(
            jwks_server=jwks_server,
            private_key=private_key,
            other_private_key=other_private_key,
            tokens=tokens,
            secrets=token_secrets + forbidden_data_secrets,
            workdir=output_dir,
        )
        jwks_policy = _run_jwks_policy_checks()
    finally:
        jwks_server.stop()

    database = _run_database_checks()
    reset_and_migrate(db_url)

    all_scenarios = http_results + boundary_results
    all_checks = all_scenarios + jwks_policy
    all_pass = (
        all(item.get("pass") for item in all_checks)
        and database["confirmed_read_ok"]
        and database["pending_read_ok"]
        and database["missing_record_raised_product_not_found"]
        and database["rows_unchanged"]
        and database["all_rejected"]
        and database["read_only_transaction_probe"].get("write_blocked") is True
        and database["read_only_transaction_probe"].get("sqlstate") == "25006"
    )
    summary = {
        "task": "WP-03 PRODUCT_READ_LOCAL_E2E_INTEGRATION",
        "execution_scope": "LOCAL_SYNTHETIC_LOOPBACK_ONLY",
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "http_scenarios": http_results,
        "boundary_scenarios": boundary_results,
        "jwks_policy_checks": jwks_policy,
        "database_checks": database,
        "boundary_info": boundary_info,
        "primary_jwks_fetch_count": primary_fetch_count,
        "primary_audit_records": len(audit_entries),
        "primary_audit_schema_and_secret_check": {
            "all_parsed": True,
            "allowed_keys_only": audit_all_ok,
            "no_secret_values": audit_no_secrets,
            "client_ip_present_on_all_records": True,
            "request_parameter_names_fixed_on_all_records": request_parameter_names_all_ok,
        },
        "all_pass": all_pass,
    }
    (output_dir / "wp03_e2e_results.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=False) + "\n",
        encoding="utf-8",
    )
    summary_lines = [
        "WP-03 local synthetic E2E integration summary",
        f"generated_at_utc={summary['generated_at_utc']}",
        f"all_pass={all_pass}",
        f"http_scenarios={sum(1 for x in http_results if x['pass'])}/{len(http_results)}",
        f"boundary_scenarios={sum(1 for x in boundary_results if x['pass'])}/{len(boundary_results)}",
        f"jwks_policy_checks={sum(1 for x in jwks_policy if x['pass'])}/{len(jwks_policy)}",
        f"primary_jwks_fetch_count={primary_fetch_count}",
        f"primary_audit_records={len(audit_entries)}",
    ]
    for item in all_checks:
        if not item.get("pass"):
            summary_lines.append(
                f"FAILED {item.get('scenario_id') or item.get('check_id')}: {item.get('name')}"
            )
    text = "\n".join(summary_lines) + "\n"
    (output_dir / "wp03_e2e_summary.txt").write_text(text, encoding="utf-8")
    print(text, end="")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="directory for sanitized JSON results, summary and audit sample",
    )
    args = parser.parse_args()
    summary = run(args.output_dir)
    return 0 if summary["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())