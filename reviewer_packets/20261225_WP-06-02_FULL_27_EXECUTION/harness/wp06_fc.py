from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import logging
import os
import shutil
import sqlite3
import stat
import sys
import time
import traceback
from pathlib import Path
from typing import Any, Callable

HARNESS_ROOT = Path(r"F:\DsBit-Validation\WP-06-02\harness")
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from wp06_common import (  # noqa: E402
    CaseRecorder,
    EVIDENCE_ROOT,
    SOURCE_ROOT,
    serialize_result,
    sha256_bytes,
    sha256_file,
    sqlite_rows,
    utc_now,
)
for p in (str(SOURCE_ROOT / "src"), str(SOURCE_ROOT), str(SOURCE_ROOT / "tests" / "integration")):
    if p not in sys.path:
        sys.path.insert(0, p)

from wp06_br import remove_tree  # noqa: E402
from wp06_ti import LogCapture, clone_from_snapshot, scan_texts  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

from _product_read_auth_doubles import SyntheticFixedTokenVerifier  # noqa: E402

from icpdf.api.app import create_app  # noqa: E402
from icpdf.api.auth import PRODUCT_READ_SCOPE  # noqa: E402
from icpdf.api.repository import ProductNotFoundError, ProductReadRepository  # noqa: E402
from icpdf.api.audit import JsonLineAuditSink  # noqa: E402
from icpdf.api.audit_store import (  # noqa: E402
    AuditCommitCoordinator,
    AuditIntegrityError,
    AuditUnavailableError,
    LocalImmutableObjectStore,
)
from icpdf.api.audit_store.acc import canonical_json  # noqa: E402

CANARY_PREFIX = "CANARY_" + "SECRET_"
TOKEN = "SYNTH_" + "TOKEN_" + "NEVER_" + "REAL_FC_TOKEN"
CALLER_ID = "SYNTH-WP06-FC04-CALLER"
DOC = "SYNTH-WP06-FC-DOC-0001"
PRODUCT = {
    "uid": "SYNTH-WP06-UID-0001",
    "pbk1": "pbk1_syntheticauditstore00000000000000000000000000000000000000000000",
    "brand": "SYNTH-BRAND",
    "mpn": "SYNTH-MPN",
    "identity_status": {"brand_status": "CONFIRMED", "mpn_status": "CONFIRMED"},
    "document_id": DOC,
    "document_version": None,
    "normalizer_version": "synth-norm-v1",
}
PRODUCT_SENTINELS = [
    PRODUCT["uid"],
    PRODUCT["pbk1"],
    "SYNTH-BRAND",
    "SYNTH-MPN",
    DOC,
]
VALID_VERIFIER = SyntheticFixedTokenVerifier(token=TOKEN, client_id=CALLER_ID)
SCOPE_APP = SyntheticFixedTokenVerifier(
    token=TOKEN,
    client_id="SYNTH-WP06-FC04-NO-SCOPE",
    scopes=frozenset(),
)
AUTH_HEADERS = {"Authorization": f"Bearer {TOKEN}"}
HEADER_DESCRIPTIONS = {
    "valid_token_with_scope": "synthetic valid bearer token WITH product.read scope (value withheld)",
    "valid_token_no_scope": "synthetic valid bearer token WITHOUT product.read scope (value withheld)",
    "missing_authorization": "no Authorization header",
    "invalid_token": "synthetic wrong bearer token (value withheld)",
    "malformed_bearer_syntax": "malformed Bearer credential with embedded space (value withheld)",
}


def canary(suffix: str) -> str:
    return CANARY_PREFIX + suffix


def marker_meta(value: str) -> dict[str, Any]:
    return {"marker_sha256": sha256_bytes(value.encode("utf-8")), "marker_length": len(value)}


class FlexRepo(ProductReadRepository):
    def __init__(self, mode: str = "ok", *, on_call: Callable[[str], None] | None = None):
        self.mode = mode
        self.on_call = on_call
        self.call_count = 0
        self.seen_document_ids: list[str] = []

    def get_by_document_id(self, document_id: str) -> Any:
        self.call_count += 1
        self.seen_document_ids.append(document_id)
        if self.on_call is not None:
            self.on_call(document_id)
        if self.mode == "notfound":
            raise ProductNotFoundError(document_id)
        if self.mode == "runtime":
            raise RuntimeError(canary("REPO_INTERNAL"))
        if self.mode == "badschema":
            return {"uid": PRODUCT["uid"], "brand": "SYNTH-BRAND-MISSING-FIELDS"}
        return dict(PRODUCT)


@contextlib.contextmanager
def capture_logs():
    cap = LogCapture()
    cap.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
    logger = logging.getLogger("icpdf.api.audit")
    logger.addHandler(cap)
    old = logger.level
    logger.setLevel(logging.DEBUG)
    try:
        yield cap
    finally:
        logger.removeHandler(cap)
        logger.setLevel(old)


def do_get(app, headers: Any) -> Any:
    client = TestClient(app, raise_server_exceptions=False)
    return client.get(f"/product/read/{DOC}", headers=headers)


def resp_info(resp) -> dict[str, Any]:
    text = resp.content.decode("utf-8", errors="replace")
    body_json = None
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            body_json = parsed
    except Exception:
        pass
    err = body_json.get("error") if isinstance(body_json, dict) else None
    return {
        "status_code": resp.status_code,
        "body_len": len(resp.content),
        "body_sha256": sha256_bytes(resp.content),
        "body_text": text,
        "body_json_keys": sorted(body_json.keys()) if isinstance(body_json, dict) else [],
        "contract_shape_ok": isinstance(body_json, dict)
        and set(body_json.keys()) == {"error"}
        and isinstance(err, dict)
        and set(err.keys()) == {"code", "message", "correlation_id"},
        "error_code": err.get("code") if isinstance(err, dict) else None,
        "www_authenticate": resp.headers.get("www-authenticate"),
    }


def leak_sum(info: dict[str, Any], logs: list[str]) -> dict[str, Any]:
    texts = [info.get("body_text", "")] + list(logs)
    scan = scan_texts(texts)
    product_hits = sum("\n".join(texts).count(s) for s in PRODUCT_SENTINELS)
    return {"regex_counts": scan["counts"], "product_field_hits": product_hits,
            "total_hits": sum(scan["counts"].values()) + product_hits}


class PredFailObjectStore:
    def __init__(self, inner: Any, predicate: Callable[["PredFailObjectStore", str], bool], marker: str):
        self._inner = inner
        self._predicate = predicate
        self._marker = marker
        self.event_attempts = 0
        self.put_ok = 0

    def put_if_absent(self, key: str, data: bytes):
        if key.startswith("events/"):
            self.event_attempts += 1
        if self._predicate(self, key):
            raise OSError(self._marker)
        self.put_ok += 1
        return self._inner.put_if_absent(key, data)

    def exists(self, key: str) -> bool:
        return self._inner.exists(key)

    def get(self, key: str) -> bytes:
        return self._inner.get(key)

    def __getattr__(self, name: str):
        return getattr(self._inner, name)


class PreFailStore:
    def __init__(self, inner: Any, exc: BaseException):
        self._inner = inner
        self._exc = exc

    def append_pre(self, *args, **kwargs):
        raise self._exc

    def __getattr__(self, name: str):
        return getattr(self._inner, name)


class TerminalFailStore:
    def __init__(self, inner: Any, exc: BaseException):
        self._inner = inner
        self._exc = exc

    def append_terminal(self, *args, **kwargs):
        raise self._exc

    def __getattr__(self, name: str):
        return getattr(self._inner, name)


def make_acc_dir(d: Path, leader_id: str, *, request_lease_seconds: float = 300.0,
                 lease_seconds: float = 3600.0, object_store: Any | None = None) -> tuple[AuditCommitCoordinator, Any, LocalImmutableObjectStore]:
    d.mkdir(parents=True, exist_ok=True)
    inner = LocalImmutableObjectStore(d / "objects")
    store = object_store if object_store is not None else inner
    acc = AuditCommitCoordinator(
        d / "acc.sqlite3",
        store,
        leader_id=leader_id,
        lease_seconds=lease_seconds,
        request_lease_seconds=request_lease_seconds,
    )
    return acc, store, inner


def events_rows(db: Path) -> list[dict[str, Any]]:
    return sqlite_rows(
        db,
        "SELECT seq, event_type, status, original_pre_seq, terminal_status, closure_type, commit_seq "
        "FROM events ORDER BY seq",
    )


def closures_rows(db: Path) -> list[dict[str, Any]]:
    return sqlite_rows(
        db,
        "SELECT original_pre_seq, effective_event_seq, terminal_status, closure_type, reason "
        "FROM closures ORDER BY original_pre_seq",
    )


