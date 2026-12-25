from __future__ import annotations

import argparse
import csv
import hashlib
import io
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
    json_dump,
    serialize_result,
    sha256_bytes,
    sha256_file,
    sqlite_rows,
    utc_now,
)
for p in (str(SOURCE_ROOT / "src"), str(SOURCE_ROOT), str(SOURCE_ROOT / "tests" / "integration")):
    if p not in sys.path:
        sys.path.insert(0, p)

from wp06_batch1 import make_acc, pre, term  # noqa: E402
from wp06_br import inventory, make_backup, remove_tree, restore_from_backup  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

from _product_read_auth_doubles import SyntheticFixedTokenVerifier  # noqa: E402

from icpdf.api.app import create_app  # noqa: E402
from icpdf.api.repository import ProductReadRepository  # noqa: E402
from icpdf.api.audit_store import (  # noqa: E402
    AuditIntegrityError,
    AuditUnavailableError,
)
from icpdf.api.audit_store.acc import canonical_json  # noqa: E402

WRAPPER_FIELDS = frozenset({
    "seq", "event_id", "object_key", "created_at", "timestamp",
    "retention_days", "retention_until", "lease_expires_at",
})
CANARY_PREFIX = "CANARY_" + "SECRET_"
CUSTOM_TOKEN = "SYNTH_" + "TOKEN_" + "NEVER_" + "REAL_TI06_TOKEN"
TI06_DOC = "SYNTH-WP06-TI06-DOC"


def canary(suffix: str) -> str:
    return CANARY_PREFIX + suffix


def marker_meta(value: str) -> dict[str, Any]:
    return {"marker_sha256": sha256_bytes(value.encode("utf-8")), "marker_length": len(value)}


def clone_from_snapshot(snapshot_dir: Path, target_dir: Path) -> None:
    if target_dir.exists():
        remove_tree(target_dir)
    shutil.copytree(snapshot_dir, target_dir)


def open_clone(target_dir: Path, leader_id: str = "SYNTH-WP06-TI-BASE",
               lease_seconds: float = 3600.0):
    return make_acc(target_dir, leader_id=leader_id, lease_seconds=lease_seconds,
                    request_lease_seconds=300.0)


def sql_write(db: Path, sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any]:
    conn = sqlite3.connect(str(db), isolation_level=None)
    try:
        conn.execute("BEGIN IMMEDIATE")
        cur = conn.execute(sql, params)
        conn.execute("COMMIT")
        return {"sql": sql, "params": [None if p is None else str(p)[:120] for p in params],
                "params_present": len(params), "rowcount": cur.rowcount, "error": None}
    except Exception as exc:
        try:
            conn.execute("ROLLBACK")
        except Exception:
            pass
        return {"sql": sql, "params": [None if p is None else str(p)[:120] for p in params],
                "params_present": len(params), "rowcount": 0,
                "error": f"{type(exc).__name__}: {exc}"}
    finally:
        conn.close()


def sql_write_with_fallback(db: Path, candidates: list[tuple[str, str, tuple[Any, ...]]]) -> dict[str, Any]:
    attempts: list[dict[str, Any]] = []
    for name, sql, params in candidates:
        res = sql_write(db, sql, params)
        res["candidate"] = name
        attempts.append(res)
        if res["error"] is None:
            res["attempts"] = [dict(a) for a in attempts]
            return res
    out = dict(attempts[-1])
    out["attempts"] = attempts
    return out


def event_row_dict(db: Path, seq: int) -> dict[str, Any] | None:
    rows = sqlite_rows(db, "SELECT * FROM events WHERE seq=?", (seq,))
    if not rows:
        return None
    row = dict(rows[0])
    # Redact potentially long JSON text in evidence; hash + length is enough.
    if "event_json" in row and row["event_json"] is not None:
        raw = str(row["event_json"])
        row["event_json"] = f"len={len(raw.encode('utf-8'))};sha256={sha256_bytes(raw.encode('utf-8'))}"
    return row


def call_get(acc, seq: int) -> dict[str, Any]:
    try:
        ev = acc.get_event(seq)
        if ev is None:
            return {"returned": True, "is_none": True, "value": None}
        return {"returned": True, "is_none": False,
                "event_type": ev.get("event_type"), "seq": ev.get("seq"),
                "record_keys": sorted(ev.get("_record", {}).keys())}
    except Exception as exc:
        return {"returned": False, "exception": type(exc).__name__, "message": str(exc)}


def call_list(acc) -> dict[str, Any]:
    try:
        events = acc.list_events()
        return {"returned": True, "count": len(events),
                "seqs": [e.get("seq") for e in events]}
    except Exception as exc:
        return {"returned": False, "exception": type(exc).__name__, "message": str(exc)}


def probe(acc, target_seq: int | None, extra_seqs: list[int] | None = None) -> dict[str, Any]:
    rep = acc.read_verify().as_dict()
    out = {
        "report": rep,
        "get_event": {str(s): call_get(acc, s) for s in ([target_seq] if target_seq is not None else [])},
        "get_event_extra": {str(s): call_get(acc, s) for s in (extra_seqs or [])},
        "list_events": call_list(acc),
    }
    return out


def scan_texts(texts: list[str]) -> dict[str, Any]:
    import re
    patterns = {
        "canary": re.compile(r"CANARY_" + r"SECRET_[A-Z0-9_]+"),
        "token": re.compile(r"SYNTH_" + r"TOKEN_NEVER_REAL_"),
        "traceback": re.compile(r"Traceback \(most recent call last\)"),
    }
    counts = {}
    for name, rx in patterns.items():
        counts[name] = sum(len(rx.findall(t)) for t in texts)
    return {"counts": counts, "ok": all(v == 0 for v in counts.values())}


def collect_probe_texts(p: dict[str, Any]) -> list[str]:
    texts = [json.dumps(p["report"], ensure_ascii=False, sort_keys=True)]
    for group in (p["get_event"], p["get_event_extra"], {"list": p["list_events"]}):
        for item in group.values():
            if isinstance(item, dict):
                if "message" in item and item["message"] is not None:
                    texts.append(str(item["message"]))
                texts.append(json.dumps(item, ensure_ascii=False, sort_keys=True))
    return texts


def make_baseline(work: Path) -> Path:
    base = work / "baseline"
    acc, _ = open_clone(base, leader_id="SYNTH-WP06-TI-BASE", lease_seconds=3600.0)
    for i in range(1, 4):
        p = pre(acc, f"SYNTH-WP06-TI-pre{i}", f"SYNTH-WP06-TI-corr{i}", caller="synth-caller-ti")
        term(acc, p.seq, f"SYNTH-WP06-TI-term{i}", f"SYNTH-WP06-TI-corr{i}", caller="synth-caller-ti")
    rep = acc.read_verify()
    if not rep.ok:
        raise RuntimeError(f"TI baseline not clean: {rep}")
    snap = work / "baseline_snapshot"
    make_backup(base, snap)
    return snap


