"""Local production-pilot real PostgreSQL E2E validation.

Strict scope: local Windows workstation, local loopback PostgreSQL 16 database
``dsbit_production_pilot_local`` and local file storage only.  No cloud server,
production credential, production database or customer file is touched.

These tests are skipped unless ``DS_PILOT_E2E=1`` is explicitly set, so the
accepted in-memory / dsbit_admin_local suites stay unchanged in a normal run.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import secrets
import time
import uuid

import psycopg
import pytest
from fastapi.testclient import TestClient

from dsbit_admin.business_read.config import BusinessReadSettings
from dsbit_admin.pilot_db import PILOT_PARSER_ROLE
from dsbit_admin.pilot_runtime import (
    LOCAL_PILOT_SYNTHETIC_AUTH_ONLY,
    PILOT_STORAGE_SUBDIR,
    build_pilot_admin_app,
    build_pilot_business_api_app,
)
from dsbit_admin.pilot_runtime import default_pilot_storage_root
from pydantic import SecretStr

DEFAULT_ADMIN_URL = "postgresql://dsbit_admin_app@127.0.0.1:5432/dsbit_production_pilot_local"
DEFAULT_PARSER_URL = "postgresql://dsbit_parser_local@127.0.0.1:5432/dsbit_production_pilot_local"
DEFAULT_BUSINESS_URL = "postgresql://dsbit_business_read@127.0.0.1:5432/dsbit_production_pilot_local"
DEFAULT_TEST_PDF = Path(
    r"E:\workspace\IcPdfParser\data\pdfs\74FCT16244CTPVCTG4__cy74fct16244t.pdf"
)
SEED_USERNAMES = {
    "R1": "admin_sys",
    "R2": "prod_mgr",
    "R3": "prod_rev",
    "R4": "pub_mgr",
    "R5": "viewer",
}
ADMIN_BFF_CLIENT_ID = "pilot-admin-bff"
FRONT_BFF_CLIENT_ID = "pilot-front-bff"
# One ephemeral high-entropy key pair per test process; never committed or persisted.
_PROCESS_CURSOR_SECRET = "pilot-cursor-" + secrets.token_hex(24)
_PROCESS_AUDIT_HMAC_KEY = "pilot-hmac-" + secrets.token_hex(24)


def _enabled() -> bool:
    return os.environ.get("DS_PILOT_E2E", "") == "1"


def _urls() -> tuple[str, str, str]:
    return (
        os.environ.get("DS_PILOT_ADMIN_DATABASE_URL", DEFAULT_ADMIN_URL),
        os.environ.get("DS_PILOT_PARSER_DATABASE_URL", DEFAULT_PARSER_URL),
        os.environ.get("DS_PILOT_BUSINESS_READ_DATABASE_URL", DEFAULT_BUSINESS_URL),
    )


def _test_pdf() -> Path:
    p = Path(os.environ.get("DS_PILOT_TEST_PDF", str(DEFAULT_TEST_PDF)))
    assert p.is_file(), f"Owner-designated local test PDF missing: {p}"
    return p


def _summary_output_path() -> Path | None:
    raw = os.environ.get("DS_PILOT_E2E_OUTPUT", "").strip()
    return Path(raw) if raw else None


def _write_summary(data: dict) -> None:
    out = _summary_output_path()
    if out is not None:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _login(client: TestClient, role: str) -> str:
    r = client.post("/api/auth/local-login", json={"username": SEED_USERNAMES[role]})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def _h(tokens: dict[str, str], role: str, extra: dict[str, str] | None = None) -> dict[str, str]:
    h = {"Authorization": f"Bearer {tokens[role]}"}
    if extra:
        h.update(extra)
    return h


def _api(client: TestClient, tokens: dict[str, str], role: str, method: str, url: str, **kwargs):
    return client.request(method, url, headers=_h(tokens, role, kwargs.pop("headers", None)), **kwargs)


def _pilot_tokens(now: float) -> dict[str, dict]:
    full = "product.catalog.read product.document.read product.artifact.read"
    return {
        "front-full": {"azp": FRONT_BFF_CLIENT_ID, "scope": full, "sub": "pilot-front-bff", "exp": now + 3600},
        "front-product": {"azp": FRONT_BFF_CLIENT_ID, "scope": "product.catalog.read", "sub": "pilot-front-bff", "exp": now + 3600},
        "front-document": {"azp": FRONT_BFF_CLIENT_ID, "scope": "product.document.read", "sub": "pilot-front-bff", "exp": now + 3600},
        "front-artifact": {"azp": FRONT_BFF_CLIENT_ID, "scope": "product.artifact.read", "sub": "pilot-front-bff", "exp": now + 3600},
        "front-v4": {"azp": FRONT_BFF_CLIENT_ID, "scope": "product.read", "sub": "pilot-front-bff", "exp": now + 3600},
        "front-forged-admin": {
            "azp": FRONT_BFF_CLIENT_ID,
            "scope": full,
            "sub": "pilot-front-bff",
            "role": "admin",
            "purpose": "ADMIN_BFF",
            "isolation": "ADMIN_BFF",
            "is_admin_client_verified": True,
            "exp": now + 3600,
        },
        "admin-full": {"azp": ADMIN_BFF_CLIENT_ID, "scope": full, "sub": "pilot-admin-bff", "exp": now + 3600},
        "admin-document": {"azp": ADMIN_BFF_CLIENT_ID, "scope": "product.document.read", "sub": "pilot-admin-bff", "exp": now + 3600},
        "admin-artifact": {"azp": ADMIN_BFF_CLIENT_ID, "scope": "product.artifact.read product.document.read", "sub": "pilot-admin-bff", "exp": now + 3600},
        "non-allowlisted-admin": {"azp": "other-admin-client", "scope": full, "sub": "other-admin", "exp": now + 3600},
        "missing-azp": {"scope": full, "sub": "pilot-no-client", "exp": now + 3600},
        "expired-admin": {"azp": ADMIN_BFF_CLIENT_ID, "scope": full, "sub": "pilot-admin-bff", "exp": 1},
    }


def _make_business_settings(read_url: str, audit_dir: Path) -> BusinessReadSettings:
    audit_dir.mkdir(parents=True, exist_ok=True)
    return BusinessReadSettings(
        admin_bff_client_ids=frozenset({ADMIN_BFF_CLIENT_ID}),
        bff_client_ids=frozenset({FRONT_BFF_CLIENT_ID}),
        read_database_url=SecretStr(read_url),
        cursor_secret=SecretStr(_PROCESS_CURSOR_SECRET),
        audit_hmac_key=SecretStr(_PROCESS_AUDIT_HMAC_KEY),
        audit_log_dir=str(audit_dir),
        require_audit=True,
    )


def _assert_error(resp, status: int, code: str, *, challenge: bool | None = None, scope: str | None = None):
    assert resp.status_code == status, resp.text
    body = resp.json()
    assert set(body) == {"error"}, body
    assert body["error"]["code"] == code, body
    assert resp.headers.get("Cache-Control") == "private, no-store"
    if challenge is True:
        assert "WWW-Authenticate" in resp.headers
        if scope:
            assert scope in resp.headers["WWW-Authenticate"]
    if challenge is False:
        assert "WWW-Authenticate" not in resp.headers
    return body


@pytest.mark.skipif(not _enabled(), reason="DS_PILOT_E2E=1 not set")
def test_pilot_database_url_boundaries_fail_closed():
    from dsbit_admin.pilot_db import PILOT_ADMIN_ROLE, PILOT_BUSINESS_READ_ROLE, PILOT_MIGRATION_OWNER_ROLE, validate_pilot_database_url

    validate_pilot_database_url(DEFAULT_ADMIN_URL, expected_username=PILOT_ADMIN_ROLE)
    validate_pilot_database_url(DEFAULT_BUSINESS_URL, expected_username=PILOT_BUSINESS_READ_ROLE)
    validate_pilot_database_url(
        "postgresql://dsbit_admin_owner@127.0.0.1:5432/dsbit_production_pilot_local",
        expected_username=PILOT_MIGRATION_OWNER_ROLE,
    )
    bad_urls = [
        "postgresql://dsbit_admin_app@127.0.0.1:5432/dsbit_admin_local",
        "postgresql://dsbit_admin_app@127.0.0.1:5432/dsbit_wo03_s1b1_test",
        "postgresql://postgres@127.0.0.1:5432/dsbit_production_pilot_local",
        "postgresql://dsbit_admin_app@db.example.com:5432/dsbit_production_pilot_local",
        "mysql://dsbit_admin_app@127.0.0.1:5432/dsbit_production_pilot_local",
        "postgresql://dsbit_business_read@127.0.0.1:5432/dsbit_production_pilot_local?service=prod",
    ]
    for url in bad_urls:
        with pytest.raises(ValueError):
            validate_pilot_database_url(url)


@pytest.mark.skipif(not _enabled(), reason="DS_PILOT_E2E=1 not set")
def test_local_pilot_real_postgres_e2e_flow(tmp_path: Path):
    admin_url, parser_url, business_url = _urls()
    pdf_path = _test_pdf()
    pdf_bytes = pdf_path.read_bytes()
    pdf_sha = hashlib.sha256(pdf_bytes).hexdigest()
    suffix = uuid.uuid4().hex[:10]
    mpn = f"LOCAL-PILOT-{suffix}"
    brand = "LOCAL-PILOT-BRAND"
    pid = f"PRD-LOCAL-PILOT-{suffix}"
    doc_id = f"DOC-LOCAL-PILOT-{suffix}"
    storage_root = default_pilot_storage_root()
    audit_dir = tmp_path / "business-read-audit"

    summary: dict = {
        "scope": "LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION",
        "suffix": suffix,
        "database": "dsbit_production_pilot_local",
        "test_pdf": {"filename": pdf_path.name, "size_bytes": len(pdf_bytes), "sha256": pdf_sha},
        "storage_root": str(storage_root),
        "checks": {},
    }

    admin_app = build_pilot_admin_app(admin_url, bind_port=8092, storage_root=storage_root)
    admin_client = TestClient(admin_app)
    parser_client = None
    biz_client = None
    try:
        # ---------------- Admin workflow ----------------
        tokens = {role: _login(admin_client, role) for role in SEED_USERNAMES}
        summary["checks"]["admin_seed_login_all_roles"] = True

        r = _api(admin_client, tokens, "R2", "POST", "/api/products", json={
            "mpn_raw": mpn,
            "brand_raw": brand,
            "product_label": f"本地试点测试产品 {suffix}（非生产）",
            "description": "LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION",
        })
        assert r.status_code == 201, r.text
        product = r.json()["product"]
        pid = product["product_id"]
        summary["product_id"] = pid
        assert product["lifecycle_stage"] == "L1"

        # Create a second draft (hidden) product for visibility/probing checks.
        r = _api(admin_client, tokens, "R2", "POST", "/api/products", json={
            "mpn_raw": f"LOCAL-PILOT-HIDDEN-{suffix}",
            "brand_raw": brand,
            "product_label": f"本地试点隐藏测试产品 {suffix}（非生产）",
        })
        assert r.status_code == 201, r.text
        hidden_pid = r.json()["product"]["product_id"]
        r = _api(admin_client, tokens, "R2", "POST", f"/api/products/{hidden_pid}/identity/submit")
        assert r.status_code == 200, r.text
        hidden_identity_id = r.json()["identity"]["identity_id"]
        r = _api(admin_client, tokens, "R3", "POST", f"/api/identities/{hidden_identity_id}/confirm", json={
            "reason": "LOCAL_PILOT hidden-product fixture",
            "confirm": True,
        })
        assert r.status_code == 200, r.text
        hidden_product = admin_app.state.store.get_product(hidden_pid)
        hidden_pbk = hidden_product.product_business_key
        assert hidden_pbk
        summary["hidden_product_business_key"] = hidden_pbk

        # Identity submit + confirm on main product
        r = _api(admin_client, tokens, "R2", "POST", f"/api/products/{pid}/identity/submit")
        assert r.status_code == 200, r.text
        identity_id = r.json()["identity"]["identity_id"]
        r = _api(admin_client, tokens, "R3", "POST", f"/api/identities/{identity_id}/confirm", json={
            "reason": "LOCAL_PILOT 人工确认测试身份",
            "confirm": True,
        })
        assert r.status_code == 200, r.text
        main_product = admin_app.state.store.get_product(pid)
        pbk = main_product.product_business_key
        assert pbk
        summary["product_business_key"] = pbk

        # Register document v1 and upload Owner-designated local test PDF
        r = _api(admin_client, tokens, "R2", "POST", "/api/documents", json={
            "document_id": doc_id,
            "title": f"本地试点测试文档 {suffix}（非生产）",
            "source_type": "DATASHEET_SYNTHETIC",
            "document_version": "v1",
            "file_sha256": pdf_sha,
            "note": "LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION; Owner-designated local PDF",
            "make_valid": True,
        })
        assert r.status_code == 201, r.text
        doc = r.json()
        ver_id = doc["versions"][0]["version_id"]
        summary["document_id"] = doc_id
        summary["version_id_v1"] = ver_id

        r = admin_client.post(
            f"/api/documents/{doc_id}/versions/{ver_id}/source-pdf?filename=LOCAL_PILOT_SOURCE.pdf",
            content=pdf_bytes,
            headers=_h(tokens, "R2", {"Content-Type": "application/pdf"}),
        )
        assert r.status_code == 201, r.text
        source_upload = r.json()
        artifact = source_upload.get("artifact") or source_upload
        source_artifact_id = artifact["artifact_id"]
        summary["source_pdf_artifact_id"] = source_artifact_id

        # Link primary document to product
        r = _api(admin_client, tokens, "R2", "POST", f"/api/products/{pid}/links", json={
            "document_id": doc_id,
            "relation_role": "PRIMARY",
            "reason": "LOCAL_PILOT primary link",
        })
        assert r.status_code == 201, r.text

        # Lifecycle: submit_review -> review_approve -> publish
        r = _api(admin_client, tokens, "R2", "POST", f"/api/products/{pid}/actions/submit_review", json={
            "reason": "LOCAL_PILOT 提交审核",
            "confirm": True,
            "confirm_impact": False,
        })
        assert r.status_code == 200, r.text
        r = _api(admin_client, tokens, "R3", "POST", f"/api/products/{pid}/actions/review_approve", json={
            "reason": "LOCAL_PILOT 审核通过",
            "confirm": True,
            "confirm_impact": False,
        })
        assert r.status_code == 200, r.text
        data_version_before_publish = admin_app.state.store.get_product(pid).data_version
        r = _api(admin_client, tokens, "R4", "POST", f"/api/products/{pid}/actions/publish", json={
            "reason": "LOCAL_PILOT 发布到本地试点公开投影",
            "confirm": True,
            "confirm_impact": True,
        })
        assert r.status_code == 200, r.text
        published = admin_app.state.store.get_product(pid)
        assert published.lifecycle_stage.value == "L6"
        assert published.last_publication_sync == "SYNCED"
        summary["data_version_before_publish"] = data_version_before_publish
        summary["data_version_after_publish"] = published.data_version
        assert published.data_version > data_version_before_publish
        summary["checks"]["admin_product_publish_l6_synced"] = True

        # ---------------- Parser run on real local PostgreSQL ----------------
        parser_app = build_pilot_admin_app(
            parser_url, expected_username=PILOT_PARSER_ROLE, bind_port=8093, storage_root=storage_root
        )
        parser_client = TestClient(parser_app)
        parser_tokens = {role: _login(parser_client, role) for role in ("R2", "R3", "R5")}
        r = _api(parser_client, parser_tokens, "R2", "POST", f"/api/documents/{doc_id}/versions/{ver_id}/parser-runs", json={
            "requested_mpn": mpn,
            "note": "LOCAL_PILOT test PDF parse (non-production)",
        })
        assert r.status_code == 202, r.text
        started = r.json()
        parser_run_id = started["parser_run"]["parser_run_id"]
        summary["parser_run_id"] = parser_run_id
        t0 = time.perf_counter()
        last = None
        deadline = time.time() + 240
        while time.time() < deadline:
            r = _api(parser_client, parser_tokens, "R5", "GET", f"/api/parser-runs/{parser_run_id}")
            assert r.status_code == 200, r.text
            last = r.json()
            if last["parser_run"]["run_status"] in ("COMPLETED", "FAILED"):
                break
            time.sleep(0.2)
        elapsed = round(time.perf_counter() - t0, 3)
        assert last is not None
        summary["parser_elapsed_seconds"] = elapsed
        summary["parser_run"] = last.get("parser_run")
        summary["parser_version_state"] = last.get("version")
        assert last["parser_run"]["run_status"] == "COMPLETED", last
        summary["checks"]["parser_run_completed"] = True

        # Inspect persisted parser run + version relation + artifact metadata
        run_detail_admin = _api(admin_client, tokens, "R5", "GET", f"/api/parser-runs/{parser_run_id}")
        assert run_detail_admin.status_code == 200, run_detail_admin.text
        v1 = admin_app.state.store.get_document(doc_id).versions[0]
        assert v1.current_parser_run_id == parser_run_id
        assert v1.parse_status == "COMPLETED"
        run_rec = admin_app.state.store.get_parser_run(parser_run_id)
        assert run_rec.version_id == ver_id
        summary["parser_run_error_code"] = run_rec.error_code
        summary["parser_run_qc_status"] = run_rec.qc_status
        assert run_rec.formal_parameter_count == 0

        artifacts = admin_app.state.store.list_artifacts(version_id=ver_id)
        source_art = next(a for a in artifacts if a.artifact_type == "SOURCE_PDF")
        assert source_art.artifact_id == source_artifact_id
        assert source_art.artifact_status == "REGISTERED"
        assert source_art.file_size_bytes == len(pdf_bytes)
        assert source_art.file_sha256 == pdf_sha
        artifact_report = []
        by_type = {a.artifact_type: a for a in artifacts}
        for a in artifacts:
            rec = {
                "artifact_id": a.artifact_id,
                "artifact_type": a.artifact_type,
                "artifact_status": a.artifact_status,
                "parser_run_id": a.parser_run_id,
                "file_size_bytes": a.file_size_bytes,
                "media_type": a.media_type,
                "schema_version": a.schema_version,
                "record_count": a.record_count,
                "file_sha256": a.file_sha256,
                "source_artifact_id": getattr(a, "source_artifact_id", None),
                "storage_relpath": a.storage_relpath,
            }
            if a.artifact_status == "REGISTERED":
                rel = a.storage_relpath
                assert rel and not rel.startswith(("/", "\\"))
                p = (storage_root / rel).resolve()
                assert str(p).startswith(str(storage_root.resolve()))
                assert p.is_file(), f"artifact file missing: {p}"
                data = p.read_bytes()
                rec["file_exists"] = True
                rec["actual_size_bytes"] = len(data)
                rec["actual_sha256"] = hashlib.sha256(data).hexdigest()
                assert len(data) == a.file_size_bytes
                if a.file_sha256:
                    assert rec["actual_sha256"] == a.file_sha256
                # Admin artifact verify endpoint also validates stored hash.
                vr = _api(admin_client, tokens, "R5", "GET", f"/api/artifacts/{a.artifact_id}/verify")
                assert vr.status_code == 200, vr.text
                rec["admin_verify"] = vr.json()
            else:
                rec["file_exists"] = False
            artifact_report.append(rec)
        summary["artifacts"] = artifact_report
        # Six artifact classes must each be represented (DERIVED_PDF is an explicit NOT_PRODUCED placeholder locally).
        expected_types = {"SOURCE_PDF", "PARSE_JSON", "PARSE_PARQUET", "QC_REPORT", "RUN_MANIFEST", "DERIVED_PDF"}
        assert expected_types <= set(by_type), set(by_type)
        assert by_type["DERIVED_PDF"].artifact_status == "NOT_PRODUCED"
        assert by_type["DERIVED_PDF"].source_artifact_id == source_artifact_id
        for t in ("PARSE_JSON", "PARSE_PARQUET", "QC_REPORT", "RUN_MANIFEST"):
            assert by_type[t].artifact_status == "REGISTERED", (t, by_type[t])
            assert by_type[t].parser_run_id == parser_run_id
            assert by_type[t].file_size_bytes and by_type[t].file_size_bytes > 0
            assert by_type[t].media_type
        summary["checks"]["six_artifact_classes_verified"] = True

        # ---------------- Business API over real pilot DB ----------------
        now = time.time()
        biz_settings = _make_business_settings(business_url, audit_dir)
        biz_app = build_pilot_business_api_app(settings=biz_settings, tokens=_pilot_tokens(now))
        biz_client = TestClient(biz_app)
        assert biz_app.state.pilot_auth_mode == LOCAL_PILOT_SYNTHETIC_AUTH_ONLY
        assert biz_app.state.pilot_database_name == "dsbit_production_pilot_local"
        fh = lambda name="front-full", extra=None: {"Authorization": f"Bearer {name}", **(extra or {})}
        ah = lambda name="admin-full", extra=None: {"Authorization": f"Bearer {name}", **(extra or {})}

        # API-01 list + pagination
        r = biz_client.get("/products", headers=fh(extra={"X-Correlation-ID": "pilot-api01"}))
        assert r.status_code == 200, r.text
        body = r.json()
        assert set(body) == {"items", "page"}
        assert any(it["product_business_key"] == pbk for it in body["items"])
        assert all(it["product_business_key"] != hidden_pbk for it in body["items"])
        summary["api01_product_count"] = len(body["items"])
        summary["api01_sample_item"] = next(it for it in body["items"] if it["product_business_key"] == pbk)
        assert set(summary["api01_sample_item"]) == {
            "product_business_key", "product_label", "brand", "mpn", "normalizer_version",
            "identity_status", "document_count", "current_primary_document_id", "updated_at", "data_version",
        }

        # API-02 detail
        r = biz_client.get(f"/products/{pbk}", headers=fh())
        assert r.status_code == 200, r.text
        summary["api02_detail"] = r.json()
        assert r.json()["product_business_key"] == pbk
        assert r.json()["document_count"] >= 1
        assert r.json()["current_primary_document_id"] == doc_id

        # API-03 product documents
        r = biz_client.get(f"/products/{pbk}/documents", headers=fh())
        assert r.status_code == 200, r.text
        summary["api03_documents"] = r.json()
        assert any(it["document_id"] == doc_id and it["relation_role"] == "PRIMARY" for it in r.json()["items"])

        # API-04 versions (current only for ordinary BFF)
        r = biz_client.get(f"/documents/{doc_id}/versions", headers=fh())
        assert r.status_code == 200, r.text
        summary["api04_versions_front"] = r.json()
        assert [v["version_id"] for v in r.json()["items"]] == [ver_id]

        # API-05 parser run (internal -> external deterministic id)
        mapping = biz_app.state.pilot_parser_run_id_mapping
        ext_run_id = mapping.to_external(parser_run_id)
        summary["parser_run_external_id"] = ext_run_id
        assert parser_run_id not in ext_run_id
        r = biz_client.get(f"/parser-runs/{ext_run_id}", headers=fh("front-document"))
        assert r.status_code == 200, r.text
        api05 = r.json()
        summary["api05_run"] = api05
        assert api05 == {
            "parser_run_id": ext_run_id,
            "document_id": doc_id,
            "version_id": ver_id,
            "run_status": "COMPLETED",
            "parser_version": api05["parser_version"],
            "started_at": api05["started_at"],
            "finished_at": api05["finished_at"],
            "qc_summary": api05["qc_summary"],
        }
        assert api05["qc_summary"]["warning_count"] is None
        assert api05["qc_summary"]["warnings"] == []
        assert parser_run_id not in json.dumps(api05)
        assert "storage_relpath" not in json.dumps(api05) and "file_sha256" not in json.dumps(api05)

        # API-06 artifacts for current run
        r = biz_client.get(f"/parser-runs/{ext_run_id}/artifacts", headers=fh("front-artifact"))
        assert r.status_code == 200, r.text
        api06 = r.json()
        summary["api06_artifacts"] = api06
        assert set(api06) == {"items", "page"}
        assert len(api06["items"]) >= 4
        for item in api06["items"]:
            assert item["parser_run_id"] == ext_run_id
            assert set(item) == {
                "artifact_id", "artifact_type", "artifact_status", "document_id", "version_id",
                "parser_run_id", "file_size_bytes", "media_type", "schema_version", "record_count", "created_at",
            }
            assert item["artifact_type"] != "SOURCE_PDF"
        text = json.dumps(api06, ensure_ascii=False)
        assert parser_run_id not in text and "storage_relpath" not in text and "file_sha256" not in text
        # filter + pagination
        r = biz_client.get(f"/parser-runs/{ext_run_id}/artifacts?artifact_type=PARSE_JSON&limit=50", headers=fh("front-artifact"))
        assert r.status_code == 200, r.text
        filtered = r.json()["items"]
        assert len(filtered) == 15
        assert all(i["artifact_type"] == "PARSE_JSON" for i in filtered)
        # Cursor pagination on the live DB over the large artifact list
        r = biz_client.get(f"/parser-runs/{ext_run_id}/artifacts?limit=5", headers=fh("front-artifact"))
        assert r.status_code == 200, r.text
        page1 = r.json()
        assert len(page1["items"]) == 5 and page1["page"]["has_more"] is True
        cur1 = page1["page"]["next_cursor"]
        assert cur1
        r = biz_client.get(f"/parser-runs/{ext_run_id}/artifacts?limit=5&cursor={cur1}", headers=fh("front-artifact"))
        assert r.status_code == 200, r.text
        page2 = r.json()
        assert len(page2["items"]) == 5
        assert {i["artifact_id"] for i in page1["items"]}.isdisjoint({i["artifact_id"] for i in page2["items"]})

        # Admin history list requires verified Admin BFF identity
        r = biz_client.get(f"/document-versions/{ver_id}/parser-runs", headers=ah("admin-document"))
        assert r.status_code == 200, r.text
        hist = r.json()
        summary["history_v1_admin"] = hist
        assert any(i["parser_run_id"] == ext_run_id for i in hist["items"])
        for bad_token in ("front-full", "front-document", "front-forged-admin", "non-allowlisted-admin"):
            rr = biz_client.get(f"/document-versions/{ver_id}/parser-runs", headers=fh(bad_token))
            _assert_error(rr, 403, "FORBIDDEN", challenge=False)

        # Auth / scope / error correlation / fail-closed checks
        r = biz_client.get("/products")
        _assert_error(r, 401, "MISSING_CREDENTIALS", challenge=False)
        for tok in ("unknown-token", "expired-admin", "missing-azp"):
            rr = biz_client.get("/products", headers=fh(tok))
            _assert_error(rr, 401, "INVALID_TOKEN", challenge=False)
        rr = biz_client.get("/products", headers=fh("front-v4"))
        _assert_error(rr, 403, "FORBIDDEN", challenge=True, scope="product.catalog.read")
        # Hidden and unknown PBK are indistinguishable 403(b)
        rr_hidden = biz_client.get(f"/products/{hidden_pbk}", headers=fh())
        rr_unknown = biz_client.get("/products/prd_" + "0" * 26, headers=fh())
        _assert_error(rr_hidden, 403, "FORBIDDEN", challenge=False)
        _assert_error(rr_unknown, 403, "FORBIDDEN", challenge=False)
        assert rr_hidden.json()["error"]["message"] == rr_unknown.json()["error"]["message"] == "Forbidden"
        # Forged Admin identity on ordinary client cannot read history even with fake admin claims
        rr = biz_client.get(f"/document-versions/{ver_id}/parser-runs", headers=fh("front-forged-admin"))
        _assert_error(rr, 403, "FORBIDDEN", challenge=False)
        # Admin BFF without scope challenge vs with scope
        rr = biz_client.get(f"/parser-runs/{ext_run_id}", headers=ah("admin-document"))
        assert rr.status_code == 200, rr.text
        rr = biz_client.get("/products", headers=ah("admin-document"))
        _assert_error(rr, 403, "FORBIDDEN", challenge=True, scope="product.catalog.read")
        summary["checks"]["api_auth_scope_hidden_error_checks"] = True

        # Fail-closed DB unavailable: no mock fallback (nonexistent loopback port but valid pilot shape)
        bad_db_app = build_pilot_business_api_app(
            settings=_make_business_settings(
                "postgresql://dsbit_business_read@127.0.0.1:59999/dsbit_production_pilot_local", audit_dir
            ),
            tokens=_pilot_tokens(now),
        )
        bad_client = TestClient(bad_db_app, raise_server_exceptions=False)
        try:
            r = bad_client.get("/products", headers=fh())
            _assert_error(r, 503, "DEPENDENCY_UNAVAILABLE", challenge=False)
            assert "items" not in r.json()
            summary["checks"]["db_failure_no_mock_fallback"] = True
        finally:
            bad_client.close()

        # ---------------- Admin post-parse queries + pagination/filter/error ----------------
        r = _api(admin_client, tokens, "R5", "GET", f"/api/products?page=1&page_size=1&mpn={mpn}")
        assert r.status_code == 200, r.text
        listing = r.json()
        assert any(it["product_id"] == pid for it in listing["items"])
        r = _api(admin_client, tokens, "R5", "GET", "/api/products?page=0")
        assert r.status_code in (400, 422), r.text
        assert r.json()["error"]["code"] == "VALIDATION_ERROR"
        r = _api(admin_client, tokens, "R5", "GET", "/api/products?category=foo")
        assert r.status_code in (400, 422), r.text
        r = _api(admin_client, tokens, "R5", "GET", f"/api/products/{pid}")
        assert r.status_code == 200, r.text
        detail = r.json()
        assert detail["product"]["product_id"] == pid
        assert detail["product"]["lifecycle_stage"] == "L6"
        assert detail["public_visibility"]["publicly_readable"] is True
        assert any(l["document_id"] == doc_id and l["relation_role"] == "PRIMARY" and l["unlinked_at"] is None for l in detail["links"])
        # document list/detail and artifacts
        r = _api(admin_client, tokens, "R5", "GET", "/api/documents")
        assert r.status_code == 200, r.text
        assert any(d["document_id"] == doc_id for d in r.json()["items"])
        r = _api(admin_client, tokens, "R5", "GET", f"/api/documents/{doc_id}/versions/{ver_id}/artifacts")
        assert r.status_code == 200, r.text
        admin_arts = r.json()
        assert len(admin_arts["artifacts"]) >= 6
        assert {a["artifact_type"] for a in admin_arts["artifacts"]} >= {
            "SOURCE_PDF", "PARSE_JSON", "PARSE_PARQUET", "QC_REPORT", "RUN_MANIFEST", "DERIVED_PDF"
        }
        r = _api(admin_client, tokens, "R5", "GET", f"/api/parser-runs?document_id={doc_id}&status=COMPLETED")
        assert r.status_code == 200, r.text
        runs = r.json()
        assert any(x["parser_run_id"] == parser_run_id for x in runs["items"])
        # unauthorized write attempt / missing permission
        r = _api(admin_client, tokens, "R5", "POST", "/api/products", json={"mpn_raw": "NO", "product_label": "NO"})
        assert r.status_code == 403, r.text
        summary["checks"]["admin_queries_pagination_filter_permissions"] = True

        # ---------------- History update: add v2, ensure front current-only / admin history ----------------
        v2_sha = hashlib.sha256(f"LOCAL_PILOT_v2:{suffix}".encode()).hexdigest()
        r = _api(admin_client, tokens, "R2", "POST", f"/api/documents/{doc_id}/versions", json={
            "document_version": "v2",
            "file_sha256": v2_sha,
            "note": "LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION v2 history fixture (not uploaded)",
            "make_valid": True,
            "supersede_previous": True,
        })
        assert r.status_code == 201, r.text
        doc_after_v2 = admin_app.state.store.get_document(doc_id)
        v2 = next(v for v in doc_after_v2.versions if v.document_version == "v2")
        summary["version_id_v2"] = v2.version_id
        assert doc_after_v2.current_version_id == v2.version_id
        v1_after = next(v for v in doc_after_v2.versions if v.version_id == ver_id)
        assert v1_after.version_state.value == "SUPERSEDED"
        # Admin sees both versions (document list carries each document's versions)
        r = _api(admin_client, tokens, "R5", "GET", "/api/documents")
        assert r.status_code == 200, r.text
        admin_doc = next(d for d in r.json()["items"] if d["document_id"] == doc_id)
        assert len(admin_doc["versions"]) == 2
        assert {v["version_id"] for v in admin_doc["versions"]} == {ver_id, v2.version_id}
        # Business API: front current only (v2), admin include_history gets both
        r = biz_client.get(f"/documents/{doc_id}/versions", headers=fh())
        assert r.status_code == 200, r.text
        front_v = r.json()
        assert {v["version_id"] for v in front_v["items"]} == {v2.version_id}
        r = biz_client.get(f"/documents/{doc_id}/versions?include_history=true", headers=fh())
        _assert_error(r, 403, "FORBIDDEN", challenge=False)
        r = biz_client.get(f"/documents/{doc_id}/versions?include_history=true", headers=ah("admin-document"))
        assert r.status_code == 200, r.text
        admin_v = r.json()
        assert {v["version_id"] for v in admin_v["items"]} == {ver_id, v2.version_id}
        # Historical v1 parser run: front 403(b); admin BFF allowed
        r = biz_client.get(f"/parser-runs/{ext_run_id}", headers=fh("front-document"))
        _assert_error(r, 403, "FORBIDDEN", challenge=False)
        r = biz_client.get(f"/parser-runs/{ext_run_id}", headers=ah("admin-document"))
        assert r.status_code == 200, r.text
        r = biz_client.get(f"/parser-runs/{ext_run_id}/artifacts", headers=fh("front-artifact"))
        _assert_error(r, 403, "FORBIDDEN", challenge=False)
        r = biz_client.get(f"/parser-runs/{ext_run_id}/artifacts", headers=ah("admin-artifact"))
        assert r.status_code == 200, r.text
        r = biz_client.get(f"/document-versions/{ver_id}/parser-runs", headers=ah("admin-document"))
        assert r.status_code == 200, r.text
        summary["checks"]["history_admin_only_front_current_only"] = True

        # ---------------- Fail-closed inconsistent current-version pointer ----------------
        # Simulate a corrupt current_version_id pointing at a same-document version
        # that is no longer VALID (composite FK still allows this inconsistent state).
        original_current = doc_after_v2.current_version_id
        with psycopg.connect(admin_url) as conn:
            conn.execute(
                "UPDATE dsbit_admin.documents SET current_version_id = %s WHERE document_id = %s",
                (ver_id, doc_id),
            )
            conn.commit()
        try:
            r = biz_client.get(f"/documents/{doc_id}/versions", headers=fh())
            _assert_error(r, 503, "DEPENDENCY_UNAVAILABLE", challenge=False)
            r = biz_client.get(f"/document-versions/{ver_id}/parser-runs", headers=ah("admin-document"))
            _assert_error(r, 503, "DEPENDENCY_UNAVAILABLE", challenge=False)
            summary["checks"]["broken_current_pointer_fail_closed_503"] = True
        finally:
            with psycopg.connect(admin_url) as conn:
                conn.execute(
                    "UPDATE dsbit_admin.documents SET current_version_id = %s WHERE document_id = %s",
                    (original_current, doc_id),
                )
                conn.commit()
        r = biz_client.get(f"/documents/{doc_id}/versions", headers=fh())
        assert r.status_code == 200, r.text

        # ---------------- Simulated service restart persistence (fresh app/store instances) ----------------
        admin_app2 = build_pilot_admin_app(admin_url, bind_port=8092, storage_root=storage_root)
        admin_client2 = TestClient(admin_app2)
        try:
            tokens2 = {role: _login(admin_client2, role) for role in SEED_USERNAMES}
            r = _api(admin_client2, tokens2, "R5", "GET", f"/api/products/{pid}")
            assert r.status_code == 200, r.text
            assert r.json()["product"]["lifecycle_stage"] == "L6"
            r = _api(admin_client2, tokens2, "R5", "GET", f"/api/parser-runs/{parser_run_id}")
            assert r.status_code == 200, r.text
            assert r.json()["parser_run"]["run_status"] == "COMPLETED"
            d2 = admin_app2.state.store.get_document(doc_id)
            assert len(d2.versions) == 2
            assert any(a.artifact_type == "SOURCE_PDF" for a in admin_app2.state.store.list_artifacts(version_id=ver_id))
        finally:
            admin_client2.close()
        # Fresh Business API app over same DB (new reader/mapping, no in-memory data)
        biz_app2 = build_pilot_business_api_app(settings=_make_business_settings(business_url, audit_dir), tokens=_pilot_tokens(time.time()))
        biz_client2 = TestClient(biz_app2)
        try:
            r = biz_client2.get(f"/products/{pbk}", headers=fh())
            assert r.status_code == 200, r.text
            r = biz_client2.get(f"/documents/{doc_id}/versions", headers=fh())
            assert r.status_code == 200, r.text
            assert {v["version_id"] for v in r.json()["items"]} == {v2.version_id}
            # Historical parser run readable via Admin BFF with same deterministic external id
            r = biz_client2.get(f"/parser-runs/{ext_run_id}", headers=ah("admin-document"))
            assert r.status_code == 200, r.text
            assert r.json()["parser_run_id"] == ext_run_id
            summary["checks"]["fresh_instances_persistence_verified"] = True
        finally:
            biz_client2.close()

        _write_summary(summary)
    finally:
        if biz_client is not None:
            biz_client.close()
        if parser_client is not None:
            parser_client.close()
        admin_client.close()


@pytest.mark.skipif(not _enabled(), reason="DS_PILOT_E2E=1 not set")
def test_local_pilot_failure_tamper_does_not_update_current_pointer(tmp_path: Path):
    admin_url, parser_url, _ = _urls()
    pdf_bytes = _test_pdf().read_bytes()
    pdf_sha = hashlib.sha256(pdf_bytes).hexdigest()
    suffix = uuid.uuid4().hex[:10]
    doc_id = f"DOC-LOCAL-PILOT-NEG-{suffix}"
    storage_root = default_pilot_storage_root()

    admin_app = build_pilot_admin_app(admin_url, bind_port=8092, storage_root=storage_root)
    admin_client = TestClient(admin_app)
    parser_client = None
    try:
        tokens = {role: _login(admin_client, role) for role in ("R2", "R3", "R5", "R1")}
        r = _api(admin_client, tokens, "R2", "POST", "/api/documents", json={
            "document_id": doc_id,
            "title": f"本地试点失败场景测试文档 {suffix}（非生产）",
            "source_type": "DATASHEET_SYNTHETIC",
            "document_version": "v1",
            "file_sha256": pdf_sha,
            "note": "LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION negative/tamper fixture",
            "make_valid": True,
        })
        assert r.status_code == 201, r.text
        ver_id = r.json()["versions"][0]["version_id"]
        r = admin_client.post(
            f"/api/documents/{doc_id}/versions/{ver_id}/source-pdf?filename=LOCAL_PILOT_NEG.pdf",
            content=pdf_bytes,
            headers=_h(tokens, "R2", {"Content-Type": "application/pdf"}),
        )
        assert r.status_code == 201, r.text
        arts = admin_app.state.store.list_artifacts(version_id=ver_id)
        src = next(a for a in arts if a.artifact_type == "SOURCE_PDF")
        stored = storage_root / src.storage_relpath
        orig = stored.read_bytes()
        try:
            stored.write_bytes(orig + b"LOCAL_PILOT_TAMPER")
            parser_app = build_pilot_admin_app(
                parser_url, expected_username=PILOT_PARSER_ROLE, bind_port=8093, storage_root=storage_root
            )
            parser_client = TestClient(parser_app)
            ptokens = {role: _login(parser_client, role) for role in ("R2", "R5")}
            r = _api(parser_client, ptokens, "R2", "POST", f"/api/documents/{doc_id}/versions/{ver_id}/parser-runs", json={
                "requested_mpn": f"LOCAL-PILOT-NEG-{suffix}",
                "note": "LOCAL_PILOT tampered source negative test",
            })
            assert r.status_code == 409, r.text
            assert r.json()["error"]["code"] == "SOURCE_PDF_INTEGRITY_ERROR", r.text
            # No parser run, no artifact, current pointer unchanged after failed start
            assert admin_app.state.store.list_parser_runs(version_id=ver_id) == []
            doc_after = admin_app.state.store.get_document(doc_id)
            v_after = next(v for v in doc_after.versions if v.version_id == ver_id)
            assert v_after.current_parser_run_id is None
            assert v_after.parse_status == "NOT_RUN"
            assert admin_app.state.store.list_artifacts(parser_run_id="__none__") == []
            out = {
                "scope": "LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION",
                "document_id": doc_id,
                "version_id": ver_id,
                "failed_start_http": r.status_code,
                "error_code": r.json()["error"]["code"],
                "current_parser_run_id_unchanged": v_after.current_parser_run_id,
                "parse_status_unchanged": v_after.parse_status,
            }
            p = _summary_output_path()
            if p is not None:
                (p.parent / "pilot_failure_path_summary.json").write_text(
                    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
                )
        finally:
            stored.write_bytes(orig)
    finally:
        if parser_client is not None:
            parser_client.close()
        admin_client.close()
