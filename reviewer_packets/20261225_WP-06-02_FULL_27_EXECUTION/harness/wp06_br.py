from __future__ import annotations

import argparse
import hashlib
import json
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
for p in (str(SOURCE_ROOT / "src"), str(SOURCE_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from wp06_batch1 import make_acc, pre, term  # noqa: E402

from icpdf.api.audit_store import (  # noqa: E402
    AuditIntegrityError,
    LocalImmutableObjectStore,
    ObjectConflictError,
)


def inventory(root: Path) -> list[dict[str, Any]]:
    if not root.exists():
        return []
    rows = []
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rows.append({"relative": p.relative_to(root).as_posix(), "size": p.stat().st_size,
                         "sha256": sha256_file(p)})
    return rows


def sqlite_online_backup(src_db: Path, target_db: Path) -> dict[str, Any]:
    target_db.parent.mkdir(parents=True, exist_ok=True)
    if target_db.exists():
        target_db.unlink()
    src = sqlite3.connect(str(src_db), timeout=30.0)
    dst = sqlite3.connect(str(target_db), timeout=30.0)
    try:
        src.backup(dst)
        dst.commit()
        # Make the backup a self-contained single-file DB and verify it.
        dst.execute("PRAGMA journal_mode=DELETE")
        integrity = [r[0] for r in dst.execute("PRAGMA integrity_check").fetchall()]
    finally:
        dst.close()
        src.close()
    return {
        "method": "python sqlite3.Connection.backup (SQLite online backup API)",
        "sqlite_version": sqlite3.sqlite_version,
        "source_db": str(src_db),
        "target_db": str(target_db),
        "target_sha256": sha256_file(target_db),
        "target_size": target_db.stat().st_size,
        "integrity_check": integrity,
    }


def make_backup(src_root: Path, backup_dir: Path) -> dict[str, Any]:
    if backup_dir.exists():
        remove_tree(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)
    src_db = src_root / "acc.sqlite3"
    src_objects = src_root / "objects"
    info = sqlite_online_backup(src_db, backup_dir / "acc.sqlite3")
    shutil.copytree(src_objects, backup_dir / "objects", dirs_exist_ok=True)
    files = sorted(p for p in backup_dir.rglob("*") if p.is_file() and p.name != "BACKUP_SHA256SUMS.txt")
    files.sort(key=lambda p: p.relative_to(backup_dir).as_posix().encode("ascii"))
    lines = [f"{sha256_file(p)}  {p.relative_to(backup_dir).as_posix()}" for p in files]
    (backup_dir / "BACKUP_SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    info.update({
        "backup_dir": str(backup_dir),
        "file_count": len(files),
        "sums_sha256": sha256_file(backup_dir / "BACKUP_SHA256SUMS.txt"),
        "objects_inventory": inventory(backup_dir / "objects"),
    })
    return info


def restore_from_backup(backup_dir: Path, restore_dir: Path) -> None:
    if restore_dir.exists():
        remove_tree(restore_dir)
    shutil.copytree(backup_dir, restore_dir)


def remove_tree(path: Path) -> None:
    import shutil as _shutil

    def _remove_readonly(func, p, _exc):
        os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
        func(p)

    _shutil.rmtree(path, onerror=_remove_readonly)


def verify_backup_sums(backup_dir: Path) -> dict[str, Any]:
    bad = []
    listed = 0
    for line in (backup_dir / "BACKUP_SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        p = backup_dir / rel
        listed += 1
        if not p.is_file() or sha256_file(p) != digest:
            bad.append(rel)
    return {"listed": listed, "mismatches": bad, "ok": not bad}


def compare_event_maps(src_acc, dst_acc, hwm: int) -> dict[str, Any]:
    diffs = []
    for seq in range(1, hwm + 1):
        a = src_acc.get_event(seq)
        b = dst_acc.get_event(seq)
        if a != b:
            diffs.append(seq)
    return {"compared_seq": hwm, "diff_seqs": diffs, "diff_count": len(diffs)}


def run_br01(rec: CaseRecorder) -> None:
    base = time.time()
    src_root = rec.work_dir / "source"
    acc, _ = make_acc(src_root, leader_id="SYNTH-WP06-BR01-SOURCE", lease_seconds=10.0, request_lease_seconds=300.0)
    p1 = pre(acc, "SYNTH-WP06-BR01-pre1", "SYNTH-WP06-BR01-corr1", caller="synth-caller-br01", now=base)
    t1 = term(acc, p1.seq, "SYNTH-WP06-BR01-term1", "SYNTH-WP06-BR01-corr1", caller="synth-caller-br01", now=base)
    p2 = pre(acc, "SYNTH-WP06-BR01-pre2", "SYNTH-WP06-BR01-corr2", caller="synth-caller-br01", now=base)
    t2 = term(acc, p2.seq, "SYNTH-WP06-BR01-term2", "SYNTH-WP06-BR01-corr2", outcome="rejected",
              reason="synthetic_business_rejected", status_code=403, caller="synth-caller-br01", now=base)
    unpaired = acc.append_terminal(
        original_pre_seq=None, idempotency_key="SYNTH-WP06-BR01-unpaired-term",
        operation="product.read", correlation_id="SYNTH-WP06-BR01-unpaired-corr",
        outcome="rejected", reason="missing_credentials", status_code=401,
        caller_client_id=None, client_ip="127.0.0.1", request_parameter_names=("document_id",), now=base,
    )
    p_rec = pre(acc, "SYNTH-WP06-BR01-recovery-pre", "SYNTH-WP06-BR01-recovery-corr", caller="synth-caller-br01", now=base)
    rec_ev = acc.create_recovery_closure(
        original_pre_seq=p_rec.seq,
        idempotency_key="SYNTH-WP06-BR01-recovery-closure",
        terminal_status="INTERRUPTED",
        reason="pre_lease_expired",
        closure_actor="synthetic-recovery-actor",
        closure_source="lease_expired",
        now=base,
    )
    rp = acc.append_pre(idempotency_key="SYNTH-WP06-BR01-pre1", operation="product.read",
                        correlation_id="SYNTH-WP06-BR01-corr1", caller_client_id="synth-caller-br01",
                        client_ip="127.0.0.1", request_parameter_names=("document_id",), now=base)
    rt = acc.append_terminal(
        original_pre_seq=p1.seq, idempotency_key="SYNTH-WP06-BR01-term1",
        operation="product.read", correlation_id="SYNTH-WP06-BR01-corr1",
        outcome="success", reason="read_succeeded", status_code=200,
        caller_client_id="synth-caller-br01", client_ip="127.0.0.1",
        request_parameter_names=("document_id",), now=base,
    )
    rec.write_json("source_state_generation.json", {
        "pre1": serialize_result(p1), "term1": serialize_result(t1),
        "pre2": serialize_result(p2), "term2": serialize_result(t2),
        "unpaired_terminal": serialize_result(unpaired),
        "recovery_pre": serialize_result(p_rec), "recovery_closure": serialize_result(rec_ev),
        "replay_pre_reused": rp.reused, "replay_terminal_reused": rt.reused,
    })
    source_before = acc.read_verify().as_dict()
    rec.write_json("report_source_before.json", source_before)
    rec.check_eq("source.ok", True, source_before["ok"])
    rec.check_eq("source.event_count", 7, source_before["event_count"])
    rec.check_eq("source.replay_pre.reused", True, rp.reused)
    rec.check_eq("source.replay_terminal.reused", True, rt.reused)

    src_files_before = {
        "acc.sqlite3": sha256_file(src_root / "acc.sqlite3"),
        "objects": inventory(src_root / "objects"),
    }
    backup_dir = rec.work_dir / "backup"
    binfo = make_backup(src_root, backup_dir)
    rec.write_json("backup_info.json", binfo)
    rec.write_json("backup_sums_verification.json", verify_backup_sums(backup_dir))
    rec.check_eq("backup.integrity_check", ["ok"], binfo["integrity_check"])
    rec.check_eq("backup.sums_ok", True, verify_backup_sums(backup_dir)["ok"])

    restore_dir = rec.work_dir / "restore"
    restore_from_backup(backup_dir, restore_dir)
    r_acc, _ = make_acc(restore_dir, leader_id="SYNTH-WP06-BR01-RESTORE", lease_seconds=3600.0, request_lease_seconds=300.0)
    restore_state_before = rec.snapshot("restore_state_before_recover.json", restore_dir / "acc.sqlite3")
    recovered = r_acc.recover_pending()
    restore_state_after = rec.snapshot("restore_state_after_recover.json", restore_dir / "acc.sqlite3")
    rec.write_json("recover_pending_on_restore.json", serialize_result(recovered))
    rec.check_eq("restore.recover_pending.empty", [], recovered)
    rec.check_eq("restore.state_unchanged_by_recover_pending", restore_state_before, restore_state_after)
    restored_report = r_acc.read_verify().as_dict()
    rec.write_json("report_restore.json", restored_report)
    rec.check_eq("restore.report_equals_source_all_fields", source_before, restored_report)
    rec.check_eq("restore.ok", True, restored_report["ok"])

    ev_cmp = compare_event_maps(acc, r_acc, int(source_before["high_water_mark"]))
    rec.write_json("events_compare.json", ev_cmp)
    rec.check_eq("events.diff_count", 0, ev_cmp["diff_count"])
    src_inv = inventory(src_root / "objects")
    res_inv = inventory(restore_dir / "objects")
    rec.write_json("objects_compare.json", {
        "source_count": len(src_inv), "restore_count": len(res_inv),
        "source_only": [r for r in src_inv if r not in res_inv],
        "restore_only": [r for r in res_inv if r not in src_inv],
        "equal": src_inv == res_inv,
        "source_inventory": src_inv, "restore_inventory": res_inv,
    })
    rec.check_eq("objects.source_eq_restore", True, src_inv == res_inv)

    expected_next = int(source_before["high_water_mark"]) + 1
    write_now = base + 20.0
    acquired_token = r_acc.acquire_leadership(now=write_now)
    rec.write_json("restore_leader_acquisition.json", {
        "leader_id": "SYNTH-WP06-BR01-RESTORE", "acquired_at": write_now, "fencing_token": acquired_token,
    })
    rec.check_eq("restore.fencing_token_incremented", int(source_before.get("fencing_token", 1)) + 1, acquired_token)
    new_pre = pre(r_acc, "SYNTH-WP06-BR01-restore-post-pre", "SYNTH-WP06-BR01-restore-post-corr",
                  caller="synth-caller-br01", now=write_now)
    rec.write_json("restore_post_write_pre.json", serialize_result(new_pre))
    rec.check_eq("restore.new_pre.seq", expected_next, new_pre.seq)
    rows = sqlite_rows(restore_dir / "acc.sqlite3",
                       "SELECT commit_seq,manifest_body FROM pending_manifest WHERE commit_seq=?",
                       (new_pre.commit_seq,))
    manifest = json.loads(rows[0]["manifest_body"]) if rows else {}
    rec.write_json("restore_post_write_manifest.json", manifest)
    rec.check_eq("restore.new_manifest.prev_commit_hash", source_before["head_hash"], manifest.get("prev_commit_hash"))
    new_term = term(r_acc, new_pre.seq, "SYNTH-WP06-BR01-restore-post-term", "SYNTH-WP06-BR01-restore-post-corr",
                    caller="synth-caller-br01", now=write_now + 1.0)
    rec.write_json("restore_post_write_terminal.json", serialize_result(new_term))
    final_report = rec.report("report_restore_after_write.json", r_acc)
    rec.check_eq("restore.final.ok", True, final_report["ok"])
    rec.check_eq("restore.final.high_water_mark", expected_next + 1, final_report["high_water_mark"])

    source_report_after = acc.read_verify().as_dict()
    src_files_after = {
        "acc.sqlite3": sha256_file(src_root / "acc.sqlite3"),
        "objects": inventory(src_root / "objects"),
    }
    rec.write_json("source_unchanged_check.json", {
        "source_report_equal": source_report_after == source_before,
        "source_db_sha_before": src_files_before["acc.sqlite3"],
        "source_db_sha_after": src_files_after["acc.sqlite3"],
        "source_objects_equal": src_files_before["objects"] == src_files_after["objects"],
    })
    rec.check_eq("source.db_unchanged", src_files_before["acc.sqlite3"], src_files_after["acc.sqlite3"])
    rec.check_eq("source.objects_unchanged", True, src_files_before["objects"] == src_files_after["objects"])
    rec.check_eq("source.report_unchanged", True, source_report_after == source_before)


def run_br02(rec: CaseRecorder) -> None:
    base = time.time()
    src_root = rec.work_dir / "source"
    acc, _ = make_acc(src_root, leader_id="SYNTH-WP06-BR02-SOURCE", lease_seconds=10.0, request_lease_seconds=60.0)
    for i in range(1, 3):
        p = pre(acc, f"SYNTH-WP06-BR02-pre{i}", f"SYNTH-WP06-BR02-corr{i}", caller="synth-caller-br02", now=base)
        term(acc, p.seq, f"SYNTH-WP06-BR02-term{i}", f"SYNTH-WP06-BR02-corr{i}", caller="synth-caller-br02", now=base)
    dangling = pre(acc, "SYNTH-WP06-BR02-dangling-pre", "SYNTH-WP06-BR02-dangling-corr", caller="synth-caller-br02", now=base)
    lease_row = sqlite_rows(src_root / "acc.sqlite3", "SELECT lease_expires_at FROM events WHERE seq=?", (dangling.seq,))
    lease_expires_at = float(lease_row[0]["lease_expires_at"])
    source_before = acc.read_verify().as_dict()
    rec.write_json("report_source_before.json", source_before)
    rec.check_eq("source.dangling_pre", [dangling.seq], source_before["dangling_pre"])
    rec.check_eq("source.ok_false", False, source_before["ok"])
    rec.check_eq("source.integrity_errors_empty", [], source_before["object_integrity_errors"] + source_before["manifest_integrity_errors"] + source_before["closure_integrity_errors"])
    dangling_event = acc.get_event(dangling.seq)
    rec.write_json("source_dangling_event.json", dangling_event)

    backup_dir = rec.work_dir / "backup"
    binfo = make_backup(src_root, backup_dir)
    rec.write_json("backup_info.json", binfo)
    rec.check_eq("backup.integrity_check", ["ok"], binfo["integrity_check"])
    restore_dir = rec.work_dir / "restore"
    restore_from_backup(backup_dir, restore_dir)
    r_acc, _ = make_acc(restore_dir, leader_id="SYNTH-WP06-BR02-RESTORE", lease_seconds=3600.0, request_lease_seconds=60.0)
    recovered = r_acc.recover_pending()
    rec.write_json("recover_pending_on_restore.json", serialize_result(recovered))
    rec.check_eq("restore.recover_pending.empty", [], recovered)
    restored_before = r_acc.read_verify().as_dict()
    rec.write_json("report_restore_before_expiry.json", restored_before)
    rec.check_eq("restore.dangling_pre_equals_source", source_before["dangling_pre"], restored_before["dangling_pre"])
    rec.check_eq("restore.ok_false", False, restored_before["ok"])
    rec.check_eq("restore.integrity_errors_empty", [], restored_before["object_integrity_errors"] + restored_before["manifest_integrity_errors"] + restored_before["closure_integrity_errors"])
    restored_dangling = r_acc.get_event(dangling.seq)
    rec.write_json("restore_dangling_event.json", restored_dangling)
    rec.check_eq("restore.dangling_event_equal_source", dangling_event, restored_dangling)

    t_expire = lease_expires_at + 1.0
    rec.write_json("expiry_params.json", {"lease_expires_at": lease_expires_at, "now_after": t_expire})
    r1 = r_acc.recover_stale_pres(now=t_expire - 2.0)
    rec.write_json("recover_stale_before_expiry.json", serialize_result(r1))
    rec.check_eq("restore.before_expiry.empty", [], r1)
    acquired_token = r_acc.acquire_leadership(now=base + 60.0)
    rec.write_json("restore_leader_acquisition.json", {
        "leader_id": "SYNTH-WP06-BR02-RESTORE", "acquired_at": base + 60.0, "fencing_token": acquired_token,
    })
    rec.check_eq("restore.fencing_token_incremented", 2, acquired_token)
    r2 = r_acc.recover_stale_pres(now=t_expire)
    rec.write_json("recover_stale_after_expiry.json", serialize_result(r2))
    rec.check_eq("restore.after_expiry.count", 1, len(r2))
    ev = r_acc.get_event(r2[0].seq) if r2 else None
    rec.write_json("recovery_closure_event.json", ev)
    rec.check_eq("restore.recovery_closure.terminal_status", "INTERRUPTED", ev.get("terminal_status") if ev else None)
    rec.check_eq("restore.recovery_closure.closure_type", "RECOVERY_CLOSURE", ev.get("closure_type") if ev else None)
    final = rec.report("report_restore_after_expiry.json", r_acc)
    rec.check_eq("restore.final.ok", True, final["ok"])
    rec.check_eq("restore.final.dangling_pre", [], final["dangling_pre"])
    rec.check_eq("restore.final.closure_count", 3, final["closure_count"])
    rec.check_eq("restore.final.recovery_closure_count", 1, final["recovery_closure_count"])


def run_br03(rec: CaseRecorder) -> None:
    src_root = rec.work_dir / "source"
    acc, _ = make_acc(src_root, leader_id="SYNTH-WP06-BR03-SOURCE", lease_seconds=3600.0, request_lease_seconds=300.0)
    for i in range(1, 3):
        p = pre(acc, f"SYNTH-WP06-BR03-pre{i}", f"SYNTH-WP06-BR03-corr{i}", caller="synth-caller-br03")
        term(acc, p.seq, f"SYNTH-WP06-BR03-term{i}", f"SYNTH-WP06-BR03-corr{i}", caller="synth-caller-br03")
    t1_dir = rec.work_dir / "t1"
    make_backup(src_root, t1_dir)
    # Continue writes at t2.
    p3 = pre(acc, "SYNTH-WP06-BR03-pre3", "SYNTH-WP06-BR03-corr3", caller="synth-caller-br03")
    t3 = term(acc, p3.seq, "SYNTH-WP06-BR03-term3", "SYNTH-WP06-BR03-corr3", caller="synth-caller-br03")
    t2_dir = rec.work_dir / "t2"
    make_backup(src_root, t2_dir)
    rec.check_eq("t2.new_pair", [5, 6], [p3.seq, t3.seq])

    # Directory A: db_t2 with obj_t1 (DB newer, objects missing).
    dir_a = rec.work_dir / "restore_A"
    dir_a.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(t2_dir / "acc.sqlite3", dir_a / "acc.sqlite3")
    shutil.copytree(t1_dir / "objects", dir_a / "objects")
    expected_keys_t2 = {r["relative"] for r in inventory((t2_dir / "objects"))}
    present_a = {r["relative"] for r in inventory(dir_a / "objects")}
    missing_a = sorted(expected_keys_t2 - present_a)
    rec.write_json("restore_A_combination.json", {
        "combination": "db_t2 + obj_t1", "db_source": "t2", "objects_source": "t1",
        "objects_file_count": len(inventory(dir_a / "objects")),
        "missing_object_keys": missing_a,
    })
    acc_a, _ = make_acc(dir_a, leader_id="SYNTH-WP06-BR03-A", lease_seconds=3600.0, request_lease_seconds=300.0)
    rep_a = rec.report("report_A.json", acc_a)
    rec.check_eq("A.read_verify.ok_false", False, rep_a["ok"])
    rec.check_true("A.object_errors_nonempty", len(rep_a["object_integrity_errors"]) > 0)
    rec.check_true("A.manifest_errors_nonempty", len(rep_a["manifest_integrity_errors"]) > 0)
    exc_get_a = None
    try:
        acc_a.get_event(5)
    except Exception as exc:
        exc_get_a = exc
    exc_list_a = None
    try:
        acc_a.list_events()
    except Exception as exc:
        exc_list_a = exc
    rec.write_json("restore_A_calls.json", {
        "get_event_seq": 5, "get_event_exception": type(exc_get_a).__name__ if exc_get_a else None,
        "get_event_message": str(exc_get_a) if exc_get_a else None,
        "list_events_exception": type(exc_list_a).__name__ if exc_list_a else None,
        "list_events_message": str(exc_list_a) if exc_list_a else None,
        "gate_allow": rep_a["ok"],
        "gate_result": "BLOCKED" if not rep_a["ok"] else "OPENED",
    })
    rec.check_eq("A.get_event.raises", "AuditIntegrityError", type(exc_get_a).__name__ if exc_get_a else None)
    rec.check_eq("A.list_events.raises", "AuditIntegrityError", type(exc_list_a).__name__ if exc_list_a else None)
    rec.check_eq("A.gate_allow", False, rep_a["ok"])

    # Directory B: db_t1 with object dir t1 but manifest commit1 bytes copied
    # from a different independent instance (exists but digest/reference mismatch).
    other_root = rec.work_dir / "other_instance"
    oacc, _ = make_acc(other_root, leader_id="SYNTH-WP06-BR03-OTHER", lease_seconds=3600.0, request_lease_seconds=300.0)
    op = pre(oacc, "SYNTH-WP06-BR03-other-pre", "SYNTH-WP06-BR03-other-corr", caller="synth-caller-br03-other")
    term(oacc, op.seq, "SYNTH-WP06-BR03-other-term", "SYNTH-WP06-BR03-other-corr", caller="synth-caller-br03-other")
    dir_b = rec.work_dir / "restore_B"
    dir_b.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(t1_dir / "acc.sqlite3", dir_b / "acc.sqlite3")
    shutil.copytree(t1_dir / "objects", dir_b / "objects")
    manifest_rel = "commits/00000000000000000001.json"
    target = dir_b / "objects" / Path(*manifest_rel.split("/"))
    other_manifest = other_root / "objects" / Path(*manifest_rel.split("/"))
    before_hash = sha256_file(target)
    os.chmod(target, stat.S_IWRITE | stat.S_IREAD)
    target.write_bytes(other_manifest.read_bytes())
    after_hash = sha256_file(target)
    rec.write_json("restore_B_combination.json", {
        "combination": "db_t1 + obj_t1 with commits/00000000000000000001.json replaced by another independent instance's manifest",
        "db_source": "t1", "objects_source": "t1 + cross-instance manifest1",
        "manifest_path": manifest_rel, "manifest_sha_before": before_hash,
        "manifest_sha_after": after_hash, "other_instance_manifest_sha": sha256_file(other_manifest),
    })
    acc_b, _ = make_acc(dir_b, leader_id="SYNTH-WP06-BR03-B", lease_seconds=3600.0, request_lease_seconds=300.0)
    rep_b = rec.report("report_B.json", acc_b)
    rec.check_eq("B.read_verify.ok_false", False, rep_b["ok"])
    rec.check_true("B.manifest_errors_nonempty", len(rep_b["manifest_integrity_errors"]) > 0)
    exc_get_b = None
    try:
        acc_b.get_event(1)
    except Exception as exc:
        exc_get_b = exc
    exc_list_b = None
    try:
        acc_b.list_events()
    except Exception as exc:
        exc_list_b = exc
    rec.write_json("restore_B_calls.json", {
        "get_event_seq": 1, "get_event_exception": type(exc_get_b).__name__ if exc_get_b else None,
        "get_event_message": str(exc_get_b) if exc_get_b else None,
        "list_events_exception": type(exc_list_b).__name__ if exc_list_b else None,
        "list_events_message": str(exc_list_b) if exc_list_b else None,
        "gate_allow": rep_b["ok"],
        "gate_result": "BLOCKED" if not rep_b["ok"] else "OPENED",
    })
    rec.check_eq("B.get_event.raises", "AuditIntegrityError", type(exc_get_b).__name__ if exc_get_b else None)
    rec.check_eq("B.list_events.raises", "AuditIntegrityError", type(exc_list_b).__name__ if exc_list_b else None)
    rec.check_eq("B.gate_allow", False, rep_b["ok"])


def run_br04(rec: CaseRecorder) -> None:
    src_root = rec.work_dir / "source"
    acc, _ = make_acc(src_root, leader_id="SYNTH-WP06-BR04-SOURCE", lease_seconds=3600.0, request_lease_seconds=300.0)
    for i in range(1, 4):
        p = pre(acc, f"SYNTH-WP06-BR04-pre{i}", f"SYNTH-WP06-BR04-corr{i}", caller="synth-caller-br04")
        term(acc, p.seq, f"SYNTH-WP06-BR04-term{i}", f"SYNTH-WP06-BR04-corr{i}", caller="synth-caller-br04")
    backup_dir = rec.work_dir / "backup"
    make_backup(src_root, backup_dir)
    restore_dir = rec.work_dir / "restore"
    restore_from_backup(backup_dir, restore_dir)
    r_acc, r_objects = make_acc(restore_dir, leader_id="SYNTH-WP06-BR04-RESTORE", lease_seconds=3600.0, request_lease_seconds=300.0)
    report_before = rec.report("report_before.json", r_acc)
    rec.check_eq("restore.before.ok", True, report_before["ok"])
    event_rows = sqlite_rows(restore_dir / "acc.sqlite3", "SELECT seq,object_key FROM events WHERE seq IN (1,3,5) ORDER BY seq")
    keys = [r["object_key"] for r in event_rows] + ["commits/00000000000000000001.json"]
    rec.check_eq("selected.keys_count", 4, len(keys))
    before_inv = inventory(restore_dir / "objects")
    inv_before = inventory(restore_dir / "objects")
    events_before = len(sqlite_rows(restore_dir / "acc.sqlite3", "SELECT seq FROM events"))
    files_before = len(inv_before)
    originals = {}
    for key in keys:
        p = restore_dir / "objects" / Path(*key.split("/"))
        originals[key] = {"sha256": sha256_file(p), "size": p.stat().st_size}
    results = []
    for key in keys:
        p = restore_dir / "objects" / Path(*key.split("/"))
        data = p.read_bytes()
        same_ref = r_objects.put_if_absent(key, data)
        same_ok = (same_ref.sha256 == originals[key]["sha256"] and sha256_file(p) == originals[key]["sha256"])
        conflict_exc = None
        try:
            r_objects.put_if_absent(key, data + b" ")
        except Exception as exc:
            conflict_exc = exc
        results.append({
            "key": key, "original_sha256": originals[key]["sha256"], "same_bytes_ref_sha256": same_ref.sha256,
            "same_bytes_idempotent_ok": same_ok,
            "different_bytes_exception": type(conflict_exc).__name__ if conflict_exc else None,
            "different_bytes_is_audit_integrity_error": isinstance(conflict_exc, AuditIntegrityError),
            "different_bytes_is_object_conflict": isinstance(conflict_exc, ObjectConflictError),
            "disk_sha_after": sha256_file(p),
            "disk_unchanged": sha256_file(p) == originals[key]["sha256"],
        })
    rec.write_json("put_if_absent_results.json", results)
    rec.check_true("all.same_bytes.idempotent", all(r["same_bytes_idempotent_ok"] for r in results))
    rec.check_true("all.different_bytes.object_conflict", all(r["different_bytes_is_object_conflict"] for r in results))
    rec.check_true("all.different_bytes.audit_integrity_error_subclass", all(r["different_bytes_is_audit_integrity_error"] for r in results))
    rec.check_true("all.disk_unchanged", all(r["disk_unchanged"] for r in results))
    after_inv = inventory(restore_dir / "objects")
    rec.write_json("inventory_before.json", before_inv)
    rec.write_json("inventory_after.json", after_inv)
    rec.check_eq("objects.inventory_unchanged", before_inv, after_inv)
    events_after_put = len(sqlite_rows(restore_dir / "acc.sqlite3", "SELECT seq FROM events"))
    rec.check_eq("events.count_unchanged_after_put", events_before, events_after_put)

    report_before_retention = r_acc.read_verify().as_dict()
    far_future = 4102444800.0  # 2100-01-01T00:00:00Z
    due = r_acc.list_retention_due(now=far_future)
    rec.write_json("list_retention_due.json", {
        "now": far_future, "returned_count": len(due), "returned": due,
        "retention_days_before": report_before_retention["retention_days"],
        "retention_until_records_before": report_before_retention["retention_until_records"],
    })
    rec.check_eq("retention.returned_count_equals_event_count", events_before, len(due))
    rec.check_eq("retention.events_after_count_equals_before", events_before,
                 len(sqlite_rows(restore_dir / "acc.sqlite3", "SELECT seq FROM events")))
    rec.check_eq("retention.objects_after_equals_before", before_inv, inventory(restore_dir / "objects"))
    report_after = rec.report("report_after.json", r_acc)
    rec.check_eq("retention.report.ok", True, report_after["ok"])
    rec.check_eq("retention.days_unchanged", report_before_retention["retention_days"], report_after["retention_days"])
    rec.check_eq("retention.metadata_unchanged", report_before_retention["retention_until_records"], report_after["retention_until_records"])


CASES: dict[str, tuple[str, Callable[[CaseRecorder], None]]] = {
    "BR-01": ("静止点成对一致性备份、哈希清单核对与恢复后持续写入", run_br01),
    "BR-02": ("含未闭合 PRE（租约未到期）备份的如实恢复与后续到期闭合", run_br02),
    "BR-03": ("跨时间点错配恢复（DB 与对象目录非同一时点配对）检测与拒绝读取", run_br03),
    "BR-04": ("恢复后的 write-once 不可覆盖语义与保留元数据只读性", run_br04),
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