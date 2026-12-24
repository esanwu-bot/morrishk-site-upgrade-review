#!/usr/bin/env python3
"""WP-04 local synthetic product.read business integration verification.

Uses only local loopback services and the isolated synthetic PostgreSQL test
database. Produces `wp04_results.json`, `wp04_summary.txt`,
`wp04_readonly_snapshot.json` and local audit JSONL evidence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import shutil
import socket
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
for _path in (str(REPO_ROOT), str(SRC_DIR)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import psycopg  # noqa: E402

from icpdf.api.postgres_repository import PostgresProductReadRepository  # noqa: E402
from icpdf.api.repository import (  # noqa: E402
    ProductNotFoundError,
    ProductReadAmbiguityError,
)
from tests.wp02_jwt_fixtures import (  # noqa: E402
    public_jwk,
    make_rsa_keypair,
    sign_token,
)
from tests.wp02_pg_fixtures import (  # noqa: E402
    reset_and_migrate,
    resolve_test_db_url,
)
from tests.wp04_product_read_fixtures import (  # noqa: E402
    WP04_DOC_AMBIGUOUS,
    WP04_DOC_CONFIRMED_A,
    WP04_DOC_CONFIRMED_B,
    WP04_DOC_CONFIRMED_NULL_VERSION,
    WP04_DOC_MISSING,
    WP04_DOC_PENDING_BOTH,
    WP04_DOC_PENDING_BRAND,
    WP04_DOC_PENDING_MPN_LOW_CONF,
    WP04_PBK1_AMBIGUOUS,
    WP04_PBK1_CONFIRMED,
    WP04_PBK1_NULL_VERSION,
    WP04_UID_AMBIGUOUS,
    WP04_UID_CONFIRMED,
    WP04_UID_NULL_VERSION,
    reset_and_seed_wp04,
    seed_wp04_synthetic_data,
)
from tools.wp03_local_e2e import (  # noqa: E402
    JwksServer,
    ServerProcess,
    TcpProbeServer,
    _free_port,
    _read_audit,
    _wait_audit_count,
)
from tools.wp04_local_client import (  # noqa: E402
    ProductReadClient,
    ProductReadClientResponse,
    ProductReadTransportError,
)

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
INTERNAL_FIELDS = {
    "pending_reasons",
    "evidence_ref",
    "source_run_id",
    "requested_mpn_raw",
    "brand_candidate_ref",
    "variant_key_candidate",
    "pending_id",
    "normalized_mpn",
    "brand_raw",
    "normalizer_version_at_creation",
    "lifecycle_status",
}
ALL_DOC_IDS = [
    WP04_DOC_CONFIRMED_A,
    WP04_DOC_CONFIRMED_B,
    WP04_DOC_CONFIRMED_NULL_VERSION,
    WP04_DOC_PENDING_BRAND,
    WP04_DOC_PENDING_MPN_LOW_CONF,
    WP04_DOC_PENDING_BOTH,
    WP04_DOC_AMBIGUOUS,
    WP04_DOC_MISSING,
]
SYNTHETIC_CLIENT_ID = "synthetic-client-01"
FROZEN_403_MESSAGE = "The caller is not authorized to access this resource."
FROZEN_401_MISSING_MESSAGE = "Authentication credentials are required."
FROZEN_401_INVALID_MESSAGE = "The access token is invalid."
CHALLENGE_MISSING = 'Bearer realm="dsbit-business-api"'
CHALLENGE_INVALID_TOKEN = (
    'Bearer realm="dsbit-business-api", error="invalid_token", '
    'error_description="The access token is invalid."'
)
CHALLENGE_INSUFFICIENT_SCOPE = (
    'Bearer realm="dsbit-business-api", error="insufficient_scope", '
    'error_description="The access token lacks the required scope.", '
    'scope="product.read"'
)
FROZEN_400_MESSAGE = "The authentication request is malformed."


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _reset_audit_path(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def _no_secrets(text: str, secrets: list[str]) -> bool:
    return not any(secret and secret in text for secret in secrets)


def _snapshot_database(db_url: str) -> dict[str, Any]:
    tables = {
        "product_identities": (
            "SELECT product_uid, pbk1, brand_norm, mpn_norm, variant_key, "
            "brand_status, mpn_status, identity_created_at, "
            "identity_updated_at, normalizer_version_at_creation "
            "FROM product_read.product_identities ORDER BY product_uid"
        ),
        "product_documents": (
            "SELECT document_id, product_uid, document_version, "
            "normalizer_version, created_at "
            "FROM product_read.product_documents ORDER BY document_id"
        ),
        "pending_product_records": (
            "SELECT pending_id, source_run_id, source_document_id, brand, mpn, "
            "brand_status, mpn_status, requested_mpn_raw, normalized_mpn, "
            "brand_raw, brand_candidate_ref, variant_key_candidate, "
            "pending_reasons, evidence_ref, document_version, "
            "normalizer_version, created_at, updated_at "
            "FROM product_read.pending_product_records ORDER BY pending_id"
        ),
    }
    snapshot: dict[str, Any] = {}
    with psycopg.connect(db_url, connect_timeout=3) as conn:
        for name, sql in tables.items():
            cur = conn.execute(sql)
            columns = [desc.name for desc in cur.description or []]
            rows = [
                {columns[i]: row[i] for i in range(len(columns))}
                for row in cur.fetchall()
            ]
            snapshot[name] = {
                "count": len(rows),
                "sha256": hashlib.sha256(
                    json.dumps(rows, sort_keys=True, default=str, ensure_ascii=False)
                    .encode("utf-8")
                ).hexdigest(),
                "rows": rows,
            }
    snapshot["combined_sha256"] = hashlib.sha256(
        json.dumps(
            {k: v["rows"] for k, v in snapshot.items() if isinstance(v, dict) and "rows" in v},
            sort_keys=True,
            default=str,
            ensure_ascii=False,
        ).encode("utf-8")
    ).hexdigest()
    return snapshot


def _readonly_write_probe(db_url: str) -> dict[str, Any]:
    result: dict[str, Any] = {
        "transaction_read_only": None,
        "write_blocked": False,
        "sqlstate": None,
        "exception_type": None,
        "pending_rows_before": None,
        "pending_rows_after": None,
    }
    with psycopg.connect(db_url, connect_timeout=3) as conn:
        try:
            with conn.transaction():
                conn.execute("SET TRANSACTION READ ONLY")
                result["transaction_read_only"] = conn.execute(
                    "SHOW transaction_read_only"
                ).fetchone()[0]
                result["pending_rows_before"] = conn.execute(
                    "SELECT count(*) FROM product_read.pending_product_records"
                ).fetchone()[0]
                conn.execute(
                    "UPDATE product_read.pending_product_records "
                    "SET brand = brand WHERE pending_id = %s",
                    ("pending-wp04-both-001",),
                )
        except psycopg.Error as exc:
            result["write_blocked"] = True
            result["sqlstate"] = exc.sqlstate
            result["exception_type"] = type(exc).__name__
        result["pending_rows_after"] = conn.execute(
            "SELECT count(*) FROM product_read.pending_product_records"
        ).fetchone()[0]
    return result


def _expected_product(
    *,
    uid: str | None,
    pbk1: str | None,
    brand: str,
    mpn: str,
    brand_status: str,
    mpn_status: str,
    document_id: str,
    document_version: str | None,
    normalizer_version: str,
) -> dict[str, Any]:
    return {
        "uid": uid,
        "pbk1": pbk1,
        "brand": brand,
        "mpn": mpn,
        "identity_status": {
            "brand_status": brand_status,
            "mpn_status": mpn_status,
        },
        "document_id": document_id,
        "document_version": document_version,
        "normalizer_version": normalizer_version,
    }


def _run_mapping_cases(db_url: str) -> list[dict[str, Any]]:
    repo = PostgresProductReadRepository(db_url)
    expected = {
        WP04_DOC_CONFIRMED_A: _expected_product(
            uid=WP04_UID_CONFIRMED,
            pbk1=WP04_PBK1_CONFIRMED,
            brand="texas instruments",
            mpn="lm358dr",
            brand_status="CONFIRMED",
            mpn_status="CONFIRMED",
            document_id=WP04_DOC_CONFIRMED_A,
            document_version="rev-wp04-a",
            normalizer_version="wp04-normalizer-v1",
        ),
        WP04_DOC_CONFIRMED_B: _expected_product(
            uid=WP04_UID_CONFIRMED,
            pbk1=WP04_PBK1_CONFIRMED,
            brand="texas instruments",
            mpn="lm358dr",
            brand_status="CONFIRMED",
            mpn_status="CONFIRMED",
            document_id=WP04_DOC_CONFIRMED_B,
            document_version="rev-wp04-b",
            normalizer_version="wp04-normalizer-v2",
        ),
        WP04_DOC_CONFIRMED_NULL_VERSION: _expected_product(
            uid=WP04_UID_NULL_VERSION,
            pbk1=WP04_PBK1_NULL_VERSION,
            brand="analog devices",
            mpn="ad8226armz",
            brand_status="CONFIRMED",
            mpn_status="CONFIRMED",
            document_id=WP04_DOC_CONFIRMED_NULL_VERSION,
            document_version=None,
            normalizer_version="wp04-normalizer-v1",
        ),
        WP04_DOC_PENDING_BRAND: _expected_product(
            uid=None,
            pbk1=None,
            brand="acme-synthetic",
            mpn="ne555dr",
            brand_status="PENDING_BRAND",
            mpn_status="CONFIRMED",
            document_id=WP04_DOC_PENDING_BRAND,
            document_version="rev-wp04-pending-brand",
            normalizer_version="wp04-normalizer-v1",
        ),
        WP04_DOC_PENDING_MPN_LOW_CONF: _expected_product(
            uid=None,
            pbk1=None,
            brand="microchip",
            mpn="mcp23017-sp",
            brand_status="CONFIRMED",
            mpn_status="PENDING",
            document_id=WP04_DOC_PENDING_MPN_LOW_CONF,
            document_version=None,
            normalizer_version="wp04-normalizer-v2",
        ),
        WP04_DOC_PENDING_BOTH: _expected_product(
            uid=None,
            pbk1=None,
            brand="unknown-brand-synthetic",
            mpn="unknown-mpn-synthetic",
            brand_status="PENDING_BRAND",
            mpn_status="PENDING",
            document_id=WP04_DOC_PENDING_BOTH,
            document_version=None,
            normalizer_version="wp04-normalizer-v1",
        ),
    }
    descriptions = {
        WP04_DOC_CONFIRMED_A: "已确认品牌+MPN，确认记录 A",
        WP04_DOC_CONFIRMED_B: "同一产品身份关联多条文档，按 document_id 精确返回文档 B",
        WP04_DOC_CONFIRMED_NULL_VERSION: "已确认记录但 document_version 缺失，返回 null 且不缺失字段",
        WP04_DOC_PENDING_BRAND: "品牌待确认、MPN 已确认，uid/pbk1 必须为 null",
        WP04_DOC_PENDING_MPN_LOW_CONF: "MPN 低置信度待人工复核，品牌已确认，uid/pbk1 必须为 null",
        WP04_DOC_PENDING_BOTH: "品牌与 MPN 双待确认，可选字段缺失且 document_version 为 null",
    }
    cases: list[dict[str, Any]] = []
    for doc_id, expected_body in expected.items():
        try:
            actual_body = repo.get_by_document_id(doc_id).model_dump(mode="json")
            internal_absent = not (set(actual_body.keys()) & INTERNAL_FIELDS)
            passed = actual_body == expected_body and internal_absent
            cases.append(
                {
                    "case_id": f"WP04-01-M{len(cases) + 1:02d}",
                    "name": descriptions[doc_id],
                    "document_id": doc_id,
                    "expected": expected_body,
                    "actual": actual_body,
                    "internal_fields_exposed": sorted(set(actual_body) & INTERNAL_FIELDS),
                    "pass": passed,
                }
            )
        except Exception as exc:  # pragma: no cover - failure evidence path
            cases.append(
                {
                    "case_id": f"WP04-01-M{len(cases) + 1:02d}",
                    "name": descriptions[doc_id],
                    "document_id": doc_id,
                    "expected": expected_body,
                    "actual_error": type(exc).__name__,
                    "pass": False,
                }
            )

    # Missing row must be ProductNotFoundError, not another product's data.
    try:
        repo.get_by_document_id(WP04_DOC_MISSING)
        cases.append(
            {
                "case_id": "WP04-01-M07",
                "name": "产品记录不存在：抛出 ProductNotFoundError",
                "document_id": WP04_DOC_MISSING,
                "expected": "ProductNotFoundError",
                "actual": "no exception",
                "pass": False,
            }
        )
    except ProductNotFoundError as exc:
        cases.append(
            {
                "case_id": "WP04-01-M07",
                "name": "产品记录不存在：抛出 ProductNotFoundError",
                "document_id": WP04_DOC_MISSING,
                "expected": "ProductNotFoundError",
                "actual": type(exc).__name__,
                "message_contains_document_id": WP04_DOC_MISSING in str(exc),
                "pass": True,
            }
        )
    except Exception as exc:  # pragma: no cover
        cases.append(
            {
                "case_id": "WP04-01-M07",
                "name": "产品记录不存在：抛出 ProductNotFoundError",
                "document_id": WP04_DOC_MISSING,
                "expected": "ProductNotFoundError",
                "actual": type(exc).__name__,
                "pass": False,
            }
        )

    # Same document_id present in both confirmed and pending tables must fail
    # closed as ambiguity, never pick one row arbitrarily.
    try:
        repo.get_by_document_id(WP04_DOC_AMBIGUOUS)
        cases.append(
            {
                "case_id": "WP04-01-M08",
                "name": "同一 document_id 同时存在于确认表与待确认表：拒绝任意选行",
                "document_id": WP04_DOC_AMBIGUOUS,
                "expected": "ProductReadAmbiguityError",
                "actual": "returned a row",
                "pass": False,
            }
        )
    except ProductReadAmbiguityError as exc:
        cases.append(
            {
                "case_id": "WP04-01-M08",
                "name": "同一 document_id 同时存在于确认表与待确认表：拒绝任意选行",
                "document_id": WP04_DOC_AMBIGUOUS,
                "expected": "ProductReadAmbiguityError",
                "actual": type(exc).__name__,
                "message_contains_document_id": WP04_DOC_AMBIGUOUS in str(exc),
                "pass": WP04_DOC_AMBIGUOUS not in str(exc),
            }
        )
    except Exception as exc:  # pragma: no cover
        cases.append(
            {
                "case_id": "WP04-01-M08",
                "name": "同一 document_id 同时存在于确认表与待确认表：拒绝任意选行",
                "document_id": WP04_DOC_AMBIGUOUS,
                "expected": "ProductReadAmbiguityError",
                "actual": type(exc).__name__,
                "pass": False,
            }
        )
    return cases


def _validate_exact_body(expected: dict[str, Any]):
    def _check(response: ProductReadClientResponse) -> bool:
        if response.body != expected:
            return False
        if set(response.body.keys()) & INTERNAL_FIELDS:
            return False
        return True

    return _check


def _run_wire_case(
    *,
    case_id: str,
    name: str,
    request_condition: str,
    client: ProductReadClient,
    document_id: str,
    expected_status: int,
    expected_outcome: str,
    expected_reason: str,
    expected_caller: str | None,
    audit_path: Path,
    secrets: list[str],
    expected_error_code: str | None = None,
    expected_message: str | None = None,
    expected_challenge: str | None = None,
    body_validator=None,
    expected_empty_body: bool = False,
    notes: str = "",
) -> tuple[dict[str, Any], ProductReadClientResponse | None]:
    before = len(_read_audit(audit_path))
    exc_name: str | None = None
    response: ProductReadClientResponse | None = None
    try:
        response = client.read_product(document_id)
    except Exception as exc:  # noqa: BLE001
        exc_name = type(exc).__name__
    entries = _wait_audit_count(audit_path, before + 1)
    new_events = entries[before:]
    event = new_events[-1] if new_events else None

    if response is None:
        return (
            {
                "case_id": case_id,
                "name": name,
                "request_condition": request_condition,
                "client_exception": exc_name,
                "pass": False,
                "notes": notes,
            },
            None,
        )

    contract_ok = response.status_code == expected_status
    if expected_status == 200:
        contract_ok = contract_ok and response.ok and response.error_code is None
        if body_validator is not None:
            contract_ok = contract_ok and bool(body_validator(response))
        if response.www_authenticate is not None:
            contract_ok = False
    elif expected_status in {400, 401, 403}:
        contract_ok = (
            contract_ok
            and response.error_code == expected_error_code
            and response.error_message == expected_message
            and isinstance(response.correlation_id, str)
            and bool(response.correlation_id)
        )
        if expected_challenge is None:
            contract_ok = contract_ok and response.www_authenticate is None
        else:
            contract_ok = contract_ok and response.www_authenticate == expected_challenge
    elif expected_status == 500:
        contract_ok = contract_ok and (response.body is None) == expected_empty_body
        if expected_empty_body:
            contract_ok = (
                contract_ok
                and response.body is None
                and response.error_code is None
                and response.error_message is None
            )

    if expected_status == 500 and expected_empty_body:
        leak_text = "" if response.body is None else json.dumps(response.body)
    elif expected_status == 200:
        leak_text = ""
    else:
        leak_text = json.dumps(response.body, ensure_ascii=False, default=str) + " "
        leak_text += response.www_authenticate or ""
    sensitive_leak = not _no_secrets(leak_text, secrets)

    audit_ok = event is not None
    audit_actual: dict[str, Any] | None = None
    if event is not None:
        audit_actual = {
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
        audit_ok = (
            set(event.keys()) <= ALLOWED_AUDIT_KEYS
            and event.get("operation") == "product.read"
            and event.get("outcome") == expected_outcome
            and event.get("reason") == expected_reason
            and event.get("status_code") == expected_status
            and event.get("client_ip") == "127.0.0.1"
            and event.get("request_parameter_names") == ["document_id"]
            and isinstance(event.get("correlation_id"), str)
            and isinstance(event.get("timestamp"), str)
        )
        if expected_caller is None:
            audit_ok = audit_ok and "caller_client_id" not in event
        else:
            audit_ok = audit_ok and event.get("caller_client_id") == expected_caller
        if response.correlation_id is not None:
            audit_ok = audit_ok and event.get("correlation_id") == response.correlation_id

    passed = bool(contract_ok and audit_ok and not sensitive_leak)
    result = {
        "case_id": case_id,
        "name": name,
        "request_condition": request_condition,
        "expected_status": expected_status,
        "http_status": response.status_code,
        "error_code": response.error_code,
        "has_correlation_id": bool(response.correlation_id),
        "body_shape": (
            "product_v3_success"
            if response.status_code == 200
            else ("empty_body_500" if expected_empty_body else "contract_error")
        ),
        "contract_ok": bool(contract_ok),
        "audit_expected": f"{expected_outcome}/{expected_reason}/{expected_status}",
        "audit_actual": audit_actual,
        "audit_ok": bool(audit_ok),
        "sensitive_leak": bool(sensitive_leak),
        "pass": passed,
        "notes": notes,
    }
    return result, response


class _LogCapture(logging.Handler):
    def __init__(self) -> None:
        super().__init__()
        self.messages: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.messages.append(self.format(record))


class _SilentServer:
    """Loopback server that accepts TCP and delays response to trigger timeout."""

    def __init__(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                time.sleep(1.0)
                try:
                    self.send_response(200)
                    self.end_headers()
                except OSError:
                    pass

            def log_message(self, format, *args):  # noqa: A002
                return

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        self._thread = threading.Thread(
            target=self._server.serve_forever, name="wp04-silent-http", daemon=True
        )

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self._server.server_port}"

    def start(self) -> "_SilentServer":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


def _run_boundary_servers(
    *,
    jwks_server: JwksServer,
    private_key,
    tokens: dict[str, str],
    db_url: str,
    secrets: list[str],
    output_dir: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    results: list[dict[str, Any]] = []
    boundary: dict[str, Any] = {}

    # Auth failure must not touch repository + DB unavailable must fail closed.
    probe = TcpProbeServer().start()
    db_audit = output_dir / "wp04_db_unavailable_audit.jsonl"
    _reset_audit_path(db_audit)
    db_server = ServerProcess(
        issuer=jwks_server.issuer,
        database_url=probe.database_url,
        audit_path=db_audit,
    ).start()
    try:
        before_probe = probe.count()
        with ProductReadClient(db_server.base_url, token=None) as no_auth_client:
            missing = no_auth_client.read_product(WP04_DOC_CONFIRMED_A)
        _wait_audit_count(db_audit, 1)
        after_missing = probe.count()
        with ProductReadClient(
            db_server.base_url, token=tokens["bad_signature"]
        ) as bad_client:
            bad = bad_client.read_product(WP04_DOC_CONFIRMED_A)
        _wait_audit_count(db_audit, 2)
        after_bad = probe.count()
        boundary["auth_no_repo_probe"] = {
            "missing_auth_status": missing.status_code,
            "bad_signature_status": bad.status_code,
            "probe_connections_before": before_probe,
            "probe_connections_after_missing_auth": after_missing,
            "probe_connections_after_bad_signature": after_bad,
            "pass": (
                missing.status_code == 401
                and bad.status_code == 401
                and before_probe == after_missing == after_bad
            ),
        }
        before_db_failure = probe.count()
        with ProductReadClient(db_server.base_url, token=tokens["valid"]) as db_client:
            db_case, db_response = _run_wire_case(
                case_id="WP04-02-13",
                name="数据库不可用",
                request_condition="有效合成 Token；数据库 URL 指向本机接受后立即关闭的 TCP 探测端口",
                client=db_client,
                document_id=WP04_DOC_CONFIRMED_A,
                expected_status=500,
                expected_outcome="server_error",
                expected_reason="internal_error",
                expected_caller=SYNTHETIC_CLIENT_ID,
                audit_path=db_audit,
                secrets=secrets,
                expected_empty_body=True,
                notes="Database connection failure follows the existing empty-body 500 internal-error path.",
            )
        boundary["db_unavailable"] = {
            "probe_connections_before_request": before_db_failure,
            "probe_connections_after_request": probe.count(),
            "response_status": db_response.status_code if db_response else None,
            "response_body_is_none": bool(db_response and db_response.body is None),
        }
        results.append(db_case)
    finally:
        db_server.stop()
        probe.stop()

    # JWKS unavailable must fail closed before repository access.
    probe2 = TcpProbeServer().start()
    dead_port = _free_port()
    dead_issuer = f"http://127.0.0.1:{dead_port}/realms/dsbit-business-api"
    jwks_audit = output_dir / "wp04_jwks_unavailable_audit.jsonl"
    _reset_audit_path(jwks_audit)
    jwks_down = ServerProcess(
        issuer=dead_issuer,
        database_url=probe2.database_url,
        audit_path=jwks_audit,
    ).start()
    try:
        unavailable_token = sign_token(
            private_key, issuer=dead_issuer, now=int(time.time())
        )
        secrets_with_dead_token = secrets + [unavailable_token]
        with ProductReadClient(jwks_down.base_url, token=unavailable_token) as jwks_client:
            jwks_case, jwks_response = _run_wire_case(
                case_id="WP04-02-14",
                name="JWKS 不可用",
                request_condition="服务 issuer 指向本机未监听端口；数据库 URL 指向 TCP 探测端口",
                client=jwks_client,
                document_id=WP04_DOC_CONFIRMED_A,
                expected_status=500,
                expected_outcome="server_error",
                expected_reason="internal_error",
                expected_caller=None,
                audit_path=jwks_audit,
                secrets=secrets_with_dead_token,
                expected_empty_body=True,
                notes="JWKS failure fails closed with empty 500; outward HTTP shape remains an Owner-open item.",
            )
        boundary["jwks_unavailable"] = {
            "probe_connections": probe2.count(),
            "response_status": jwks_response.status_code if jwks_response else None,
            "response_body_is_none": bool(jwks_response and jwks_response.body is None),
            "external_shape_owner_open": True,
        }
        results.append(jwks_case)
    finally:
        jwks_down.stop()
        probe2.stop()

    # Audit sink write failure on the success path must not return product data.
    audit_fail_path = output_dir / "wp04_audit_failure_target"
    audit_fail_server = ServerProcess(
        issuer=jwks_server.issuer,
        database_url=db_url,
        audit_path=audit_fail_path,
    ).start()
    try:
        _reset_audit_path(audit_fail_path)
        audit_fail_path.mkdir(parents=True)
        with ProductReadClient(audit_fail_server.base_url, token=tokens["valid"]) as c:
            response = c.read_product(WP04_DOC_CONFIRMED_A)
        passed = (
            response.status_code == 500
            and response.body is None
            and response.ok is False
            and response.error_code is None
        )
        results.append(
            {
                "case_id": "WP04-02-15",
                "name": "审计写入失败（成功读取路径）",
                "request_condition": "服务启动后把审计文件路径替换为目录，使 JSONL 追加失败；其余配置有效",
                "expected_status": 500,
                "http_status": response.status_code,
                "body_shape": "empty_body_500",
                "contract_ok": passed,
                "audit_expected": "required success audit write fails -> no product data",
                "audit_actual": None,
                "audit_ok": passed,
                "sensitive_leak": False,
                "pass": passed,
                "notes": "Operational error log is checked after server stop; product data must not be returned.",
            }
        )
    finally:
        audit_fail_server.stop()
    stderr = audit_fail_server.stderr
    log_ok = (
        "product.read audit_write_failed" in stderr
        and "attempted_outcome=success" in stderr
        and "attempted_reason=read_succeeded" in stderr
        and _no_secrets(
            stderr,
            secrets + [WP04_PBK1_CONFIRMED, WP04_UID_CONFIRMED, db_url],
        )
    )
    boundary["audit_write_failure"] = {
        "stderr_has_fixed_operational_error": "product.read audit_write_failed" in stderr,
        "stderr_has_no_sensitive_values": _no_secrets(
            stderr, secrets + [WP04_PBK1_CONFIRMED, WP04_UID_CONFIRMED, db_url]
        ),
        "pass": log_ok,
    }
    # Reflect operational log check in the case result.
    results[-1]["audit_ok"] = bool(results[-1]["audit_ok"] and log_ok)
    results[-1]["pass"] = bool(results[-1]["pass"] and log_ok)
    return results, boundary


def _run_client_checks(
    *,
    primary_base_url: str,
    token: str,
    log_messages: list[str],
    secrets: list[str],
) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []

    # Loopback-only configuration validation and no credentials in URL.
    config_ok = False
    config_detail: list[str] = []
    for bad_url in (
        "http://example.com:8000",
        "http://user:secret-pass@127.0.0.1:8000",
        "http://127.0.0.1",
        "http://127.0.0.1:8000/some/path",
    ):
        try:
            ProductReadClient(bad_url, token=token)
            config_detail.append(f"accepted:{bad_url.split('@')[-1]}")
        except ValueError as exc:
            detail = str(exc)
            if "secret-pass" in detail:
                config_detail.append("error_leaked_credential")
            else:
                config_detail.append("rejected")
    config_ok = all(x == "rejected" for x in config_detail)
    checks.append(
        {
            "check_id": "WP04-03-C01",
            "name": "客户端仅允许无凭据的 loopback base URL",
            "detail": config_detail,
            "pass": config_ok,
        }
    )

    # Token redaction via repr.
    with ProductReadClient(primary_base_url, token=token) as c:
        repr_value = repr(c)
    checks.append(
        {
            "check_id": "WP04-03-C02",
            "name": "客户端 repr 不包含 Token",
            "detail": "redacted" if token not in repr_value and "<redacted>" in repr_value else repr_value,
            "pass": token not in repr_value and "<redacted>" in repr_value,
        }
    )

    # Actual 404 response handling (encoded slash leads to unmatched route).
    with ProductReadClient(primary_base_url, token=token) as c:
        response = c.read_product("unexpected/extra")
    checks.append(
        {
            "check_id": "WP04-03-C03",
            "name": "客户端处理 404 框架响应（不伪装为产品数据）",
            "detail": {
                "status_code": response.status_code,
                "ok": response.ok,
                "body_is_dict": isinstance(response.body, dict),
                "error_code": response.error_code,
            },
            "pass": (
                response.status_code == 404
                and response.ok is False
                and response.error_code is None
            ),
        }
    )

    # Timeout safety: loopback server accepts and delays beyond timeout.
    silent = _SilentServer().start()
    timeout_ok = False
    timeout_message = ""
    try:
        with ProductReadClient(silent.base_url, token=token, timeout=0.15) as c:
            try:
                c.read_product("doc-timeout-synthetic")
            except ProductReadTransportError as exc:
                timeout_message = str(exc)
                timeout_ok = (
                    "timed out" in timeout_message
                    and token not in timeout_message
                    and "doc-timeout-synthetic" not in timeout_message
                )
    finally:
        silent.stop()
    checks.append(
        {
            "check_id": "WP04-03-C04",
            "name": "客户端超时返回安全失败且不泄露 Token/文档参数",
            "detail": timeout_message or "no timeout error",
            "pass": timeout_ok,
        }
    )

    # Connection refused safety: loopback port that is not listening.
    dead_port = _free_port()
    conn_ok = False
    conn_message = ""
    try:
        with ProductReadClient(
            f"http://127.0.0.1:{dead_port}", token=token, timeout=4.0
        ) as c:
            try:
                c.read_product("doc-unavailable-synthetic")
            except ProductReadTransportError as exc:
                conn_message = str(exc)
                conn_ok = (
                    conn_message == "product.read service unavailable"
                    and token not in conn_message
                    and "doc-unavailable-synthetic" not in conn_message
                )
    except Exception as exc:  # pragma: no cover
        conn_message = type(exc).__name__
    checks.append(
        {
            "check_id": "WP04-03-C05",
            "name": "客户端连接失败返回安全失败且不泄露 Token/文档参数",
            "detail": conn_message or "no transport error",
            "pass": conn_ok,
        }
    )

    # Client logs must not contain tokens, document ids, product data or DB URL.
    joined = "\n".join(log_messages)
    logs_ok = bool(log_messages) and _no_secrets(joined, secrets)
    checks.append(
        {
            "check_id": "WP04-03-C06",
            "name": "客户端普通日志不含 Token、文档 ID、产品数据或数据库连接信息",
            "detail": {"log_record_count": len(log_messages), "sensitive_value_found": not logs_ok},
            "pass": logs_ok,
        }
    )
    return checks


def run(output_dir: Path) -> dict[str, Any]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    db_url = resolve_test_db_url()
    reset_and_seed_wp04(db_url)
    before_snapshot = _snapshot_database(db_url)

    mapping_cases = _run_mapping_cases(db_url)

    private_key, public_key = make_rsa_keypair()
    other_private_key, _ = make_rsa_keypair()
    jwks_server = JwksServer().start()
    jwks_server.set_keys(public_jwk(public_key))
    audit_path = output_dir / "wp04_business_audit.jsonl"
    if audit_path.exists():
        audit_path.unlink()
    server = ServerProcess(
        issuer=jwks_server.issuer,
        database_url=db_url,
        audit_path=audit_path,
    ).start()

    tokens: dict[str, str] = {}
    client_logs: list[str] = []
    capture = _LogCapture()
    capture.setLevel(logging.INFO)
    capture.setFormatter(logging.Formatter("%(levelname)s %(name)s %(message)s"))
    client_logger = logging.getLogger("icpdf.wp04.client")
    old_level = client_logger.level
    client_logger.setLevel(logging.INFO)
    client_logger.addHandler(capture)

    business_cases: list[dict[str, Any]] = []
    boundary_results: list[dict[str, Any]] = []
    boundary_info: dict[str, Any] = {}
    client_checks: list[dict[str, Any]] = []
    try:
        now = int(time.time())
        tokens = {
            "valid": sign_token(private_key, issuer=jwks_server.issuer, now=now),
            "no_scope": sign_token(
                private_key, issuer=jwks_server.issuer, now=now, scopes="openid"
            ),
            "bad_signature": sign_token(
                other_private_key, issuer=jwks_server.issuer, now=now
            ),
            "expired": sign_token(
                private_key, issuer=jwks_server.issuer, now=now - 200, lifetime=60
            ),
        }
        secrets = list(tokens.values()) + ALL_DOC_IDS + [
            WP04_PBK1_CONFIRMED,
            WP04_PBK1_NULL_VERSION,
            WP04_PBK1_AMBIGUOUS,
            WP04_UID_CONFIRMED,
            WP04_UID_NULL_VERSION,
            WP04_UID_AMBIGUOUS,
            db_url,
        ]

        success_expectations = [
            (
                "WP04-02-01",
                "已确认产品读取（文档 A）",
                "有效合成 Token + product.read scope；已确认品牌与 MPN 合成记录 A",
                WP04_DOC_CONFIRMED_A,
                _expected_product(
                    uid=WP04_UID_CONFIRMED,
                    pbk1=WP04_PBK1_CONFIRMED,
                    brand="texas instruments",
                    mpn="lm358dr",
                    brand_status="CONFIRMED",
                    mpn_status="CONFIRMED",
                    document_id=WP04_DOC_CONFIRMED_A,
                    document_version="rev-wp04-a",
                    normalizer_version="wp04-normalizer-v1",
                ),
            ),
            (
                "WP04-02-02",
                "同一产品身份的第二条文档读取（文档 B）",
                "有效合成 Token；同一 product_uid 关联文档 B，验证按 document_id 精确返回",
                WP04_DOC_CONFIRMED_B,
                _expected_product(
                    uid=WP04_UID_CONFIRMED,
                    pbk1=WP04_PBK1_CONFIRMED,
                    brand="texas instruments",
                    mpn="lm358dr",
                    brand_status="CONFIRMED",
                    mpn_status="CONFIRMED",
                    document_id=WP04_DOC_CONFIRMED_B,
                    document_version="rev-wp04-b",
                    normalizer_version="wp04-normalizer-v2",
                ),
            ),
            (
                "WP04-02-03",
                "已确认记录但 document_version 缺失",
                "有效合成 Token；document_version 为数据库 NULL",
                WP04_DOC_CONFIRMED_NULL_VERSION,
                _expected_product(
                    uid=WP04_UID_NULL_VERSION,
                    pbk1=WP04_PBK1_NULL_VERSION,
                    brand="analog devices",
                    mpn="ad8226armz",
                    brand_status="CONFIRMED",
                    mpn_status="CONFIRMED",
                    document_id=WP04_DOC_CONFIRMED_NULL_VERSION,
                    document_version=None,
                    normalizer_version="wp04-normalizer-v1",
                ),
            ),
            (
                "WP04-02-04",
                "品牌待确认、MPN 已确认",
                "有效合成 Token；brand_status=PENDING_BRAND, mpn_status=CONFIRMED",
                WP04_DOC_PENDING_BRAND,
                _expected_product(
                    uid=None,
                    pbk1=None,
                    brand="acme-synthetic",
                    mpn="ne555dr",
                    brand_status="PENDING_BRAND",
                    mpn_status="CONFIRMED",
                    document_id=WP04_DOC_PENDING_BRAND,
                    document_version="rev-wp04-pending-brand",
                    normalizer_version="wp04-normalizer-v1",
                ),
            ),
            (
                "WP04-02-05",
                "MPN 低置信度待人工复核",
                "有效合成 Token；brand_status=CONFIRMED, mpn_status=PENDING，pending_reasons 含低置信度与人工复核",
                WP04_DOC_PENDING_MPN_LOW_CONF,
                _expected_product(
                    uid=None,
                    pbk1=None,
                    brand="microchip",
                    mpn="mcp23017-sp",
                    brand_status="CONFIRMED",
                    mpn_status="PENDING",
                    document_id=WP04_DOC_PENDING_MPN_LOW_CONF,
                    document_version=None,
                    normalizer_version="wp04-normalizer-v2",
                ),
            ),
            (
                "WP04-02-06",
                "品牌与 MPN 双待确认、可选字段缺失",
                "有效合成 Token；双待确认、可选字段与 document_version 均为 NULL",
                WP04_DOC_PENDING_BOTH,
                _expected_product(
                    uid=None,
                    pbk1=None,
                    brand="unknown-brand-synthetic",
                    mpn="unknown-mpn-synthetic",
                    brand_status="PENDING_BRAND",
                    mpn_status="PENDING",
                    document_id=WP04_DOC_PENDING_BOTH,
                    document_version=None,
                    normalizer_version="wp04-normalizer-v1",
                ),
            ),
        ]

        for case_id, name, condition, doc_id, expected_body in success_expectations:
            with ProductReadClient(server.base_url, token=tokens["valid"]) as c:
                case, _resp = _run_wire_case(
                    case_id=case_id,
                    name=name,
                    request_condition=condition,
                    client=c,
                    document_id=doc_id,
                    expected_status=200,
                    expected_outcome="success",
                    expected_reason="read_succeeded",
                    expected_caller=SYNTHETIC_CLIENT_ID,
                    audit_path=audit_path,
                    secrets=secrets,
                    body_validator=_validate_exact_body(expected_body),
                    notes="200 body checked against frozen v3 field set; no lifecycle_status or internal pending fields.",
                )
                business_cases.append(case)

        # Missing product.
        with ProductReadClient(server.base_url, token=tokens["valid"]) as c:
            case, _resp = _run_wire_case(
                case_id="WP04-02-07",
                name="产品记录不存在",
                request_condition="有效 Token + 不存在的合成 document_id",
                client=c,
                document_id=WP04_DOC_MISSING,
                expected_status=403,
                expected_outcome="rejected",
                expected_reason="resource_not_found",
                expected_caller=SYNTHETIC_CLIENT_ID,
                audit_path=audit_path,
                secrets=secrets,
                expected_error_code="FORBIDDEN",
                expected_message=FROZEN_403_MESSAGE,
                expected_challenge=None,
                notes="D-28 existence-hiding 403(b), no WWW-Authenticate.",
            )
            business_cases.append(case)

        # Ambiguous record.
        with ProductReadClient(server.base_url, token=tokens["valid"]) as c:
            case, _resp = _run_wire_case(
                case_id="WP04-02-08",
                name="同一 document_id 存在确认与待确认冲突记录",
                request_condition="有效 Token；同一 document_id 同时存在于 product_documents 与 pending_product_records",
                client=c,
                document_id=WP04_DOC_AMBIGUOUS,
                expected_status=500,
                expected_outcome="server_error",
                expected_reason="internal_error",
                expected_caller=SYNTHETIC_CLIENT_ID,
                audit_path=audit_path,
                secrets=secrets,
                expected_empty_body=True,
                notes="Repository fails closed on ambiguity; handler returns existing empty-body 500, never arbitrary row.",
            )
            business_cases.append(case)

        # Missing credentials.
        with ProductReadClient(server.base_url, token=None) as c:
            case, _resp = _run_wire_case(
                case_id="WP04-02-09",
                name="缺少认证凭据",
                request_condition="无 Authorization 请求头",
                client=c,
                document_id=WP04_DOC_CONFIRMED_A,
                expected_status=401,
                expected_outcome="rejected",
                expected_reason="missing_credentials",
                expected_caller=None,
                audit_path=audit_path,
                secrets=secrets,
                expected_error_code="MISSING_CREDENTIALS",
                expected_message=FROZEN_401_MISSING_MESSAGE,
                expected_challenge=CHALLENGE_MISSING,
                notes="401 contract error; audit has no caller_client_id.",
            )
            business_cases.append(case)

        # Invalid signature.
        with ProductReadClient(server.base_url, token=tokens["bad_signature"]) as c:
            case, _resp = _run_wire_case(
                case_id="WP04-02-10",
                name="JWT 签名无效",
                request_condition="合成 Token 由不同 RSA 私钥签发，签名校验失败",
                client=c,
                document_id=WP04_DOC_CONFIRMED_A,
                expected_status=401,
                expected_outcome="rejected",
                expected_reason="signature_verification_failed",
                expected_caller=None,
                audit_path=audit_path,
                secrets=secrets,
                expected_error_code="INVALID_TOKEN",
                expected_message=FROZEN_401_INVALID_MESSAGE,
                expected_challenge=CHALLENGE_INVALID_TOKEN,
                notes="401 INVALID_TOKEN contract error.",
            )
            business_cases.append(case)

        # Expired token.
        with ProductReadClient(server.base_url, token=tokens["expired"]) as c:
            case, _resp = _run_wire_case(
                case_id="WP04-02-11",
                name="JWT 已过期",
                request_condition="合成 Token exp 已过期且 exp-iat<=300s",
                client=c,
                document_id=WP04_DOC_CONFIRMED_A,
                expected_status=401,
                expected_outcome="rejected",
                expected_reason="token_expired",
                expected_caller=None,
                audit_path=audit_path,
                secrets=secrets,
                expected_error_code="INVALID_TOKEN",
                expected_message=FROZEN_401_INVALID_MESSAGE,
                expected_challenge=CHALLENGE_INVALID_TOKEN,
                notes="401 INVALID_TOKEN contract error; expired token rejected.",
            )
            business_cases.append(case)

        # Insufficient scope.
        with ProductReadClient(server.base_url, token=tokens["no_scope"]) as c:
            case, _resp = _run_wire_case(
                case_id="WP04-02-12",
                name="Scope 不足",
                request_condition="有效签名 Token 仅含 openid，不含 product.read",
                client=c,
                document_id=WP04_DOC_CONFIRMED_A,
                expected_status=403,
                expected_outcome="rejected",
                expected_reason="insufficient_scope",
                expected_caller=SYNTHETIC_CLIENT_ID,
                audit_path=audit_path,
                secrets=secrets,
                expected_error_code="FORBIDDEN",
                expected_message=FROZEN_403_MESSAGE,
                expected_challenge=CHALLENGE_INSUFFICIENT_SCOPE,
                notes="403(a) contract error with insufficient_scope challenge.",
            )
            business_cases.append(case)

        boundary_results, boundary_info = _run_boundary_servers(
            jwks_server=jwks_server,
            private_key=private_key,
            tokens=tokens,
            db_url=db_url,
            secrets=secrets,
            output_dir=output_dir,
        )
        # Re-case IDs for readability: boundary cases are appended to business list.
        business_cases.extend(boundary_results)

        client_checks = _run_client_checks(
            primary_base_url=server.base_url,
            token=tokens["valid"],
            log_messages=capture.messages,
            secrets=secrets,
        )
    finally:
        client_logger.removeHandler(capture)
        client_logger.setLevel(old_level)
        server.stop()
        jwks_server.stop()

    after_snapshot = _snapshot_database(db_url)
    readonly_probe = _readonly_write_probe(db_url)
    readonly_unchanged = (
        before_snapshot["combined_sha256"] == after_snapshot["combined_sha256"]
        and all(
            before_snapshot[t]["count"] == after_snapshot[t]["count"]
            and before_snapshot[t]["sha256"] == after_snapshot[t]["sha256"]
            for t in (
                "product_identities",
                "product_documents",
                "pending_product_records",
            )
        )
    )
    readonly_evidence = {
        "before_counts": {
            t: before_snapshot[t]["count"]
            for t in ("product_identities", "product_documents", "pending_product_records")
        },
        "after_counts": {
            t: after_snapshot[t]["count"]
            for t in ("product_identities", "product_documents", "pending_product_records")
        },
        "before_sha256_by_table": {
            t: before_snapshot[t]["sha256"]
            for t in ("product_identities", "product_documents", "pending_product_records")
        },
        "after_sha256_by_table": {
            t: after_snapshot[t]["sha256"]
            for t in ("product_identities", "product_documents", "pending_product_records")
        },
        "before_combined_sha256": before_snapshot["combined_sha256"],
        "after_combined_sha256": after_snapshot["combined_sha256"],
        "rows_unchanged": readonly_unchanged,
        "write_probe": readonly_probe,
        "write_probe_pass": (
            readonly_probe["transaction_read_only"] == "on"
            and readonly_probe["write_blocked"] is True
            and readonly_probe["sqlstate"] == "25006"
            and readonly_probe["pending_rows_before"]
            == readonly_probe["pending_rows_after"]
        ),
    }
    (output_dir / "wp04_readonly_snapshot.json").write_text(
        json.dumps(
            {
                "before": before_snapshot,
                "after": after_snapshot,
                "evidence": readonly_evidence,
            },
            indent=2,
            ensure_ascii=False,
            default=str,
        )
        + "\n",
        encoding="utf-8",
    )

    audit_entries = _read_audit(audit_path)
    audit_text = audit_path.read_text(encoding="utf-8") if audit_path.exists() else ""
    all_audit_secret_free = _no_secrets(
        audit_text,
        list(tokens.values()) + ALL_DOC_IDS + [
            WP04_PBK1_CONFIRMED,
            WP04_PBK1_NULL_VERSION,
            WP04_PBK1_AMBIGUOUS,
            WP04_UID_CONFIRMED,
            WP04_UID_NULL_VERSION,
            WP04_UID_AMBIGUOUS,
            db_url,
        ],
    )
    audit_schema_ok = all(
        set(e.keys()) <= ALLOWED_AUDIT_KEYS
        and e.get("operation") == "product.read"
        and e.get("client_ip") == "127.0.0.1"
        and e.get("request_parameter_names") == ["document_id"]
        for e in audit_entries
    )
    audit_evidence = {
        "primary_records": len(audit_entries),
        "all_parsed": True,
        "allowed_keys_only": audit_schema_ok,
        "no_secret_values": all_audit_secret_free,
        "request_parameter_names_fixed": audit_schema_ok,
    }

    # Recompute client log check after all requests (capture messages is shared).
    all_checks = (
        mapping_cases
        + business_cases
        + client_checks
    )
    all_pass = (
        all(item.get("pass") for item in all_checks)
        and boundary_info.get("auth_no_repo_probe", {}).get("pass", False)
        and boundary_info.get("db_unavailable", {}).get("probe_connections_after_request", 0) == 1
        and boundary_info.get("jwks_unavailable", {}).get("probe_connections", 1) == 0
        and boundary_info.get("audit_write_failure", {}).get("pass", False)
        and readonly_unchanged
        and readonly_evidence["write_probe_pass"]
        and audit_schema_ok
        and all_audit_secret_free
    )
    result = {
        "task": "WP-04 PRODUCT_READ_FUNCTIONAL_INTEGRATION",
        "execution_scope": "LOCAL_SYNTHETIC_LOOPBACK_ONLY",
        "generated_at_utc": _now_utc(),
        "mapping_cases": mapping_cases,
        "business_cases": business_cases,
        "boundary_info": boundary_info,
        "client_checks": client_checks,
        "readonly_evidence": readonly_evidence,
        "audit_evidence": audit_evidence,
        "all_pass": bool(all_pass),
    }
    (output_dir / "wp04_results.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    summary_lines = [
        "WP-04 local synthetic product.read business integration summary",
        f"generated_at_utc={result['generated_at_utc']}",
        f"all_pass={all_pass}",
        f"mapping_cases={sum(1 for x in mapping_cases if x.get('pass'))}/{len(mapping_cases)}",
        f"business_cases={sum(1 for x in business_cases if x.get('pass'))}/{len(business_cases)}",
        f"client_checks={sum(1 for x in client_checks if x.get('pass'))}/{len(client_checks)}",
        f"rows_unchanged={readonly_unchanged}",
        f"readonly_write_probe_pass={readonly_evidence['write_probe_pass']}",
        f"primary_audit_records={len(audit_entries)}",
    ]
    for item in all_checks:
        if not item.get("pass"):
            summary_lines.append(
                f"FAILED {item.get('case_id') or item.get('check_id')} {item.get('name')}"
            )
    (output_dir / "wp04_summary.txt").write_text(
        "\n".join(summary_lines) + "\n", encoding="utf-8"
    )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    result = run(Path(args.output_dir))
    print(
        "\n".join(
            [
                "WP-04 local synthetic business integration summary",
                f"all_pass={result['all_pass']}",
                f"mapping_cases={sum(1 for x in result['mapping_cases'] if x['pass'])}/{len(result['mapping_cases'])}",
                f"business_cases={sum(1 for x in result['business_cases'] if x['pass'])}/{len(result['business_cases'])}",
                f"client_checks={sum(1 for x in result['client_checks'] if x['pass'])}/{len(result['client_checks'])}",
            ]
        )
    )
    return 0 if result["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())