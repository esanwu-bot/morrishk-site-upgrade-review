"""B2a verification summary for retested local PDFs and regression comparison."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_summary(run_dir: Path) -> dict:
    manifest = json.loads((run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    listed = manifest.get("artifacts", [])
    verified_ok = 0
    verified_bad = []
    for entry in listed:
        p = run_dir / entry["name"]
        if p.is_file() and sha256_file(p) == entry["sha256"] and p.stat().st_size == entry["bytes"]:
            verified_ok += 1
        else:
            verified_bad.append(entry["name"])
    duckdb_path = run_dir / "lake" / "duckdb_verification.json"
    duckdb = json.loads(duckdb_path.read_text(encoding="utf-8")) if duckdb_path.is_file() else None
    identity_query = None
    identity_missing = None
    identity_values = None
    if duckdb:
        by_id = {q["id"]: q for q in duckdb.get("queries", [])}
        identity_query = by_id.get("parameter_run_identity")
        identity_missing = by_id.get("parameter_identity_missing")
        identity_values = by_id.get("parameter_identity_values")
    return {
        "run_dir": str(run_dir),
        "run_id": manifest.get("run_id"),
        "run_status": manifest.get("run_status"),
        "final_status": manifest.get("final_status"),
        "failed_stage": manifest.get("failed_stage"),
        "error": manifest.get("error"),
        "qc_status": manifest.get("qc_status"),
        "stage_statuses": {k: v.get("status") for k, v in manifest.get("stages", {}).items()},
        "page_count": manifest.get("page_count"),
        "table_count": manifest.get("table_count"),
        "candidate_count": manifest.get("candidate_count"),
        "evidence_count": manifest.get("evidence_count"),
        "quarantined_parameter_count": manifest.get("quarantined_parameter_count"),
        "formal_parameter_count": manifest.get("formal_parameter_count"),
        "artifact_count_in_manifest": len(listed),
        "artifacts_verified_ok": verified_ok,
        "artifacts_verified_bad": verified_bad,
        "run_manifest_sha256": sha256_file(run_dir / "run_manifest.json"),
        "duckdb_status": duckdb.get("status") if duckdb else None,
        "duckdb_failures": duckdb.get("failures") if duckdb else None,
        "parameter_run_identity_query": identity_query,
        "parameter_identity_missing_query": identity_missing,
        "parameter_identity_values_query": identity_values,
    }


def main() -> None:
    stage_a = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01\a2_pdf_probe\runs")
    stage_b = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b\b2a\runs")
    out = stage_b.parent / "b2a_retest_verification.json"
    data = {
        "stage_b_stageb_32f8104": run_summary(stage_b / "stageb-32f8104"),
        "stage_a_readiness_32f8104": run_summary(stage_a / "readiness-32f8104"),
        "stage_b_stageb_74fct": run_summary(stage_b / "stageb-74fct"),
        "stage_a_readiness_74fct": run_summary(stage_a / "readiness-74fct"),
        "stage_b_stageb_bt": run_summary(stage_b / "stageb-bt"),
        "stage_a_readiness_bt": run_summary(stage_a / "readiness-bt"),
    }
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    # concise print
    for k, v in data.items():
        print(k, v["run_status"], v["failed_stage"], v["error"].get("code") if isinstance(v["error"], dict) else None,
              "duckdb=", v["duckdb_status"], "bad=", v["artifacts_verified_bad"])


if __name__ == "__main__":
    main()
