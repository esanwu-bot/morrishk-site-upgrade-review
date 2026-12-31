"""Capture the unmodified baseline (f9bce6c) results response body for B1 comparison.

Read-only: replaces auth principal in-process and performs one direct service call.
No database rows or files in the baseline worktree are modified.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ADMIN_DIR = Path(r"E:\workspace\.scratch\dsbit-production-pilot-local\admin")
for p in (str(ADMIN_DIR / "src"), str(ADMIN_DIR.parent / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

from dsbit_admin.auth import Principal  # noqa: E402
from dsbit_admin.enums import RoleId  # noqa: E402
from dsbit_admin.pilot_runtime import build_pilot_admin_app  # noqa: E402

RUN_ID = "ar-20261231T095042-fb9cf4ce"
DB_URL = "postgresql://dsbit_admin_app@127.0.0.1:5432/dsbit_production_pilot_local"
OUT = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b\b1")

principal = Principal(
    user_id="USR-BENCH-READONLY",
    username="benchmark_viewer",
    display_name="benchmark_viewer",
    roles=(RoleId.R5,),
    session_id="SES-BENCH-READONLY",
)


def main() -> None:
    app = build_pilot_admin_app(DB_URL, expected_username="dsbit_admin_app", bind_port=18092)
    service = app.state.service
    t0 = time.perf_counter()
    result = service.get_parser_run_results(principal, RUN_ID)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    # FastAPI renders via its JSONResponse encoder; json.dumps matches field values/content.
    body = json.dumps(result, ensure_ascii=False).encode("utf-8")
    (OUT / "baseline_response.json").write_bytes(body)
    meta = {
        "worktree": str(ADMIN_DIR),
        "worktree_commit": "f9bce6c441eca15ff4f361c5c4df682691fe320b",
        "service_call_ms": round(elapsed_ms, 3),
        "body_bytes": len(body),
        "body_sha256": hashlib.sha256(body).hexdigest(),
    }
    (OUT / "baseline_response_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