def tamper_object(acc_dir: Path, target: Path, transform: Callable[[bytes], bytes]) -> dict[str, Any]:
    target.parent.mkdir(parents=True, exist_ok=True)
    before = target.read_bytes()
    os.chmod(target, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    after = transform(before)
    target.write_bytes(after)
    return {"path": target.as_posix(), "before_sha256": sha256_bytes(before),
            "before_len": len(before), "after_sha256": sha256_bytes(after),
            "after_len": len(after)}


def write_case_summary(rec: CaseRecorder, name: str, data: Any) -> None:
    rec.write_json(name, serialize_result(data))


def run_ti01(rec: CaseRecorder) -> None:
    snap = make_baseline(rec.work_dir)
    base_acc, _ = open_clone(rec.work_dir / "baseline", lease_seconds=3600.0)
    base_rep = base_acc.read_verify().as_dict()
    rec.write_json("report_baseline.json", base_rep)
    rec.check_eq("baseline.ok", True, base_rep["ok"])
    results = {}

    # TI-01a: rewrite event object bytes with canary in reason.
    d_a = rec.work_dir / "ti01a"
    clone_from_snapshot(snap, d_a)
    acc_a, _ = open_clone(d_a)
    key_a = acc_a.get_event(1)["object_key"]
    f_a = d_a / "objects" / Path(*key_a.split("/"))
    can = canary("TI01A")
    def mutate_obj(raw: bytes) -> bytes:
        parsed = json.loads(raw.decode("utf-8"))
        parsed["reason"] = can
        return canonical_json(parsed).encode("utf-8")
    ta = tamper_object(d_a, f_a, mutate_obj)
    ta.update({"seq": 1, "object_key": key_a, **marker_meta(can)})
    rec.write_json("ti01a_tamper.json", ta)
    pa = probe(acc_a, 1)
    rec.write_json("ti01a_probe.json", pa)
    scan_a = scan_texts(collect_probe_texts(pa))
    rec.write_json("ti01a_leak_scan.json", {"counts": scan_a["counts"], "ok": scan_a["ok"]})
    results["TI-01a"] = {
        "ok": pa["report"]["ok"], "object_errors": len(pa["report"]["object_integrity_errors"]),
        "get_event": pa["get_event"]["1"], "list_events": pa["list_events"], "leak_ok": scan_a["ok"],
        "object_error_entries": pa["report"]["object_integrity_errors"],
    }
    rec.check_eq("TI-01a.read_verify.ok", False, pa["report"]["ok"])
    rec.check_true("TI-01a.object_errors_nonempty", len(pa["report"]["object_integrity_errors"]) > 0)
    rec.check_eq("TI-01a.get_event.exception", "AuditIntegrityError", pa["get_event"]["1"].get("exception"))
    rec.check_eq("TI-01a.list_events.exception", "AuditIntegrityError", pa["list_events"].get("exception"))
    rec.check_eq("TI-01a.leak_hits", 0, sum(scan_a["counts"].values()))

    # TI-01b: delete event object file for seq=3 (PRE).
    d_b = rec.work_dir / "ti01b"
    clone_from_snapshot(snap, d_b)
    acc_b, _ = open_clone(d_b)
    key_b = acc_b.get_event(3)["object_key"]
    f_b = d_b / "objects" / Path(*key_b.split("/"))
    before_b = sha256_file(f_b)
    os.chmod(f_b, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    f_b.unlink()
    rec.write_json("ti01b_tamper.json", {"seq": 3, "object_key": key_b, "before_sha256": before_b,
                                         "exists_after": f_b.exists()})
    pb = probe(acc_b, 3)
    rec.write_json("ti01b_probe.json", pb)
    scan_b = scan_texts(collect_probe_texts(pb))
    rec.write_json("ti01b_leak_scan.json", {"counts": scan_b["counts"], "ok": scan_b["ok"]})
    results["TI-01b"] = {
        "ok": pb["report"]["ok"], "object_errors": len(pb["report"]["object_integrity_errors"]),
        "get_event": pb["get_event"]["3"], "list_events": pb["list_events"], "leak_ok": scan_b["ok"],
        "object_error_entries": pb["report"]["object_integrity_errors"],
    }
    rec.check_eq("TI-01b.read_verify.ok", False, pb["report"]["ok"])
    rec.check_true("TI-01b.object_errors_nonempty", len(pb["report"]["object_integrity_errors"]) > 0)
    rec.check_true("TI-01b.object_missing_label",
                   any("object missing" in e for e in pb["report"]["object_integrity_errors"]))
    rec.check_eq("TI-01b.get_event.exception", "AuditIntegrityError", pb["get_event"]["3"].get("exception"))
    rec.check_eq("TI-01b.list_events.exception", "AuditIntegrityError", pb["list_events"].get("exception"))
    rec.check_eq("TI-01b.leak_hits", 0, sum(scan_b["counts"].values()))

    # TI-01c: rewrite commit manifest object 000...02 bytes.
    d_c = rec.work_dir / "ti01c"
    clone_from_snapshot(snap, d_c)
    acc_c, _ = open_clone(d_c)
    key_c = "commits/00000000000000000002.json"
    f_c = d_c / "objects" / Path(*key_c.split("/"))
    def mutate_manifest(raw: bytes) -> bytes:
        obj = json.loads(raw.decode("utf-8"))
        recs = obj.get("records")
        if isinstance(recs, list) and recs:
            recs[0]["status"] = "COMMITTED_ABORTED" if recs[0].get("status") != "COMMITTED_ABORTED" else "COMMITTED"
        return canonical_json(obj).encode("utf-8")
    tc = tamper_object(d_c, f_c, mutate_manifest)
    tc.update({"target_seq": 2, "manifest_key": key_c})
    rec.write_json("ti01c_tamper.json", tc)
    pc = probe(acc_c, 2)
    rec.write_json("ti01c_probe.json", pc)
    scan_c = scan_texts(collect_probe_texts(pc))
    rec.write_json("ti01c_leak_scan.json", {"counts": scan_c["counts"], "ok": scan_c["ok"]})
    results["TI-01c"] = {
        "ok": pc["report"]["ok"], "manifest_errors": len(pc["report"]["manifest_integrity_errors"]),
        "get_event": pc["get_event"]["2"], "list_events": pc["list_events"], "leak_ok": scan_c["ok"],
        "manifest_error_entries": pc["report"]["manifest_integrity_errors"],
    }
    rec.check_eq("TI-01c.read_verify.ok", False, pc["report"]["ok"])
    rec.check_true("TI-01c.manifest_errors_nonempty", len(pc["report"]["manifest_integrity_errors"]) > 0)
    rec.check_eq("TI-01c.get_event.exception", "AuditIntegrityError", pc["get_event"]["2"].get("exception"))
    rec.check_eq("TI-01c.list_events.exception", "AuditIntegrityError", pc["list_events"].get("exception"))
    rec.check_eq("TI-01c.leak_hits", 0, sum(scan_c["counts"].values()))
    write_case_summary(rec, "TI-01_SUMMARY.json", results)


def run_ti02(rec: CaseRecorder) -> None:
    snap = make_baseline(rec.work_dir)
    results = {}
    can = canary("TI02A")

    # TI-02a: mutate event_json only.
    d_a = rec.work_dir / "ti02a"
    clone_from_snapshot(snap, d_a)
    acc_a, _ = open_clone(d_a)
    row_a = sqlite_rows(d_a / "acc.sqlite3", "SELECT event_json FROM events WHERE seq=1")[0]
    raw_a = str(row_a["event_json"])
    obj_a = json.loads(raw_a)
    obj_a["reason"] = can
    new_a = canonical_json(obj_a)
    res_a = sql_write(d_a / "acc.sqlite3", "UPDATE events SET event_json = ? WHERE seq = ?", (new_a, 1))
    rec.write_json("ti02a_tamper.json", {
        "sql_operation": "UPDATE events SET event_json = ? WHERE seq = 1 (parameterized)",
        "sql_result": res_a,
        "event_json_sha_before": sha256_bytes(raw_a.encode("utf-8")),
        "event_json_sha_after": sha256_bytes(new_a.encode("utf-8")),
        "event_json_len_before": len(raw_a.encode("utf-8")),
        "event_json_len_after": len(new_a.encode("utf-8")),
        "object_unchanged": True, **marker_meta(can),
    })
    pa = probe(acc_a, 1)
    rec.write_json("ti02a_probe.json", pa)
    scan_a = scan_texts(collect_probe_texts(pa))
    rec.write_json("ti02a_leak_scan.json", {"counts": scan_a["counts"], "ok": scan_a["ok"]})
    results["TI-02a"] = {"ok": pa["report"]["ok"],
        "error_groups": {"object": len(pa["report"]["object_integrity_errors"]),
                         "manifest": len(pa["report"]["manifest_integrity_errors"]),
                         "closure": len(pa["report"]["closure_integrity_errors"])},
        "get_event": pa["get_event"]["1"], "list_events": pa["list_events"], "leak_ok": scan_a["ok"]}
    rec.check_eq("TI-02a.update_applied", None, res_a["error"])
    rec.check_eq("TI-02a.read_verify.ok", False, pa["report"]["ok"])
    rec.check_true("TI-02a.integrity_errors_nonempty",
                   len(pa["report"]["object_integrity_errors"]) + len(pa["report"]["manifest_integrity_errors"]) + len(pa["report"]["closure_integrity_errors"]) > 0)
    rec.check_eq("TI-02a.get_event.exception", "AuditIntegrityError", pa["get_event"]["1"].get("exception"))
    rec.check_eq("TI-02a.list_events.exception", "AuditIntegrityError", pa["list_events"].get("exception"))
    rec.check_eq("TI-02a.leak_hits", 0, sum(scan_a["counts"].values()))

    # TI-02b: mutate event_json and forge events.payload_hash.
    d_b = rec.work_dir / "ti02b"
    clone_from_snapshot(snap, d_b)
    acc_b, _ = open_clone(d_b)
    row_b = sqlite_rows(d_b / "acc.sqlite3", "SELECT event_json, payload_hash FROM events WHERE seq=1")[0]
    raw_b = str(row_b["event_json"])
    obj_b = json.loads(raw_b)
    obj_b["reason"] = can
    content_b = {k: v for k, v in obj_b.items() if k not in WRAPPER_FIELDS}
    forged_ph = sha256_bytes(canonical_json(content_b).encode("utf-8"))
    new_b = canonical_json(obj_b)
    res_b1 = sql_write(d_b / "acc.sqlite3", "UPDATE events SET event_json = ? WHERE seq = ?", (new_b, 1))
    res_b2 = sql_write(d_b / "acc.sqlite3", "UPDATE events SET payload_hash = ? WHERE seq = ?", (forged_ph, 1))
    rec.write_json("ti02b_tamper.json", {
        "sql_operation": "UPDATE events SET event_json = ?, payload_hash = ? WHERE seq = 1 (two parameterized updates)",
        "sql_results": [res_b1, res_b2],
        "payload_hash_before": str(row_b["payload_hash"]), "payload_hash_forged": forged_ph,
        "event_json_sha_before": sha256_bytes(raw_b.encode("utf-8")),
        "event_json_sha_after": sha256_bytes(new_b.encode("utf-8")),
        "object_file_unchanged": True, **marker_meta(can),
    })
    pb = probe(acc_b, 1)
    rec.write_json("ti02b_probe.json", pb)
    scan_b = scan_texts(collect_probe_texts(pb))
    rec.write_json("ti02b_leak_scan.json", {"counts": scan_b["counts"], "ok": scan_b["ok"]})
    results["TI-02b"] = {"ok": pb["report"]["ok"],
        "error_groups": {"object": len(pb["report"]["object_integrity_errors"]),
                         "manifest": len(pb["report"]["manifest_integrity_errors"]),
                         "closure": len(pb["report"]["closure_integrity_errors"])},
        "get_event": pb["get_event"]["1"], "list_events": pb["list_events"], "leak_ok": scan_b["ok"]}
    rec.check_eq("TI-02b.updates_applied", [None, None], [res_b1["error"], res_b2["error"]])
    rec.check_eq("TI-02b.read_verify.ok", False, pb["report"]["ok"])
    rec.check_true("TI-02b.integrity_errors_nonempty",
                   len(pb["report"]["object_integrity_errors"]) + len(pb["report"]["manifest_integrity_errors"]) + len(pb["report"]["closure_integrity_errors"]) > 0)
    rec.check_eq("TI-02b.get_event.exception", "AuditIntegrityError", pb["get_event"]["1"].get("exception"))
    rec.check_eq("TI-02b.list_events.exception", "AuditIntegrityError", pb["list_events"].get("exception"))
    rec.check_eq("TI-02b.leak_hits", 0, sum(scan_b["counts"].values()))

    # TI-02c: delete one events row seq=2, keep closures.
    d_c = rec.work_dir / "ti02c"
    clone_from_snapshot(snap, d_c)
    acc_c, _ = open_clone(d_c)
    before_c = rec.snapshot("ti02c_state_before_delete.json", d_c / "acc.sqlite3")
    res_c = sql_write(d_c / "acc.sqlite3", "DELETE FROM events WHERE seq = ?", (2,))
    after_c = rec.snapshot("ti02c_state_after_delete.json", d_c / "acc.sqlite3")
    rec.write_json("ti02c_delete.json", {"sql": "DELETE FROM events WHERE seq = ?", "params": [2],
                                         "sql_result": res_c,
                                         "events_count_before": len(before_c["events"]),
                                         "events_count_after": len(after_c["events"])})
    pc = probe(acc_c, 2)
    rec.write_json("ti02c_probe.json", pc)
    scan_c = scan_texts(collect_probe_texts(pc))
    rec.write_json("ti02c_leak_scan.json", {"counts": scan_c["counts"], "ok": scan_c["ok"]})
    results["TI-02c"] = {
        "ok": pc["report"]["ok"], "sequence_gaps": pc["report"]["sequence_gaps"],
        "manifest_errors": pc["report"]["manifest_integrity_errors"],
        "closure_errors": pc["report"]["closure_integrity_errors"],
        "get_event_2": pc["get_event"]["2"], "list_events_observation": pc["list_events"],
        "leak_ok": scan_c["ok"],
    }
    rec.check_eq("TI-02c.delete_applied", None, res_c["error"])
    rec.check_eq("TI-02c.read_verify.ok", False, pc["report"]["ok"])
    rec.check_true("TI-02c.sequence_gaps_contains_2", 2 in pc["report"]["sequence_gaps"], pc["report"]["sequence_gaps"])
    rec.check_true("TI-02c.manifest_errors_nonempty", len(pc["report"]["manifest_integrity_errors"]) > 0)
    rec.check_true("TI-02c.manifest_no_events_row_label",
                   any("manifest record has no events row" in e for e in pc["report"]["manifest_integrity_errors"]))
    # Observation only, not hard pass criteria.
    rec.check_eq("TI-02c.get_event_returned_none_observation", True, pc["get_event"]["2"].get("is_none"))
    rec.check_eq("TI-02c.list_events_remaining_count_observation", 5, pc["list_events"].get("count"))
    rec.check_eq("TI-02c.leak_hits", 0, sum(scan_c["counts"].values()))
    write_case_summary(rec, "TI-02_SUMMARY.json", results)


def run_ti03(rec: CaseRecorder) -> None:
    snap = make_baseline(rec.work_dir)
    base_acc, _ = open_clone(rec.work_dir / "baseline", lease_seconds=3600.0)
    normal_ev = base_acc.get_event(1)
    expected_keys = sorted(["seq", "event_id", "event_type", "status", "original_pre_seq",
                            "terminal_status", "closure_type", "payload_hash", "object_key",
                            "object_sha256", "created_at", "retention_until", "commit_seq"])
    actual_keys = sorted(normal_ev["_record"].keys())
    rec.write_json("normal_record_check.json", {
        "expected_keys": expected_keys, "actual_keys": actual_keys,
        "keys_equal": actual_keys == expected_keys,
        "contains_idempotency_key": "idempotency_key" in actual_keys,
        "key_count": len(actual_keys),
    })
    rec.check_eq("normal._record.keys_exact_13", expected_keys, actual_keys)
    rec.check_true("normal._record.no_idempotency_key", "idempotency_key" not in actual_keys)

    # 14 logical subcases. Each: id, record_key, sql_column, target_seq, candidates.
    now_bad = "2030-01-01T00:00:00Z"
    ret_bad = "2099-01-01T00:00:00Z"
    sha_bad_a = "2" + "0" * 63
    ph_bad = "b" * 64
    subcases = [
        ("status", "status", "status", 1, [("status_committed_aborted",
            "UPDATE events SET status = ? WHERE seq = ?", ("COMMITTED_ABORTED", 1))]),
        ("commit_seq_A", "commit_seq", "commit_seq", 1, [("to_existing_verified_2",
            "UPDATE events SET commit_seq = ? WHERE seq = ?", (2, 1))]),
        ("commit_seq_B", "commit_seq", "commit_seq", 1, [("to_nonexistent_999999",
            "UPDATE events SET commit_seq = ? WHERE seq = ?", (999999, 1))]),
        ("created_at", "created_at", "created_at", 1, [("future_2030",
            "UPDATE events SET created_at = ? WHERE seq = ?", (now_bad, 1))]),
        ("retention_until", "retention_until", "retention_until", 1, [("future_2099",
            "UPDATE events SET retention_until = ? WHERE seq = ?", (ret_bad, 1))]),
        ("terminal_status", "terminal_status", "terminal_status", 2, [("failed",
            "UPDATE events SET terminal_status = ? WHERE seq = ?", ("FAILED", 2))]),
        ("closure_type", "closure_type", "closure_type", 2, [
            ("null", "UPDATE events SET closure_type = ? WHERE seq = ?", (None, 2)),
            ("recovery_closure", "UPDATE events SET closure_type = ? WHERE seq = ?", ("RECOVERY_CLOSURE", 2)),
        ]),
        ("original_pre_seq", "original_pre_seq", "original_pre_seq", 1, [
            ("pre_seq_to_3", "UPDATE events SET original_pre_seq = ? WHERE seq = ?", (3, 1)),
            ("terminal_seq_to_999", "UPDATE events SET original_pre_seq = ? WHERE seq = ?", (999, 2)),
        ]),
        ("object_key", "object_key", "object_key", 1, [
            ("point_to_seq3_object", "UPDATE events SET object_key = ? WHERE seq = ?", None),  # filled below
        ]),
        ("event_type", "event_type", "event_type", 1, [("pre_to_terminal",
            "UPDATE events SET event_type = ? WHERE seq = ?", ("TERMINAL", 1))]),
        ("object_sha256", "object_sha256", "object_sha256", 1, [("independent_64hex",
            "UPDATE events SET object_sha256 = ? WHERE seq = ?", (sha_bad_a, 1))]),
        ("payload_hash", "payload_hash", "payload_hash", 1, [("independent_64hex",
            "UPDATE events SET payload_hash = ? WHERE seq = ?", (ph_bad, 1))]),
        ("event_id", "event_id", "event_id", 1, [("new_unique_id",
            "UPDATE events SET event_id = ? WHERE seq = ?", ("SYNTH-WP06-TI03-new-event-id", 1))]),
    ]
    seq3_key = base_acc.get_event(3)["object_key"]
    rows = []
    matrix_results = {}
    for sub_id, record_key, column, target_seq, candidates in subcases:
        d = rec.work_dir / f"ti03_{sub_id}"
        clone_from_snapshot(snap, d)
        db = d / "acc.sqlite3"
        acc, _ = open_clone(d)
        before_inv = inventory(d / "objects")
        before_row = sqlite_rows(db, "SELECT * FROM events WHERE seq=?", (target_seq,))[0]
        before_event_summary = event_row_dict(db, target_seq)
        before_obj_sha = sha256_file(d / "objects" / Path(*str(before_row["object_key"]).split("/")))
        orig_val = before_row[column]
        cands = []
        for name, sql, params in candidates:
            if params is None:
                params = (seq3_key, target_seq)
            if column == "object_sha256" and params[0] == orig_val:
                params = ("3" + "0" * 63, target_seq)
            if column == "payload_hash" and params[0] == orig_val:
                params = ("c" * 64, target_seq)
            cands.append((name, sql, params))
        upd = sql_write_with_fallback(db, cands)
        after_row = sqlite_rows(db, "SELECT * FROM events WHERE seq=?", (target_seq,))
        after_inv = inventory(d / "objects")
        objects_unchanged = before_inv == after_inv
        other_cols_unchanged = False
        if after_row:
            ar = dict(after_row[0])
            br = dict(before_row)
            other_cols_unchanged = all(ar[k] == br[k] for k in br if k != column)
        probe_res = probe(acc, target_seq)
        rep = probe_res["report"]
        errors_hit = [g for g, k in (("object", "object_integrity_errors"), ("manifest", "manifest_integrity_errors"),
                                     ("closure", "closure_integrity_errors")) if rep.get(k)]
        get_res = probe_res["get_event"].get(str(target_seq), {})
        list_res = probe_res["list_events"]
        hard_pass = (upd["error"] is None and rep["ok"] is False and bool(errors_hit)
                     and get_res.get("exception") == "AuditIntegrityError"
                     and list_res.get("exception") == "AuditIntegrityError"
                     and objects_unchanged and other_cols_unchanged)
        row = {
            "_record_key": record_key, "subcase_id": sub_id, "sql_column": column,
            "target_seq": target_seq, "original_value": str(orig_val)[:120],
            "target_value": str(upd.get("params", [None])[0])[:120] if "params" in upd else str(cands[-1][2][0])[:120],
            "update_applied": upd["error"] is None,
            "constraint_errors": json.dumps([a.get("error") for a in upd.get("attempts", []) if a.get("error")], ensure_ascii=False),
            "objects_unchanged": objects_unchanged,
            "other_columns_unchanged": other_cols_unchanged,
            "read_verify_ok": rep["ok"],
            "error_groups_hit": ",".join(errors_hit),
            "get_event_exception": get_res.get("exception") or ("None" if get_res.get("is_none") else "returned"),
            "list_events_exception": list_res.get("exception") or f"returned_count={list_res.get('count')}",
            "hard_pass": hard_pass,
        }
        rows.append(row)
        matrix_results[sub_id] = {
            "record_key": record_key, "sql_column": column, "target_seq": target_seq,
            "update": upd, "before_row": before_event_summary,
            "after_row": event_row_dict(db, target_seq),
            "objects_unchanged": objects_unchanged, "other_columns_unchanged": other_cols_unchanged,
            "report": rep, "get_event": probe_res["get_event"],
            "list_events": probe_res["list_events"], "hard_pass": hard_pass,
            "object_sha_before": before_obj_sha,
            "object_sha_after_inventory": before_inv == after_inv,
        }
        rec.check_true(f"TI-03.{sub_id}.update_applied", upd["error"] is None, upd["error"])
        rec.check_eq(f"TI-03.{sub_id}.read_verify.ok", False, rep["ok"])
        rec.check_true(f"TI-03.{sub_id}.error_groups_nonempty", bool(errors_hit), errors_hit)
        rec.check_eq(f"TI-03.{sub_id}.get_event.exception", "AuditIntegrityError", get_res.get("exception"))
        rec.check_eq(f"TI-03.{sub_id}.list_events.exception", "AuditIntegrityError", list_res.get("exception"))
        rec.check_true(f"TI-03.{sub_id}.objects_unchanged", objects_unchanged)
        rec.check_true(f"TI-03.{sub_id}.other_columns_unchanged", other_cols_unchanged)
        if sub_id == "object_sha256":
            rec.write_json("object_sha256_subcase_report.json", {
                "target_sha": sha_bad_a, "original_sha": str(orig_val),
                "length": len(sha_bad_a), "is_lower_hex": all(c in "0123456789abcdef" for c in sha_bad_a),
                "object_file_sha_before": before_obj_sha,
                "objects_unchanged": objects_unchanged, "report": rep,
                "get_event": probe_res.get("get_event"), "list_events": probe_res.get("list_events"),
                "object_sha_error_entries": [e for e in rep["object_integrity_errors"] if "object SHA-256 mismatch" in e],
            })

    # seq special subcase: migrate events.seq 1 -> 10001.
    d = rec.work_dir / "ti03_seq"
    clone_from_snapshot(snap, d)
    db = d / "acc.sqlite3"
    acc, _ = open_clone(d)
    before_row = sqlite_rows(db, "SELECT * FROM events WHERE seq=1")[0]
    upd = sql_write(db, "UPDATE events SET seq = ? WHERE seq = ?", (10001, 1))
    rep = acc.read_verify().as_dict()
    get_k_new = call_get(acc, 10001)
    get_k_obs = call_get(acc, 1)
    list_res = call_list(acc)
    hard_pass = (upd["error"] is None and rep["ok"] is False and bool(rep["sequence_gaps"] or rep["manifest_integrity_errors"])
                 and get_k_new.get("exception") == "AuditIntegrityError" and list_res.get("exception") == "AuditIntegrityError")
    rec.write_json("seq_subcase.json", {
        "update": upd, "before_row": event_row_dict(db, 1), "report": rep,
        "get_event_k_new": get_k_new, "get_event_k_observation": get_k_obs,
        "list_events": list_res, "hard_pass": hard_pass,
    })
    rec.check_eq("TI-03.seq.update_applied", None, upd["error"])
    rec.check_eq("TI-03.seq.read_verify.ok", False, rep["ok"])
    rec.check_true("TI-03.seq.gaps_or_manifest_nonempty", bool(rep["sequence_gaps"]) or bool(rep["manifest_integrity_errors"]))
    rec.check_eq("TI-03.seq.get_event_k_new.exception", "AuditIntegrityError", get_k_new.get("exception"))
    rec.check_eq("TI-03.seq.list_events.exception", "AuditIntegrityError", list_res.get("exception"))
    rec.check_eq("TI-03.seq.get_event_k_observation_is_none", True, get_k_obs.get("is_none"))
    rows.append({
        "_record_key": "seq", "subcase_id": "seq", "sql_column": "seq",
        "target_seq": 1, "original_value": "1", "target_value": "10001",
        "update_applied": upd["error"] is None, "constraint_errors": "" if upd["error"] is None else upd["error"],
        "objects_unchanged": True, "other_columns_unchanged": True,
        "read_verify_ok": rep["ok"],
        "error_groups_hit": (("object," if rep["object_integrity_errors"] else "") + ("manifest," if rep["manifest_integrity_errors"] else "") + ("closure" if rep["closure_integrity_errors"] else "")).strip(","),
        "get_event_exception": get_k_new.get("exception") or ("None" if get_k_new.get("is_none") else "returned"),
        "list_events_exception": list_res.get("exception") or f"returned_count={list_res.get('count')}",
        "hard_pass": hard_pass,
    })
    matrix_results["seq"] = {"report": rep, "get_event_k_new": get_k_new, "get_event_k": get_k_obs,
                             "list_events": list_res, "hard_pass": hard_pass}

    # Write CSV with 14 logical subcases.
    buf = io.StringIO()
    fieldnames = list(rows[0].keys())
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow({k: r.get(k) for k in fieldnames})
    csv_text = buf.getvalue()
    rec.write_text("TI03_MATRIX.csv", csv_text)
    rec.write_json("TI03_RESULTS.json", matrix_results)
    rec.check_eq("TI03.matrix_row_count", 14, len(rows))
    rec.check_eq("TI03.matrix_all_hard_pass", True, all(bool(r["hard_pass"]) for r in rows))
    rec.write_json("TI03_MATRIX_META.json", {
        "row_count": len(rows), "logical_subcases": len(rows),
        "csv_sha256": sha256_bytes(csv_text.encode("utf-8")),
        "record_keys_covered": sorted({r["_record_key"] for r in rows}),
        "expected_record_keys": expected_keys,
    })


def run_ti04(rec: CaseRecorder) -> None:
    snap = make_baseline(rec.work_dir)
    results = {}
    # TI-04a: closures terminal_status SUCCESS -> FAILED for pre_seq 1.
    d_a = rec.work_dir / "ti04a"
    clone_from_snapshot(snap, d_a)
    db_a = d_a / "acc.sqlite3"
    acc_a, _ = open_clone(d_a)
    before_a = sqlite_rows(db_a, "SELECT * FROM closures WHERE original_pre_seq=1")[0]
    res_a = sql_write(db_a, "UPDATE closures SET terminal_status = ? WHERE original_pre_seq = ?", ("FAILED", 1))
    rec.write_json("ti04a_tamper.json", {
        "sql": "UPDATE closures SET terminal_status = ? WHERE original_pre_seq = ?",
        "params": ["FAILED", 1], "result": res_a,
        "before": dict(before_a), "after": dict(sqlite_rows(db_a, "SELECT * FROM closures WHERE original_pre_seq=1")[0]),
    })
    pa = probe(acc_a, 2, extra_seqs=[1])
    rec.write_json("ti04a_probe.json", pa)
    scan_a = scan_texts(collect_probe_texts(pa))
    rec.write_json("ti04a_leak_scan.json", {"counts": scan_a["counts"], "ok": scan_a["ok"]})
    results["TI-04a"] = {
        "ok": pa["report"]["ok"], "closure_errors": pa["report"]["closure_integrity_errors"],
        "get_event_effective_2": pa["get_event"]["2"],
        "get_event_pre_1_observation": pa["get_event_extra"]["1"],
        "list_events": pa["list_events"], "leak_ok": scan_a["ok"],
    }
    rec.check_eq("TI-04a.update_applied", None, res_a["error"])
    rec.check_eq("TI-04a.read_verify.ok", False, pa["report"]["ok"])
    rec.check_true("TI-04a.closure_errors_nonempty", len(pa["report"]["closure_integrity_errors"]) > 0)
    rec.check_eq("TI-04a.get_event_effective.exception", "AuditIntegrityError", pa["get_event"]["2"].get("exception"))
    rec.check_eq("TI-04a.list_events.exception", "AuditIntegrityError", pa["list_events"].get("exception"))
    rec.check_eq("TI-04a.leak_hits", 0, sum(scan_a["counts"].values()))

    # TI-04b: closures.effective_event_seq for pre1 -> 3 (non-closure PRE).
    d_b = rec.work_dir / "ti04b"
    clone_from_snapshot(snap, d_b)
    db_b = d_b / "acc.sqlite3"
    acc_b, _ = open_clone(d_b)
    before_b = sqlite_rows(db_b, "SELECT * FROM closures WHERE original_pre_seq=1")[0]
    res_b = sql_write(db_b, "UPDATE closures SET effective_event_seq = ? WHERE original_pre_seq = ?", (3, 1))
    rec.write_json("ti04b_tamper.json", {
        "sql": "UPDATE closures SET effective_event_seq = ? WHERE original_pre_seq = ?",
        "params": [3, 1], "result": res_b,
        "before": dict(before_b), "after": dict(sqlite_rows(db_b, "SELECT * FROM closures WHERE original_pre_seq=1")[0]),
    })
    pb = probe(acc_b, 3, extra_seqs=[2, 1])
    rec.write_json("ti04b_probe.json", pb)
    scan_b = scan_texts(collect_probe_texts(pb))
    rec.write_json("ti04b_leak_scan.json", {"counts": scan_b["counts"], "ok": scan_b["ok"]})
    results["TI-04b"] = {
        "ok": pb["report"]["ok"], "closure_errors": pb["report"]["closure_integrity_errors"],
        "get_event_seq3": pb["get_event"]["3"], "get_event_seq2": pb["get_event_extra"]["2"],
        "get_event_pre_1_observation": pb["get_event_extra"]["1"],
        "list_events": pb["list_events"], "leak_ok": scan_b["ok"],
    }
    rec.check_eq("TI-04b.update_applied", None, res_b["error"])
    rec.check_eq("TI-04b.read_verify.ok", False, pb["report"]["ok"])
    rec.check_true("TI-04b.closure_errors_nonempty", len(pb["report"]["closure_integrity_errors"]) > 0)
    rec.check_eq("TI-04b.get_event_nonclosure3.exception", "AuditIntegrityError", pb["get_event"]["3"].get("exception"))
    rec.check_eq("TI-04b.get_event_original_terminal2.exception", "AuditIntegrityError", pb["get_event_extra"]["2"].get("exception"))
    rec.check_eq("TI-04b.list_events.exception", "AuditIntegrityError", pb["list_events"].get("exception"))
    rec.check_eq("TI-04b.leak_hits", 0, sum(scan_b["counts"].values()))

    # TI-04c: pending_manifest manifest_body record status changed + forge sha; object untouched.
    d_c = rec.work_dir / "ti04c"
    clone_from_snapshot(snap, d_c)
    db_c = d_c / "acc.sqlite3"
    acc_c, _ = open_clone(d_c)
    mrow = sqlite_rows(db_c, "SELECT manifest_body, manifest_sha256, object_key FROM pending_manifest WHERE commit_seq=2")[0]
    body_raw = str(mrow["manifest_body"])
    body_obj = json.loads(body_raw)
    records = body_obj.get("records")
    target_rec = None
    if isinstance(records, list):
        for r in records:
            if isinstance(r, dict) and r.get("seq") == 2:
                target_rec = r
                break
    if target_rec is None and isinstance(records, list) and records:
        target_rec = records[0]
    old_status = target_rec.get("status")
    target_rec["status"] = "COMMITTED_ABORTED" if old_status != "COMMITTED_ABORTED" else "COMMITTED"
    new_body = canonical_json(body_obj)
    new_sha = sha256_bytes(new_body.encode("utf-8"))
    res_c1 = sql_write(db_c, "UPDATE pending_manifest SET manifest_body = ? WHERE commit_seq = ?", (new_body, 2))
    res_c2 = sql_write(db_c, "UPDATE pending_manifest SET manifest_sha256 = ? WHERE commit_seq = ?", (new_sha, 2))
    manifest_file = d_c / "objects" / Path(*str(mrow["object_key"]).split("/"))
    rec.write_json("ti04c_tamper.json", {
        "sql": ["UPDATE pending_manifest SET manifest_body = ? WHERE commit_seq = 2",
                "UPDATE pending_manifest SET manifest_sha256 = ? WHERE commit_seq = 2"],
        "results": [res_c1, res_c2],
        "manifest_body_sha_before": sha256_bytes(body_raw.encode("utf-8")),
        "manifest_body_sha_after": sha256_bytes(new_body.encode("utf-8")),
        "manifest_sha_column_before": str(mrow["manifest_sha256"]),
        "manifest_sha_column_forged": new_sha,
        "manifest_file_sha_on_disk": sha256_file(manifest_file),
        "manifest_file_unchanged": sha256_file(manifest_file) == sha256_bytes(body_raw.encode("utf-8")),
        "record_seq_changed": target_rec.get("seq"), "status_before": old_status,
        "status_after": target_rec.get("status"),
    })
    pc = probe(acc_c, 2)
    rec.write_json("ti04c_probe.json", pc)
    scan_c = scan_texts(collect_probe_texts(pc))
    rec.write_json("ti04c_leak_scan.json", {"counts": scan_c["counts"], "ok": scan_c["ok"]})
    results["TI-04c"] = {
        "ok": pc["report"]["ok"], "manifest_errors": pc["report"]["manifest_integrity_errors"],
        "get_event_2": pc["get_event"]["2"], "list_events": pc["list_events"], "leak_ok": scan_c["ok"],
    }
    rec.check_eq("TI-04c.updates_applied", [None, None], [res_c1["error"], res_c2["error"]])
    rec.check_eq("TI-04c.read_verify.ok", False, pc["report"]["ok"])
    rec.check_true("TI-04c.manifest_errors_nonempty", len(pc["report"]["manifest_integrity_errors"]) > 0)
    rec.check_eq("TI-04c.get_event.exception", "AuditIntegrityError", pc["get_event"]["2"].get("exception"))
    rec.check_eq("TI-04c.list_events.exception", "AuditIntegrityError", pc["list_events"].get("exception"))
    rec.check_eq("TI-04c.leak_hits", 0, sum(scan_c["counts"].values()))
    write_case_summary(rec, "TI-04_SUMMARY.json", results)


def run_ti05(rec: CaseRecorder) -> None:
    snap = make_baseline(rec.work_dir)
    results = {}
    # TI-05a: head_hash = 0*64
    d_a = rec.work_dir / "ti05a"
    clone_from_snapshot(snap, d_a)
    db_a = d_a / "acc.sqlite3"
    acc_a, _ = open_clone(d_a)
    st_before = rec.snapshot("ti05a_state_before.json", db_a)
    old_head = str(st_before["acc_state"][0]["head_hash"])
    res_a = sql_write(db_a, "UPDATE acc_state SET head_hash = ? WHERE singleton = 1", ("0" * 64,))
    rec.write_json("ti05a_tamper.json", {
        "sql": "UPDATE acc_state SET head_hash = ? WHERE singleton = 1",
        "head_hash_before": old_head, "head_hash_after": "0" * 64,
        "different_from_original": old_head != "0" * 64, "result": res_a,
    })
    rep_a = acc_a.read_verify().as_dict()
    get_obs = call_get(acc_a, 1)
    list_obs = call_list(acc_a)
    rec.write_json("ti05a_before_write.json", {
        "report": rep_a,
        "head_hash_error_entries": [e for e in rep_a["manifest_integrity_errors"] if "head_hash mismatch" in e],
        "get_event_1_observation": get_obs, "list_events_observation": list_obs,
    })
    scan_a1 = scan_texts([json.dumps(rep_a, ensure_ascii=False, sort_keys=True), json.dumps(get_obs), json.dumps(list_obs)])
    rec.check_eq("TI-05a.update_applied", None, res_a["error"])
    rec.check_eq("TI-05a.read_verify.ok", False, rep_a["ok"])
    rec.check_true("TI-05a.head_hash_error_present",
                   any("head_hash mismatch" in e for e in rep_a["manifest_integrity_errors"]),
                   rep_a["manifest_integrity_errors"])
    rec.check_eq("TI-05a.leak_hits", 0, sum(scan_a1["counts"].values()))

    # Additional observation: try a new append_pre under tampered head_hash.
    write_exc: str | None = None
    write_result = None
    try:
        write_result = serialize_result(pre(acc_a, "SYNTH-WP06-TI05A-post-pre", "SYNTH-WP06-TI05A-post-corr",
                                            caller="synth-caller-ti"))
    except Exception as exc:
        write_exc = f"{type(exc).__name__}: {exc}"
    rep_after = acc_a.read_verify().as_dict()
    rec.write_json("ti05a_after_write_observation.json", {
        "append_pre_exception": write_exc, "append_pre_result": write_result,
        "report_after": rep_after,
        "still_ok_false": rep_after["ok"] is False,
        "head_hash_errors_after": [e for e in rep_after["manifest_integrity_errors"] if "head_hash mismatch" in e],
    })
    rec.check_eq("TI-05a.after_write.still_ok_false", False, rep_after["ok"])
    results["TI-05a"] = {
        "ok": rep_a["ok"], "head_hash_errors": [e for e in rep_a["manifest_integrity_errors"] if "head_hash mismatch" in e],
        "get_event_1_observation": get_obs, "list_events_observation": list_obs,
        "post_write_observation": {"append_pre_exception": write_exc,
                                   "report_after_ok": rep_after["ok"],
                                   "head_hash_errors_after": [e for e in rep_after["manifest_integrity_errors"] if "head_hash mismatch" in e]},
    }

    # TI-05b: high_water_mark + 1
    d_b = rec.work_dir / "ti05b"
    clone_from_snapshot(snap, d_b)
    db_b = d_b / "acc.sqlite3"
    acc_b, _ = open_clone(d_b)
    st_before_b = rec.snapshot("ti05b_state_before.json", db_b)
    hwm_before = int(st_before_b["acc_state"][0]["high_water_mark"])
    res_b = sql_write(db_b, "UPDATE acc_state SET high_water_mark = ? WHERE singleton = 1", (hwm_before + 1,))
    rec.write_json("ti05b_tamper.json", {
        "sql": "UPDATE acc_state SET high_water_mark = ? WHERE singleton = 1",
        "high_water_mark_before": hwm_before, "high_water_mark_after": hwm_before + 1,
        "result": res_b,
    })
    rep_b = acc_b.read_verify().as_dict()
    rec.write_json("ti05b_probe.json", {"report": rep_b,
                                        "state_after": rec.snapshot("ti05b_state_after.json", db_b)})
    rec.check_eq("TI-05b.update_applied", None, res_b["error"])
    rec.check_eq("TI-05b.read_verify.ok", False, rep_b["ok"])
    rec.check_true("TI-05b.gaps_or_manifest_nonempty",
                   bool(rep_b["sequence_gaps"]) or bool(rep_b["manifest_integrity_errors"]),
                   {"gaps": rep_b["sequence_gaps"], "manifest": rep_b["manifest_integrity_errors"]})
    results["TI-05b"] = {"ok": rep_b["ok"], "sequence_gaps": rep_b["sequence_gaps"],
                         "manifest_errors": rep_b["manifest_integrity_errors"]}
    scan_b = scan_texts([json.dumps(rep_b, ensure_ascii=False, sort_keys=True)])
    rec.check_eq("TI-05b.leak_hits", 0, sum(scan_b["counts"].values()))
    write_case_summary(rec, "TI-05_SUMMARY.json", results)


class StubRepo(ProductReadRepository):
    def __init__(self):
        self.call_count = 0
        self.seen_document_ids: list[str] = []

    def get_by_document_id(self, document_id: str) -> dict[str, Any]:
        self.call_count += 1
        self.seen_document_ids.append(document_id)
        return {
            "uid": "SYNTH-WP06-UID-0001",
            "pbk1": "pbk1_syntheticauditstore00000000000000000000000000000000000000000000",
            "brand": "SYNTH-BRAND",
            "mpn": "SYNTH-MPN",
            "identity_status": {"brand_status": "CONFIRMED", "mpn_status": "CONFIRMED"},
            "document_id": TI06_DOC,
            "document_version": None,
            "normalizer_version": "synth-norm-v1",
        }


class LogCapture(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lines.append(self.format(record))


class PreBlockedStore:
    """Wrapper whose append_pre fails with a canary-bearing internal error message."""

    def __init__(self, inner, marker: str):
        self._inner = inner
        self._marker = marker

    def append_pre(self, *args, **kwargs):
        raise AuditUnavailableError("synthetic unavailable: " + self._marker)

    def __getattr__(self, name):
        return getattr(self._inner, name)


def apply_sample_tamper(sample: str, d: Path, acc, rec: CaseRecorder) -> dict[str, Any]:
    db = d / "acc.sqlite3"
    info: dict[str, Any] = {"sample": sample, "tampered_seq": 1}
    if sample == "object_tamper":
        key = acc.get_event(1)["object_key"]
        f = d / "objects" / Path(*key.split("/"))
        can = canary("TI06_OBJECT")
        info.update(marker_meta(can)); info["object_key"] = key
        info.update(tamper_object(d, f, lambda raw: canonical_json({**json.loads(raw), "reason": can}).encode()))
    elif sample == "event_json_tamper":
        row = sqlite_rows(db, "SELECT event_json FROM events WHERE seq=1")[0]
        obj = json.loads(str(row["event_json"]))
        can = canary("TI06_EVENTJSON")
        obj["reason"] = can
        new = canonical_json(obj)
        res = sql_write(db, "UPDATE events SET event_json = ? WHERE seq = ?", (new, 1))
        info.update({"sql_result": res, **marker_meta(can),
                     "event_json_sha_after": sha256_bytes(new.encode("utf-8"))})
    elif sample == "status_tamper":
        res = sql_write(db, "UPDATE events SET status = ? WHERE seq = ?", ("COMMITTED_ABORTED", 1))
        info.update({"sql_result": res, "column": "status", "target_value": "COMMITTED_ABORTED"})
    elif sample == "manifest_body_tamper":
        info["tampered_seq"] = 2
        mrow = sqlite_rows(db, "SELECT manifest_body, manifest_sha256, object_key FROM pending_manifest WHERE commit_seq=2")[0]
        raw = str(mrow["manifest_body"])
        obj = json.loads(raw)
        for r in obj.get("records", []):
            if isinstance(r, dict) and r.get("seq") == 2:
                r["status"] = "COMMITTED_ABORTED" if r.get("status") != "COMMITTED_ABORTED" else "COMMITTED"
                break
        new = canonical_json(obj)
        new_sha = sha256_bytes(new.encode("utf-8"))
        r1 = sql_write(db, "UPDATE pending_manifest SET manifest_body = ? WHERE commit_seq = 2", (new,))
        r2 = sql_write(db, "UPDATE pending_manifest SET manifest_sha256 = ? WHERE commit_seq = 2", (new_sha,))
        info.update({"sql_results": [r1, r2], "commit_seq": 2,
                     "manifest_file_unchanged": sha256_file(d / "objects" / Path(*str(mrow["object_key"]).split("/"))) == sha256_bytes(raw.encode("utf-8"))})
    return info


def run_ti06(rec: CaseRecorder) -> None:
    snap = make_baseline(rec.work_dir)
    samples = ["object_tamper", "event_json_tamper", "status_tamper", "manifest_body_tamper"]
    summary: dict[str, Any] = {"samples": {}, "regex_counts": {}, "http": {}, "all_texts_checked": 0}
    all_texts: list[str] = []
    repo = StubRepo()
    verifier = SyntheticFixedTokenVerifier(token=CUSTOM_TOKEN, client_id="SYNTH-WP06-TI06-CALLER")
    # Ensure custom token uses never-real prefix.
    for sample in samples:
        d = rec.work_dir / sample
        clone_from_snapshot(snap, d)
        acc, _ = open_clone(d)
        tamper_info = apply_sample_tamper(sample, d, acc, rec)
        rep = acc.read_verify().as_dict()
        exc_records = []
        for seq in (1, 2):
            try:
                ev = acc.get_event(seq)
                exc_records.append({"seq": seq, "returned": True, "is_none": ev is None})
            except Exception as exc:
                exc_records.append({"seq": seq, "returned": False, "exception": type(exc).__name__,
                                    "str": str(exc), "repr": repr(exc)})
        list_exc = None
        try:
            events = acc.list_events()
            list_obs = {"returned": True, "count": len(events)}
        except Exception as exc:
            list_obs = {"returned": False, "exception": type(exc).__name__, "str": str(exc), "repr": repr(exc)}
        report_text = json.dumps(rep, ensure_ascii=False, sort_keys=True)
        sample_texts = [report_text] + [json.dumps(e, ensure_ascii=False, sort_keys=True) for e in exc_records] + [json.dumps(list_obs, ensure_ascii=False, sort_keys=True)]
        # Captured logs during HTTP.
        cap = LogCapture()
        cap.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
        logger = logging.getLogger("icpdf.api.audit")
        logger.addHandler(cap)
        old_level = logger.level
        logger.setLevel(logging.DEBUG)
        http_info: dict[str, Any] = {}
        try:
            app = create_app(repo, token_verifier=verifier, audit_store=acc)
            app.debug = True
            client = TestClient(app, raise_server_exceptions=False,
                                headers={"Authorization": f"Bearer {CUSTOM_TOKEN}"})
            resp = client.get(f"/product/read/{TI06_DOC}")
            body_text = resp.content.decode("utf-8", errors="replace")
            http_info["request"] = {"path": f"/product/read/{TI06_DOC}", "debug": True}
            http_info["first_status"] = resp.status_code
            http_info["first_body_len"] = len(resp.content)
            http_info["first_body_text"] = body_text
            sample_texts.append(body_text)
            if resp.status_code == 200:
                # extra direct get_event on tampered seq
                target_seq = int(tamper_info.get("tampered_seq", 1))
                try:
                    acc.get_event(target_seq)
                    http_info["extra_get_event"] = {"seq": target_seq, "returned": True}
                except Exception as exc:
                    http_info["extra_get_event"] = {"seq": target_seq, "returned": False,
                                                    "exception": type(exc).__name__,
                                                    "str": str(exc), "repr": repr(exc)}
                    sample_texts.append(str(exc)); sample_texts.append(repr(exc))
                # forced PRE-block wrapper
                blocked_marker = canary("TI06_PRE_BLOCK")
                wrapper = PreBlockedStore(acc, blocked_marker)
                app2 = create_app(repo, token_verifier=verifier, audit_store=wrapper)
                app2.debug = True
                resp2 = TestClient(app2, raise_server_exceptions=False,
                                   headers={"Authorization": f"Bearer {CUSTOM_TOKEN}"}).get(f"/product/read/{TI06_DOC}")
                b2 = resp2.content.decode("utf-8", errors="replace")
                http_info["pre_blocked"] = {"status": resp2.status_code, "body_len": len(resp2.content),
                                            "body_text": b2, "marker_meta": marker_meta(blocked_marker)}
                sample_texts.append(b2)
            http_info["repo_call_count"] = repo.call_count
        finally:
            logger.removeHandler(cap)
            logger.setLevel(old_level)
        log_text = "\n".join(cap.lines)
        http_info["captured_logs"] = log_text
        sample_texts.append(log_text)
        sample_scan = scan_texts(sample_texts)
        summary["samples"][sample] = {
            "tamper": tamper_info,
            "read_verify_ok": rep["ok"],
            "report_sha256": sha256_bytes(report_text.encode("utf-8")),
            "error_tuple_sizes": {k: len(rep[k]) for k in ("object_integrity_errors", "manifest_integrity_errors", "closure_integrity_errors")},
            "exceptions": exc_records,
            "list_events": list_obs,
            "http": http_info,
            "regex_counts": sample_scan["counts"],
            "error_entries_all_short_labels": all(
                isinstance(e, str) and len(e) <= 300 and "{" not in e and "reason" not in e.lower() and not e.startswith("CANARY")
                for k in ("object_integrity_errors", "manifest_integrity_errors", "closure_integrity_errors")
                for e in rep[k]
            ),
        }
        all_texts.extend(sample_texts)
        rec.check_eq(f"TI-06.{sample}.read_verify.ok", False, rep["ok"])
        rec.check_true(f"TI-06.{sample}.integrity_errors_nonempty",
                       any(rep[k] for k in ("object_integrity_errors", "manifest_integrity_errors", "closure_integrity_errors")))
        rec.check_eq(f"TI-06.{sample}.leak_hits", 0, sum(sample_scan["counts"].values()))
        if http_info.get("first_status") == 200:
            rec.check_eq(f"TI-06.{sample}.extra_get_event.exception", "AuditIntegrityError",
                         http_info.get("extra_get_event", {}).get("exception"))
        rec.check_true(f"TI-06.{sample}.http_no_forced_500_nonempty",
                       http_info.get("first_status") != 500 or http_info.get("first_body_len") == 0,
                       http_info)
        if "pre_blocked" in http_info:
            rec.check_eq(f"TI-06.{sample}.pre_blocked.status", 500, http_info["pre_blocked"]["status"])
            rec.check_eq(f"TI-06.{sample}.pre_blocked.body_len", 0, http_info["pre_blocked"]["body_len"])

    final_scan = scan_texts(all_texts)
    summary["regex_counts"] = final_scan["counts"]
    summary["all_texts_checked"] = len(all_texts)
    summary["ok"] = final_scan["ok"]
    rec.write_json("leak_scan_result.json", summary)
    rec.check_eq("TI-06.total_canary_hits", 0, final_scan["counts"]["canary"])
    rec.check_eq("TI-06.total_token_hits", 0, final_scan["counts"]["token"])
    rec.check_eq("TI-06.total_traceback_hits", 0, final_scan["counts"]["traceback"])
    # Summary of representative TI-01~05 samples for traceability.
    rec.write_json("TI06_SCOPE_NOTE.json", {
        "samples_covered": samples,
        "note": "Samples regenerate the representative tamper classes from TI-01..TI-05 in isolated clones; "
                "TI-01..05 own evidence directories remain the source for those cases.",
        "forced_500_empty_body_rule": "Any 500 response observed must have len(body)==0; 200 responses are additionally probed with forced PRE-block wrapper.",
    })


CASES: dict[str, tuple[str, Callable[[CaseRecorder], None]]] = {
    "TI-01": ("不可变对象文件篡改（事件对象改写/删除、Manifest 对象改写）", run_ti01),
    "TI-02": ("SQLite event_json / payload_hash 篡改与整行删除", run_ti02),
    "TI-03": ("_record 元数据列单列篡改 14 逻辑子用例与键白名单核验", run_ti03),
    "TI-04": ("closures 表与 pending_manifest manifest_body 篡改", run_ti04),
    "TI-05": ("acc_state 链头与高水位篡改", run_ti05),
    "TI-06": ("篡改失败输出脱敏与 CANARY 零泄露横切验证", run_ti06),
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
            scan = rec.scan_objects_and_db()
            rec.check_eq("sensitive_scan.ok", True, scan.get("ok"))
        except Exception:
            rec.error = traceback.format_exc()
            rec.err(rec.error)
        rec.finalize()
        print(f"=== {cid} end {utc_now()} ===", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())