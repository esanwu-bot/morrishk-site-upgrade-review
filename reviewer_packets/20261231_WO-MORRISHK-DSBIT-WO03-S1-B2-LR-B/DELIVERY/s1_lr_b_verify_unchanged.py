"""Compare pre/post read-only fingerprints to prove only schema_migrations changed."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from typing import Any

ACCEPTED_CATALOG_SHA256 = "ae05f1f73c2e3ad8df531bca8eadba5b3177a42c182368676b4b17c9025a062a"
ACCEPTED_DATA_SHA256_PRE = "7864917f58436fff20ccfdd2e11032b3fb86670046fcbc2579e0114296464000"
EXPECTED_VERSIONS = {
    "0004A_s1_pbk_expand",
    "0005_s1_version_link_foundation",
    "0004B_s1_pbk_enforce",
}


def canonical_sha256(obj: Any) -> str:
    text = json.dumps(obj, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pre-fingerprint", required=True)
    ap.add_argument("--post-fingerprint", required=True)
    ap.add_argument("--before-json", required=True)
    ap.add_argument("--after-json", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    pre = json.load(open(args.pre_fingerprint, encoding="utf-8"))
    post = json.load(open(args.post_fingerprint, encoding="utf-8"))
    before = json.load(open(args.before_json, encoding="utf-8"))
    after = json.load(open(args.after_json, encoding="utf-8"))

    checks: list[dict[str, Any]] = []
    failed: list[dict[str, Any]] = []

    def check(name: str, cond: bool, detail: Any = None) -> None:
        item = {"name": name, "ok": bool(cond), "detail": detail}
        checks.append(item)
        if not cond:
            failed.append(item)

    pre_table = pre["table_data"]
    post_table = post["table_data"]
    pre_business = {k: v for k, v in pre_table.items() if k != "schema_migrations"}
    post_business = {k: v for k, v in post_table.items() if k != "schema_migrations"}
    pre_business_sha = canonical_sha256(pre_business)
    post_business_sha = canonical_sha256(post_business)

    check("pre catalog hash equals accepted S1-B2 final catalog hash",
          pre["catalog_sha256"] == ACCEPTED_CATALOG_SHA256,
          {"pre": pre["catalog_sha256"], "expected": ACCEPTED_CATALOG_SHA256})
    check("post catalog hash equals pre catalog hash",
          post["catalog_sha256"] == pre["catalog_sha256"],
          {"pre": pre["catalog_sha256"], "post": post["catalog_sha256"]})
    check("pre full data hash equals accepted S1-B2 final data hash",
          pre["data_sha256"] == ACCEPTED_DATA_SHA256_PRE,
          {"pre": pre["data_sha256"], "expected": ACCEPTED_DATA_SHA256_PRE})
    check("table set unchanged", set(pre_table) == set(post_table),
          {"pre": sorted(pre_table), "post": sorted(post_table)})
    check("all non-schema_migrations tables have unchanged row_count and digest",
          pre_business == post_business,
          {"pre_business_sha256": pre_business_sha, "post_business_sha256": post_business_sha})
    check("business data hash excluding schema_migrations unchanged",
          pre_business_sha == post_business_sha,
          {"pre": pre_business_sha, "post": post_business_sha})
    check("schema_migrations row count before is 0", pre_table.get("schema_migrations", {}).get("row_count") == 0,
          pre_table.get("schema_migrations"))
    check("schema_migrations row count after is 3", post_table.get("schema_migrations", {}).get("row_count") == 3,
          post_table.get("schema_migrations"))
    check("schema_migrations was the only table whose data digest changed",
          pre_table.get("schema_migrations", {}).get("digest") != post_table.get("schema_migrations", {}).get("digest")
          and pre_business == post_business,
          {"pre_digest": pre_table.get("schema_migrations", {}).get("digest"),
           "post_digest": post_table.get("schema_migrations", {}).get("digest")})
    check("pre-registration JSON reports 0 rows and after JSON reports 3 rows",
          before.get("schema_migrations", {}).get("row_count") == 0
          and after.get("schema_migrations", {}).get("row_count") == 3
          and after.get("ok") is True,
          {"before": before.get("schema_migrations", {}).get("row_count"),
           "after": after.get("schema_migrations", {}).get("row_count"),
           "after_ok": after.get("ok")})
    after_versions = {r["version"] for r in after.get("schema_migrations", {}).get("rows", [])}
    check("after JSON contains exactly the authorized three versions",
          after_versions == EXPECTED_VERSIONS, sorted(after_versions))

    report = {
        "phase": "S1-LR-C",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "target_database": pre.get("target_database"),
        "ok": len(failed) == 0,
        "checks": checks,
        "failed_checks": failed,
        "catalog_sha256_before": pre["catalog_sha256"],
        "catalog_sha256_after": post["catalog_sha256"],
        "catalog_unchanged": pre["catalog_sha256"] == post["catalog_sha256"],
        "full_data_sha256_before": pre["data_sha256"],
        "full_data_sha256_after": post["data_sha256"],
        "business_data_excluding_schema_migrations_sha256_before": pre_business_sha,
        "business_data_excluding_schema_migrations_sha256_after": post_business_sha,
        "business_data_unchanged": pre_business == post_business,
        "schema_migrations_before": pre_table.get("schema_migrations"),
        "schema_migrations_after": post_table.get("schema_migrations"),
        "tables_compared": sorted(pre_table),
        "expected_only_change": "exactly three rows inserted into dsbit_admin.schema_migrations; all other schema/data unchanged",
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    print(json.dumps({
        "ok": report["ok"],
        "checks": len(checks),
        "failed": len(failed),
        "catalog_before": report["catalog_sha256_before"],
        "catalog_after": report["catalog_sha256_after"],
        "business_before": report["business_data_excluding_schema_migrations_sha256_before"],
        "business_after": report["business_data_excluding_schema_migrations_sha256_after"],
        "schema_migrations_before": report["schema_migrations_before"],
        "schema_migrations_after": report["schema_migrations_after"],
    }, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