def event_summary(ev: dict[str, Any] | None) -> dict[str, Any] | None:
    if ev is None:
        return None
    rec = ev.get("_record") if isinstance(ev.get("_record"), dict) else {}
    return {
        "seq": ev.get("seq"),
        "event_type": ev.get("event_type"),
        "outcome": ev.get("outcome"),
        "reason": ev.get("reason"),
        "status_code": ev.get("status_code"),
        "terminal_status": ev.get("terminal_status"),
        "closure_type": ev.get("closure_type"),
        "original_pre_seq_json": ev.get("original_pre_seq"),
        "original_pre_seq_column": rec.get("original_pre_seq"),
        "caller_client_id_present": "caller_client_id" in ev,
        "caller_client_id": ev.get("caller_client_id"),
        "correlation_id": ev.get("correlation_id"),
    }


def safe_get(acc: Any, seq: int) -> dict[str, Any]:
    try:
        ev = acc.get_event(seq)
        return {"returned": True, "is_none": ev is None, "summary": event_summary(ev)}
    except Exception as exc:
        return {"returned": False, "exception": type(exc).__name__, "message": str(exc)}


def five_failed_requests(rec: CaseRecorder, label: str, app: Any, repo: FlexRepo,
                         logs_out: list[str]) -> list[dict[str, Any]]:
    out = []
    for i in range(1, 6):
        with capture_logs() as cap:
            resp = do_get(app, AUTH_HEADERS)
        info = resp_info(resp)
        logs = list(cap.lines)
        logs_out.extend(logs)
        lk = leak_sum(info, logs)
        rec.check_eq(f"{label}.req{i}.status", 500, info["status_code"])
        rec.check_eq(f"{label}.req{i}.body_len", 0, info["body_len"])
        rec.check_eq(f"{label}.req{i}.read_calls", 0, repo.call_count)
        rec.check_eq(f"{label}.req{i}.leak_hits", 0, lk["total_hits"])
        info["captured_logs"] = "\n".join(logs)
        info["leak"] = lk
        out.append(info)
    return out


def run_fc01(rec: CaseRecorder) -> None:
    rec.parameters = {"requests_per_subcase": 5, "app_debug": True}
    work = rec.work_dir
    legacy = work / "legacy_jsonl_must_not_be_written.jsonl"
    old_env = os.environ.get("ICPDF_PRODUCT_READ_AUDIT_LOG")
    os.environ["ICPDF_PRODUCT_READ_AUDIT_LOG"] = str(legacy)
    all_logs: list[str] = []
    summary: dict[str, Any] = {"subcases": {}, "legacy_jsonl_path": str(legacy)}
    try:
        # FC-01a
        rec.fault_hooks.append("FC-01a: object store rejects events/ put_if_absent with OSError sentinel; control/ allowed")
        d = work / "a_object_fail_control_ok"
        marker = canary("OBJ_FAIL")
        wrapper = PredFailObjectStore(LocalImmutableObjectStore(d / "objects"),
                                      lambda s, k: k.startswith("events/"), marker)
        d.mkdir(parents=True, exist_ok=True)
        acc = AuditCommitCoordinator(d / "acc.sqlite3", wrapper, leader_id="SYNTH-WP06-FC01A",
                                     lease_seconds=3600, request_lease_seconds=60)
        repo = FlexRepo()
        app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
        app.debug = True
        responses = five_failed_requests(rec, "FC-01a", app, repo, all_logs)
        rep = acc.read_verify().as_dict()
        rows = events_rows(d / "acc.sqlite3")
        reasons = [acc.get_event(r["seq"]).get("reason") for r in rows]
        summary["subcases"]["FC-01a"] = {
            "fault_hook": rec.fault_hooks[-1],
            "marker_meta": marker_meta(marker),
            "responses": responses,
            "events_after": rows,
            "event_reasons": reasons,
            "read_verify": rep,
        }
        rec.check_eq("FC-01a.read_verify.ok", True, rep["ok"])
        rec.check_eq("FC-01a.control_abort_count", 5, rep["control_abort_count"])
        rec.check_eq("FC-01a.event_count", 5, len(rows))
        rec.check_eq("FC-01a.event_types", ["CONTROL_ABORT"] * 5, [r["event_type"] for r in rows])
        rec.check_eq("FC-01a.statuses", ["COMMITTED_ABORTED"] * 5, [r["status"] for r in rows])
        rec.check_eq("FC-01a.fixed_reasons", ["object_write_failed:OSError"] * 5, reasons)

        # FC-01b
        rec.fault_hooks.append("FC-01b: all object writes (events/ and control/) fail with OSError sentinel")
        d = work / "b_all_object_writes_fail"
        marker = canary("OBJ_ALL_FAIL")
        wrapper = PredFailObjectStore(LocalImmutableObjectStore(d / "objects"),
                                      lambda s, k: True, marker)
        d.mkdir(parents=True, exist_ok=True)
        acc, _, inner = make_acc_dir(d, "SYNTH-WP06-FC01B", object_store=wrapper)
        repo = FlexRepo()
        app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
        app.debug = True
        responses = five_failed_requests(rec, "FC-01b", app, repo, all_logs)
        open_before = sqlite_rows(d / "acc.sqlite3", "SELECT slot, state, seq, event_type FROM open_intent")
        events_before = events_rows(d / "acc.sqlite3")
        acc.object_store = inner
        recovered = acc.recover_pending()
        rep = acc.read_verify().as_dict()
        events_after = events_rows(d / "acc.sqlite3")
        summary["subcases"]["FC-01b"] = {
            "fault_hook": rec.fault_hooks[-1], "marker_meta": marker_meta(marker),
            "responses": responses, "open_intent_before_cleanup": open_before,
            "events_before_cleanup": events_before, "recover_pending": serialize_result(recovered),
            "events_after_cleanup": events_after, "read_verify": rep,
        }
        rec.check_eq("FC-01b.open_intent_blocked_before_cleanup", 1, len(open_before))
        rec.check_eq("FC-01b.events_before_cleanup", 0, len(events_before))
        rec.check_true("FC-01b.recover_pending_returned_one", len(recovered) == 1, len(recovered))
        rec.check_eq("FC-01b.after_cleanup.event_types", ["CONTROL_ABORT"],
                     [r["event_type"] for r in events_after])
        rec.check_eq("FC-01b.after_cleanup.read_verify.ok", True, rep["ok"])

        # FC-01c
        rec.fault_hooks.append("FC-01c: second leader acquires lease; first coordinator loses leadership (NotLeaderError)")
        d = work / "c_not_leader"
        acc, _, inner = make_acc_dir(d, "SYNTH-WP06-FC01C-A", lease_seconds=3600)
        acc_b = AuditCommitCoordinator(d / "acc.sqlite3", inner, leader_id="SYNTH-WP06-FC01C-B",
                                       lease_seconds=3600, request_lease_seconds=60)
        token_b = acc_b.acquire_leadership(now=time.time() + 100000.0)
        repo = FlexRepo()
        app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
        app.debug = True
        responses = five_failed_requests(rec, "FC-01c", app, repo, all_logs)
        rep = acc.read_verify().as_dict()
        summary["subcases"]["FC-01c"] = {
            "fault_hook": rec.fault_hooks[-1], "second_leader_fencing_token": token_b,
            "responses": responses, "events": events_rows(d / "acc.sqlite3"), "read_verify": rep,
        }
        rec.check_eq("FC-01c.events_zero", 0, len(events_rows(d / "acc.sqlite3")))
        rec.check_eq("FC-01c.read_verify.ok", True, rep["ok"])

        # FC-01d
        rec.fault_hooks.append("FC-01d: pre-seed residual OPEN intent (all object puts failed once); subsequent commits blocked")
        d = work / "d_residual_open_intent"
        acc, _, inner = make_acc_dir(d, "SYNTH-WP06-FC01D", lease_seconds=3600, request_lease_seconds=60)
        blocker = PredFailObjectStore(inner, lambda s, k: True, canary("SEED_OPEN"))
        acc.object_store = blocker
        seed_exc = None
        try:
            acc.append_pre(
                idempotency_key="product.read:SYNTH-WP06-FC01D-seed:pre",
                operation="product.read",
                correlation_id="SYNTH-WP06-FC01D-seed",
                caller_client_id=CALLER_ID,
                client_ip="127.0.0.1",
                request_parameter_names=("document_id",),
            )
        except Exception as exc:
            seed_exc = type(exc).__name__
        acc.object_store = inner
        open_before = sqlite_rows(d / "acc.sqlite3", "SELECT slot, state, seq, event_type FROM open_intent")
        repo = FlexRepo()
        app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
        app.debug = True
        responses = five_failed_requests(rec, "FC-01d", app, repo, all_logs)
        rep_before = acc.read_verify().as_dict()
        recovered = acc.recover_pending()
        rep_after = acc.read_verify().as_dict()
        summary["subcases"]["FC-01d"] = {
            "fault_hook": rec.fault_hooks[-1], "seed_exception_type": seed_exc,
            "open_intent_before": open_before, "responses": responses,
            "read_verify_before_cleanup": rep_before, "recover_pending": serialize_result(recovered),
            "events_after_cleanup": events_rows(d / "acc.sqlite3"), "read_verify_after": rep_after,
        }
        rec.check_eq("FC-01d.residual_open_intent_present", 1, len(open_before))
        rec.check_eq("FC-01d.events_zero_before_cleanup", 0, len(events_rows(d / "acc.sqlite3")) - len(recovered))
        rec.check_true("FC-01d.recover_pending_returned_one", len(recovered) == 1, len(recovered))
        rec.check_eq("FC-01d.read_verify.ok_after_cleanup", True, rep_after["ok"])

        # FC-01e
        for suffix, exc_cls, exc_label in (
            ("e1_integrity_error", AuditIntegrityError, "INTEG"),
            ("e2_unavailable_error", AuditUnavailableError, "UNAVAIL"),
        ):
            rec.fault_hooks.append(f"FC-01e: append_pre wrapper raises {exc_cls.__name__} with canary sentinel")
            d = work / suffix
            acc, _, _ = make_acc_dir(d, f"SYNTH-WP06-FC01-{suffix}", lease_seconds=3600, request_lease_seconds=60)
            marker = canary(exc_label)
            wrapper = PreFailStore(acc, exc_cls(marker))
            repo = FlexRepo()
            app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=wrapper)
            app.debug = True
            responses = five_failed_requests(rec, f"FC-01{suffix}", app, repo, all_logs)
            rep = acc.read_verify().as_dict()
            summary["subcases"][f"FC-01{suffix}"] = {
                "fault_hook": rec.fault_hooks[-1], "exception_type": exc_cls.__name__,
                "marker_meta": marker_meta(marker), "responses": responses,
                "events": events_rows(d / "acc.sqlite3"), "read_verify": rep,
            }
            rec.check_eq(f"FC-01{suffix}.events_zero", 0, len(events_rows(d / "acc.sqlite3")))
            rec.check_eq(f"FC-01{suffix}.read_verify.ok", True, rep["ok"])

        # FC-01f
        rec.fault_hooks.append("FC-01f: SQLite _connect raises sqlite3.OperationalError with canary sentinel")
        d = work / "f_sqlite_unavailable"
        acc, _, _ = make_acc_dir(d, "SYNTH-WP06-FC01F", lease_seconds=3600, request_lease_seconds=60)
        marker = canary("DB_DOWN")
        orig_connect = acc._connect

        def broken_connect():
            raise sqlite3.OperationalError(marker)

        acc._connect = broken_connect
        repo = FlexRepo()
        app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
        app.debug = True
        try:
            responses = five_failed_requests(rec, "FC-01f", app, repo, all_logs)
        finally:
            acc._connect = orig_connect
        rep = acc.read_verify().as_dict()
        summary["subcases"]["FC-01f"] = {
            "fault_hook": rec.fault_hooks[-1], "marker_meta": marker_meta(marker),
            "responses": responses, "events": events_rows(d / "acc.sqlite3"), "read_verify": rep,
        }
        rec.check_eq("FC-01f.events_zero", 0, len(events_rows(d / "acc.sqlite3")))
        rec.check_eq("FC-01f.read_verify.ok_after_restore", True, rep["ok"])

        # legacy JSONL non-degradation
        legacy_exists = legacy.exists()
        legacy_size = legacy.stat().st_size if legacy_exists else 0
        summary["legacy_jsonl"] = {
            "env_var_during_run": "ICPDF_PRODUCT_READ_AUDIT_LOG",
            "path": str(legacy), "exists": legacy_exists, "size": legacy_size,
            "note": "create_app(audit_store=...) does not create or use JsonLineAuditSink; env path was never created.",
        }
        rec.check_eq("FC-01.legacy_jsonl_not_written", False, legacy_exists)
        rec.check_eq("FC-01.legacy_jsonl_size", 0, legacy_size)
        all_scan = scan_texts(all_logs)
        rec.check_eq("FC-01.all_logs_canary_token_traceback_hits", 0, sum(all_scan["counts"].values()))
        rec.write_json("fc01_summary.json", summary)
    finally:
        if old_env is None:
            os.environ.pop("ICPDF_PRODUCT_READ_AUDIT_LOG", None)
        else:
            os.environ["ICPDF_PRODUCT_READ_AUDIT_LOG"] = old_env


