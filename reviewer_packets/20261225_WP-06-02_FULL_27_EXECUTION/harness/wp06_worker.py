from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

HARNESS_ROOT = Path(r"F:\DsBit-Validation\WP-06-02\harness")
SOURCE_ROOT = Path(r"F:\DsBit-Validation\WP-06-02\src-a250c59")
for p in (str(SOURCE_ROOT / "src"), str(SOURCE_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from icpdf.api.audit_store import (  # noqa: E402
    AuditCommitCoordinator,
    LocalImmutableObjectStore,
    RecoveryRequiredError,
)


def write_json_atomic(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(path)


def spin_forever() -> None:
    while True:
        time.sleep(0.5)


def make_acc(args: argparse.Namespace) -> tuple[AuditCommitCoordinator, LocalImmutableObjectStore]:
    work = Path(args.work_dir)
    objects = LocalImmutableObjectStore(work / "objects")
    acc = AuditCommitCoordinator(
        work / "acc.sqlite3",
        objects,
        leader_id=args.leader_id,
        lease_seconds=args.lease_seconds,
        request_lease_seconds=args.request_lease_seconds,
    )
    return acc, objects


def pre(acc: AuditCommitCoordinator, key: str, correlation_id: str, *, caller: str = "synth-caller-wp06"):
    return acc.append_pre(
        idempotency_key=key,
        operation="product.read",
        correlation_id=correlation_id,
        caller_client_id=caller,
        client_ip="127.0.0.1",
        request_parameter_names=("document_id",),
    )


def terminal(acc: AuditCommitCoordinator, pre_seq: int, key: str, correlation_id: str, *,
             caller: str = "synth-caller-wp06"):
    return acc.append_terminal(
        original_pre_seq=pre_seq,
        idempotency_key=key,
        operation="product.read",
        correlation_id=correlation_id,
        outcome="success",
        reason="read_succeeded",
        status_code=200,
        caller_client_id=caller,
        client_ip="127.0.0.1",
        request_parameter_names=("document_id",),
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True)
    ap.add_argument("--work-dir", required=True)
    ap.add_argument("--leader-id", default="SYNTH-WP06-WORKER")
    ap.add_argument("--lease-seconds", type=float, default=30.0)
    ap.add_argument("--request-lease-seconds", type=float, default=300.0)
    ap.add_argument("--ready", default="")
    ap.add_argument("--release", default="")
    ap.add_argument("--meta", default="")
    ap.add_argument("--result", default="")
    ap.add_argument("--log", default="")
    ap.add_argument("--worker-index", type=int, default=0)
    ap.add_argument("--pairs", type=int, default=8)
    args = ap.parse_args()
    mode = args.mode

    if mode in {"cr01", "cr02", "cr03", "cr04"}:
        acc, objects = make_acc(args)
        original_put = objects.put_if_absent
        ready = Path(args.ready)

        if mode == "cr01":
            def hook(key: str, data: bytes):
                if key.startswith("events/"):
                    write_json_atomic(ready, {"mode": mode, "hook": "events/ before put", "object_key": key})
                    spin_forever()
                return original_put(key, data)
            objects.put_if_absent = hook  # type: ignore[method-assign]
            pre(acc, "SYNTH-WP06-CR01-pre", "SYNTH-WP06-CR01-corr", caller="synth-caller-cr01")
        elif mode == "cr02":
            def hook(key: str, data: bytes):
                if key.startswith("events/"):
                    ref = original_put(key, data)
                    write_json_atomic(ready, {
                        "mode": mode, "hook": "events/ after put before return",
                        "object_key": key, "object_sha256": ref.sha256, "object_size": ref.size,
                    })
                    spin_forever()
                return original_put(key, data)
            objects.put_if_absent = hook  # type: ignore[method-assign]
            pre(acc, "SYNTH-WP06-CR02-pre", "SYNTH-WP06-CR02-corr", caller="synth-caller-cr02")
        elif mode == "cr03":
            def blocked_materialize(commit_seq: int, now_ts: float) -> None:
                write_json_atomic(ready, {
                    "mode": mode, "hook": "coordinator._materialize_and_confirm entry",
                    "commit_seq": int(commit_seq),
                })
                spin_forever()
            acc._materialize_and_confirm = blocked_materialize  # type: ignore[method-assign]
            pre(acc, "SYNTH-WP06-CR03-pre", "SYNTH-WP06-CR03-corr", caller="synth-caller-cr03")
        elif mode == "cr04":
            def hook(key: str, data: bytes):
                if key.startswith("commits/"):
                    ref = original_put(key, data)
                    write_json_atomic(ready, {
                        "mode": mode, "hook": "commits/ after put before SQLite confirm",
                        "object_key": key, "object_sha256": ref.sha256, "object_size": ref.size,
                    })
                    spin_forever()
                return original_put(key, data)
            objects.put_if_absent = hook  # type: ignore[method-assign]
            pre(acc, "SYNTH-WP06-CR04-pre", "SYNTH-WP06-CR04-corr", caller="synth-caller-cr04")
        return 0

    if mode == "cr05":
        acc, _ = make_acc(args)
        for i in (1, 2):
            p = pre(acc, f"SYNTH-WP06-CR05-base-{i}-pre", f"SYNTH-WP06-CR05-base-{i}-corr", caller="synth-caller-cr05")
            terminal(acc, p.seq, f"SYNTH-WP06-CR05-base-{i}-term", f"SYNTH-WP06-CR05-base-{i}-corr", caller="synth-caller-cr05")
        target = pre(acc, "SYNTH-WP06-CR05-target-pre", "SYNTH-WP06-CR05-target-corr", caller="synth-caller-cr05")
        import sqlite3
        conn = sqlite3.connect(str(Path(args.work_dir) / "acc.sqlite3"))
        conn.row_factory = sqlite3.Row
        try:
            row = conn.execute("SELECT lease_expires_at, created_at FROM events WHERE seq = ?", (target.seq,)).fetchone()
        finally:
            conn.close()
        write_json_atomic(Path(args.ready), {
            "mode": mode, "hook": "after committed PRE before SIGKILL",
            "pre_seq": target.seq, "lease_expires_at": float(row["lease_expires_at"]),
            "created_at": row["created_at"], "leader_id": args.leader_id,
        })
        spin_forever()

    if mode == "cr06":
        acc, _ = make_acc(args)
        result = pre(acc, "SYNTH-WP06-CR06-key", "SYNTH-WP06-CR06-corr", caller="synth-caller-cr06")
        write_json_atomic(Path(args.ready), {
            "mode": mode, "hook": "after committed PRE return before response delivered",
            "append_result": asdict(result),
        })
        spin_forever()

    if mode == "cf02":
        acc, _ = make_acc(args)
        log_path = Path(args.log)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        completed = 0
        failed = 0
        recovery_required_count = 0
        max_attempts_used = 0

        def append_log(entry: dict) -> None:
            with log_path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")

        def commit_with_retry(request_id: str, kind: str, fn):
            nonlocal recovery_required_count, max_attempts_used
            last_exc = None
            for attempt in range(1, 21):
                max_attempts_used = max(max_attempts_used, attempt)
                t0 = time.monotonic()
                try:
                    res = fn()
                    append_log({
                        "worker_index": args.worker_index, "request_id": request_id, "kind": kind,
                        "attempt": attempt, "outcome": "ok", "seq": res.seq, "commit_seq": res.commit_seq,
                        "reused": res.reused, "exc_type": None, "monotonic_ts": t0,
                        "elapsed": time.monotonic() - t0,
                    })
                    return res
                except RecoveryRequiredError as exc:
                    recovery_required_count += 1
                    last_exc = exc
                    append_log({
                        "worker_index": args.worker_index, "request_id": request_id, "kind": kind,
                        "attempt": attempt, "outcome": "retry", "seq": None, "commit_seq": None,
                        "reused": None, "exc_type": type(exc).__name__, "monotonic_ts": t0,
                        "elapsed": time.monotonic() - t0,
                    })
                    time.sleep(min(0.05 * attempt, 0.5))
                except Exception as exc:
                    last_exc = exc
                    append_log({
                        "worker_index": args.worker_index, "request_id": request_id, "kind": kind,
                        "attempt": attempt, "outcome": "error", "seq": None, "commit_seq": None,
                        "reused": None, "exc_type": type(exc).__name__, "monotonic_ts": t0,
                        "elapsed": time.monotonic() - t0,
                    })
                    return None
            append_log({
                "worker_index": args.worker_index, "request_id": request_id, "kind": kind,
                "attempt": 20, "outcome": "exhausted", "seq": None, "commit_seq": None,
                "reused": None, "exc_type": type(last_exc).__name__ if last_exc else None,
                "monotonic_ts": time.monotonic(),
            })
            return None

        for j in range(1, args.pairs + 1):
            request_id = f"SYNTH-WP06-CF02-w{args.worker_index}-r{j:02d}"
            corr = request_id + "-corr"
            p = commit_with_retry(
                request_id, "PRE",
                lambda rid=request_id, c=corr: pre(acc, rid + "-pre", c, caller="synth-caller-cf02"),
            )
            if p is None:
                failed += 1
                continue
            t = commit_with_retry(
                request_id, "TERMINAL",
                lambda rid=request_id, c=corr, seq=p.seq: terminal(acc, seq, rid + "-term", c, caller="synth-caller-cf02"),
            )
            if t is None:
                failed += 1
            else:
                completed += 1
        result = {
            "worker_index": args.worker_index,
            "completed_pairs": completed,
            "failed_pairs": failed,
            "recovery_required_count": recovery_required_count,
            "max_attempts_used": max_attempts_used,
        }
        write_json_atomic(Path(args.result), result)
        return 0

    if mode == "cf04":
        acc, objects = make_acc(args)
        original_put = objects.put_if_absent
        ready = Path(args.ready)
        release = Path(args.release)
        result_path = Path(args.result)

        def hook(key: str, data: bytes):
            if key.startswith("events/"):
                ref = original_put(key, data)
                write_json_atomic(ready, {
                    "mode": mode, "hook": "events/ after put before return; T0 committed",
                    "object_key": key, "object_sha256": ref.sha256,
                })
                deadline = time.time() + 60.0
                while not release.exists() and time.time() < deadline:
                    time.sleep(0.1)
            return original_put(key, data)

        objects.put_if_absent = hook  # type: ignore[method-assign]
        try:
            res = pre(acc, "SYNTH-WP06-CF04-pre", "SYNTH-WP06-CF04-corr", caller="synth-caller-cf04")
            write_json_atomic(result_path, {"outcome": "success", "append_result": asdict(res)})
            return 0
        except Exception as exc:
            write_json_atomic(result_path, {
                "outcome": "exception", "exc_type": type(exc).__name__,
                "exc_message": str(exc), "exc_repr": repr(exc),
            })
            return 0

    raise SystemExit(f"unsupported mode: {mode}")


if __name__ == "__main__":
    raise SystemExit(main())