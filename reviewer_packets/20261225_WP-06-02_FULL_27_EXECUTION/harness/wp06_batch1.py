from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable

HARNESS_ROOT = Path(r"F:\DsBit-Validation\WP-06-02\harness")
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from wp06_common import (  # noqa: E402
    CaseRecorder,
    EVIDENCE_ROOT,
    FIXED_COMMIT,
    HARNESS_ROOT as HARNESS_DIR,
    PYTHON_EXE,
    SOURCE_ROOT,
    WORKER_SCRIPT,
    CaseRecorder as Recorder,
    db_snapshot,
    json_dump,
    serialize_result,
    sha256_bytes,
    sha256_file,
    sqlite_rows,
    utc_now,
)

for p in (str(SOURCE_ROOT / "src"), str(SOURCE_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from icpdf.api.audit_store import (  # noqa: E402
    AuditCommitCoordinator,
    AuditIntegrityError,
    AuditUnavailableError,
    ClosureConflictError,
    IdempotencyConflictError,
    LocalImmutableObjectStore,
    NotLeaderError,
    RecoveryRequiredError,
)


def worker_env() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join([str(SOURCE_ROOT), str(SOURCE_ROOT / "src"), str(HARNESS_DIR)])
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["NO_PROXY"] = "127.0.0.1,localhost"
    return env


def make_acc(work_dir: Path, *, leader_id: str, lease_seconds: float = 30.0,
             request_lease_seconds: float = 300.0) -> tuple[AuditCommitCoordinator, LocalImmutableObjectStore]:
    objects = LocalImmutableObjectStore(work_dir / "objects")
    acc = AuditCommitCoordinator(
        work_dir / "acc.sqlite3",
        objects,
        leader_id=leader_id,
        lease_seconds=lease_seconds,
        request_lease_seconds=request_lease_seconds,
    )
    return acc, objects


def pre(acc: AuditCommitCoordinator, key: str, corr: str, *, caller: str = "synth-caller-wp06",
        now: float | None = None):
    return acc.append_pre(
        idempotency_key=key,
        operation="product.read",
        correlation_id=corr,
        caller_client_id=caller,
        client_ip="127.0.0.1",
        request_parameter_names=("document_id",),
        now=now,
    )


def term(acc: AuditCommitCoordinator, pre_seq: int, key: str, corr: str, *, outcome: str = "success",
         reason: str = "read_succeeded", status_code: int = 200, caller: str = "synth-caller-wp06",
         now: float | None = None):
    return acc.append_terminal(
        original_pre_seq=pre_seq,
        idempotency_key=key,
        operation="product.read",
        correlation_id=corr,
        outcome=outcome,
        reason=reason,
        status_code=status_code,
        caller_client_id=caller,
        client_ip="127.0.0.1",
        request_parameter_names=("document_id",),
        now=now,
    )


def wait_file(path: Path, timeout: float = 20.0) -> dict[str, Any]:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
        time.sleep(0.05)
    raise TimeoutError(f"timed out waiting for {path}")


def object_inventory(object_root: Path) -> list[dict[str, Any]]:
    if not object_root.exists():
        return []
    out = []
    for p in sorted(object_root.rglob("*")):
        if p.is_file():
            out.append({
                "relative": p.relative_to(object_root).as_posix(),
                "size": p.stat().st_size,
                "sha256": sha256_file(p),
            })
    return out


def start_worker(rec: CaseRecorder, *, mode: str, name: str, purpose: str,
                 extra_args: list[str] | None = None, leader_id: str = "SYNTH-WP06-WORKER",
                 lease_seconds: float = 30.0, request_lease_seconds: float = 300.0) -> tuple[subprocess.Popen, dict[str, str]]:
    cmd = [
        PYTHON_EXE, str(WORKER_SCRIPT), "--mode", mode,
        "--work-dir", str(rec.work_dir),
        "--leader-id", leader_id,
        "--lease-seconds", str(lease_seconds),
        "--request-lease-seconds", str(request_lease_seconds),
    ]
    if extra_args:
        cmd.extend(extra_args)
    started = utc_now()
    out_path = rec.evidence_dir / f"worker_{name}.stdout.log"
    err_path = rec.evidence_dir / f"worker_{name}.stderr.log"
    out_f = out_path.open("w", encoding="utf-8", newline="\n")
    err_f = err_path.open("w", encoding="utf-8", newline="\n")
    proc = subprocess.Popen(cmd, cwd=str(HARNESS_DIR), env=worker_env(), stdout=out_f, stderr=err_f, text=True)
    out_f.close()
    err_f.close()
    rec.register_worker(
        pid=proc.pid,
        executable=PYTHON_EXE,
        parent_pid=os.getpid(),
        started_at=started,
        purpose=purpose,
        command=subprocess.list2cmdline(cmd),
    )
    rec.add_command(subprocess.list2cmdline(cmd), pid=proc.pid, started_at=started,
                    note=f"worker launch ({purpose})")
    return proc, {"stdout": str(out_path), "stderr": str(err_path), "started_at": started}


def stop_worker(rec: CaseRecorder, proc: subprocess.Popen, *, name: str) -> tuple[str, int, str]:
    started = utc_now()
    cmd = ["taskkill", "/PID", str(proc.pid), "/F", "/T"]
    cp = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    ended = utc_now()
    out = cp.stdout + cp.stderr
    rec.add_command(subprocess.list2cmdline(cmd), pid=proc.pid, exit_code=cp.returncode,
                    started_at=started, ended_at=ended, note=f"force terminate worker {name}")
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        rec.err(f"worker {name} still alive after taskkill")
    rec.write_json(f"worker_{name}_termination.json", {
        "command": subprocess.list2cmdline(cmd), "returncode": cp.returncode,
        "output": out, "worker_exit_code": proc.returncode,
        "started_at": started, "ended_at": ended,
    })
    return subprocess.list2cmdline(cmd), cp.returncode, out


def wait_worker_exit(rec: CaseRecorder, proc: subprocess.Popen, *, name: str, timeout: float = 90.0) -> tuple[int, str]:
    started = utc_now()
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate(timeout=10)
        rec.err(f"worker {name} timed out and was killed")
    ended = utc_now()
    rec.add_command(f"wait worker {name}", pid=proc.pid, exit_code=proc.returncode,
                    started_at=started, ended_at=ended, note="wait for normal worker exit")
    return proc.returncode, (out or "") + (err or "")


def finalize_case(rec: CaseRecorder, fn: Callable[[CaseRecorder], None]) -> None:
    try:
        fn(rec)
        scan = rec.scan_objects_and_db()
        rec.check_eq("sensitive_scan.ok", True, scan.get("ok"))
    except Exception:
        rec.error = traceback.format_exc()
        rec.err(rec.error)
    rec.finalize()


# ---------------------------------------------------------------------------
# CR cases
# ---------------------------------------------------------------------------

def run_cr01(rec: CaseRecorder) -> None:
    leader = "SYNTH-WP06-CR01-LEADER"
    acc, _ = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    p1 = pre(acc, "SYNTH-WP06-CR01-base-pre", "SYNTH-WP06-CR01-base-corr", caller="synth-caller-cr01")
    t1 = term(acc, p1.seq, "SYNTH-WP06-CR01-base-term", "SYNTH-WP06-CR01-base-corr", caller="synth-caller-cr01")
    rec.check_eq("baseline.seq.pre", 1, p1.seq)
    rec.check_eq("baseline.seq.terminal", 2, t1.seq)
    rec.write_json("report_before.json", acc.read_verify().as_dict())

    ready = rec.work_dir / "cr01_ready.json"
    rec.fault_hooks.append("runtime wrapper: object_store.put_if_absent for events/ emits READY and spins before real write")
    proc, _ = start_worker(rec, mode="cr01", name="cr01", purpose="CR-01 T0 OPEN intent crash worker",
                           extra_args=["--ready", str(ready)], leader_id=leader,
                           lease_seconds=30.0, request_lease_seconds=300.0)
    ready_info = wait_file(ready, timeout=20.0)
    rec.write_json("cr01_ready.json", ready_info)
    kill_cmd, kill_rc, kill_out = stop_worker(rec, proc, name="cr01")
    rec.check_eq("kill.taskkill.returncode", 0, kill_rc)

    snap = rec.snapshot("after_kill.json", rec.work_dir / "acc.sqlite3", {"ready": ready_info})
    oi = snap["open_intent"]
    st = snap["acc_state"][0] if snap["acc_state"] else {}
    events = snap["events"]
    rec.check_eq("open_intent.count", 1, len(oi))
    rec.check_eq("open_intent.state", "OPEN", oi[0]["state"] if oi else None)
    rec.check_eq("open_intent.seq", 3, oi[0]["seq"] if oi else None)
    rec.check_true("acc_state.open_intent_id.nonempty", bool(st.get("open_intent_id")))
    rec.check_true("events.seq3.absent", all(e["seq"] != 3 for e in events))
    integrity = snap["integrity_check"]
    rec.check_eq("sqlite.integrity_check", "ok", integrity[0].get("integrity_check") if integrity else None)

    acc2, _ = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    blocked_exc = None
    try:
        pre(acc2, "SYNTH-WP06-CR01-blocked-pre", "SYNTH-WP06-CR01-blocked-corr", caller="synth-caller-cr01")
    except Exception as exc:
        blocked_exc = exc
    rec.write_json("blocked_exception.json", {
        "type": type(blocked_exc).__name__ if blocked_exc else None,
        "message": str(blocked_exc) if blocked_exc else None,
    })
    rec.check_eq("new_commit.blocked_exception", "RecoveryRequiredError", type(blocked_exc).__name__ if blocked_exc else None)
    snap2 = rec.snapshot("after_blocked_attempt.json", rec.work_dir / "acc.sqlite3")
    rec.check_eq("events.unchanged_after_block", len(events), len(snap2["events"]))

    recovered = acc2.recover_pending()
    rec.write_json("recover_pending_result.json", serialize_result(recovered))
    rec.check_eq("recover_pending.count", 1, len(recovered))
    if recovered:
        rec.check_eq("recover_pending.event_type", "CONTROL_ABORT", recovered[0].event_type)
        rec.check_eq("recover_pending.seq", 3, recovered[0].seq)
    ca = acc2.get_event(3)
    rec.write_json("control_abort_event.json", ca)
    rec.check_eq("control_abort.reason", "recovered_open_intent", ca.get("reason") if ca else None)
    rec.check_eq("control_abort.status", "COMMITTED_ABORTED", ca.get("_record", {}).get("status") if ca else None)

    p4 = pre(acc2, "SYNTH-WP06-CR01-post-pre", "SYNTH-WP06-CR01-post-corr", caller="synth-caller-cr01")
    t5 = term(acc2, p4.seq, "SYNTH-WP06-CR01-post-term", "SYNTH-WP06-CR01-post-corr", caller="synth-caller-cr01")
    rec.check_eq("post_recovery.pre.seq", 4, p4.seq)
    rec.check_eq("post_recovery.terminal.seq", 5, t5.seq)
    report_after = rec.report("report_after.json", acc2)
    rec.check_eq("report.ok", True, report_after["ok"])
    rec.check_eq("report.sequence_gaps", [], report_after["sequence_gaps"])
    rec.check_eq("report.control_abort_count", 1, report_after["control_abort_count"])
    rec.check_eq("report.high_water_mark", 5, report_after["high_water_mark"])
    rec.check_eq("events.seq.unique", [1, 2, 3, 4, 5], [e["seq"] for e in sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT seq FROM events ORDER BY seq")])


def run_cr02(rec: CaseRecorder) -> None:
    leader = "SYNTH-WP06-CR02-LEADER"
    acc, objects = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    p1 = pre(acc, "SYNTH-WP06-CR02-base-pre", "SYNTH-WP06-CR02-base-corr", caller="synth-caller-cr02")
    t1 = term(acc, p1.seq, "SYNTH-WP06-CR02-base-term", "SYNTH-WP06-CR02-base-corr", caller="synth-caller-cr02")
    rec.check_eq("baseline.seq.pre", 1, p1.seq)
    rec.check_eq("baseline.seq.terminal", 2, t1.seq)
    rec.write_json("report_before.json", acc.read_verify().as_dict())

    ready = rec.work_dir / "cr02_ready.json"
    rec.fault_hooks.append("runtime wrapper: object_store.put_if_absent writes events/ object, emits READY, spins before return/T1")
    proc, _ = start_worker(rec, mode="cr02", name="cr02", purpose="CR-02 orphan object crash worker",
                           extra_args=["--ready", str(ready)], leader_id=leader,
                           lease_seconds=30.0, request_lease_seconds=300.0)
    ready_info = wait_file(ready, timeout=20.0)
    rec.write_json("cr02_ready.json", ready_info)
    orphan_key = ready_info["object_key"]
    orphan_path = objects.root / Path(*orphan_key.split("/"))
    before_hash = sha256_file(orphan_path)
    rec.check_eq("orphan.sha_ready_vs_disk", ready_info["object_sha256"], before_hash)
    kill_cmd, kill_rc, _ = stop_worker(rec, proc, name="cr02")
    rec.check_eq("kill.taskkill.returncode", 0, kill_rc)

    snap = rec.snapshot("after_kill.json", rec.work_dir / "acc.sqlite3")
    rec.check_true("orphan_object.exists", orphan_path.is_file())
    rec.check_true("events.seq3.absent_after_kill", all(e["seq"] != 3 for e in snap["events"]))
    rec.check_eq("open_intent.state", "OPEN", snap["open_intent"][0]["state"] if snap["open_intent"] else None)
    rec.check_true("orphan.hash_unchanged_after_kill", sha256_file(orphan_path) == before_hash)

    acc2, objects2 = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    blocked_exc = None
    try:
        pre(acc2, "SYNTH-WP06-CR02-blocked-pre", "SYNTH-WP06-CR02-blocked-corr", caller="synth-caller-cr02")
    except Exception as exc:
        blocked_exc = exc
    rec.check_eq("new_commit.blocked_exception", "RecoveryRequiredError", type(blocked_exc).__name__ if blocked_exc else None)
    recovered = acc2.recover_pending()
    rec.write_json("recover_pending_result.json", serialize_result(recovered))
    rec.check_eq("recover_pending.count", 1, len(recovered))
    ca = acc2.get_event(3)
    rec.write_json("control_abort_event.json", ca)
    rec.check_eq("control_abort.reason", "recovered_open_intent", ca.get("reason") if ca else None)
    rec.check_eq("control_abort.original_object_key", orphan_key, ca.get("original_object_key") if ca else None)
    after_hash = sha256_file(objects2.root / Path(*orphan_key.split("/")))
    rec.check_eq("orphan.hash_unchanged_after_recovery", before_hash, after_hash)
    rec.write_json("object_inventory_after_recovery.json", object_inventory(objects2.root))

    p4 = pre(acc2, "SYNTH-WP06-CR02-post-pre", "SYNTH-WP06-CR02-post-corr", caller="synth-caller-cr02")
    t5 = term(acc2, p4.seq, "SYNTH-WP06-CR02-post-term", "SYNTH-WP06-CR02-post-corr", caller="synth-caller-cr02")
    rec.check_eq("post_recovery.pre.seq", 4, p4.seq)
    rec.check_eq("post_recovery.terminal.seq", 5, t5.seq)
    report_after = rec.report("report_after.json", acc2)
    rec.check_eq("report.ok", True, report_after["ok"])
    rec.check_eq("report.sequence_gaps", [], report_after["sequence_gaps"])
    rec.check_eq("report.control_abort_count", 1, report_after["control_abort_count"])
    rec.check_eq("orphan.hash_still_unchanged", before_hash, sha256_file(objects2.root / Path(*orphan_key.split("/"))))


def run_cr03(rec: CaseRecorder) -> None:
    leader = "SYNTH-WP06-CR03-LEADER"
    acc, _ = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    rec.write_json("report_before.json", acc.read_verify().as_dict())
    ready = rec.work_dir / "cr03_ready.json"
    rec.fault_hooks.append("runtime wrapper: coordinator._materialize_and_confirm blocks at entry after T1 committed, before manifest materialization")
    proc, _ = start_worker(rec, mode="cr03", name="cr03", purpose="CR-03 pending manifest crash worker",
                           extra_args=["--ready", str(ready)], leader_id=leader,
                           lease_seconds=30.0, request_lease_seconds=300.0)
    ready_info = wait_file(ready, timeout=20.0)
    rec.write_json("cr03_ready.json", ready_info)
    kill_cmd, kill_rc, _ = stop_worker(rec, proc, name="cr03")
    rec.check_eq("kill.taskkill.returncode", 0, kill_rc)

    snap = rec.snapshot("after_kill.json", rec.work_dir / "acc.sqlite3")
    pm = snap["pending_manifest"]
    oi = snap["open_intent"]
    manifest_rel = "commits/00000000000000000001.json"
    manifest_path = rec.work_dir / "objects" / Path(*manifest_rel.split("/"))
    rec.check_eq("pending_manifest.count", 1, len(pm))
    rec.check_eq("pending_manifest.state", "PENDING", pm[0]["state"] if pm else None)
    rec.check_eq("pending_manifest.commit_seq", 1, pm[0]["commit_seq"] if pm else None)
    rec.check_eq("open_intent.state", "COMMITTED_MANIFEST_PENDING", oi[0]["state"] if oi else None)
    rec.check_true("events.seq1.exists", any(e["seq"] == 1 for e in snap["events"]))
    rec.check_true("manifest.object.absent_after_kill", not manifest_path.exists())

    acc2, objects2 = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    blocked_exc = None
    try:
        pre(acc2, "SYNTH-WP06-CR03-blocked-pre", "SYNTH-WP06-CR03-blocked-corr", caller="synth-caller-cr03")
    except Exception as exc:
        blocked_exc = exc
    rec.check_eq("new_commit.blocked_exception", "RecoveryRequiredError", type(blocked_exc).__name__ if blocked_exc else None)
    recovered = acc2.recover_pending()
    rec.write_json("recover_pending_result.json", serialize_result(recovered))
    rec.check_eq("recover_pending.count", 1, len(recovered))
    snap_rec = rec.snapshot("after_recover_pending.json", rec.work_dir / "acc.sqlite3")
    pm2 = snap_rec["pending_manifest"]
    rec.check_eq("pending_manifest.state.after_recovery", "VERIFIED", pm2[0]["state"] if pm2 else None)
    rec.check_true("manifest.object.exists_after_recovery", manifest_path.is_file())
    if manifest_path.is_file():
        manifest_bytes = manifest_path.read_bytes()
        manifest_body_rows = sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT manifest_body FROM pending_manifest WHERE commit_seq=1")
        manifest_body = manifest_body_rows[0]["manifest_body"] if manifest_body_rows else None
        rec.check_eq("manifest.bytes_match_db_body", sha256_bytes(manifest_body.encode("utf-8")) if manifest_body is not None else None, sha256_bytes(manifest_bytes))
        rec.check_eq("manifest.bytes_equal_db_body", manifest_body.encode("utf-8") if manifest_body is not None else b"", manifest_bytes)
    acc2_report1 = acc2.read_verify().as_dict()
    rec.write_json("report_phase1_after_recover_pending.json", acc2_report1)
    rec.check_eq("phase1.dangling_pre", [1], acc2_report1["dangling_pre"])
    rec.check_eq("phase1.ok", False, acc2_report1["ok"])
    rec.check_eq("phase1.object_integrity_errors", [], acc2_report1["object_integrity_errors"])
    rec.check_eq("phase1.manifest_integrity_errors", [], acc2_report1["manifest_integrity_errors"])
    rec.check_eq("phase1.closure_integrity_errors", [], acc2_report1["closure_integrity_errors"])

    t2 = term(acc2, 1, "SYNTH-WP06-CR03-term", "SYNTH-WP06-CR03-corr", caller="synth-caller-cr03")
    rec.write_json("terminal_result.json", asdict(t2))
    report_after = rec.report("report_after.json", acc2)
    rec.check_eq("phase2.report.ok", True, report_after["ok"])
    rec.check_eq("phase2.dangling_pre", [], report_after["dangling_pre"])
    rec.check_eq("phase2.sequence_gaps", [], report_after["sequence_gaps"])


def run_cr04(rec: CaseRecorder) -> None:
    leader = "SYNTH-WP06-CR04-LEADER"
    acc, _ = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    p1 = pre(acc, "SYNTH-WP06-CR04-base-pre", "SYNTH-WP06-CR04-base-corr", caller="synth-caller-cr04")
    t1 = term(acc, p1.seq, "SYNTH-WP06-CR04-base-term", "SYNTH-WP06-CR04-base-corr", caller="synth-caller-cr04")
    rec.check_eq("baseline.seq", [1, 2], [p1.seq, t1.seq])
    report_before = rec.report("report_before.json", acc)
    old_head_hash = report_before["head_hash"]

    ready = rec.work_dir / "cr04_ready.json"
    rec.fault_hooks.append("runtime wrapper: object_store.put_if_absent for commits/ writes real manifest object, emits READY, spins before SQLite confirm")
    proc, _ = start_worker(rec, mode="cr04", name="cr04", purpose="CR-04 manifest object written crash worker",
                           extra_args=["--ready", str(ready)], leader_id=leader,
                           lease_seconds=30.0, request_lease_seconds=300.0)
    ready_info = wait_file(ready, timeout=20.0)
    rec.write_json("cr04_ready.json", ready_info)
    kill_cmd, kill_rc, _ = stop_worker(rec, proc, name="cr04")
    rec.check_eq("kill.taskkill.returncode", 0, kill_rc)

    snap = rec.snapshot("after_kill.json", rec.work_dir / "acc.sqlite3")
    pm = [p for p in snap["pending_manifest"] if int(p["commit_seq"]) == 3]
    state = snap["acc_state"][0] if snap["acc_state"] else {}
    rec.check_eq("pending_manifest.count_for_commit3", 1, len(pm))
    rec.check_eq("pending_manifest.state", "PENDING", pm[0]["state"] if pm else None)
    rec.check_eq("acc_state.head_hash.old", old_head_hash, state.get("head_hash"))
    manifest_rel = ready_info["object_key"]
    manifest_path = rec.work_dir / "objects" / Path(*manifest_rel.split("/"))
    rec.check_true("manifest.object.exists_after_kill", manifest_path.is_file())
    rec.check_eq("manifest.object.sha_matches_pending", pm[0]["manifest_sha256"] if pm else None, sha256_file(manifest_path))
    before_manifest_hash = sha256_file(manifest_path)

    acc2, _ = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    recovered1 = acc2.recover_pending()
    rec.write_json("recover_pending_first.json", serialize_result(recovered1))
    snap1 = rec.snapshot("after_first_recover_pending.json", rec.work_dir / "acc.sqlite3")
    pm1 = [p for p in snap1["pending_manifest"] if int(p["commit_seq"]) == 3]
    st1 = snap1["acc_state"][0] if snap1["acc_state"] else {}
    rec.check_eq("first_recover.count", 1, len(recovered1))
    rec.check_eq("pending_manifest.state.after_first", "VERIFIED", pm1[0]["state"] if pm1 else None)
    rec.check_eq("head_hash.updated_to_manifest_sha", pm1[0]["manifest_sha256"] if pm1 else None, st1.get("head_hash"))
    rec.check_eq("manifest.object.hash_unchanged", before_manifest_hash, sha256_file(manifest_path))
    rec.check_eq("open_intent.empty_after_first", 0, len(snap1["open_intent"]))

    recovered2 = acc2.recover_pending()
    rec.write_json("recover_pending_second.json", serialize_result(recovered2))
    snap2 = rec.snapshot("after_second_recover_pending.json", rec.work_dir / "acc.sqlite3")
    rec.check_eq("second_recover.empty", [], recovered2)
    rec.check_eq("second_recover.state_unchanged", snap1["acc_state"], snap2["acc_state"])

    t3 = term(acc2, 3, "SYNTH-WP06-CR04-term", "SYNTH-WP06-CR04-corr", caller="synth-caller-cr04")
    rec.write_json("terminal_result.json", asdict(t3))
    report_after = rec.report("report_after.json", acc2)
    rec.check_eq("report.ok", True, report_after["ok"])
    rec.check_eq("report.sequence_gaps", [], report_after["sequence_gaps"])
    rec.check_eq("report.dangling_pre", [], report_after["dangling_pre"])


def run_cr05(rec: CaseRecorder) -> None:
    leader = "SYNTH-WP06-CR05-LEADER"
    ready = rec.work_dir / "cr05_ready.json"
    rec.fault_hooks.append("worker commits baseline pairs and one PRE, then spins; supervisor sends Windows taskkill /F /T")
    proc, _ = start_worker(rec, mode="cr05", name="cr05", purpose="CR-05 committed PRE then crash worker",
                           extra_args=["--ready", str(ready)], leader_id=leader,
                           lease_seconds=3600.0, request_lease_seconds=60.0)
    ready_info = wait_file(ready, timeout=20.0)
    rec.write_json("cr05_ready.json", ready_info)
    kill_cmd, kill_rc, _ = stop_worker(rec, proc, name="cr05")
    rec.check_eq("kill.taskkill.returncode", 0, kill_rc)

    pre_seq = int(ready_info["pre_seq"])
    lease_expires_at = float(ready_info["lease_expires_at"])
    snap = rec.snapshot("after_kill.json", rec.work_dir / "acc.sqlite3")
    rec.check_eq("open_intent.empty_after_kill", 0, len(snap["open_intent"]))
    acc2, _ = make_acc(rec.work_dir, leader_id=leader, lease_seconds=3600.0, request_lease_seconds=60.0)
    rec.check_eq("recover_pending.empty_after_kill", [], acc2.recover_pending())
    before = acc2.read_verify().as_dict()
    rec.write_json("report_after_kill.json", before)
    rec.check_eq("dangling_pre.after_kill", [pre_seq], before["dangling_pre"])
    rec.check_eq("report.ok.after_kill", False, before["ok"])

    t_before = lease_expires_at - 1.0
    r_before = acc2.recover_stale_pres(now=t_before)
    rec.write_json("recover_stale_before_expiry.json", {"now": t_before, "results": serialize_result(r_before)})
    rec.check_eq("before_expiry.count", 0, len(r_before))
    rec.check_eq("before_expiry.dangling_still", [pre_seq], list(acc2.read_verify().dangling_pre))

    t_after = lease_expires_at + 1.0
    r_after = acc2.recover_stale_pres(now=t_after)
    rec.write_json("recover_stale_after_expiry.json", {"now": t_after, "results": serialize_result(r_after)})
    rec.check_eq("after_expiry.count", 1, len(r_after))
    recovery_event = acc2.get_event(r_after[0].seq) if r_after else None
    rec.write_json("recovery_closure_event.json", recovery_event)
    rec.check_eq("recovery_closure.event_type", "RECOVERY_CLOSURE", recovery_event.get("event_type") if recovery_event else None)
    rec.check_eq("recovery_closure.terminal_status", "INTERRUPTED", recovery_event.get("terminal_status") if recovery_event else None)
    rec.check_eq("recovery_closure.closure_type", "RECOVERY_CLOSURE", recovery_event.get("closure_type") if recovery_event else None)
    rec.check_eq("recovery_closure.reason", "pre_lease_expired", recovery_event.get("reason") if recovery_event else None)
    rec.check_eq("recovery_closure.closure_source", "lease_expired", recovery_event.get("closure_source") if recovery_event else None)

    r_again = acc2.recover_stale_pres(now=t_after)
    rec.write_json("recover_stale_again.json", {"now": t_after, "results": serialize_result(r_again)})
    rec.check_eq("after_expiry.second_call_empty", [], r_again)
    late_exc = None
    try:
        acc2.append_terminal(
            original_pre_seq=pre_seq,
            idempotency_key="SYNTH-WP06-CR05-late-term",
            operation="product.read",
            correlation_id="SYNTH-WP06-CR05-late-corr",
            outcome="success",
            reason="read_succeeded",
            status_code=200,
            caller_client_id="synth-caller-cr05",
            client_ip="127.0.0.1",
            request_parameter_names=("document_id",),
            now=t_after,
        )
    except Exception as exc:
        late_exc = exc
    rec.write_json("late_terminal_exception.json", {
        "type": type(late_exc).__name__ if late_exc else None,
        "message": str(late_exc) if late_exc else None,
        "conflict_seq": getattr(late_exc, "conflict_seq", None),
    })
    rec.check_eq("late_terminal.conflict_exception", "ClosureConflictError", type(late_exc).__name__ if late_exc else None)
    closures = sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT original_pre_seq,effective_event_seq,terminal_status,closure_type FROM closures")
    rec.write_json("closures.json", closures)
    rec.check_eq("closures.for_pre.count", 1, sum(1 for r in closures if r["original_pre_seq"] == pre_seq))
    final_report = rec.report("report_after.json", acc2)
    rec.check_eq("final.report.ok", True, final_report["ok"])
    rec.check_eq("final.sequence_gaps", [], final_report["sequence_gaps"])
    rec.check_eq("final.dangling_pre", [], final_report["dangling_pre"])


def run_cr06(rec: CaseRecorder) -> None:
    leader = "SYNTH-WP06-CR06-LEADER"
    ready = rec.work_dir / "cr06_ready.json"
    rec.fault_hooks.append("worker commits PRE with fixed idempotency key, writes result, spins; supervisor sends taskkill /F /T")
    proc, _ = start_worker(rec, mode="cr06", name="cr06", purpose="CR-06 post-PRE response-delivery crash worker",
                           extra_args=["--ready", str(ready)], leader_id=leader,
                           lease_seconds=30.0, request_lease_seconds=300.0)
    ready_info = wait_file(ready, timeout=20.0)
    rec.write_json("cr06_ready.json", ready_info)
    first = ready_info["append_result"]
    rec.check_eq("first.pre.seq", 1, first["seq"])
    rec.check_eq("first.pre.event_type", "PRE", first["event_type"])
    kill_cmd, kill_rc, _ = stop_worker(rec, proc, name="cr06")
    rec.check_eq("kill.taskkill.returncode", 0, kill_rc)

    snap = rec.snapshot("after_kill.json", rec.work_dir / "acc.sqlite3")
    rec.check_eq("open_intent.empty_after_kill", 0, len(snap["open_intent"]))
    acc2, objects2 = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    rec.check_eq("recover_pending.empty_after_kill", [], acc2.recover_pending())
    rec.check_eq("report.ok.after_kill_false_due_dangling", False, acc2.read_verify().ok)
    inv_before_replay = object_inventory(objects2.root)
    events_before_replay = len(sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT seq FROM events"))

    replay = acc2.append_pre(
        idempotency_key="SYNTH-WP06-CR06-key",
        operation="product.read",
        correlation_id="SYNTH-WP06-CR06-corr",
        caller_client_id="synth-caller-cr06",
        client_ip="127.0.0.1",
        request_parameter_names=("document_id",),
    )
    rec.write_json("replay_result.json", asdict(replay))
    rec.check_eq("replay.reused", True, replay.reused)
    rec.check_eq("replay.seq.same", first["seq"], replay.seq)
    rec.check_eq("replay.events_count.unchanged", events_before_replay, len(sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT seq FROM events")))
    inv_after_replay = object_inventory(objects2.root)
    rec.check_eq("replay.objects.unchanged", inv_before_replay, inv_after_replay)

    term_res = term(acc2, first["seq"], "SYNTH-WP06-CR06-term", "SYNTH-WP06-CR06-corr", caller="synth-caller-cr06")
    rec.write_json("terminal_result.json", asdict(term_res))
    events_before_conflict = len(sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT seq FROM events"))
    conflict_exc = None
    try:
        acc2.append_pre(
            idempotency_key="SYNTH-WP06-CR06-key",
            operation="product.read",
            correlation_id="SYNTH-WP06-CR06-DIFFERENT-corr",
            caller_client_id="synth-caller-cr06",
            client_ip="127.0.0.1",
            request_parameter_names=("document_id",),
        )
    except Exception as exc:
        conflict_exc = exc
    rec.write_json("different_content_exception.json", {
        "type": type(conflict_exc).__name__ if conflict_exc else None,
        "message": str(conflict_exc) if conflict_exc else None,
    })
    rec.check_eq("different_content.exception", "IdempotencyConflictError", type(conflict_exc).__name__ if conflict_exc else None)
    rec.check_eq("different_content.no_new_events", events_before_conflict, len(sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT seq FROM events")))
    final_report = rec.report("report_after.json", acc2)
    rec.check_eq("final.report.ok", True, final_report["ok"])
    rec.check_eq("final.sequence_gaps", [], final_report["sequence_gaps"])
    rec.check_eq("final.high_water_mark", 2, final_report["high_water_mark"])


# ---------------------------------------------------------------------------
# CF cases
# ---------------------------------------------------------------------------

def run_cf01(rec: CaseRecorder) -> None:
    acc, _ = make_acc(rec.work_dir, leader_id="SYNTH-WP06-CF01-LEADER", lease_seconds=300.0, request_lease_seconds=300.0)
    rec.parameters.update({"threads_pairs": 16, "pairs": 64, "closure_proposals": 16, "replay_threads": 8})

    def one_pair(i: int) -> tuple[int, int]:
        p = pre(acc, f"SYNTH-WP06-CF01-p{i:02d}", f"SYNTH-WP06-CF01-c{i:02d}", caller="synth-caller-cf01")
        t = term(acc, p.seq, f"SYNTH-WP06-CF01-t{i:02d}", f"SYNTH-WP06-CF01-c{i:02d}", caller="synth-caller-cf01")
        return p.seq, t.seq

    with ThreadPoolExecutor(max_workers=16) as pool:
        pairs = list(pool.map(one_pair, range(1, 65)))
    rec.check_eq("pairs.count", 64, len(pairs))
    all_pair_seqs = sorted([s for pair in pairs for s in pair])
    rec.check_eq("pairs.sequence_1_128", list(range(1, 129)), all_pair_seqs)
    rec.check_true("pairs.terminal_after_pre", all(t > p for p, t in pairs))

    target = pre(acc, "SYNTH-WP06-CF01-target-pre", "SYNTH-WP06-CF01-target-corr", caller="synth-caller-cf01")
    rec.check_eq("target.pre.seq", 129, target.seq)
    proposals = []
    for i in range(1, 17):
        if i == 1:
            proposals.append({"index": i, "key": "SYNTH-WP06-CF01-proposal-01", "outcome": "success",
                              "reason": "read_succeeded", "status_code": 200})
        else:
            proposals.append({"index": i, "key": f"SYNTH-WP06-CF01-proposal-{i:02d}", "outcome": "rejected",
                              "reason": f"synthetic_conflict_{i:02d}", "status_code": 403})

    def propose(item: dict[str, Any]) -> dict[str, Any]:
        try:
            res = acc.append_terminal(
                original_pre_seq=target.seq,
                idempotency_key=item["key"],
                operation="product.read",
                correlation_id="SYNTH-WP06-CF01-target-corr",
                outcome=item["outcome"],
                reason=item["reason"],
                status_code=item["status_code"],
                caller_client_id="synth-caller-cf01",
                client_ip="127.0.0.1",
                request_parameter_names=("document_id",),
            )
            return {"proposal": item, "outcome": "success", "result": asdict(res)}
        except ClosureConflictError as exc:
            return {"proposal": item, "outcome": "closure_conflict", "conflict_seq": exc.conflict_seq, "message": str(exc)}
        except Exception as exc:
            return {"proposal": item, "outcome": "exception", "type": type(exc).__name__, "message": str(exc)}

    with ThreadPoolExecutor(max_workers=16) as pool:
        proposal_results = list(pool.map(propose, proposals))
    rec.write_text("cf01_proposals.jsonl", "\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in proposal_results) + "\n")
    winners = [r for r in proposal_results if r["outcome"] == "success"]
    losers = [r for r in proposal_results if r["outcome"] != "success"]
    precheck_losers = [r for r in losers if r.get("outcome") == "closure_conflict" and isinstance(r.get("conflict_seq"), int)]
    t0_losers = [r for r in losers if r.get("outcome") == "closure_conflict" and r.get("conflict_seq") is None]
    rec.write_json("cf01_loser_path_breakdown.json", {
        "total_losers": len(losers),
        "precheck_with_conflict_seq": len(precheck_losers),
        "t0_direct_without_conflict_seq": len(t0_losers),
        "unexpected_loser_types": [r for r in losers if r.get("outcome") != "closure_conflict"],
    })
    rec.check_eq("proposals.success_count", 1, len(winners))
    rec.check_eq("proposals.loser_count", 15, len(losers))
    rec.check_true("proposals.losers_are_closure_conflict", all(r["outcome"] == "closure_conflict" for r in losers))
    rec.check_eq("proposals.loser_path_sum", len(losers), len(precheck_losers) + len(t0_losers))
    rec.check_true("proposals.t0_direct_path_present", len(t0_losers) > 0)
    rec.check_true("proposals.precheck_path_present", len(precheck_losers) > 0)
    winner = winners[0]
    win_result = winner["result"]
    win_item = winner["proposal"]

    def replay(_: int) -> dict[str, Any]:
        try:
            res = acc.append_terminal(
                original_pre_seq=target.seq,
                idempotency_key=win_item["key"],
                operation="product.read",
                correlation_id="SYNTH-WP06-CF01-target-corr",
                outcome=win_item["outcome"],
                reason=win_item["reason"],
                status_code=win_item["status_code"],
                caller_client_id="synth-caller-cf01",
                client_ip="127.0.0.1",
                request_parameter_names=("document_id",),
            )
            return {"outcome": "success", "result": asdict(res)}
        except Exception as exc:
            return {"outcome": "exception", "type": type(exc).__name__, "message": str(exc)}

    with ThreadPoolExecutor(max_workers=8) as pool:
        replay_results = list(pool.map(replay, range(8)))
    rec.write_text("cf01_replays.jsonl", "\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in replay_results) + "\n")
    rec.check_eq("replays.success_count", 8, sum(1 for r in replay_results if r["outcome"] == "success"))
    rec.check_true("replays.all_same_seq", all(r.get("result", {}).get("seq") == win_result["seq"] for r in replay_results if r["outcome"] == "success"))
    rec.check_true("replays.all_reused", all(r.get("result", {}).get("reused") is True for r in replay_results if r["outcome"] == "success"))

    closures = sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT original_pre_seq,effective_event_seq,terminal_status,closure_type FROM closures")
    rec.write_json("closures.json", closures)
    rec.check_eq("closures.target.count", 1, sum(1 for c in closures if c["original_pre_seq"] == target.seq))
    seqs = [e["seq"] for e in sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT seq FROM events ORDER BY seq")]
    rec.write_json("all_sequences.json", seqs)
    conflict_rows = sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT seq,event_type,original_pre_seq FROM events WHERE event_type='CONFLICT' ORDER BY seq")
    conflict_details = []
    for lr in precheck_losers:
        ce = acc.get_event(lr["conflict_seq"])
        conflict_details.append({"expected_seq": lr["conflict_seq"], "event": ce})
    rec.write_json("cf01_conflict_events.json", conflict_details)
    rec.check_eq("conflict_events.count_equals_precheck_losers", len(precheck_losers), len(conflict_rows))
    rec.check_true("conflict_events.all_payload_original_pre_seq", all(
        d["event"].get("original_pre_seq") == target.seq for d in conflict_details if d["event"]
    ))
    rec.check_true("conflict_events.all_sql_column_null", all(row["original_pre_seq"] is None for row in conflict_rows))
    rec.check_true("conflict_events.all_record_original_pre_seq_null", all(
        d["event"].get("_record", {}).get("original_pre_seq") is None for d in conflict_details if d["event"]
    ))
    rec.check_true("conflict_events.all_rejected_event_type_terminal", all(
        d["event"].get("rejected_event_type") == "TERMINAL" for d in conflict_details if d["event"]
    ))
    rec.check_eq("sequences.continuous", list(range(1, len(seqs) + 1)), seqs)
    report_after = rec.report("report_after.json", acc)
    rec.check_eq("report.ok", True, report_after["ok"])
    rec.check_eq("report.sequence_gaps", [], report_after["sequence_gaps"])
    rec.check_eq("report.event_count", len(seqs), report_after["event_count"])
    rec.check_eq("report.high_water_mark", len(seqs), report_after["high_water_mark"])


def run_cf02(rec: CaseRecorder) -> None:
    leader = "SYNTH-SHARED-LEADER"
    acc, _ = make_acc(rec.work_dir, leader_id=leader, lease_seconds=120.0, request_lease_seconds=300.0)
    rec.parameters.update({"worker_processes": 4, "pairs_per_worker": 8, "max_retries": 20, "leader_id": leader})
    procs = []
    for i in range(1, 5):
        log_file = rec.evidence_dir / f"cf02_worker_{i}.jsonl"
        result_file = rec.evidence_dir / f"cf02_worker_{i}_result.json"
        cmd = [
            str(PYTHON_EXE), str(WORKER_SCRIPT), "--mode", "cf02",
            "--work-dir", str(rec.work_dir), "--leader-id", leader,
            "--lease-seconds", "120", "--request-lease-seconds", "300",
            "--worker-index", str(i), "--pairs", "8",
            "--log", str(log_file), "--result", str(result_file),
        ]
        started = utc_now()
        out_path = rec.evidence_dir / f"worker_cf02_{i}.stdout.log"
        err_path = rec.evidence_dir / f"worker_cf02_{i}.stderr.log"
        out_f = out_path.open("w", encoding="utf-8", newline="\n")
        err_f = err_path.open("w", encoding="utf-8", newline="\n")
        proc = subprocess.Popen(cmd, cwd=str(HARNESS_DIR), env=worker_env(), stdout=out_f, stderr=err_f, text=True)
        out_f.close(); err_f.close()
        rec.register_worker(pid=proc.pid, executable=PYTHON_EXE, parent_pid=os.getpid(), started_at=started,
                            purpose=f"CF-02 worker {i}", command=subprocess.list2cmdline(cmd))
        rec.add_command(subprocess.list2cmdline(cmd), pid=proc.pid, started_at=started, note=f"CF-02 worker {i} launch")
        procs.append((i, proc, started))

    for i, proc, started in procs:
        try:
            proc.wait(timeout=120.0)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=10)
            rec.err(f"CF-02 worker {i} timeout")
        rec.add_command(f"wait worker cf02_{i}", pid=proc.pid, exit_code=proc.returncode,
                        started_at=started, ended_at=utc_now(), note="CF-02 normal completion")
        rec.check_eq(f"worker_{i}.exit_code", 0, proc.returncode)

    worker_results = []
    for i in range(1, 5):
        p = rec.evidence_dir / f"cf02_worker_{i}_result.json"
        if p.exists():
            worker_results.append(json.loads(p.read_text(encoding="utf-8")))
        else:
            worker_results.append({"worker_index": i, "missing": True})
    rec.write_json("cf02_worker_results.json", worker_results)
    completed = sum(int(r.get("completed_pairs", 0)) for r in worker_results)
    failed = sum(int(r.get("failed_pairs", 0)) for r in worker_results)
    rec.check_eq("workers.completed_pairs_total", 32, completed)
    rec.check_eq("workers.failed_pairs_total", 0, failed)
    rec.check_true("workers.all_present", all(not r.get("missing") for r in worker_results))

    snap = rec.snapshot("after_workers.json", rec.work_dir / "acc.sqlite3")
    rec.check_eq("after_workers.open_intent.count", 0, len(snap["open_intent"]))
    recovered = acc.recover_pending()
    rec.write_json("recover_pending_result.json", serialize_result(recovered))
    report_after = rec.report("report_after.json", acc)
    rec.check_eq("report.ok", True, report_after["ok"])
    rec.check_eq("report.high_water_mark", 64, report_after["high_water_mark"])
    rec.check_eq("report.event_count", 64, report_after["event_count"])
    rec.check_eq("report.closure_count", 32, report_after["closure_count"])
    rec.check_eq("report.dangling_pre", [], report_after["dangling_pre"])
    rec.check_eq("report.sequence_gaps", [], report_after["sequence_gaps"])
    # local single-machine multi-process evidence only
    rec.write_text("cf02_scope_note.txt", "本结果仅覆盖单机多进程共享同一 SQLite 文件，不代表多主机分布式 ACC。\n")


def run_cf03(rec: CaseRecorder) -> None:
    leader1 = "SYNTH-L1"
    leader2 = "SYNTH-L2"
    L1, _ = make_acc(rec.work_dir, leader_id=leader1, lease_seconds=10.0, request_lease_seconds=300.0)
    p1 = pre(L1, "SYNTH-WP06-CF03-base-pre", "SYNTH-WP06-CF03-base-corr", caller="synth-caller-cf03")
    t1 = term(L1, p1.seq, "SYNTH-WP06-CF03-base-term", "SYNTH-WP06-CF03-base-corr", caller="synth-caller-cf03")
    state1 = rec.snapshot("step1_after_L1_baseline.json", rec.work_dir / "acc.sqlite3")["acc_state"][0]
    token1 = int(state1["fencing_token"])
    lease1 = float(state1["lease_expires_at"])
    rec.check_eq("step1.leader", leader1, state1["leader_id"])
    rec.check_true("step1.lease_in_future_at_baseline", lease1 > time.time())

    L2, _ = make_acc(rec.work_dir, leader_id=leader2, lease_seconds=60.0, request_lease_seconds=300.0)
    before_step2 = rec.snapshot("step2_before_L2_attempt.json", rec.work_dir / "acc.sqlite3")
    exc_acquire = None
    try:
        L2.acquire_leadership()
    except Exception as exc:
        exc_acquire = exc
    exc_pre = None
    try:
        pre(L2, "SYNTH-WP06-CF03-L2-blocked-pre", "SYNTH-WP06-CF03-L2-blocked-corr", caller="synth-caller-cf03")
    except Exception as exc:
        exc_pre = exc
    rec.write_json("step2_not_leader_exceptions.json", {
        "acquire_leadership": {"type": type(exc_acquire).__name__ if exc_acquire else None, "message": str(exc_acquire) if exc_acquire else None},
        "append_pre": {"type": type(exc_pre).__name__ if exc_pre else None, "message": str(exc_pre) if exc_pre else None},
    })
    rec.check_eq("step2.L2.acquire.exception", "NotLeaderError", type(exc_acquire).__name__ if exc_acquire else None)
    rec.check_eq("step2.L2.append_pre.exception", "NotLeaderError", type(exc_pre).__name__ if exc_pre else None)
    after_step2 = rec.snapshot("step2_after_L2_attempt.json", rec.work_dir / "acc.sqlite3")
    rec.check_eq("step2.leader_unchanged", leader1, after_step2["acc_state"][0]["leader_id"])
    rec.check_eq("step2.token_unchanged", token1, after_step2["acc_state"][0]["fencing_token"])
    rec.check_eq("step2.events_unchanged", before_step2["events"], after_step2["events"])

    t_expire = lease1 + 1.0
    token2 = L2.acquire_leadership(now=t_expire)
    rec.check_true("step3.L2.token_increased", token2 > token1)
    rec.check_eq("step3.L2.token_is_plus_one", token1 + 1, token2)
    rec.check_eq("step3.L2.recover_pending_empty", [], L2.recover_pending(now=t_expire + 0.5))
    p_l2 = pre(L2, "SYNTH-WP06-CF03-L2-pre", "SYNTH-WP06-CF03-L2-corr", caller="synth-caller-cf03", now=t_expire + 0.5)
    rec.write_json("step3_L2_pre.json", asdict(p_l2))
    state3 = rec.snapshot("step3_after_L2_takeover.json", rec.work_dir / "acc.sqlite3")
    rec.check_eq("step3.leader_is_L2", leader2, state3["acc_state"][0]["leader_id"])
    rec.check_eq("step3.token_is_T2", token2, state3["acc_state"][0]["fencing_token"])
    rec.check_true("step3.lease_expires_in_future", float(state3["acc_state"][0]["lease_expires_at"]) > time.time())

    before_l1 = rec.snapshot("step4_before_L1_calls.json", rec.work_dir / "acc.sqlite3")
    inv_before = object_inventory(rec.work_dir / "objects")
    pre_lease_before_calls = float(before_l1["acc_state"][0]["lease_expires_at"])
    rec.check_true("step4.lease_valid_when_L1_calls", pre_lease_before_calls > time.time())
    l1_calls = []
    for label, fn in [
        ("append_pre", lambda: pre(L1, "SYNTH-WP06-CF03-L1-pre", "SYNTH-WP06-CF03-L1-pre-corr", caller="synth-caller-cf03")),
        ("append_terminal", lambda: term(L1, p_l2.seq, "SYNTH-WP06-CF03-L1-term", "SYNTH-WP06-CF03-L1-term-corr", caller="synth-caller-cf03")),
        ("acquire_leadership", lambda: L1.acquire_leadership()),
    ]:
        try:
            r = fn()
            l1_calls.append({"call": label, "outcome": "success", "result": serialize_result(r)})
        except Exception as exc:
            l1_calls.append({"call": label, "outcome": "exception", "type": type(exc).__name__, "message": str(exc)})
    rec.write_json("step4_L1_calls.json", l1_calls)
    rec.check_eq("step4.L1.append_pre.NotLeader", "NotLeaderError", l1_calls[0].get("type"))
    rec.check_eq("step4.L1.append_terminal.NotLeader", "NotLeaderError", l1_calls[1].get("type"))
    rec.check_eq("step4.L1.acquire_leadership.NotLeader", "NotLeaderError", l1_calls[2].get("type"))
    after_l1 = rec.snapshot("step4_after_L1_calls.json", rec.work_dir / "acc.sqlite3")
    inv_after = object_inventory(rec.work_dir / "objects")
    rec.check_eq("step4.events_unchanged", before_l1["events"], after_l1["events"])
    rec.check_eq("step4.open_intent_unchanged", before_l1["open_intent"], after_l1["open_intent"])
    rec.check_eq("step4.object_inventory_unchanged", inv_before, inv_after)
    rec.check_eq("step4.leader_still_L2", leader2, after_l1["acc_state"][0]["leader_id"])
    rec.check_eq("step4.token_still_T2", token2, after_l1["acc_state"][0]["fencing_token"])

    t_close = L2.append_terminal(
        original_pre_seq=p_l2.seq,
        idempotency_key="SYNTH-WP06-CF03-L2-term",
        operation="product.read",
        correlation_id="SYNTH-WP06-CF03-L2-corr",
        outcome="success",
        reason="read_succeeded",
        status_code=200,
        caller_client_id="synth-caller-cf03",
        client_ip="127.0.0.1",
        request_parameter_names=("document_id",),
        now=t_expire + 1.0,
    )
    rec.write_json("step4_L2_terminal.json", asdict(t_close))
    report_after = rec.report("report_after.json", L2)
    rec.check_eq("report.ok", True, report_after["ok"])
    rec.check_eq("report.sequence_gaps", [], report_after["sequence_gaps"])
    rec.check_eq("report.dangling_pre", [], report_after["dangling_pre"])
    rec.check_eq("report.closure_count", 2, report_after["closure_count"])


def run_cf04(rec: CaseRecorder) -> None:
    leader = "SYNTH-SAME-LEADER"
    ready = rec.work_dir / "cf04_ready.json"
    release = rec.work_dir / "cf04_release.flag"
    result_path = rec.evidence_dir / "cf04_worker_result.json"
    rec.fault_hooks.append("runtime wrapper: object_store.put_if_absent writes real event object after T0, emits T0_DONE, waits for release; same leader takeover bumps fencing epoch before T1")
    proc, _ = start_worker(rec, mode="cf04", name="cf04", purpose="CF-04 stale fencing epoch worker",
                           extra_args=["--ready", str(ready), "--release", str(release), "--result", str(result_path)],
                           leader_id=leader, lease_seconds=5.0, request_lease_seconds=300.0)
    ready_info = wait_file(ready, timeout=20.0)
    rec.write_json("cf04_t0_done.json", ready_info)
    snap1 = rec.snapshot("after_t0_done.json", rec.work_dir / "acc.sqlite3")
    oi1 = snap1["open_intent"]
    st1 = snap1["acc_state"][0]
    F1 = int(oi1[0]["fencing_token"]) if oi1 else None
    rec.check_eq("after_t0_done.open_intent.count", 1, len(oi1))
    rec.check_eq("after_t0_done.open_intent.state", "OPEN", oi1[0]["state"] if oi1 else None)
    rec.check_eq("after_t0_done.events.empty", 0, len(snap1["events"]))
    old_lease_expires = float(st1["lease_expires_at"])
    rec.check_true("worker_pid.registered", any(p["pid"] == proc.pid for p in rec.process_registry))

    # Wait until the worker's original lease is genuinely expired, then construct
    # the same-leader takeover instance so the fencing token advances to F2.
    while time.time() <= old_lease_expires + 0.2:
        time.sleep(0.2)
    takeover, _ = make_acc(rec.work_dir, leader_id=leader, lease_seconds=30.0, request_lease_seconds=300.0)
    t_expire = old_lease_expires + 1.0
    token_acquired = takeover.acquire_leadership(now=t_expire)
    snap2 = rec.snapshot("after_takeover_before_release.json", rec.work_dir / "acc.sqlite3")
    st2 = snap2["acc_state"][0]
    oi2 = snap2["open_intent"][0] if snap2["open_intent"] else {}
    F2 = int(st2["fencing_token"])
    rec.write_json("fencing_epochs.json", {
        "F1_open_intent": F1, "F1_acc_state_before": st1["fencing_token"],
        "F2_acc_state_after": F2, "token_acquired_return": token_acquired,
        "open_intent_fencing_token_after": oi2.get("fencing_token"),
        "old_lease_expires_at": old_lease_expires, "t_expire": t_expire,
        "real_time_when_released": time.time(),
    })
    rec.check_true("takeover.token_greater_than_F1", F2 > F1)
    rec.check_eq("takeover.token_is_F1_plus_one", F1 + 1, F2)
    rec.check_eq("takeover.open_intent_still_F1", F1, int(oi2.get("fencing_token")))

    release.write_text("release\n", encoding="utf-8", newline="\n")
    rc, out = wait_worker_exit(rec, proc, name="cf04", timeout=30.0)
    rec.check_eq("worker.exit_code", 0, rc)
    worker_result = json.loads(result_path.read_text(encoding="utf-8"))
    rec.write_json("cf04_worker_result_copy.json", worker_result)
    rec.check_eq("T1.worker.outcome", "exception", worker_result.get("outcome"))
    rec.check_eq("T1.worker.exc_type", "NotLeaderError", worker_result.get("exc_type"))
    rec.check_true("T1.worker.exc_message_contains_fencing_epoch", "fencing epoch" in str(worker_result.get("exc_message", "")))
    snap3 = rec.snapshot("after_worker_T1_failure.json", rec.work_dir / "acc.sqlite3")
    rec.check_eq("after_T1.events.empty", 0, len(snap3["events"]))
    rec.check_true("after_T1.open_intent_remains_OPEN", any(r["state"] == "OPEN" and int(r["fencing_token"]) == F1 for r in snap3["open_intent"]))
    rec.check_true("after_T1.pending_manifest.empty", len(snap3["pending_manifest"]) == 0)

    recovered = takeover.recover_pending()
    rec.write_json("recover_pending_result.json", serialize_result(recovered))
    rec.check_eq("recover_pending.count", 1, len(recovered))
    rec.check_eq("recover_pending.event_type", "CONTROL_ABORT", recovered[0].event_type if recovered else None)
    ca = takeover.get_event(1)
    rec.write_json("control_abort_event.json", ca)
    rec.check_eq("control_abort.seq", 1, ca.get("_record", {}).get("seq") if ca else None)
    rec.check_eq("control_abort.reason", "recovered_open_intent", ca.get("reason") if ca else None)
    p2 = pre(takeover, "SYNTH-WP06-CF04-post-pre", "SYNTH-WP06-CF04-post-corr", caller="synth-caller-cf04")
    t3 = term(takeover, p2.seq, "SYNTH-WP06-CF04-post-term", "SYNTH-WP06-CF04-post-corr", caller="synth-caller-cf04")
    rec.check_eq("post_recovery.seq", [2, 3], [p2.seq, t3.seq])
    report_after = rec.report("report_after.json", takeover)
    rec.check_eq("report.ok", True, report_after["ok"])
    rec.check_eq("report.sequence_gaps", [], report_after["sequence_gaps"])
    rec.check_eq("report.dangling_pre", [], report_after["dangling_pre"])


def run_cf05(rec: CaseRecorder) -> None:
    acc, _ = make_acc(rec.work_dir, leader_id="SYNTH-WP06-CF05-LEADER", lease_seconds=300.0, request_lease_seconds=300.0)
    p1 = pre(acc, "SYNTH-WP06-CF05-pre1", "SYNTH-WP06-CF05-corr1", caller="synth-caller-cf05")
    t_win = term(acc, p1.seq, "SYNTH-WP06-CF05-win", "SYNTH-WP06-CF05-corr1", outcome="success",
                 reason="read_succeeded", status_code=200, caller="synth-caller-cf05")
    rec.write_json("seq_pre_terminal_win.json", {"pre": asdict(p1), "terminal": asdict(t_win)})
    events_after_win = len(sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT seq FROM events"))

    replay = acc.append_terminal(
        original_pre_seq=p1.seq,
        idempotency_key="SYNTH-WP06-CF05-win",
        operation="product.read",
        correlation_id="SYNTH-WP06-CF05-corr1",
        outcome="success",
        reason="read_succeeded",
        status_code=200,
        caller_client_id="synth-caller-cf05",
        client_ip="127.0.0.1",
        request_parameter_names=("document_id",),
    )
    rec.write_json("same_key_replay.json", asdict(replay))
    rec.check_eq("same_key.reused", True, replay.reused)
    rec.check_eq("same_key.seq", t_win.seq, replay.seq)
    rec.check_eq("same_key.no_new_events", events_after_win, len(sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT seq FROM events")))

    conflict_exc = None
    try:
        acc.append_terminal(
            original_pre_seq=p1.seq,
            idempotency_key="SYNTH-WP06-CF05-losing-proposal",
            operation="product.read",
            correlation_id="SYNTH-WP06-CF05-corr1",
            outcome="rejected",
            reason="synthetic_losing_proposal",
            status_code=403,
            caller_client_id="synth-caller-cf05",
            client_ip="127.0.0.1",
            request_parameter_names=("document_id",),
        )
    except Exception as exc:
        conflict_exc = exc
    rec.check_eq("losing_proposal.exception", "ClosureConflictError", type(conflict_exc).__name__ if conflict_exc else None)
    conflict_seq = getattr(conflict_exc, "conflict_seq", None)
    rec.check_true("losing_proposal.conflict_seq_present", isinstance(conflict_seq, int))
    conflict_event = acc.get_event(conflict_seq) if isinstance(conflict_seq, int) else None
    rec.write_json("losing_proposal_exception_and_conflict_event.json", {
        "exception": {"type": type(conflict_exc).__name__ if conflict_exc else None,
                      "message": str(conflict_exc) if conflict_exc else None,
                      "conflict_seq": conflict_seq},
        "conflict_event": conflict_event,
    })
    rec.check_eq("conflict_event.event_type", "CONFLICT", conflict_event.get("event_type") if conflict_event else None)
    rec.check_eq("conflict_event.original_pre_seq", p1.seq, conflict_event.get("original_pre_seq") if conflict_event else None)
    rec.check_eq("conflict_event.rejected_event_type", "TERMINAL", conflict_event.get("rejected_event_type") if conflict_event else None)
    rec.check_true("conflict_event.existing_closure.present", isinstance(conflict_event.get("existing_closure"), dict) if conflict_event else False)
    rec.check_eq("conflict_event._record.original_pre_seq", None, conflict_event.get("_record", {}).get("original_pre_seq") if conflict_event else "missing")

    p2 = pre(acc, "SYNTH-WP06-CF05-pre2", "SYNTH-WP06-CF05-corr2", caller="synth-caller-cf05")
    shared_proposal = {"key": "SYNTH-WP06-CF05-compete-win", "outcome": "success", "reason": "read_succeeded", "status_code": 200}
    tasks = [
        ("thread-1", shared_proposal),
        ("thread-2", shared_proposal),
        ("thread-3", {"key": "SYNTH-WP06-CF05-compete-lose1", "outcome": "rejected", "reason": "synthetic_compete_1", "status_code": 403}),
        ("thread-4", {"key": "SYNTH-WP06-CF05-compete-lose2", "outcome": "rejected", "reason": "synthetic_compete_2", "status_code": 403}),
    ]

    def compete(item: tuple[str, dict[str, Any]]) -> dict[str, Any]:
        name, prop = item
        try:
            res = acc.append_terminal(
                original_pre_seq=p2.seq,
                idempotency_key=prop["key"],
                operation="product.read",
                correlation_id="SYNTH-WP06-CF05-corr2",
                outcome=prop["outcome"],
                reason=prop["reason"],
                status_code=prop["status_code"],
                caller_client_id="synth-caller-cf05",
                client_ip="127.0.0.1",
                request_parameter_names=("document_id",),
            )
            return {"thread": name, "proposal": prop, "outcome": "success", "result": asdict(res)}
        except ClosureConflictError as exc:
            return {"thread": name, "proposal": prop, "outcome": "closure_conflict",
                    "conflict_seq": exc.conflict_seq, "message": str(exc)}
        except Exception as exc:
            return {"thread": name, "proposal": prop, "outcome": "exception", "type": type(exc).__name__, "message": str(exc)}

    with ThreadPoolExecutor(max_workers=4) as pool:
        competition = list(pool.map(compete, tasks))
    rec.write_text("cf05_competition.jsonl", "\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in competition) + "\n")
    losings = [r for r in competition if r["outcome"] != "success"]
    winners = [r for r in competition if r["outcome"] == "success"]
    rec.check_true("competition.has_success", len(winners) > 0)
    rec.check_eq("competition.winners_count", 2, len(winners))
    rec.check_eq("competition.losers_count", 2, len(losings))
    rec.check_eq("competition.winner_new_write_count", 1, sum(1 for r in winners if r["result"].get("reused") is False))
    rec.check_eq("competition.winner_replay_count", 1, sum(1 for r in winners if r["result"].get("reused") is True))
    rec.check_eq("competition.winner_seq_consistent", 1, len({r["result"].get("seq") for r in winners}))
    rec.check_true("competition.losers_closure_conflict", all(r["outcome"] == "closure_conflict" for r in losings))
    precheck_losers = [r for r in losings if isinstance(r.get("conflict_seq"), int)]
    t0_losers = [r for r in losings if r.get("conflict_seq") is None]
    rec.write_json("cf05_competition_loser_breakdown.json", {
        "loser_total": len(losings),
        "precheck_with_conflict_seq": len(precheck_losers),
        "t0_direct_without_conflict_seq": len(t0_losers),
    })
    rec.check_eq("competition.loser_path_sum", len(losings), len(precheck_losers) + len(t0_losers))

    closures = sqlite_rows(rec.work_dir / "acc.sqlite3", "SELECT original_pre_seq,effective_event_seq,terminal_status,closure_type FROM closures")
    rec.write_json("closures.json", closures)
    rec.check_eq("closures.pre1.count", 1, sum(1 for c in closures if c["original_pre_seq"] == p1.seq))
    rec.check_eq("closures.pre2.count", 1, sum(1 for c in closures if c["original_pre_seq"] == p2.seq))
    report_after = rec.report("report_after.json", acc)
    rec.check_eq("report.ok", True, report_after["ok"])
    rec.check_eq("report.sequence_gaps", [], report_after["sequence_gaps"])
    rec.check_eq("report.dangling_pre", [], report_after["dangling_pre"])


CASES: dict[str, tuple[str, Callable[[CaseRecorder], None]]] = {
    "CR-01": ("T0 提交后、事件对象写入前强制终止（残留 `OPEN` intent）", run_cr01),
    "CR-02": ("事件对象写入完成后、T1 提交前强制终止（孤儿对象与 `CONTROL_ABORT` 共存）", run_cr02),
    "CR-03": ("T1 提交后、Manifest 物化前强制终止（`PENDING` manifest 从事务日志恢复）", run_cr03),
    "CR-04": ("Manifest 对象已写入、SQLite 确认前强制终止（同哈希对象幂等确认）", run_cr04),
    "CR-05": ("已提交 `PRE` 后请求进程强杀，过期前后两阶段恢复闭合（绝不伪造 `SUCCESS`/`REJECTED`）", run_cr05),
    "CR-06": ("崩溃恢复后的幂等重试与同键异载荷冲突（跨进程重启边界）", run_cr06),
    "CF-01": ("单机多线程并发提交与同一 PRE 闭合竞争", run_cf01),
    "CF-02": ("单机多进程共享本地 SQLite 与对象目录的跨进程并发（同 `leader_id`）", run_cf02),
    "CF-03": ("不同 `leader_id` 租约互斥、到期接管与旧 leader fencing", run_cf03),
    "CF-04": ("同 `leader_id` 跨 fencing epoch 接续旧 intent 的 T1 拒绝（FIX1 防护的环境级复验）", run_cf04),
    "CF-05": ("闭合竞争中的幂等重放、`CONFLICT` 记录与异常分支精确核验", run_cf05),
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", action="append", default=[])
    ap.add_argument("--batch", choices=["cr", "cf", "all"], default=None)
    args = ap.parse_args()
    requested = list(args.case)
    if args.batch == "cr":
        requested = [c for c in CASES if c.startswith("CR-")]
    elif args.batch == "cf":
        requested = [c for c in CASES if c.startswith("CF-")]
    elif args.batch == "all":
        requested = list(CASES)
    if not requested:
        raise SystemExit("no cases requested")
    for case_id in requested:
        if case_id not in CASES:
            raise SystemExit(f"unknown case: {case_id}")
        print(f"=== {case_id} start {utc_now()} ===", flush=True)
        # respect operation window
        now_local = time.localtime()
        start_ts = time.mktime((2026, 12, 25, 8, 30, 0, 0, 0, -1))
        end_ts = time.mktime((2026, 12, 25, 12, 30, 0, 0, 0, -1))
        if time.time() < start_ts or time.time() > end_ts:
            print(f"WINDOW_CLOSED: {time.strftime('%Y-%m-%d %H:%M:%S')}", file=sys.stderr)
            return 2
        title, fn = CASES[case_id]
        rec = CaseRecorder(case_id, title)
        finalize_case(rec, fn)
        print(f"=== {case_id} end {utc_now()} status={json.loads((rec.evidence_dir / 'case_result.json').read_text(encoding='utf-8'))['status']} ===", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())