def run_fc02(rec: CaseRecorder) -> None:
    rec.parameters = {"request_lease_seconds": 3.0, "app_debug": True}
    work = rec.work_dir
    summary: dict[str, Any] = {"terminal_failure_subcases": {}, "order_fc02b": {}}
    all_logs: list[str] = []
    req_lease = 3.0

    def one_terminal_failure(name: str, make_store: Callable[[Path], tuple[Any, Any]]):
        rec.fault_hooks.append(f"FC-02/{name}: terminal write failure injected")
        d = work / name
        acc, store, inner = make_acc_dir(d, f"SYNTH-WP06-FC02-{name}", request_lease_seconds=req_lease)
        app_store, marker_meta_info = make_store(d, acc)
        repo = FlexRepo()
        app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=app_store)
        app.debug = True
        with capture_logs() as cap:
            resp = do_get(app, AUTH_HEADERS)
        info = resp_info(resp)
        logs = list(cap.lines)
        all_logs.extend(logs)
        lk = leak_sum(info, logs)
        rec.check_eq(f"FC-02.{name}.status", 500, info["status_code"])
        rec.check_eq(f"FC-02.{name}.body_len", 0, info["body_len"])
        rec.check_eq(f"FC-02.{name}.read_calls", 1, repo.call_count)
        rec.check_eq(f"FC-02.{name}.product_leak_hits", 0, lk["total_hits"])
        pre_rows = sqlite_rows(d / "acc.sqlite3", "SELECT seq FROM events WHERE event_type='PRE'")
        pre_seq = int(pre_rows[0]["seq"])
        rep_before = acc.read_verify().as_dict()
        rec.check_true(f"FC-02.{name}.dangling_pre_contains_pre",
                       pre_seq in list(rep_before.get("dangling_pre", [])), rep_before.get("dangling_pre"))
        rec.check_eq(f"FC-02.{name}.read_verify.before.ok", False, rep_before["ok"])
        recovered_pending = acc.recover_pending()
        recovered_stale = acc.recover_stale_pres(now=time.time() + 60.0)
        rep_after = acc.read_verify().as_dict()
        closure_rows = sqlite_rows(d / "acc.sqlite3",
                                   "SELECT seq, original_pre_seq, terminal_status, closure_type "
                                   "FROM events WHERE event_type='RECOVERY_CLOSURE'")
        closure_info = None
        if closure_rows:
            closure_info = event_summary(acc.get_event(int(closure_rows[0]["seq"])))
        rec.check_eq(f"FC-02.{name}.recovery_closure_count", 1, len(recovered_stale))
        rec.check_eq(f"FC-02.{name}.final.ok", True, rep_after["ok"])
        rec.check_eq(f"FC-02.{name}.final.dangling_pre", [], list(rep_after.get("dangling_pre", [])))
        rec.check_eq(f"FC-02.{name}.closure.terminal_status", "INTERRUPTED",
                     closure_rows[0]["terminal_status"] if closure_rows else None)
        rec.check_eq(f"FC-02.{name}.closure.closure_type", "RECOVERY_CLOSURE",
                     closure_rows[0]["closure_type"] if closure_rows else None)
        summary["terminal_failure_subcases"][name] = {
            "fault_hook": rec.fault_hooks[-1], "marker_meta": marker_meta_info,
            "response": info, "captured_logs": "\n".join(logs), "read_calls": repo.call_count,
            "pre_seq": pre_seq, "read_verify_before_recovery": rep_before,
            "recover_pending": serialize_result(recovered_pending),
            "recover_stale_pres": serialize_result(recovered_stale),
            "recovery_closure_event": closure_info, "read_verify_after": rep_after,
        }

    def wrapper_store(exc_factory):
        def make(_d, acc):
            marker = canary("TERM_FAIL")
            return TerminalFailStore(acc, exc_factory(marker)), marker_meta(marker)
        return make

    one_terminal_failure("unavailable", wrapper_store(AuditUnavailableError))
    one_terminal_failure("integrity", wrapper_store(AuditIntegrityError))
    one_terminal_failure("oserror", wrapper_store(OSError))

    def obj_store(abort_also_fails: bool):
        def make(d, _acc):
            marker = canary("TERM_OBJ_FAIL")
            pred = (lambda s, k: s.event_attempts > 1 and (k.startswith("events/") or (abort_also_fails and k.startswith("control/"))))
            inner = LocalImmutableObjectStore(d / "objects")
            return pred, inner, marker
        return make

    for name, abort_fails in (("object_abort_ok", False), ("object_abort_fail", True)):
        rec.fault_hooks.append(f"FC-02/{name}: terminal event object put fails; control abort {'also fails' if abort_fails else 'succeeds'}")
        d = work / name
        marker = canary("TERM_OBJ_FAIL")
        inner = LocalImmutableObjectStore(d / "objects")
        d.mkdir(parents=True, exist_ok=True)
        wrapper = PredFailObjectStore(
            inner,
            lambda s, k, abort_fails=abort_fails: s.event_attempts > 1
            and (k.startswith("events/") or (abort_fails and k.startswith("control/"))),
            marker,
        )
        acc = AuditCommitCoordinator(d / "acc.sqlite3", wrapper, leader_id=f"SYNTH-WP06-FC02-{name}",
                                     lease_seconds=3600, request_lease_seconds=req_lease)
        repo = FlexRepo()
        app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
        app.debug = True
        with capture_logs() as cap:
            resp = do_get(app, AUTH_HEADERS)
        info = resp_info(resp)
        logs = list(cap.lines)
        all_logs.extend(logs)
        lk = leak_sum(info, logs)
        rec.check_eq(f"FC-02.{name}.status", 500, info["status_code"])
        rec.check_eq(f"FC-02.{name}.body_len", 0, info["body_len"])
        rec.check_eq(f"FC-02.{name}.read_calls", 1, repo.call_count)
        rec.check_eq(f"FC-02.{name}.product_leak_hits", 0, lk["total_hits"])
        pre_seq = int(sqlite_rows(d / "acc.sqlite3", "SELECT seq FROM events WHERE event_type='PRE'")[0]["seq"])
        open_before = sqlite_rows(d / "acc.sqlite3", "SELECT slot, state, seq, event_type FROM open_intent")
        rep_before = acc.read_verify().as_dict()
        rec.check_true(f"FC-02.{name}.dangling_pre_contains_pre",
                       pre_seq in list(rep_before.get("dangling_pre", [])), rep_before.get("dangling_pre"))
        acc.object_store = inner  # restore for maintenance
        recovered_pending = acc.recover_pending()
        recovered_stale = acc.recover_stale_pres(now=time.time() + 60.0)
        rep_after = acc.read_verify().as_dict()
        closure_rows = sqlite_rows(d / "acc.sqlite3",
                                   "SELECT seq, original_pre_seq, terminal_status, closure_type "
                                   "FROM events WHERE event_type='RECOVERY_CLOSURE'")
        closure_info = event_summary(acc.get_event(int(closure_rows[0]["seq"]))) if closure_rows else None
        rec.check_eq(f"FC-02.{name}.open_intent_count_before_cleanup", 1 if abort_fails else 0, len(open_before))
        rec.check_eq(f"FC-02.{name}.recovery_closure_count", 1, len(recovered_stale))
        rec.check_eq(f"FC-02.{name}.final.ok", True, rep_after["ok"])
        rec.check_eq(f"FC-02.{name}.closure.terminal_status", "INTERRUPTED",
                     closure_rows[0]["terminal_status"] if closure_rows else None)
        rec.check_eq(f"FC-02.{name}.closure.closure_type", "RECOVERY_CLOSURE",
                     closure_rows[0]["closure_type"] if closure_rows else None)
        summary["terminal_failure_subcases"][name] = {
            "fault_hook": rec.fault_hooks[-1], "marker_meta": marker_meta(marker),
            "response": info, "captured_logs": "\n".join(logs), "read_calls": repo.call_count,
            "pre_seq": pre_seq, "open_intent_before_cleanup": open_before,
            "read_verify_before_recovery": rep_before,
            "recover_pending": serialize_result(recovered_pending),
            "recover_stale_pres": serialize_result(recovered_stale),
            "recovery_closure_event": closure_info, "read_verify_after": rep_after,
        }

    # FC-02b ordering assertion
    d = work / "b_order_pre_before_repo"
    d.mkdir(parents=True, exist_ok=True)
    db = d / "acc.sqlite3"
    observed: dict[str, Any] = {}

    def on_call(document_id: str) -> None:
        conn = sqlite3.connect(str(db), timeout=10.0)
        try:
            ev = conn.execute("SELECT seq, event_type, commit_seq FROM events ORDER BY seq").fetchall()
            pm = conn.execute("SELECT commit_seq, state FROM pending_manifest ORDER BY commit_seq").fetchall()
            observed["events_at_repo_call"] = [(int(r[0]), str(r[1]), int(r[2])) for r in ev]
            observed["pending_manifest_at_repo_call"] = [(int(r[0]), str(r[1])) for r in pm]
        finally:
            conn.close()

    acc, _, _ = make_acc_dir(d, "SYNTH-WP06-FC02B", request_lease_seconds=300.0)
    repo = FlexRepo(on_call=on_call)
    app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
    app.debug = True
    with capture_logs() as cap:
        resp = do_get(app, AUTH_HEADERS)
    info = resp_info(resp)
    rep = acc.read_verify().as_dict()
    summary["order_fc02b"] = {
        "response": info, "read_calls": repo.call_count, "observed_during_repo_call": observed,
        "events_after": events_rows(db), "closures_after": closures_rows(db),
        "read_verify": rep, "captured_logs": "\n".join(cap.lines),
    }
    rec.check_eq("FC-02b.status", 200, info["status_code"])
    rec.check_eq("FC-02b.read_calls", 1, repo.call_count)
    rec.check_eq("FC-02b.events_at_repo_call", [(1, "PRE", 1)], observed.get("events_at_repo_call"))
    rec.check_eq("FC-02b.pending_manifest_state_at_repo_call", [(1, "VERIFIED")],
                 observed.get("pending_manifest_at_repo_call"))
    rec.check_eq("FC-02b.read_verify.ok", True, rep["ok"])

    rec.write_json("fc02_summary.json", summary)


