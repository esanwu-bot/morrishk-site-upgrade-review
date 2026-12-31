"""Compare baseline (f9bce6c) and Stage B B1 results responses field-by-field."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

BASE = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b\b1")
STAGE_A_SHA = "4993ab5ae25e03a251cd1f123e7ce5a5a5af3a72bfd6eab718d8bc63decf18e2"


def diff_paths(a, b, prefix=""):
    out = []
    if type(a) is not type(b):
        return [f"{prefix}: type {type(a).__name__} != {type(b).__name__}"]
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            p = f"{prefix}.{k}" if prefix else str(k)
            if k not in a:
                out.append(f"{p}: only in stage_b")
            elif k not in b:
                out.append(f"{p}: only in baseline")
            else:
                out.extend(diff_paths(a[k], b[k], p))
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append(f"{prefix}: len {len(a)} != {len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                out.extend(diff_paths(x, y, f"{prefix}[{i}]"))
    elif a != b:
        out.append(f"{prefix}: {a!r} != {b!r}")
    return out


def main() -> None:
    baseline_raw = (BASE / "baseline_response.json").read_bytes()
    stage_b_raw = (BASE / "stage_b_results_response.json").read_bytes()
    baseline = json.loads(baseline_raw.decode("utf-8"))
    stage_b = json.loads(stage_b_raw.decode("utf-8"))
    diffs = diff_paths(baseline, stage_b)
    meta_b = json.loads((BASE / "results_http_benchmark_stage_b.json").read_text(encoding="utf-8"))
    meta_base = json.loads((BASE / "baseline_response_meta.json").read_text(encoding="utf-8"))
    breakdown_b = json.loads((BASE / "results_breakdown_stage_b.json").read_text(encoding="utf-8"))
    result = {
        "baseline_body_bytes_raw_json_dumps": len(baseline_raw),
        "stage_b_http_body_bytes": len(stage_b_raw),
        "stage_b_http_body_sha256": hashlib.sha256(stage_b_raw).hexdigest(),
        "stage_a_recorded_body_sha256": STAGE_A_SHA,
        "stage_b_sha_equals_stage_a": hashlib.sha256(stage_b_raw).hexdigest() == STAGE_A_SHA,
        "parsed_json_equal_baseline_vs_stage_b": baseline == stage_b,
        "diff_count": len(diffs),
        "diffs": diffs[:20],
        "top_level_keys": sorted(stage_b.keys()),
        "parameter_count": len(stage_b.get("parameters", [])),
        "formal_parameter_count": len(stage_b.get("formal_parameters", [])),
        "evidence_entry_count": sum(len(p.get("evidence", [])) for p in stage_b.get("parameters", [])),
        "artifact_count": len(stage_b.get("artifacts", [])),
        "artifact_verification_summary": stage_b.get("artifact_verification_summary"),
        "all_7_stage_b_bodies_identical": len({
            r["body_sha256"] for r in meta_b["requests"]
        }) == 1 and all(r["status"] == 200 for r in meta_b["requests"]),
        "stage_b_median_ms": meta_b["median_ms"],
        "stage_a_median_ms": 12547.145,
        "baseline_direct_service_call_ms": meta_base["service_call_ms"],
        "stage_b_direct_service_call_ms": breakdown_b["total_service_ms"],
        "stage_b_review_read_calls": breakdown_b["calls"].get("store.list_artifact_reviews", {}).get("count"),
        "stage_b_per_item_review_calls": breakdown_b["calls"].get("store.get_latest_artifact_review", {}).get("count"),
        "permission_probe": meta_b.get("permission_probe"),
    }
    (BASE / "b1_response_comparison.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
