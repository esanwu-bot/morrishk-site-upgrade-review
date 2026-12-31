"""Read-only check of Admin parser_run_plan behavior against fresh probe run dirs."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, r"E:\workspace\.scratch\dsbit-production-pilot-local\admin\src")
from dsbit_admin.errors import AdminError
from dsbit_admin.parser_run_plan import build_parser_run_plan

PDF_DIR = Path(r"E:\workspace\IcPdfParser\data\pdfs")
RUN_ROOT = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01\a2_pdf_probe\runs")
CASES = [
    ("readiness-bt", "BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf"),
    ("readiness-32f8104", "32F8104-CNR__32F8104.pdf"),
    ("readiness-74fct", "74FCT16244CTPVCTG4__cy74fct16244t.pdf"),
]
out = {}
for run_id, filename in CASES:
    raw = (PDF_DIR / filename).read_bytes()
    try:
        plan = build_parser_run_plan(
            RUN_ROOT / run_id,
            run_id=run_id,
            source_sha256=hashlib.sha256(raw).hexdigest(),
            source_size_bytes=len(raw),
        )
        out[run_id] = {
            "plan": "OK",
            "run_status": plan.run_status,
            "failed_stage": plan.failed_stage,
            "artifact_count": len(plan.artifacts),
            "excluded_count": len(plan.excluded),
        }
    except AdminError as exc:
        out[run_id] = {
            "plan": "ERROR",
            "code": getattr(exc, "code", None),
            "message": getattr(exc, "message", str(exc)),
            "details": getattr(exc, "details", None),
        }
print(json.dumps(out, ensure_ascii=False, indent=2))