def run_fc03(rec: CaseRecorder) -> None:
    d = rec.work_dir / "main"
    acc, _, _ = make_acc_dir(d, "SYNTH-WP06-FC03", request_lease_seconds=300.0)
    repo = FlexRepo()
    app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
    app.debug = True
    legacy = rec.work_dir / "legacy_jsonl_must_not_be_written.jsonl"
    old_env = os.environ.get("ICPDF_PRODUCT_READ_AUDIT_LOG")
    os.environ["ICPDF_PRODUCT_READ_AUDIT_LOG"] = str(legacy)
    summary: dict[str, Any] = {}
    all_logs: list[str] = []
    try:
        with capture_logs() as cap:
            resp0 = do_get(app, AUTH_HEADERS)
        info0 = resp_info(resp0)
        all_logs.extend(cap.lines)
        rep0 = acc.read_verify().as_dict()
        rec.check_eq("FC-03.baseline.status", 200, info0["status_code"])
        rec.check_eq("FC-03.baseline.read_calls", 1, repo.call_count)
        rec.check_eq("FC-03.baseline.read_verify.ok", True, rep0["ok"])
        rec.check_eq("FC-03.baseline.events", 2, len(events_rows(d / "acc.sqlite3")))
        rec.check_eq("FC-03.baseline.closures", 1, len(closures_rows(d / "acc.sqlite3")))

        rec.fault_hooks.append("FC-03: append_pre persistently raises AuditUnavailableError with canary sentinel for 20 requests")
        marker = canary("FC03_UNAVAIL")
        app.state.product_read_audit_store = PreFailStore(acc, AuditUnavailableError(marker))
        calls_before = repo.call_count
        req_rows = []
        for i in range(1, 21):
            with capture_logs() as cap:
                resp = do_get(app, AUTH_HEADERS)
            info = resp_info(resp)
            logs = list(cap.lines)
            all_logs.extend(logs)
            lk = leak_sum(info, logs)
            req_rows.append({"request": i, "status_code": info["status_code"],
                             "body_len": info["body_len"], "leak_hits": lk["total_hits"]})
        rec.check_eq("FC-03.unavailable.statuses_all_500", [500] * 20, [r["status_code"] for r in req_rows])
        rec.check_eq("FC-03.unavailable.body_lens_all_zero", [0] * 20, [r["body_len"] for r in req_rows])
        rec.check_eq("FC-03.unavailable.leak_hits_all_zero", [0] * 20, [r["leak_hits"] for r in req_rows])
        rec.check_eq("FC-03.unavailable.read_calls_delta", 0, repo.call_count - calls_before)
        rep_unavail = acc.read_verify().as_dict()
        rec.check_eq("FC-03.unavailable.read_verify.ok", True, rep_unavail["ok"])
        legacy_exists_mid = legacy.exists()
        events_before_recovery = events_rows(d / "acc.sqlite3")

        # restore store and maintenance sequence
        app.state.product_read_audit_store = acc
        maintenance: dict[str, Any] = {}
        maintenance["acquire_leadership_fencing_token"] = acc.acquire_leadership()
        recovered_pending = acc.recover_pending()
        maintenance["recover_pending"] = serialize_result(recovered_pending)
        recovered_stale = acc.recover_stale_pres(now=time.time() + 60.0)
        maintenance["recover_stale_pres"] = serialize_result(recovered_stale)
        rep_maintained = acc.read_verify().as_dict()
        maintenance["read_verify"] = rep_maintained
        maintenance["events_after"] = events_rows(d / "acc.sqlite3")
        rec.check_eq("FC-03.maintenance.recover_pending_empty", 0, len(recovered_pending))
        rec.check_eq("FC-03.maintenance.recover_stale_pres_empty", 0, len(recovered_stale))
        rec.check_eq("FC-03.maintenance.read_verify.ok", True, rep_maintained["ok"])
        rec.check_eq("FC-03.maintenance.sequence_gaps", [], list(rep_maintained.get("sequence_gaps", [])))
        rec.check_eq("FC-03.maintenance.dangling_pre", [], list(rep_maintained.get("dangling_pre", [])))

        after_rows = []
        for i in range(1, 6):
            with capture_logs() as cap:
                resp = do_get(app, AUTH_HEADERS)
            info = resp_info(resp)
            logs = list(cap.lines)
            all_logs.extend(logs)
            after_rows.append({"request": i, "status_code": info["status_code"],
                               "body_len": info["body_len"], "body": info["body_text"]})
        rec.check_eq("FC-03.after.statuses", [200] * 5, [r["status_code"] for r in after_rows])
        rep_final = acc.read_verify().as_dict()
        rec.check_eq("FC-03.after.read_verify.ok", True, rep_final["ok"])
        rec.check_eq("FC-03.after.events", 12, len(events_rows(d / "acc.sqlite3")))
        rec.check_eq("FC-03.after.closures", 6, len(closures_rows(d / "acc.sqlite3")))
        rec.check_eq("FC-03.after.read_calls", 6, repo.call_count)
        assoc = []
        for i in range(5):
            pre_seq = 3 + 2 * i
            term_seq = 4 + 2 * i
            pe = event_summary(acc.get_event(pre_seq))
            te = event_summary(acc.get_event(term_seq))
            assoc.append({"request": i + 1, "pre_seq": pre_seq, "terminal_seq": term_seq,
                          "correlation_id": pe.get("correlation_id") if pe else None,
                          "pre_correlation_id": pe.get("correlation_id") if pe else None,
                          "terminal_correlation_id": te.get("correlation_id") if te else None,
                          "outcome": te.get("outcome") if te else None,
                          "status_code": te.get("status_code") if te else None})
        rec.check_true("FC-03.after.association_complete",
                       all(a["outcome"] == "success" and a["status_code"] == 200
                           and a["pre_correlation_id"] == a["terminal_correlation_id"] for a in assoc),
                       assoc)
        closure_after = closures_rows(d / "acc.sqlite3")
        rec.check_eq("FC-03.after.new_pair_closures",
                     [(3 + 2 * i, 4 + 2 * i, "SUCCESS", "NORMAL_TERMINAL", "read_succeeded") for i in range(5)],
                     [(r["original_pre_seq"], r["effective_event_seq"], r["terminal_status"],
                       r["closure_type"], r["reason"]) for r in closure_after if r["original_pre_seq"] >= 3])
        summary = {
            "baseline_response": info0,
            "unavailable_marker_meta": marker_meta(marker),
            "unavailable_requests": req_rows,
            "unavailable_read_calls_delta": repo.call_count - calls_before - 5,
            "unavailable_read_verify": rep_unavail,
            "events_before_recovery": events_before_recovery,
            "legacy_jsonl_exists_mid": legacy_exists_mid,
            "maintenance": maintenance,
            "after_responses": after_rows,
            "after_association": assoc,
            "after_closures": closure_after,
            "final_read_verify": rep_final,
            "legacy_jsonl_exists_final": legacy.exists(),
            "legacy_jsonl_size_final": legacy.stat().st_size if legacy.exists() else 0,
        }
        rec.check_eq("FC-03.legacy_jsonl_not_written", False, legacy.exists())
    finally:
        if old_env is None:
            os.environ.pop("ICPDF_PRODUCT_READ_AUDIT_LOG", None)
        else:
            os.environ["ICPDF_PRODUCT_READ_AUDIT_LOG"] = old_env
    rec.write_json("fc03_summary.json", summary)


