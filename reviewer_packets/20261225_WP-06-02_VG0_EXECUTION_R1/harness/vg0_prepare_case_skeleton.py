from __future__ import annotations

import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
EVIDENCE_ROOT = VERIFY_ROOT / "evidence"
WORKORDER = Path(r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\WO-WP-06-02-LOCAL-ENV-VALIDATION-01_DRAFT.md")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    text = WORKORDER.read_text(encoding="utf-8")
    pat = re.compile(r"^####\s+((?:CR|CF|BR|TI|FC)-\d{2})：(.*)$", re.M)
    cases = [(m.group(1), m.group(2).strip()) for m in pat.finditer(text)]
    ids = [c[0] for c in cases]
    expected = ([f"CR-{i:02d}" for i in range(1, 7)] + [f"CF-{i:02d}" for i in range(1, 6)] +
                [f"BR-{i:02d}" for i in range(1, 5)] + [f"TI-{i:02d}" for i in range(1, 7)] +
                [f"FC-{i:02d}" for i in range(1, 7)])
    missing = [x for x in expected if x not in ids]
    extra = [x for x in ids if x not in expected]
    if missing or extra or len(ids) != 27:
        raise SystemExit(f"case heading mismatch: count={len(ids)} missing={missing} extra={extra}")
    domain_by_prefix = {"CR": "VG-1 process crash recovery", "CF": "VG-2 concurrency/fencing",
                        "BR": "VG-3 backup/recovery", "TI": "VG-3 tamper detection", "FC": "VG-4 fail-closed/regression"}
    rows = []
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for cid, title in cases:
        d = EVIDENCE_ROOT / cid
        d.mkdir(parents=True, exist_ok=True)
        result = d / "case_result.json"
        if not result.exists():
            result.write_text(json.dumps({
                "case_id": cid,
                "title": title,
                "status": "NOT_RUN",
                "started_at": None,
                "ended_at": None,
                "assertions": [],
                "summary": None,
                "evidence": []
            }, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        for fname in ["commands.log", "stdout.log", "stderr.log"]:
            p = d / fname
            if not p.exists():
                p.write_text("", encoding="utf-8", newline="\n")
        for fname in ["report_before.json", "report_after.json"]:
            p = d / fname
            if not p.exists():
                p.write_text("{}\n", encoding="utf-8", newline="\n")
        files = [result, d / "commands.log", d / "stdout.log", d / "stderr.log", d / "report_before.json", d / "report_after.json"]
        checks = d / "EVIDENCE_SHA256SUMS.txt"
        checks.write_text("".join(f"{sha256(p)}  {p.name}\n" for p in files), encoding="utf-8", newline="\n")
        rows.append({
            "case_id": cid,
            "title": title,
            "gate": domain_by_prefix[cid.split("-")[0]],
            "evidence_dir": f"evidence\\{cid}",
            "status": "NOT_RUN",
            "executed": "FALSE",
            "notes": "VG-0 skeleton only; execution requires separate Owner confirmation after VG-0 PASS",
        })
    matrix = EVIDENCE_ROOT / "VG0" / "TRACEABILITY_MATRIX.csv"
    with matrix.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["case_id", "title", "gate", "evidence_dir", "status", "executed", "notes"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({"cases": len(rows), "missing": missing, "matrix": str(matrix),
                      "created_skeleton_dirs": len(rows), "recorded_at_utc": now}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())