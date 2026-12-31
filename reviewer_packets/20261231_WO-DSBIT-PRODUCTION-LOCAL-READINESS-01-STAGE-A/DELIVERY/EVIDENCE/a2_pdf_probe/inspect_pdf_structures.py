"""Read-only structural inspection for A2 PDF failure analysis.

Produces structural metrics only (no raw document text or extracted business content).
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

import fitz

PDF_DIR = Path(r"E:\workspace\IcPdfParser\data\pdfs")
RUN_ROOT = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01\a2_pdf_probe\runs")
OUT = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01\a2_pdf_probe")

CASES = [
    ("success_74FCT", "74FCT16244CTPVCTG4__cy74fct16244t.pdf", "readiness-74fct"),
    ("fail_BT", "BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf", "readiness-bt"),
    ("fail_32F8104", "32F8104-CNR__32F8104.pdf", "readiness-32f8104"),
]


def pdf_stats(path: Path) -> dict:
    raw = path.read_bytes()
    doc = fitz.open(path)
    pages = []
    for i in range(doc.page_count):
        page = doc.load_page(i)
        text = page.get_text("text")
        blocks = page.get_text("blocks")
        images = page.get_images(full=True)
        drawings = page.get_drawings()
        pages.append({
            "page": i + 1,
            "rect": [round(float(v), 2) for v in page.rect],
            "rotation": int(page.rotation),
            "text_chars": len(text),
            "text_blocks": len(blocks),
            "image_count": len(images),
            "drawing_paths": len(drawings),
        })
    header = raw[:8].decode("latin-1", "replace")
    stats = {
        "file": path.name,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "header": header,
        "has_eof_marker": b"%%EOF" in raw[-2048:],
        "pdf_version": doc.metadata.get("format") if doc.metadata else None,
        "producer": doc.metadata.get("producer") if doc.metadata else None,
        "creator": doc.metadata.get("creator") if doc.metadata else None,
        "is_encrypted": bool(doc.is_encrypted),
        "page_count": doc.page_count,
        "pages": pages,
    }
    doc.close()
    return stats


def parser_run_stats(run_id: str) -> dict:
    run_dir = RUN_ROOT / run_id
    manifest = json.loads((run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    out = {
        "run_id": run_id,
        "run_status": manifest.get("run_status"),
        "failed_stage": manifest.get("failed_stage"),
        "error": manifest.get("error"),
        "qc_status": manifest.get("qc_status"),
        "page_count": manifest.get("page_count"),
        "table_count": manifest.get("table_count"),
        "candidate_count": manifest.get("candidate_count"),
        "evidence_count": manifest.get("evidence_count"),
        "quarantined_parameter_count": manifest.get("quarantined_parameter_count"),
        "formal_parameter_count": manifest.get("formal_parameter_count"),
        "stages": {k: {"status": v.get("status"), "detail": v.get("detail")} for k, v in manifest.get("stages", {}).items()},
        "warnings": manifest.get("warnings"),
    }
    parse_dir = run_dir / "parse" / f"{run_id}-parse"
    tables_path = parse_dir / "tables.json"
    if tables_path.is_file():
        tables = json.loads(tables_path.read_text(encoding="utf-8"))
        out["tables"] = [
            {
                "table_id": t.get("table_id"),
                "rows": len(t.get("rows", [])),
                "columns": len(t.get("columns", [])),
                "reconstruction_status": t.get("reconstruction_status"),
                "table_type": t.get("table_type"),
                "confidence": t.get("confidence"),
            }
            for t in tables
        ]
    text_blocks_path = parse_dir / "text_blocks.json"
    if text_blocks_path.is_file():
        tb = json.loads(text_blocks_path.read_text(encoding="utf-8"))
        blocks = tb.get("blocks") if isinstance(tb, dict) else tb
        if not isinstance(blocks, list):
            blocks = []
        per_page = Counter(str(b.get("page_number")) for b in blocks if isinstance(b, dict))
        out["text_blocks_summary"] = {
            "top_level_keys": sorted(tb.keys()) if isinstance(tb, dict) else None,
            "block_count": len(blocks),
            "blocks_per_page": dict(sorted(per_page.items())),
            "text_chars_total": sum(len(str(b.get("text", ""))) for b in blocks if isinstance(b, dict)),
        }
    cand_path = parse_dir / "candidates.json"
    if cand_path.is_file():
        cands = json.loads(cand_path.read_text(encoding="utf-8")).get("candidates", [])
        out["candidates_summary"] = {
            "count": len(cands),
            "column_roles": dict(Counter(c.get("column_role") for c in cands)),
            "candidate_types": dict(Counter(c.get("candidate_type") for c in cands)),
            "normalized_value_non_null": sum(1 for c in cands if c.get("normalized_value") is not None),
            "non_empty_raw_text": sum(1 for c in cands if str(c.get("raw_text") or "").strip()),
            "row_groups": sorted({f"{c.get('table_id')}/{c.get('row_id')}" for c in cands}),
            "source_text_types": dict(Counter(c.get("source_text_type") for c in cands)),
        }
    domain_path = run_dir / "domain" / "domain_result.json"
    if domain_path.is_file():
        dom = json.loads(domain_path.read_text(encoding="utf-8"))
        out["domain_summary"] = {
            "parameter_counts": dom.get("parameter_counts"),
            "skipped_row_groups": dom.get("skipped_row_groups"),
            "tables_summary": dom.get("tables_summary"),
        }
    duck_path = run_dir / "lake" / "duckdb_verification.json"
    if duck_path.is_file():
        duck = json.loads(duck_path.read_text(encoding="utf-8"))
        out["duckdb_summary"] = {
            "status": duck.get("status"),
            "failures": duck.get("failures"),
            "queries": [
                {"id": q.get("id"), "result": q.get("result"), "expected": q.get("expected"), "passed": q.get("passed")}
                for q in duck.get("queries", [])
            ],
        }
    return out


def main() -> None:
    result = {"pdfs": {}, "parser_runs": {}}
    for label, filename, run_id in CASES:
        result["pdfs"][label] = pdf_stats(PDF_DIR / filename)
        result["parser_runs"][label] = parser_run_stats(run_id)
    (OUT / "pdf_structure_and_parser_summary.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