def run_fc04(rec: CaseRecorder) -> None:
    work = rec.work_dir
    summary: dict[str, Any] = {"normal": {}, "injection": {}}

    def execute(name: str, *, headers: Any, verifier: Any, repo_mode: str,
                expect_status: int, expect_error_code: str | None,
                expect_challenge: bool | None, expect_read_calls: int,
                expect_events: int, fault: str | None = None):
        d = work / name
        acc, _, inner = make_acc_dir(d, f"SYNTH-WP06-FC04-{name}")
        marker = None
        app_store = acc
        if fault is not None:
            marker = canary(f"FC04_{name.upper()}")
            app_store = TerminalFailStore(acc, AuditUnavailableError(marker))
            rec.fault_hooks.append(f"FC-04/{name}: append_terminal fails with AuditUnavailableError canary sentinel")
        repo = FlexRepo(repo_mode)
        app = create_app(repo, token_verifier=verifier, audit_store=app_store)
        app.debug = True
        with capture_logs() as cap:
            resp = do_get(app, headers)
        info = resp_info(resp)
        logs = list(cap.lines)
        lk = leak_sum(info, logs)
        rep = acc.read_verify().as_dict()
        rows = events_rows(d / "acc.sqlite3")
        evs = []
        for r in rows:
            got = safe_get(acc, int(r["seq"]))
            evs.append({"seq": r["seq"], "event_type": r["event_type"], "summary": got.get("summary"),
                        "raw": acc.get_event(int(r["seq"])) if got.get("returned") and not got.get("is_none") else None})
        closures = closures_rows(d / "acc.sqlite3")
        item = {"scenario": name, "headers_description": HEADER_DESCRIPTIONS.get(name, "see scenario"),
                "fault": fault, "marker_meta": marker_meta(marker) if marker else None,
                "response": info, "captured_logs": "\n".join(logs), "leak": lk,
                "read_calls": repo.call_count, "events": rows, "event_details": evs,
                "closures": closures, "read_verify": rep}
        rec.check_eq(f"FC-04.{name}.status", expect_status, info["status_code"])
        rec.check_eq(f"FC-04.{name}.read_calls", expect_read_calls, repo.call_count)
        rec.check_eq(f"FC-04.{name}.leak_hits", 0, lk["total_hits"])
        rec.check_eq(f"FC-04.{name}.event_count", expect_events, len(rows))
        if expect_status in (400, 401, 403):
            rec.check_true(f"FC-04.{name}.contract_shape_ok", info["contract_shape_ok"], info["body_json_keys"])
            rec.check_eq(f"FC-04.{name}.error_code", expect_error_code, info["error_code"])
        if expect_status == 500:
            rec.check_eq(f"FC-04.{name}.body_len", 0, info["body_len"])
        if expect_challenge is not None:
            has_challenge = info["www_authenticate"] is not None
            rec.check_eq(f"FC-04.{name}.challenge_present", expect_challenge, has_challenge)
        if fault is not None:
            rec.check_true(f"FC-04.{name}.sanitized_log_present",
                           any("audit_write_failed" in line for line in logs), logs)
            rec.check_true(f"FC-04.{name}.no_traceback_in_body",
                           "Traceback" not in info["body_text"], info["body_len"])
        return item

    # Normal audit scenarios
    s = execute("400_malformed", headers={"Authorization": f"Bearer {TOKEN} extra"},
                verifier=VALID_VERIFIER, repo_mode="ok", expect_status=400,
                expect_error_code="INVALID_REQUEST", expect_challenge=True,
                expect_read_calls=0, expect_events=1)
    ev = s["event_details"][0]["summary"]
    rec.check_eq("FC-04.400_malformed.event_fields",
                 ("TERMINAL", "rejected", "invalid_request", 400, "REJECTED", None, None, False),
                 (ev["event_type"], ev["outcome"], ev["reason"], ev["status_code"],
                  ev["terminal_status"], ev["original_pre_seq_json"], ev["original_pre_seq_column"],
                  ev["caller_client_id_present"]))
    rec.check_eq("FC-04.400_malformed.closures_zero", 0, len(s["closures"]))
    rec.check_eq("FC-04.400_malformed.read_verify.ok", True, s["read_verify"]["ok"])
    summary["normal"]["400_malformed"] = s

    s = execute("401_missing", headers=None, verifier=VALID_VERIFIER, repo_mode="ok",
                expect_status=401, expect_error_code="MISSING_CREDENTIALS", expect_challenge=True,
                expect_read_calls=0, expect_events=1)
    ev = s["event_details"][0]["summary"]
    rec.check_eq("FC-04.401_missing.event_fields",
                 ("TERMINAL", "rejected", "missing_credentials", 401, "REJECTED", None, None, False),
                 (ev["event_type"], ev["outcome"], ev["reason"], ev["status_code"],
                  ev["terminal_status"], ev["original_pre_seq_json"], ev["original_pre_seq_column"],
                  ev["caller_client_id_present"]))
    rec.check_eq("FC-04.401_missing.closures_zero", 0, len(s["closures"]))
    rec.check_eq("FC-04.401_missing.read_verify.ok", True, s["read_verify"]["ok"])
    summary["normal"]["401_missing"] = s

    s = execute("401_invalid", headers={"Authorization": "Bearer " + "wrong-synthetic-token"},
                verifier=VALID_VERIFIER, repo_mode="ok", expect_status=401,
                expect_error_code="INVALID_TOKEN", expect_challenge=True,
                expect_read_calls=0, expect_events=1)
    ev = s["event_details"][0]["summary"]
    rec.check_eq("FC-04.401_invalid.event_fields",
                 ("TERMINAL", "rejected", "invalid_token", 401, "REJECTED", None, None, False),
                 (ev["event_type"], ev["outcome"], ev["reason"], ev["status_code"],
                  ev["terminal_status"], ev["original_pre_seq_json"], ev["original_pre_seq_column"],
                  ev["caller_client_id_present"]))
    rec.check_eq("FC-04.401_invalid.closures_zero", 0, len(s["closures"]))
    rec.check_eq("FC-04.401_invalid.read_verify.ok", True, s["read_verify"]["ok"])
    summary["normal"]["401_invalid"] = s

    s = execute("500_verifier_unconfigured", headers=AUTH_HEADERS, verifier=None, repo_mode="ok",
                expect_status=500, expect_error_code=None, expect_challenge=None,
                expect_read_calls=0, expect_events=1)
    ev = s["event_details"][0]["summary"]
    rec.check_eq("FC-04.500_verifier_unconfigured.event_fields",
                 ("TERMINAL", "server_error", "verifier_not_configured", 500, "FAILED", None, None, False),
                 (ev["event_type"], ev["outcome"], ev["reason"], ev["status_code"],
                  ev["terminal_status"], ev["original_pre_seq_json"], ev["original_pre_seq_column"],
                  ev["caller_client_id_present"]))
    rec.check_eq("FC-04.500_verifier_unconfigured.closures_zero", 0, len(s["closures"]))
    rec.check_eq("FC-04.500_verifier_unconfigured.read_verify.ok", True, s["read_verify"]["ok"])
    summary["normal"]["500_verifier_unconfigured"] = s

    s = execute("403a_scope", headers=AUTH_HEADERS, verifier=SCOPE_APP, repo_mode="ok",
                expect_status=403, expect_error_code="FORBIDDEN", expect_challenge=True,
                expect_read_calls=0, expect_events=1)
    ev = s["event_details"][0]["summary"]
    rec.check_eq("FC-04.403a_scope.event_fields",
                 ("TERMINAL", "rejected", "insufficient_scope", 403, "REJECTED", None, None, True,
                  "SYNTH-WP06-FC04-NO-SCOPE"),
                 (ev["event_type"], ev["outcome"], ev["reason"], ev["status_code"],
                  ev["terminal_status"], ev["original_pre_seq_json"], ev["original_pre_seq_column"],
                  ev["caller_client_id_present"], ev["caller_client_id"]))
    rec.check_eq("FC-04.403a_scope.closures_zero", 0, len(s["closures"]))
    rec.check_eq("FC-04.403a_scope.read_verify.ok", True, s["read_verify"]["ok"])
    summary["normal"]["403a_scope"] = s

    s = execute("403b_notfound", headers=AUTH_HEADERS, verifier=VALID_VERIFIER, repo_mode="notfound",
                expect_status=403, expect_error_code="FORBIDDEN", expect_challenge=False,
                expect_read_calls=1, expect_events=2)
    pre_ev = s["event_details"][0]["summary"]
    term_ev = s["event_details"][1]["summary"]
    rec.check_eq("FC-04.403b_notfound.pre_fields",
                 ("PRE", "started", "request_started", 0, None, None, True, CALLER_ID),
                 (pre_ev["event_type"], pre_ev["outcome"], pre_ev["reason"], pre_ev["status_code"],
                  pre_ev["terminal_status"], pre_ev["original_pre_seq_json"],
                  pre_ev["caller_client_id_present"], pre_ev["caller_client_id"]))
    rec.check_eq("FC-04.403b_notfound.terminal_fields",
                 ("TERMINAL", "rejected", "resource_not_found", 403, "REJECTED", "NORMAL_TERMINAL", 1, 1, True),
                 (term_ev["event_type"], term_ev["outcome"], term_ev["reason"], term_ev["status_code"],
                  term_ev["terminal_status"], term_ev["closure_type"], term_ev["original_pre_seq_json"],
                  term_ev["original_pre_seq_column"], term_ev["caller_client_id_present"]))
    rec.check_eq("FC-04.403b_notfound.closure_row",
                 [(1, 2, "REJECTED", "NORMAL_TERMINAL", "resource_not_found")],
                 [(c["original_pre_seq"], c["effective_event_seq"], c["terminal_status"],
                   c["closure_type"], c["reason"]) for c in s["closures"]])
    rec.check_eq("FC-04.403b_notfound.read_verify.ok", True, s["read_verify"]["ok"])
    summary["normal"]["403b_notfound"] = s

    # Injection scenarios preserving contract responses
    s = execute("inject_400_malformed", headers={"Authorization": f"Bearer {TOKEN} extra"},
                verifier=VALID_VERIFIER, repo_mode="ok", expect_status=400,
                expect_error_code="INVALID_REQUEST", expect_challenge=True,
                expect_read_calls=0, expect_events=0, fault="terminal_audit_unavailable")
    rec.check_eq("FC-04.inject_400_malformed.read_verify.ok", True, s["read_verify"]["ok"])
    summary["injection"]["400_malformed"] = s

    s = execute("inject_401_missing", headers=None, verifier=VALID_VERIFIER, repo_mode="ok",
                expect_status=401, expect_error_code="MISSING_CREDENTIALS", expect_challenge=True,
                expect_read_calls=0, expect_events=0, fault="terminal_audit_unavailable")
    rec.check_eq("FC-04.inject_401_missing.read_verify.ok", True, s["read_verify"]["ok"])
    summary["injection"]["401_missing"] = s

    s = execute("inject_403a_scope", headers=AUTH_HEADERS, verifier=SCOPE_APP, repo_mode="ok",
                expect_status=403, expect_error_code="FORBIDDEN", expect_challenge=True,
                expect_read_calls=0, expect_events=0, fault="terminal_audit_unavailable")
    rec.check_eq("FC-04.inject_403a_scope.read_verify.ok", True, s["read_verify"]["ok"])
    summary["injection"]["403a_scope"] = s

    s = execute("inject_403b_notfound", headers=AUTH_HEADERS, verifier=VALID_VERIFIER, repo_mode="notfound",
                expect_status=403, expect_error_code="FORBIDDEN", expect_challenge=False,
                expect_read_calls=1, expect_events=1, fault="terminal_audit_unavailable")
    rec.check_eq("FC-04.inject_403b_notfound.preserved_403_contract_body", True,
                 s["response"]["contract_shape_ok"] and s["response"]["error_code"] == "FORBIDDEN")
    rec.check_eq("FC-04.inject_403b_notfound.closures_zero", 0, len(s["closures"]))
    rec.check_eq("FC-04.inject_403b_notfound.dangling_pre_contains_1", [1],
                 list(s["read_verify"].get("dangling_pre", [])))
    summary["injection"]["403b_notfound"] = s
    summary["d15_note"] = "D-15 pending items remain unchanged by this verification; see IMPLEMENTATION_NOTES section 3."
    rec.write_json("fc04_summary.json", summary)


