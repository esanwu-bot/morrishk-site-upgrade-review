from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
SOURCE_ROOT = VERIFY_ROOT / "src-a250c59"
for p in (SOURCE_ROOT / "src", SOURCE_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
from icpdf.api.audit_store import AuditCommitCoordinator, LocalImmutableObjectStore


def main() -> int:
    src = Path(r"H:\DsBit-Validation-Recovery\WP-06-02\baseline_snapshot")
    dst = VERIFY_ROOT / "temp" / "vg0_readback_check"
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst)
    store = LocalImmutableObjectStore(dst / "objects")
    coord = AuditCommitCoordinator(
        dst / "db" / "baseline.sqlite3",
        store,
        leader_id="vg0-readback-check",
        lease_seconds=300.0,
        request_lease_seconds=300.0,
    )
    report = coord.read_verify().as_dict()
    out = {
        "recorded_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_snapshot": str(src),
        "temporary_readback_root": str(dst),
        "purpose": "VG0-19 readability check from the H: recovery copy via a disposable local copy; not a 27-case restore execution.",
        "ok": bool(report.get("ok")),
        "report": report,
    }
    target = VERIFY_ROOT / "evidence" / "VG0" / "RESTORE_READ_VERIFY_REPORT.json"
    target.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": out["ok"], "high_water_mark": report.get("high_water_mark"), "event_count": report.get("event_count"),
                      "head_hash": report.get("head_hash")}, ensure_ascii=False, indent=2))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())