"""Stage B B1 benchmark for Admin GET /api/parser-runs/{id}/results (read-only).

Uses the same local pilot DB, fixed read-only R5 Principal and HTTP loopback pattern as
Stage A; writes only evidence files under the Stage B evidence directory.
"""

from __future__ import annotations

import hashlib
import json
import statistics
import sys
import threading
import time
import urllib.request
from pathlib import Path

ADMIN_DIR = Path(r"E:\workspace\.scratch\dsbit-readiness-01-admin\admin")
for p in (str(ADMIN_DIR / "src"), str(ADMIN_DIR.parent / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

import uvicorn  # noqa: E402

from dsbit_admin.auth import Principal, get_principal  # noqa: E402
from dsbit_admin.enums import RoleId  # noqa: E402
from dsbit_admin.errors import AdminError  # noqa: E402
from dsbit_admin.pilot_runtime import build_pilot_admin_app  # noqa: E402

RUN_ID = "ar-20261231T095042-fb9cf4ce"
DB_URL = "postgresql://dsbit_admin_app@127.0.0.1:5432/dsbit_production_pilot_local"
PORT = 18092
OUT = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b\b1")

principal = Principal(
    user_id="USR-BENCH-READONLY",
    username="benchmark_viewer",
    display_name="benchmark_viewer",
    roles=(RoleId.R5,),
    session_id="SES-BENCH-READONLY",
)


def main() -> None:
    app = build_pilot_admin_app(DB_URL, expected_username="dsbit_admin_app", bind_port=PORT)
    app.dependency_overrides[get_principal] = lambda: principal

    # ---- 1) Clean in-process HTTP benchmark (7 requests), no instrumentation ----
    config = uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning", access_log=False)
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 20
    while not server.started and time.time() < deadline:
        time.sleep(0.05)
    if not server.started:
        raise RuntimeError("benchmark server failed to start")

    url = f"http://127.0.0.1:{PORT}/api/parser-runs/{RUN_ID}/results"
    timings_ms: list[float] = []
    responses: list[dict] = []
    body_bytes: bytes | None = None
    try:
        for i in range(1, 8):
            t0 = time.perf_counter()
            with urllib.request.urlopen(url, timeout=180) as resp:
                status = resp.status
                body = resp.read()
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            timings_ms.append(elapsed_ms)
            body_bytes = body
            parsed = json.loads(body.decode("utf-8"))
            responses.append({
                "request": i,
                "status": status,
                "elapsed_ms": round(elapsed_ms, 3),
                "body_bytes": len(body),
                "body_sha256": hashlib.sha256(body).hexdigest(),
                "returned_parameter_count": parsed.get("summary", {}).get("returned_parameter_count"),
                "evidence_entries": sum(len(p.get("evidence", [])) for p in parsed.get("parameters", [])),
            })
            print(f"request {i}: status={status} elapsed_ms={elapsed_ms:.2f} bytes={len(body)}", flush=True)
    finally:
        server.should_exit = True
        thread.join(timeout=10)

    assert body_bytes is not None
    body_sha = hashlib.sha256(body_bytes).hexdigest()
    (OUT / "stage_b_results_response.json").write_bytes(body_bytes)
    parsed = json.loads(body_bytes.decode("utf-8"))

    # Permission semantics: R5 allowed; a principal with no roles is forbidden.
    empty_principal = Principal(
        user_id="USR-BENCH-NOROLES", username="benchmark_noroles", display_name="benchmark_noroles",
        roles=(), session_id="SES-BENCH-NOROLES",
    )
    permission_probe: dict[str, object]
    try:
        app.state.service.get_parser_run_results(empty_principal, RUN_ID)
        permission_probe = {"no_role_denied": False, "error": None}
    except AdminError as exc:
        permission_probe = {
            "no_role_denied": True,
            "http_status": exc.status_code,
            "code": exc.code,
        }

    summary = {
        "run_id": RUN_ID,
        "endpoint": f"GET /api/parser-runs/{RUN_ID}/results",
        "worktree": str(ADMIN_DIR),
        "worktree_branch": "feat/wo-dsbit-readiness-01-stage-b",
        "worktree_base_commit": "f9bce6c441eca15ff4f361c5c4df682691fe320b",
        "principal_roles": ["R5"],
        "database": "dsbit_production_pilot_local (role=dsbit_admin_app, 127.0.0.1:5432)",
        "transport": "uvicorn 127.0.0.1 in-process + urllib.request (HTTP/1.1 loopback)",
        "python": sys.version,
        "requests": responses,
        "median_ms": round(statistics.median(timings_ms), 3),
        "min_ms": round(min(timings_ms), 3),
        "max_ms": round(max(timings_ms), 3),
        "mean_ms": round(statistics.mean(timings_ms), 3),
        "body_bytes": len(body_bytes),
        "body_sha256": body_sha,
        "parameter_count": len(parsed.get("parameters", [])),
        "artifact_count": len(parsed.get("artifacts", [])),
        "permission_probe": permission_probe,
    }
    (OUT / "results_http_benchmark_stage_b.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # ---- 2) Instrumented direct service call for time breakdown ----
    service = app.state.service
    store = app.state.store
    stats: dict[str, list] = {
        name: [] for name in (
            "store.get_parser_run", "store.list_artifacts", "store.list_artifact_reviews",
            "store.get_latest_artifact_review", "artifact_storage.verify", "artifact_storage.read_bytes",
            "service._locate_document_version", "service._load_run_json_artifacts",
            "service._source_pdf_context", "service._build_evidence_entry",
            "service._artifact_verification_brief",
        )
    }
    lock = threading.Lock()

    def record(name: str, elapsed_ms: float):
        with lock:
            stats.setdefault(name, []).append(elapsed_ms)

    def wrap(obj, attr, name):
        original = getattr(obj, attr)

        def wrapped(*args, **kwargs):
            t0 = time.perf_counter()
            try:
                return original(*args, **kwargs)
            finally:
                record(name, (time.perf_counter() - t0) * 1000.0)

        setattr(obj, attr, wrapped)

    wrap(store, "get_parser_run", "store.get_parser_run")
    wrap(store, "list_artifacts", "store.list_artifacts")
    wrap(store, "list_artifact_reviews", "store.list_artifact_reviews")
    wrap(store, "get_latest_artifact_review", "store.get_latest_artifact_review")
    wrap(service.artifact_storage, "verify", "artifact_storage.verify")
    wrap(service.artifact_storage, "read_bytes", "artifact_storage.read_bytes")
    wrap(service, "_locate_document_version", "service._locate_document_version")
    wrap(service, "_load_run_json_artifacts", "service._load_run_json_artifacts")
    wrap(service, "_source_pdf_context", "service._source_pdf_context")
    wrap(service, "_build_evidence_entry", "service._build_evidence_entry")
    wrap(service, "_artifact_verification_brief", "service._artifact_verification_brief")

    t0 = time.perf_counter()
    result = service.get_parser_run_results(principal, RUN_ID)
    total_ms = (time.perf_counter() - t0) * 1000.0

    t0 = time.perf_counter()
    rendered = json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    serialize_ms = (time.perf_counter() - t0) * 1000.0

    breakdown = {
        "total_service_ms": round(total_ms, 3),
        "serialization_json_dumps_ms": round(serialize_ms, 3),
        "serialized_bytes": len(rendered),
        "calls": {
            k: {
                "count": len(v),
                "total_ms": round(sum(v), 3),
                "mean_ms": round(sum(v) / len(v), 3) if v else 0.0,
                "max_ms": round(max(v), 3) if v else 0.0,
            }
            for k, v in sorted(stats.items())
        },
    }
    (OUT / "results_breakdown_stage_b.json").write_text(
        json.dumps(breakdown, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(breakdown, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