def clone_dir(src: Path, dst: Path) -> None:
    if dst.exists():
        remove_tree(dst)
    shutil.copytree(src, dst)


def run_fc05(rec: CaseRecorder) -> None:
    work = rec.work_dir
    base = work / "base_three_pairs"
    summary: dict[str, Any] = {"base": {}, "subcases": {}}
    base_acc, _, _ = make_acc_dir(base, "SYNTH-WP06-FC05-BASE", request_lease_seconds=300.0)
    base_repo = FlexRepo()
    base_app = create_app(base_repo, token_verifier=VALID_VERIFIER, audit_store=base_acc)
    base_app.debug = True
    base_statuses = []
    for _ in range(3):
        with capture_logs() as cap:
            r = do_get(base_app, AUTH_HEADERS)
        base_statuses.append(r.status_code)
    base_rep = base_acc.read_verify().as_dict()
    base_closures = closures_rows(base / "acc.sqlite3")
    rec.check_eq("FC-05.base.statuses", [200, 200, 200], base_statuses)
    rec.check_eq("FC-05.base.read_calls", 3, base_repo.call_count)
    rec.check_eq("FC-05.base.read_verify.ok", True, base_rep["ok"])
    rec.check_eq("FC-05.base.events", 6, len(events_rows(base / "acc.sqlite3")))
    rec.check_eq("FC-05.base.closures", 3, len(base_closures))
    summary["base"] = {"statuses": base_statuses, "read_calls": base_repo.call_count,
                       "events": events_rows(base / "acc.sqlite3"), "closures": base_closures,
                       "read_verify": base_rep}

    def run_sub(name: str, tamper_fn: Callable[[Path, Any], dict[str, Any]]):
        rec.fault_hooks.append(f"FC-05/{name}: post-write history tamper on seq 1 (isolated clone)")
        d = work / name
        clone_dir(base, d)
        acc, _, _ = make_acc_dir(d, f"SYNTH-WP06-FC05-{name}", request_lease_seconds=300.0)
        token = acc.acquire_leadership(now=time.time() + 100000.0)
        tp = tamper_fn(d, acc)
        rep_before = acc.read_verify().as_dict()
        get1_first = safe_get(acc, 1)
        try:
            acc.list_events()
            list_first = {"returned": True}
        except Exception as exc:
            list_first = {"returned": False, "exception": type(exc).__name__, "message": str(exc)}
        repo = FlexRepo()
        app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
        app.debug = True
        with capture_logs() as cap:
            resp = do_get(app, AUTH_HEADERS)
        info = resp_info(resp)
        logs = list(cap.lines)
        rows_after = events_rows(d / "acc.sqlite3")
        new_events = [r for r in rows_after if int(r["seq"]) > 6]
        rep_after = acc.read_verify().as_dict()
        get1_second = safe_get(acc, 1)
        texts = [
            json.dumps(rep_before, ensure_ascii=False, sort_keys=True),
            json.dumps(rep_after, ensure_ascii=False, sort_keys=True),
            json.dumps(get1_first, ensure_ascii=False, sort_keys=True),
            json.dumps(get1_second, ensure_ascii=False, sort_keys=True),
            json.dumps(list_first, ensure_ascii=False, sort_keys=True),
            info["body_text"],
            "\n".join(logs),
        ]
        lk = scan_texts(texts)
        # Ensure response body has no product fields only if 500; if 200 it is a normal product read.
        rec.check_eq(f"FC-05.{name}.read_verify.before.ok", False, rep_before["ok"])
        rec.check_true(f"FC-05.{name}.integrity_errors_nonempty",
                       any(rep_before[k] for k in ("object_integrity_errors", "manifest_integrity_errors",
                                                   "closure_integrity_errors")))
        rec.check_eq(f"FC-05.{name}.get_event_1.first.raises", "AuditIntegrityError",
                     get1_first.get("exception"))
        rec.check_eq(f"FC-05.{name}.get_event_1.second.raises", "AuditIntegrityError",
                     get1_second.get("exception"))
        rec.check_eq(f"FC-05.{name}.get_event_1.exception_text_consistent", True,
                     get1_first.get("message") == get1_second.get("message"))
        rec.check_eq(f"FC-05.{name}.list_events.first.raises", "AuditIntegrityError",
                     list_first.get("exception"))
        rec.check_eq(f"FC-05.{name}.canary_leak_hits", 0, sum(lk["counts"].values()))
        rec.check_eq(f"FC-05.{name}.read_verify.after.ok", False, rep_after["ok"])
        rec.check_true(f"FC-05.{name}.integrity_errors_after_nonempty",
                       any(rep_after[k] for k in ("object_integrity_errors", "manifest_integrity_errors",
                                                  "closure_integrity_errors")))
        rec.check_true(f"FC-05.{name}.post_tamper.get_event_1_still_raises",
                       get1_second.get("exception") == "AuditIntegrityError", get1_second)
        if info["status_code"] == 500:
            rec.check_eq(f"FC-05.{name}.if_500_body_must_be_empty", 0, info["body_len"])
        else:
            rec.check_eq(f"FC-05.{name}.observed_status_is_200_or_500", 200, info["status_code"])
        observed_behavior = (
            "在线新请求未因历史篡改自动阻断：返回 200 并写入新事件（见 new_events）"
            if info["status_code"] == 200 else
            "在线新请求被阻断：返回空体 500，未写入新事件"
        )
        conclusion = {
            "hard_conclusion": "历史篡改可被 read_verify() 检出，get_event(1)/list_events() 持续抛 AuditIntegrityError，"
                               "错误报告与 API 响应中 CANARY 零命中；验证后 read_verify() 仍为 False。",
            "observed_new_request": {
                "status_code": info["status_code"], "body_len": info["body_len"],
                "read_calls": repo.call_count,
                "new_events": new_events,
                "new_pre_seq": new_events[0]["seq"] if len(new_events) >= 1 else None,
                "new_terminal_seq": new_events[-1]["seq"] if len(new_events) >= 2 else None,
            },
            "behavior_conclusion": observed_behavior,
            "scope_note": "本版本对历史篡改提供离线/校验时检出与读取拒绝保护；"
                          "是否在每次新写入前自动阻断属于另一层在线门禁语义，本用例只如实记录观测值。",
        }
        item = {"subcase": name, "fault_hook": rec.fault_hooks[-1], "tamper": tp,
                "leadership_fencing_token": token, "read_verify_before": rep_before,
                "get_event_1_first": get1_first, "get_event_1_second": get1_second,
                "list_events_first": list_first, "new_request": info,
                "captured_logs": "\n".join(logs), "read_calls": repo.call_count,
                "events_after": rows_after, "new_events": new_events,
                "read_verify_after": rep_after, "regex_scan": lk,
                "conclusion": conclusion}
        summary["subcases"][name] = item
        rec.write_json(f"fc05_{name}_conclusion.json", conclusion)
        return item

    def tamper_event_json(d: Path, acc: Any) -> dict[str, Any]:
        db = d / "acc.sqlite3"
        row = sqlite_rows(db, "SELECT event_json, object_key, event_type FROM events WHERE seq=1")[0]
        raw = str(row["event_json"])
        obj_path = d / "objects" / Path(*str(row["object_key"]).split("/"))
        sha_before = sha256_bytes(raw.encode("utf-8"))
        obj_sha_before = sha256_file(obj_path)
        can = canary("FC05")
        obj = json.loads(raw)
        obj["reason"] = can
        new = canonical_json(obj)
        sha_after = sha256_bytes(new.encode("utf-8"))
        conn = sqlite3.connect(str(db), isolation_level=None)
        try:
            conn.execute("BEGIN IMMEDIATE")
            cur = conn.execute("UPDATE events SET event_json = ? WHERE seq = 1", (new,))
            conn.execute("COMMIT")
            update = {"rowcount": cur.rowcount, "error": None}
        except Exception as exc:
            try:
                conn.execute("ROLLBACK")
            except Exception:
                pass
            update = {"rowcount": 0, "error": type(exc).__name__}
        finally:
            conn.close()
        raw_db_after = (db.read_bytes()).count(CANARY_PREFIX.encode("utf-8"))
        return {"type": "event_json_tamper_seq1", "event_type": row["event_type"],
                "event_json_sha256_before": sha_before, "event_json_sha256_after": sha_after,
                "object_file_sha256_before": obj_sha_before,
                "object_file_sha256_after": sha256_file(obj_path),
                "object_file_unchanged": sha256_file(obj_path) == obj_sha_before,
                "sql_update": update, **marker_meta(can),
                "tamper_storage_canary_bytes_present": raw_db_after}

    def tamper_object_deleted(d: Path, acc: Any) -> dict[str, Any]:
        row = sqlite_rows(d / "acc.sqlite3", "SELECT event_json, object_key FROM events WHERE seq=1")[0]
        raw = str(row["event_json"])
        obj_path = d / "objects" / Path(*str(row["object_key"]).split("/"))
        sha_before = sha256_file(obj_path)
        existed_before = obj_path.exists()
        os.chmod(obj_path, stat.S_IWRITE)
        obj_path.unlink()
        return {"type": "object_file_deleted_seq1", "object_key": row["object_key"],
                "object_file_sha256_before": sha_before, "existed_before": existed_before,
                "exists_after": obj_path.exists(), "event_json_sha256": sha256_bytes(raw.encode("utf-8"))}

    a = run_sub("event_json_tamper", tamper_event_json)
    rec.check_eq("FC-05.event_json_tamper.tamper_storage_canary_present", True,
                 a["tamper"]["tamper_storage_canary_bytes_present"] > 0)
    b = run_sub("object_deleted", tamper_object_deleted)
    rec.check_eq("FC-05.object_deleted.file_deleted", False, b["tamper"]["exists_after"])

    summary["scope_note"] = (
        "History is tampered deliberately on an isolated clone. CANARY sentinel exists only in the tampered "
        "storage (SQLite event_json), never in error reports, API responses, logs, or harness evidence; "
        "sensitive_scan records DB-storage hits separately as expected tamper payload."
    )
    rec.write_json("fc05_summary.json", summary)


