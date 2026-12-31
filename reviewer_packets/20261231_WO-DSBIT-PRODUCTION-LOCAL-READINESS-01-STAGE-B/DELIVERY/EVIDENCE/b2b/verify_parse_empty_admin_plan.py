"""B2b verification against real parse-empty Parser output directories (read-only)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ADMIN_DIR = Path(r"E:\workspace\.scratch\dsbit-readiness-01-admin\admin")
for p in (str(ADMIN_DIR / "src"), str(ADMIN_DIR.parent / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

from dsbit_admin.parser_run_plan import build_parser_run_plan  # noqa: E402
from dsbit_admin.pilot_runtime import build_pilot_admin_app  # noqa: E402

DB_URL = "postgresql://dsbit_admin_app@127.0.0.1:5432/dsbit_production_pilot_local"
OUT = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b\b2b")
FIXED_COMMIT = "55852f126d50971c67c42f0c2613ae585217adfd"
RUN_DIRS = {
    "stage_a_readiness_bt": Path(
        r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01\a2_pdf_probe\runs\readiness-bt"
    ),
    "stage_b_stageb_bt": Path(
        r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b\b2a\runs\stageb-bt"
    ),
}


def main() -> None:
    app = build_pilot_admin_app(DB_URL, expected_username="dsbit_admin_app", bind_port=18092)
    service = app.state.service
    process = SimpleNamespace(
        timed_out=False,
        launch_error=None,
        exit_code=1,
        stdout="",
        stderr="parser returned zero candidates (empty parse result)",
    )
    results = {}
    for label, run_dir in RUN_DIRS.items():
        manifest = json.loads((run_dir / "run_manifest.json").read_text(encoding="utf-8"))
        run_id = manifest["run_id"]
        source_sha = manifest["source_sha256"]
        nested_rel = f"parse/{run_id}-parse/source.pdf"
        plan = build_parser_run_plan(
            run_dir, run_id=run_id, source_sha256=source_sha, expected_commit=FIXED_COMMIT
        )
        code, message, failed_stage = service._parser_process_error(process, plan)
        excluded = [
            {
                "source_relpath": e.source_relpath,
                "category": e.category,
                "sha256": e.sha256,
            }
            for e in plan.excluded
        ]
        results[label] = {
            "run_dir": str(run_dir),
            "run_status": plan.run_status,
            "failed_stage": plan.failed_stage,
            "error": plan.error,
            "excluded": excluded,
            "nested_source_copy_excluded": any(e.source_relpath == nested_rel for e in plan.excluded),
            "nested_source_copy_in_artifacts": any(a.source_relpath == nested_rel for a in plan.artifacts),
            "artifact_count": len(plan.artifacts),
            "artifact_paths": sorted(a.source_relpath for a in plan.artifacts),
            "parser_process_error": {
                "code": code,
                "message": message,
                "failed_stage": failed_stage,
            },
            "run_remains_failed": plan.run_status == "FAILED",
            "error_preserves_parse_empty": code == "PARSE_EMPTY" and failed_stage == "parse",
        }
    (OUT / "parse_empty_plan_verification.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
