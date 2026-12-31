"""Live local-pilot HTTP smoke (loopback services only).

Requires explicitly started local pilot services:
  Admin           http://127.0.0.1:8092
  Business API v1 http://127.0.0.1:8091
  Parser Worker   http://127.0.0.1:8093

Authentication uses local synthetic tokens only.  No cloud endpoint or
production credential is referenced.  Run with environment:
  DS_PILOT_TOKENS_JSON  path to local token-map JSON (not committed)
  DS_PILOT_SMOKE_OUTPUT path for JSON summary (optional)
  DS_PILOT_SMOKE_TARGET JSON with product_business_key, product_id,
                        document_id, version_id_v1, parser_run_id,
                        parser_run_external_id
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys

import requests

ADMIN_DIR = Path(__file__).resolve().parents[1]
for p in (str(ADMIN_DIR / "src"),):
    if p not in sys.path:
        sys.path.insert(0, p)

from dsbit_admin.pilot_runtime import load_pilot_tokens_from_env  # noqa: E402


def _pick_token(tokens: dict[str, dict], *, azp: str, must_include: tuple[str, ...]) -> str:
    for tok, claims in tokens.items():
        if claims.get("azp") == azp and all(
            s in str(claims.get("scope", "")).split() for s in must_include
        ):
            return tok
    raise KeyError(f"missing synthetic token for azp={azp} scope>={must_include}")


def _bearer(tok: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {tok}"}


def main() -> int:
    admin_base = os.environ.get("DS_PILOT_ADMIN_URL", "http://127.0.0.1:8092").rstrip("/")
    biz_base = os.environ.get("DS_PILOT_BUSINESS_API_URL", "http://127.0.0.1:8091").rstrip("/")
    parser_base = os.environ.get("DS_PILOT_PARSER_URL", "http://127.0.0.1:8093").rstrip("/")
    tokens = load_pilot_tokens_from_env()
    target = json.loads(os.environ["DS_PILOT_SMOKE_TARGET"])
    pbk = target["product_business_key"]
    doc_id = target["document_id"]
    ver_id = target["version_id_v1"]
    run_id = target["parser_run_id"]
    ext_run_id = target["parser_run_external_id"]
    mpn = target.get("mpn", "")

    client = requests.Session()
    out: dict = {"services": {"admin": admin_base, "business_api": biz_base, "parser_worker": parser_base}, "checks": {}}

    # Admin health and live authenticated reads
    r = client.get(admin_base + "/api/health", timeout=10)
    r.raise_for_status()
    out["admin_health"] = r.json()

    def local_login(base: str, username: str) -> str:
        rr = client.post(base + "/api/auth/local-login", json={"username": username}, timeout=10)
        rr.raise_for_status()
        return rr.json()["access_token"]

    mgr = local_login(admin_base, "prod_mgr")
    viewer = local_login(admin_base, "viewer")
    for base_name, base in (("admin", admin_base), ("parser_worker", parser_base)):
        tok = mgr if base_name == "admin" else local_login(parser_base, "prod_mgr")
        r = client.get(base + f"/api/parser-runs/{run_id}", headers=_bearer(tok), timeout=10)
        r.raise_for_status()
        assert r.json()["parser_run"]["run_status"] == "COMPLETED"
        out["checks"][f"{base_name}_parser_run_read"] = True
    viewer_parser = local_login(parser_base, "viewer")

    r = client.get(admin_base + "/api/products", params={"mpn": mpn}, headers=_bearer(viewer), timeout=10)
    r.raise_for_status()
    products = r.json()["items"]
    assert any(x["product_id"] == target["product_id"] for x in products)
    out["checks"]["admin_products_filter"] = len(products)

    r = client.get(admin_base + f"/api/documents/{doc_id}/versions/{ver_id}/artifacts", headers=_bearer(viewer), timeout=10)
    r.raise_for_status()
    art_types = sorted({a["artifact_type"] for a in r.json()["artifacts"]})
    assert {"SOURCE_PDF", "PARSE_JSON", "PARSE_PARQUET", "QC_REPORT", "RUN_MANIFEST", "DERIVED_PDF"} <= set(art_types)
    out["checks"]["admin_artifact_types"] = art_types

    # Live parser worker accepts a lightweight authenticated read (no new parse submitted in smoke)
    r = client.get(parser_base + "/api/products", params={"mpn": mpn}, headers=_bearer(viewer_parser), timeout=10)
    r.raise_for_status()
    out["checks"]["parser_worker_admin_read"] = r.status_code

    # Business API over live uvicorn with explicit synthetic token map
    front_full = _pick_token(
        tokens, azp="pilot-front-bff",
        must_include=("product.catalog.read", "product.document.read", "product.artifact.read"),
    )
    admin_full = _pick_token(
        tokens, azp="pilot-admin-bff",
        must_include=("product.catalog.read", "product.document.read", "product.artifact.read"),
    )
    r = client.get(biz_base + "/products", headers=_bearer(front_full), timeout=10)
    r.raise_for_status()
    assert any(it["product_business_key"] == pbk for it in r.json()["items"])
    out["checks"]["business_api01_products"] = len(r.json()["items"])

    r = client.get(biz_base + f"/products/{pbk}", headers=_bearer(front_full), timeout=10)
    r.raise_for_status()
    out["business_api02_detail"] = r.json()
    r = client.get(biz_base + f"/products/{pbk}/documents", headers=_bearer(front_full), timeout=10)
    r.raise_for_status()
    out["business_api03_documents"] = r.json()
    r = client.get(biz_base + f"/documents/{doc_id}/versions", headers=_bearer(front_full), timeout=10)
    r.raise_for_status()
    out["business_api04_versions"] = r.json()
    r = client.get(biz_base + f"/parser-runs/{ext_run_id}", headers=_bearer(admin_full), timeout=10)
    r.raise_for_status()
    out["business_api05_run"] = r.json()
    r = client.get(biz_base + f"/parser-runs/{ext_run_id}/artifacts?limit=50", headers=_bearer(admin_full), timeout=10)
    r.raise_for_status()
    out["business_api06_artifacts_status"] = r.status_code
    out["business_api06_artifact_count"] = len(r.json()["items"])
    r = client.get(biz_base + f"/document-versions/{ver_id}/parser-runs", headers=_bearer(admin_full), timeout=10)
    r.raise_for_status()
    out["business_history_count"] = len(r.json()["items"])

    r = client.get(biz_base + "/products", timeout=10)
    assert r.status_code == 401
    out["checks"]["business_missing_auth_401"] = r.status_code

    output = os.environ.get("DS_PILOT_SMOKE_OUTPUT", "").strip()
    if output:
        p = Path(output)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "checks": out["checks"], "business_api06_artifact_count": out["business_api06_artifact_count"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
