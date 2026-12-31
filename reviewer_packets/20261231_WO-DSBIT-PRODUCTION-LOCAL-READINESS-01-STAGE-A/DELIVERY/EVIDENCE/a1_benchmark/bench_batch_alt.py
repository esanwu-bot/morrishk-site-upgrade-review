"""Read-only measurement of batch-review query cost (supports A1 fix estimate)."""
from __future__ import annotations
import json
import statistics
import sys
import time
from pathlib import Path

ADMIN_DIR = Path(r"E:\workspace\.scratch\dsbit-production-pilot-local\admin")
sys.path.insert(0, str(ADMIN_DIR / "src"))
from dsbit_admin.pilot_db import PilotPostgresDatabase  # noqa: E402
from dsbit_admin.postgres_store import PostgresAdminStore  # noqa: E402

URL = "postgresql://dsbit_admin_app@127.0.0.1:5432/dsbit_production_pilot_local"
RUN_ID = "ar-20261231T095042-fb9cf4ce"

db = PilotPostgresDatabase(URL, expected_username="dsbit_admin_app")
store = PostgresAdminStore(db)

batch_ms = []
for _ in range(5):
    t0 = time.perf_counter()
    rows = store.list_artifact_reviews(parser_run_id=RUN_ID)
    batch_ms.append((time.perf_counter() - t0) * 1000.0)
latest = {}
for r in rows:
    key = (r.target_type, r.target_id)
    if key not in latest or r.revision > latest[key].revision:
        latest[key] = r

artifacts_ms = []
for _ in range(5):
    t0 = time.perf_counter()
    arts = store.list_artifacts(parser_run_id=RUN_ID)
    artifacts_ms.append((time.perf_counter() - t0) * 1000.0)

out = {
    "batch_list_artifact_reviews_ms": [round(x, 3) for x in batch_ms],
    "batch_list_artifact_reviews_median_ms": round(statistics.median(batch_ms), 3),
    "reviews_rows": len(rows),
    "latest_targets": len(latest),
    "list_artifacts_run_ms": [round(x, 3) for x in artifacts_ms],
    "list_artifacts_run_median_ms": round(statistics.median(artifacts_ms), 3),
    "run_artifact_rows": len(arts),
}
print(json.dumps(out, ensure_ascii=False, indent=2))