def run_fc06(rec: CaseRecorder) -> None:
    work = rec.work_dir
    summary: dict[str, Any] = {"subcases": {}}
    all_logs: list[str] = []
    for name, mode, reason in (("repo_internal_error", "runtime", "internal_error"),
                               ("output_boundary_failure", "badschema", "output_boundary_failure")):
        rec.fault_hooks.append(f"FC-06/{name}: repository {'raises RuntimeError with canary sentinel' if mode == 'runtime' else 'returns schema-invalid dict'}")
        d = work / name
        acc, _, _ = make_acc_dir(d, f"SYNTH-WP06-FC06-{name}", request_lease_seconds=300.0)
        repo = FlexRepo(mode)
        app = create_app(repo, token_verifier=VALID_VERIFIER, audit_store=acc)
        app.debug = True
        with capture_logs() as cap:
            resp = do_get(app, AUTH_HEADERS)
        info = resp_info(resp)
        logs = list(cap.lines)
        all_logs.extend(logs)
        lk = leak_sum(info, logs)
        rep = acc.read_verify().as_dict()
        rows = events_rows(d / "acc.sqlite3")
        closures = closures_rows(d / "acc.sqlite3")
        pre_ev = event_summary(acc.get_event(1)) if any(r["seq"] == 1 for r in rows) else None
        term_ev = event_summary(acc.get_event(2)) if any(r["seq"] == 2 for r in rows) else None
        raw_objects = []
        obj_root = d / "objects"
        if obj_root.exists():
            for p in sorted(obj_root.rglob("*")):
                if p.is_file() and p.name != "PRAGMA":
                    raw_objects.append(p.read_bytes())
        obj_canary_hits = sum(b.count(CANARY_PREFIX.encode("utf-8")) for b in raw_objects)
        db_rows = sqlite_rows(d / "acc.sqlite3", "SELECT event_json FROM events")
        db_canary_hits = sum(str(r["event_json"]).count(CANARY_PREFIX) for r in db_rows if r["event_json"])
        rec.check_eq(f"FC-06.{name}.status", 500, info["status_code"])
        rec.check_eq(f"FC-06.{name}.body_len", 0, info["body_len"])
        rec.check_eq(f"FC-06.{name}.read_calls", 1, repo.call_count)
        rec.check_eq(f"FC-06.{name}.leak_hits", 0, lk["total_hits"])
        rec.check_eq(f"FC-06.{name}.events_count", 2, len(rows))
        rec.check_eq(f"FC-06.{name}.pre_fields",
                     ("PRE", "started", "request_started", 0, None, None, 1, True),
                     (pre_ev["event_type"], pre_ev["outcome"], pre_ev["reason"], pre_ev["status_code"],
                      pre_ev["terminal_status"], pre_ev["original_pre_seq_json"], pre_ev["seq"],
                      pre_ev["caller_client_id_present"]) if pre_ev else None)
        rec.check_eq(f"FC-06.{name}.terminal_fields",
                     ("TERMINAL", "server_error", reason, 500, "FAILED", "NORMAL_TERMINAL", 1, 1, True),
                     (term_ev["event_type"], term_ev["outcome"], term_ev["reason"], term_ev["status_code"],
                      term_ev["terminal_status"], term_ev["closure_type"], term_ev["original_pre_seq_json"],
                      term_ev["original_pre_seq_column"], term_ev["caller_client_id_present"]) if term_ev else None)
        rec.check_eq(f"FC-06.{name}.closure_row",
                     [(1, 2, "FAILED", "NORMAL_TERMINAL", reason)],
                     [(c["original_pre_seq"], c["effective_event_seq"], c["terminal_status"],
                       c["closure_type"], c["reason"]) for c in closures])
        rec.check_eq(f"FC-06.{name}.dangling_pre", [], list(rep.get("dangling_pre", [])))
        rec.check_eq(f"FC-06.{name}.read_verify.ok", True, rep["ok"])
        rec.check_eq(f"FC-06.{name}.object_files_canary_hits", 0, obj_canary_hits)
        rec.check_eq(f"FC-06.{name}.event_json_canary_hits", 0, db_canary_hits)
        summary["subcases"][name] = {
            "fault_hook": rec.fault_hooks[-1], "repo_mode": mode,
            "expected_reason": reason, "response": info, "captured_logs": "\n".join(logs),
            "leak": lk, "read_calls": repo.call_count, "events": rows,
            "pre_event": pre_ev, "terminal_event": term_ev, "closures": closures,
            "read_verify": rep, "object_files_scanned": len(raw_objects),
            "object_files_canary_hits": obj_canary_hits, "event_json_canary_hits": db_canary_hits,
        }
    rec.write_json("fc06_summary.json", summary)


