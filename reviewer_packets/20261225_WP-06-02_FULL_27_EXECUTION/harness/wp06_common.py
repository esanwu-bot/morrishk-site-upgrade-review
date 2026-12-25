from __future__ import annotations

import hashlib
import json
import os
import platform
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
SOURCE_ROOT = VERIFY_ROOT / "src-a250c59"
EVIDENCE_ROOT = VERIFY_ROOT / "evidence"
WORK_ROOT = VERIFY_ROOT / "work"
HARNESS_ROOT = VERIFY_ROOT / "harness"
FIXED_COMMIT = "a250c59662bf7880cd1c1b2444f0967557576a7a"
BASE_COMMIT = "96ec641547880910ec3989c3f797d666291e0067"
PYTHON_EXE = sys.executable
WORKER_SCRIPT = HARNESS_ROOT / "wp06_worker.py"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def local_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_dump(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def sqlite_rows(db_path: Path, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    conn = sqlite3.connect(str(db_path), timeout=30.0)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()


def db_snapshot(db_path: Path) -> dict[str, Any]:
    if not db_path.exists():
        return {"db_exists": False}
    state = sqlite_rows(db_path, "SELECT * FROM acc_state")
    open_intent = sqlite_rows(db_path, "SELECT * FROM open_intent")
    pending = sqlite_rows(
        db_path,
        "SELECT commit_seq,state,manifest_sha256,object_key,created_at,verified_at "
        "FROM pending_manifest ORDER BY commit_seq",
    )
    events = sqlite_rows(
        db_path,
        "SELECT seq,event_type,status,commit_seq,object_key,object_sha256,idempotency_key "
        "FROM events ORDER BY seq",
    )
    closures = sqlite_rows(
        db_path,
        "SELECT original_pre_seq,effective_event_seq,terminal_status,closure_type,reason "
        "FROM closures ORDER BY original_pre_seq",
    )
    try:
        integrity = sqlite_rows(db_path, "PRAGMA integrity_check")
    except sqlite3.Error as exc:
        integrity = [{"integrity_check_error": str(exc)}]
    return {
        "acc_state": state,
        "open_intent": open_intent,
        "pending_manifest": pending,
        "events": events,
        "closures": closures,
        "integrity_check": integrity,
    }


def serialize_result(obj: Any) -> Any:
    if hasattr(obj, "__dataclass_fields__"):
        from dataclasses import asdict

        return asdict(obj)
    if isinstance(obj, (list, tuple)):
        return [serialize_result(v) for v in obj]
    if isinstance(obj, dict):
        return {k: serialize_result(v) for k, v in obj.items()}
    return obj


class CaseRecorder:
    def __init__(self, case_id: str, title: str, *, parameters: dict[str, Any] | None = None):
        self.case_id = case_id
        self.title = title
        self.evidence_dir = EVIDENCE_ROOT / case_id
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        self.work_dir = WORK_ROOT / case_id
        if self.work_dir.exists():
            import shutil
            import stat as _stat

            def _remove_readonly(func, path, _exc):
                os.chmod(path, _stat.S_IWRITE)
                func(path)

            shutil.rmtree(self.work_dir, onerror=_remove_readonly)
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self.started_at = utc_now()
        self.ended_at: str | None = None
        self.parameters = parameters or {}
        self.assertions: list[dict[str, Any]] = []
        self.commands: list[dict[str, Any]] = []
        self.fault_hooks: list[str] = []
        self.process_registry: list[dict[str, Any]] = []
        self.stdout_lines: list[str] = []
        self.stderr_lines: list[str] = []
        self.error: str | None = None

    def out(self, text: str) -> None:
        self.stdout_lines.append(text)
        print(text)

    def err(self, text: str) -> None:
        self.stderr_lines.append(text)
        print(text, file=sys.stderr)

    def check(self, name: str, passed: bool, expected: Any, actual: Any) -> bool:
        item = {
            "name": name,
            "expected": expected,
            "actual": actual,
            "passed": bool(passed),
        }
        self.assertions.append(item)
        self.out(f"[{'PASS' if passed else 'FAIL'}] {name} expected={expected!r} actual={actual!r}")
        return bool(passed)

    def check_eq(self, name: str, expected: Any, actual: Any) -> bool:
        return self.check(name, expected == actual, expected, actual)

    def check_true(self, name: str, condition: bool, actual: Any = None) -> bool:
        return self.check(name, bool(condition), True, actual if actual is not None else bool(condition))

    def add_command(self, command: str, *, pid: int | None = None, exit_code: int | None = None,
                    started_at: str | None = None, ended_at: str | None = None, note: str = "") -> None:
        self.commands.append(
            {
                "command": command,
                "pid": pid,
                "exit_code": exit_code,
                "started_at": started_at,
                "ended_at": ended_at,
                "note": note,
            }
        )

    def write_json(self, relative: str, obj: Any) -> None:
        json_dump(self.evidence_dir / relative, obj)

    def write_text(self, relative: str, text: str) -> None:
        p = self.evidence_dir / relative
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")

    def snapshot(self, relative: str, db_path: Path, extra: dict[str, Any] | None = None) -> dict[str, Any]:
        snap = db_snapshot(db_path)
        if extra:
            snap.update(extra)
        self.write_json(relative, snap)
        return snap

    def report(self, relative: str, acc: Any) -> dict[str, Any]:
        data = acc.read_verify().as_dict()
        self.write_json(relative, data)
        return data

    def register_worker(self, *, pid: int, executable: str, parent_pid: int, started_at: str,
                        purpose: str, command: str) -> None:
        self.process_registry.append(
            {
                "pid": pid,
                "executable": executable,
                "parent_pid": parent_pid,
                "started_at": started_at,
                "purpose": purpose,
                "command": command,
            }
        )

    def scan_objects_and_db(self) -> dict[str, Any]:
        canary_prefix = ("CANARY_" + "SECRET_").encode("utf-8")
        token_prefix = ("SYNTH_TOKEN_" + "NEVER_REAL_").encode("utf-8")
        canary_hits = 0
        token_hits = 0
        scanned_object_files = 0
        scanned_db_rows = 0
        scanned_evidence_files = 0
        scanned_runtime_lines = 0

        def scan_bytes(data: bytes) -> None:
            nonlocal canary_hits, token_hits
            canary_hits += data.count(canary_prefix)
            token_hits += data.count(token_prefix)

        for p in sorted((self.work_dir / "objects").rglob("*")) if (self.work_dir / "objects").exists() else []:
            if p.is_file():
                scanned_object_files += 1
                scan_bytes(p.read_bytes())
        db = self.work_dir / "acc.sqlite3"
        if db.exists():
            conn = sqlite3.connect(str(db))
            try:
                for row in conn.execute("SELECT event_json FROM events"):
                    if row[0] is not None:
                        scanned_db_rows += 1
                        scan_bytes(str(row[0]).encode("utf-8"))
            finally:
                conn.close()
        for p in sorted(self.evidence_dir.rglob("*")):
            if p.is_file() and p.name not in {"sensitive_scan.json", "EVIDENCE_SHA256SUMS.txt"}:
                scanned_evidence_files += 1
                scan_bytes(p.read_bytes())
        for line in self.stdout_lines + self.stderr_lines:
            scanned_runtime_lines += 1
            scan_bytes(line.encode("utf-8"))
        result = {
            "scope": "case work directory objects, SQLite events.event_json, case evidence reports/logs/exceptions, and captured stdout/stderr",
            "scanned_object_files": scanned_object_files,
            "scanned_db_event_rows": scanned_db_rows,
            "scanned_evidence_files": scanned_evidence_files,
            "scanned_runtime_log_lines": scanned_runtime_lines,
            "canary_hits": canary_hits,
            "token_hits": token_hits,
            "ok": canary_hits == 0 and token_hits == 0,
        }
        self.write_json("sensitive_scan.json", result)
        return result

    def finalize(self, *, status: str | None = None, summary: str | None = None) -> None:
        self.ended_at = utc_now()
        all_passed = bool(self.assertions) and all(a["passed"] for a in self.assertions) and self.error is None
        if status is None:
            status = "PASS" if all_passed else "FAIL"
        if summary is None:
            summary = f"{sum(1 for a in self.assertions if a['passed'])}/{len(self.assertions)} assertions passed"
        self.write_text("stdout.log", "\n".join(self.stdout_lines) + ("\n" if self.stdout_lines else ""))
        self.write_text("stdout.txt", "\n".join(self.stdout_lines) + ("\n" if self.stdout_lines else ""))
        self.write_text("stderr.log", "\n".join(self.stderr_lines) + ("\n" if self.stderr_lines else ""))
        self.write_text("stderr.txt", "\n".join(self.stderr_lines) + ("\n" if self.stderr_lines else ""))
        commands_text = "\n".join(json.dumps(c, ensure_ascii=False, sort_keys=True) for c in self.commands) + "\n"
        self.write_text("commands.log", commands_text)
        self.write_json("process_registry.json", {
            "case_id": self.case_id,
            "registered_workers": self.process_registry,
            "note": "Every worker is registered before launch/termination; only registered own worker PIDs may be terminated.",
        })
        self.write_json("fault_injection_hooks.json", {
            "case_id": self.case_id,
            "hooks": self.fault_hooks,
            "product_files_modified": False,
        })
        evidence_files = sorted(
            p.relative_to(self.evidence_dir).as_posix()
            for p in self.evidence_dir.rglob("*")
            if p.is_file() and p.name not in {"EVIDENCE_SHA256SUMS.txt", "case_result.json"}
        )
        case_result = {
            "case_id": self.case_id,
            "title": self.title,
            "commit": FIXED_COMMIT,
            "base_commit": BASE_COMMIT,
            "status": status,
            "started_at": self.started_at,
            "ended_at": self.ended_at,
            "os_version": platform.platform(),
            "python_version": platform.python_version(),
            "sqlite_version": sqlite3.sqlite_version,
            "parameters": self.parameters,
            "assertions": self.assertions,
            "fault_injection_hook": self.fault_hooks,
            "evidence": evidence_files,
            "summary": summary,
            "error": self.error,
        }
        self.write_json("case_result.json", case_result)
        files = sorted(
            p for p in self.evidence_dir.rglob("*")
            if p.is_file() and p.name != "EVIDENCE_SHA256SUMS.txt"
        )
        files.sort(key=lambda p: p.relative_to(self.evidence_dir).as_posix().encode("ascii"))
        lines = [f"{sha256_file(p)}  {p.relative_to(self.evidence_dir).as_posix()}" for p in files]
        self.write_text("EVIDENCE_SHA256SUMS.txt", "\n".join(lines) + "\n")
        print(f"[{self.case_id}] {status}: {summary}")