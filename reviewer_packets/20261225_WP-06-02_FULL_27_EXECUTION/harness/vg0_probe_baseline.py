from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
DB = VERIFY_ROOT / "data" / "db" / "baseline.sqlite3"
OBJ = VERIFY_ROOT / "data" / "objects" / "baseline"
OUT = VERIFY_ROOT / "evidence" / "VG0"


def main() -> int:
    conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True, timeout=30.0)
    conn.row_factory = sqlite3.Row
    try:
        state = dict(conn.execute("SELECT * FROM acc_state WHERE singleton=1").fetchone())
        counts = {r["event_type"]: r["n"] for r in conn.execute("SELECT event_type, COUNT(*) n FROM events GROUP BY event_type ORDER BY event_type")}
        pending = [dict(r) for r in conn.execute("SELECT commit_seq, state, manifest_sha256, created_at FROM pending_manifest ORDER BY commit_seq")]
        closures = [dict(r) for r in conn.execute("SELECT * FROM closures ORDER BY original_pre_seq")]
        open_intent = conn.execute("SELECT * FROM open_intent").fetchall()
        event_rows = [dict(r) for r in conn.execute("SELECT seq, event_id, event_type, event_json FROM events ORDER BY seq")]
    finally:
        conn.close()

    snapshot = {
        "recorded_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "db_path": str(DB),
        "object_root": str(OBJ),
        "acc_state": state,
        "event_type_counts": counts,
        "pending_manifest": pending,
        "closures": closures,
        "open_intent_count": len(open_intent),
        "events": [{"seq": e["seq"], "event_id": e["event_id"], "event_type": e["event_type"]} for e in event_rows],
    }
    (OUT / "BASELINE_STATE_SNAPSHOT.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    forbidden = ["CANARY_SECRET_", "SYNTH_TOKEN_NEVER_REAL_"]
    hits = {"CANARY_SECRET_": 0, "SYNTH_TOKEN_NEVER_REAL_": 0}
    checked = []
    for e in event_rows:
        s = e["event_json"] or ""
        for token in forbidden:
            hits[token] += s.count(token)
        checked.append(f"db:events.seq={e['seq']}")
    for p in sorted(OBJ.rglob("*")):
        if p.is_file():
            raw = p.read_bytes()
            for token in forbidden:
                hits[token] += raw.count(token.encode("utf-8"))
            checked.append("object:" + p.relative_to(OBJ).as_posix())
    scan = {
        "recorded_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "VG-0 baseline only (evidence/VG0 not fully scanned for all future cases)",
        "tokens_scanned": forbidden,
        "hit_counts": hits,
        "hits_zero": all(v == 0 for v in hits.values()),
        "checked_db_raw_sources": len(event_rows),
        "checked_object_files": len([c for c in checked if c.startswith("object:")]),
        "synthetic_prefix_counts": {
            "SYNTH-WP06-": sum((e["event_json"] or "").count("SYNTH-WP06-") for e in event_rows),
            "synth-caller-": sum((e["event_json"] or "").count("synth-caller-") for e in event_rows),
        },
        "files_checked": checked,
    }
    (OUT / "SENSITIVE_DATA_SCAN_REPORT.json").write_text(json.dumps(scan, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"snapshot_ok": True, "event_type_counts": counts, "hits": hits, "hits_zero": scan["hits_zero"], "checked_object_files": scan["checked_object_files"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())