def deep_scan(rec: CaseRecorder) -> dict[str, Any]:
    canary_b = CANARY_PREFIX.encode("utf-8")
    token_b = ("SYNTH_" + "TOKEN_" + "NEVER_" + "REAL_").encode("utf-8")
    exposed_canary = 0
    exposed_token = 0
    db_storage_canary = 0
    files_scanned = 0
    db_files_scanned = 0
    for p in sorted(rec.work_dir.rglob("*")):
        if not p.is_file():
            continue
        data = p.read_bytes()
        files_scanned += 1
        c = data.count(canary_b)
        t = data.count(token_b)
        if p.name.startswith("acc.sqlite3"):
            db_files_scanned += 1
            db_storage_canary += c
            exposed_token += t
        else:
            exposed_canary += c
            exposed_token += t
    evidence_files_scanned = 0
    for p in sorted(rec.evidence_dir.rglob("*")):
        if p.is_file() and p.name not in {"sensitive_scan.json", "EVIDENCE_SHA256SUMS.txt"}:
            evidence_files_scanned += 1
            data = p.read_bytes()
            exposed_canary += data.count(canary_b)
            exposed_token += data.count(token_b)
    runtime_lines = 0
    for line in rec.stdout_lines + rec.stderr_lines:
        runtime_lines += 1
        data = line.encode("utf-8")
        exposed_canary += data.count(canary_b)
        exposed_token += data.count(token_b)
    result = {
        "scope": "all work files (SQLite DB storage hits recorded separately as expected tamper payload), "
                 "all evidence files, and captured stdout/stderr",
        "work_files_scanned": files_scanned,
        "sqlite_storage_files_scanned": db_files_scanned,
        "evidence_files_scanned": evidence_files_scanned,
        "runtime_lines_scanned": runtime_lines,
        "exposed_canary_hits": exposed_canary,
        "token_hits": exposed_token,
        "sqlite_storage_canary_hits": db_storage_canary,
        "ok": exposed_canary == 0 and exposed_token == 0,
    }
    rec.write_json("sensitive_scan.json", result)
    return result


CASES: dict[str, tuple[str, Callable[[CaseRecorder], None]]] = {
    "FC-01": ("L1/L2 通过后 PRE 写入失败矩阵（空体 500、零仓库读取、不降级 JSONL）", run_fc01),
    "FC-02": ("仓库成功读取后 TERMINAL 写失败与遗留 PRE 恢复闭合（含 FC-02b 顺序断言）", run_fc02),
    "FC-03": ("审计存储持续不可用期间不降级执行，维护恢复后业务闭环恢复", run_fc03),
    "FC-04": ("非强制配对路径未配对/配对终态与契约保留响应一致性核对", run_fc04),
    "FC-05": ("历史审计完整性受损下的读取阻断与在线新写入行为测量", run_fc05),
    "FC-06": ("仓库内部异常与输出边界失败的配对失败终态及脱敏保护", run_fc06),
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", action="append", default=[])
    args = ap.parse_args()
    requested = args.case or list(CASES)
    for cid in requested:
        if cid not in CASES:
            raise SystemExit(f"unknown case {cid}")
        now = time.time()
        start_ts = time.mktime((2026, 12, 25, 8, 30, 0, 0, 0, -1))
        end_ts = time.mktime((2026, 12, 25, 12, 30, 0, 0, 0, -1))
        if now < start_ts or now > end_ts:
            print(f"WINDOW_CLOSED at {time.strftime('%Y-%m-%d %H:%M:%S')}", file=sys.stderr)
            return 2
        title, fn = CASES[cid]
        print(f"=== {cid} start {utc_now()} ===", flush=True)
        evd = EVIDENCE_ROOT / cid
        if evd.exists():
            remove_tree(evd)
        rec = CaseRecorder(cid, title)
        try:
            fn(rec)
            scan = deep_scan(rec)
            rec.check_eq("sensitive_scan.ok", True, scan.get("ok"))
        except Exception:
            rec.error = traceback.format_exc()
            rec.err(rec.error)
        rec.finalize()
        print(f"=== {cid} end {utc_now()} ===", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())