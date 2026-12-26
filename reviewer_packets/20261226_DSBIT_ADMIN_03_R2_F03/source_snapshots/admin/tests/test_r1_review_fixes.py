"""R1 targeted regression tests for Reviewer findings F-01..F-05 on WO-DSB-ADMIN-03."""

from __future__ import annotations

from fastapi.testclient import TestClient
import pytest

from dsbit_admin.business_api import LocalPublicProjection, validate_public_search_params
from dsbit_admin.config import AdminSettings
from dsbit_admin.errors import ForbiddenError

from conftest import act, advance_to_stage, confirm_identity_for, create_product, link_doc, register_doc


# ---------------- F-01: R4 identity data isolation on product list/detail & filters ----------------


def test_f01_r4_cannot_read_identity_via_product_list_or_detail(h):
    pid = create_product(h, mpn="R4-SECRET-MPN-991", brand="SecretBrandCorp", label="公开测试产品名")
    confirm_identity_for(h, pid)  # identity becomes CONFIRMED, product L3

    # Precondition: R4 /api/identities is 403
    assert h.api("R4", "GET", "/api/identities").status_code == 403

    # R4 product list: 200 but no identity fields or identity strings anywhere in body
    r = h.api("R4", "GET", "/api/products")
    assert r.status_code == 200
    body = r.json()
    assert body["identity_fields_included"] is False
    assert body["total"] == 1
    item = body["items"][0]
    for k in ("mpn_raw", "mpn_norm", "brand_raw", "brand_norm", "identity_state"):
        assert k not in item
    assert item["product_label"] == "公开测试产品名"
    assert "R4-SECRET-MPN-991" not in r.text and "SecretBrandCorp" not in r.text

    # R4 product detail: identity=None, identity_redacted=True, no internal identity fields
    r = h.api("R4", "GET", f"/api/products/{pid}")
    assert r.status_code == 200
    d = r.json()
    assert d["identity"] is None and d["identity_redacted"] is True
    assert "R4-SECRET-MPN-991" not in r.text and "SecretBrandCorp" not in r.text
    assert "confirmed_by" not in r.text and "normalizer_version" not in r.text
    assert all(t["action"] not in ("submit_identity", "identity_confirmed") for t in d["transitions"])
    assert "identity_confirmed_active" not in d["public_visibility"]
    assert "triple_gate_passed" not in d["public_visibility"]
    # R4 still sees product basics, docs and its allowed lifecycle actions (e.g. can still view L1/L3)
    assert d["product"]["lifecycle_stage"] == "L3"
    assert d["product"]["product_label"] == "公开测试产品名"

    # Dashboard aggregate identity counter is also hidden from R4
    dash = h.api("R4", "GET", "/api/dashboard").json()
    assert dash["counts"]["pending_identity_review"] is None

    # Regression: R1/R2/R3/R5 still see full identity data on product endpoints
    for role in ("R1", "R2", "R3", "R5"):
        dl = h.api(role, "GET", "/api/products").json()
        assert dl["identity_fields_included"] is True
        assert dl["items"][0]["mpn_raw"] == "R4-SECRET-MPN-991"
        dd = h.api(role, "GET", f"/api/products/{pid}").json()
        assert dd["identity"]["mpn_raw"] == "R4-SECRET-MPN-991"
        assert dd["identity_redacted"] is False


def test_f01_r4_cannot_probe_mpn_or_brand_via_query_filters(h):
    create_product(h, mpn="ORACLE-MPN-777", brand="OracleBrandX", label="探测目标")
    r_real = h.api("R4", "GET", "/api/products?mpn=ORACLE-MPN-777")
    r_fake = h.api("R4", "GET", "/api/products?mpn=NO-SUCH-MPN-000")
    assert r_real.status_code == 403 and r_fake.status_code == 403
    # Identical fixed FORBIDDEN body apart from request_id (no existence oracle)
    e1 = {k: v for k, v in r_real.json()["error"].items() if k != "request_id"}
    e2 = {k: v for k, v in r_fake.json()["error"].items() if k != "request_id"}
    assert e1 == e2 and e1["code"] == "FORBIDDEN"
    assert h.api("R4", "GET", "/api/products?brand=OracleBrandX").status_code == 403
    # Lifecycle stage filter still works for R4
    assert h.api("R4", "GET", "/api/products?stage=L1").status_code == 200


def test_f01_frontend_respects_missing_identity_permission():
    js_path = __import__("pathlib").Path(__file__).resolve().parents[1] / "src" / "dsbit_admin" / "static" / "app.js"
    js = js_path.read_text(encoding="utf-8")
    assert "identity_fields_included" in js
    assert "canIdentityRead" in js
    assert "identity_redacted" in js or "id ?" in js


# ---------------- F-02: local_test_auth_enabled=False blocks ALL local auth entries ----------------


def test_f02_disabled_local_test_auth_blocks_all_local_entries_and_service_layer():
    from dsbit_admin.app import create_admin_app

    app = create_admin_app(AdminSettings(local_test_auth_enabled=False))
    c = TestClient(app)

    # 1. Test users list -> 403
    assert c.get("/api/auth/local/test-users").status_code == 403

    # 2. Local login -> 403 even with correct username and without password; no token issued
    r1 = c.post("/api/auth/local-login", json={"username": "prod_mgr"})
    r2 = c.post("/api/auth/local-login", json={"username": "prod_mgr", "test_password": "wrong"})
    assert r1.status_code == 403 and r2.status_code == 403
    assert "access_token" not in r1.text and "access_token" not in r2.text

    # Disabled login must NOT mutate failure counters or lock accounts (gate before lookup)
    user = app.state.store.get_user_by_username("prod_mgr")
    assert user.failed_login_count == 0 and user.locked_until is None

    # 3. Simulate OIDC code -> 403
    r3 = c.post("/api/auth/local/simulate-oidc-code", json={"username": "prod_mgr", "state": "1234567890abcdef"})
    assert r3.status_code == 403

    # 4. Direct service-layer call also refuses (not only route)
    with pytest.raises(ForbiddenError):
        app.state.auth.login_local_test("prod_mgr", None, "REQ-DIRECT")

    # 5. Outstanding authorization code cannot be exchanged after switch turned off
    app_on = create_admin_app(AdminSettings(local_test_auth_enabled=True))
    u = app_on.state.store.get_user_by_username("prod_mgr")
    code = app_on.state.auth.oidc.issue_code(u, "state-abcdef123456")
    app_on.state.settings.local_test_auth_enabled = False
    cb = TestClient(app_on).post("/api/auth/oidc/callback", json={"code": code, "state": "state-abcdef123456"})
    assert cb.status_code in (401, 403) and "access_token" not in cb.text


def test_f02_default_enabled_local_login_still_works(h):
    assert h.client.post("/api/auth/local-login", json={"username": "prod_mgr"}).status_code == 200
    # Flipping setting off at runtime immediately disables login too
    h.app.state.settings.local_test_auth_enabled = False
    assert h.client.post("/api/auth/local-login", json={"username": "viewer"}).status_code == 403
    h.app.state.settings.local_test_auth_enabled = True


# ---------------- F-03: request_change_review (L6->L4) projection failure consistency ----------------


def test_f03_change_review_projection_failure_mismatch_and_retry_success(make_harness):
    proj = LocalPublicProjection()
    h = make_harness(projection=proj)
    pid = create_product(h, mpn="CR-MPN-1", brand="TI")
    advance_to_stage(h, pid, "L6", doc_id="DOC-CR-1")
    assert proj.contains_public(pid) is True
    assert h.api("R5", "GET", f"/api/products/{pid}").json()["product"]["last_publication_sync"] == "SYNCED"

    # Fault injection: removal effect for request_change_review fails
    proj.fail_actions.add("request_change_review")
    r = act(h, "R2", pid, "request_change_review", reason="已发布内容需要修改重审")
    assert r.status_code == 200  # same failure contract as publish/pause/revoke
    d = r.json()
    # Internal request recorded as L4, NEVER marked SYNCED, explicit MISMATCH
    assert d["product"]["lifecycle_stage"] == "L4"
    assert d["product"]["last_publication_sync"] == "MISMATCH"
    assert d["public_visibility"]["last_publication_sync"] == "MISMATCH"
    # Fail-safe fallback removed local projection entry (since 'pause' action is not faulted)
    assert proj.contains_public(pid) is False
    assert d["public_visibility"]["present_in_local_public_projection"] is False

    # Reconciliation task created in FAILED status, of type CHANGE_REVIEW_EFFECT
    tasks = h.api("R4", "GET", "/api/reconciliation").json()["items"]
    cr_tasks = [t for t in tasks if t["product_id"] == pid and t["task_type"] == "CHANGE_REVIEW_EFFECT"]
    assert len(cr_tasks) == 1 and cr_tasks[0]["status"] == "FAILED"
    tid = cr_tasks[0]["task_id"]

    # Retry while removal fault still active -> stays FAILED + MISMATCH (never SYNCED)
    # Also inject pause failure to simulate persistent outage
    proj.fail_actions.add("pause")
    r_retry1 = h.api("R4", "POST", f"/api/reconciliation/{tid}/resolve", {"resolution": "retry", "reason": "故障未恢复重试", "confirm": True})
    assert r_retry1.status_code == 200 and r_retry1.json()["status"] == "FAILED"
    assert h.api("R5", "GET", f"/api/products/{pid}").json()["product"]["last_publication_sync"] == "MISMATCH"

    # Clear fault -> retry succeeds -> task SUCCESS and SYNCED and projection not containing item
    proj.fail_actions.clear()
    r_retry2 = h.api("R4", "POST", f"/api/reconciliation/{tid}/resolve", {"resolution": "retry", "reason": "上游恢复后重试", "confirm": True})
    assert r_retry2.status_code == 200 and r_retry2.json()["status"] == "SUCCESS"
    d_after = h.api("R5", "GET", f"/api/products/{pid}").json()
    assert d_after["product"]["last_publication_sync"] == "SYNCED"
    assert proj.contains_public(pid) is False


def test_f03_change_review_total_outage_keeps_mismatch_and_blocks_public_reads(make_harness):
    proj = LocalPublicProjection()
    h = make_harness(projection=proj)
    pid = create_product(h, mpn="CR-MPN-2", brand="TI")
    advance_to_stage(h, pid, "L6", doc_id="DOC-CR-2")
    assert proj.get_public(pid) is not None

    # Both request_change_review and fallback pause fail -> physical residual remains, but public reads are blocked
    proj.fail_actions.update({"request_change_review", "pause"})
    r = act(h, "R2", pid, "request_change_review", reason="双重故障测试")
    assert r.status_code == 200
    d = r.json()
    assert d["product"]["lifecycle_stage"] == "L4"
    assert d["product"]["last_publication_sync"] == "MISMATCH"  # never falsely SYNCED
    assert d["public_visibility"]["present_in_local_public_projection"] is True  # physical residual truthfully reported
    assert d["public_visibility"]["publicly_readable"] is False
    # Public search & public detail reads must NOT serve the residual item
    assert proj.get_public(pid) is None
    assert proj.search_public(None, None) == []
    sp = h.client.get("/api/business-api/search-preview", params={"q": "CR-MPN-2"}, headers=h.h("R5"))
    assert sp.status_code == 200 and sp.json()["local_public_projection_items"] == []
    assert h.api("R4", "GET", "/api/reconciliation").json()["mismatches"]  # visible as actionable mismatch

    # Only non-R4 roles cannot resolve
    tasks = h.api("R4", "GET", "/api/reconciliation").json()["items"]
    tid = next(t["task_id"] for t in tasks if t["task_type"] == "CHANGE_REVIEW_EFFECT")
    assert h.api("R2", "POST", f"/api/reconciliation/{tid}/resolve", {"resolution": "retry", "reason": "x", "confirm": True}).status_code == 403

    # Normal request_change_review without fault works and removes projection + SYNCED
    proj2 = LocalPublicProjection()
    h2 = make_harness(projection=proj2)
    pid2 = create_product(h2, mpn="CR-MPN-3", brand="TI")
    advance_to_stage(h2, pid2, "L6", doc_id="DOC-CR-3")
    r_ok = act(h2, "R2", pid2, "request_change_review", reason="正常变更重审")
    assert r_ok.status_code == 200
    assert r_ok.json()["product"]["lifecycle_stage"] == "L4"
    assert r_ok.json()["product"]["last_publication_sync"] == "SYNCED"
    assert proj2.contains_public(pid2) is False


@pytest.mark.parametrize(
    "action,role,extra_kwargs,target_stage",
    [
        ("request_change_review", "R2", {}, "L4"),
        ("pause", "R4", {}, "L7"),
        ("revoke", "R4", {"withdrawal_kind": "OPERATOR_HOLD"}, "L8"),
    ],
)
def test_f03_double_fault_blocks_public_search_and_detail_for_nonpublic_stages(
    make_harness, action, role, extra_kwargs, target_stage
):
    proj = LocalPublicProjection()
    h = make_harness(projection=proj)
    mpn = f"DF-{target_stage}-MPN"
    pid = create_product(h, mpn=mpn, brand="TI")
    advance_to_stage(h, pid, "L6", doc_id=f"DOC-{target_stage}")
    # A second unaffected published product proves we block only ineligible rows, not public search itself.
    pid_ok = create_product(h, mpn="KEEP-PUB-OK", brand="TI")
    advance_to_stage(h, pid_ok, "L6", doc_id=f"DOC-OK-{target_stage}")
    assert proj.get_public(pid) is not None and proj.get_public(pid_ok) is not None

    # Double fault: both primary removal action and fallback pause fail.
    proj.fail_actions.update({action, "pause"})
    r = act(h, role, pid, action, reason="双故障公开读取拦截验证", **extra_kwargs)
    assert r.status_code == 200
    assert r.json()["product"]["lifecycle_stage"] == target_stage
    assert r.json()["product"]["last_publication_sync"] == "MISMATCH"

    # Physical residual truthfully reported (never pretend removal succeeded)...
    assert proj.contains_public(pid) is True
    detail = h.api("R5", "GET", f"/api/products/{pid}").json()
    assert detail["public_visibility"]["present_in_local_public_projection"] is True
    assert detail["public_visibility"]["publicly_readable"] is False
    # R4 detail also carries truthful flags without identity fields
    vis4 = h.api("R4", "GET", f"/api/products/{pid}").json()["public_visibility"]
    assert vis4["present_in_local_public_projection"] is True and vis4["publicly_readable"] is False

    # ...while public search AND public detail queries never return the residual item.
    assert proj.get_public(pid) is None
    assert [r_["product_id"] for r_ in proj.search_public(None, None)] == [pid_ok]
    for params in ({"q": mpn}, {"q": mpn, "brand": "TI"}):
        sp = h.client.get("/api/business-api/search-preview", params=params, headers=h.h("R5"))
        assert sp.status_code == 200 and sp.json()["local_public_projection_items"] == []
        assert sp.json()["public_read_guard"] == "L6_AND_LAST_PUBLICATION_SYNCED_AND_TRIPLE_GATE"
    sp_ok = h.client.get("/api/business-api/search-preview", params={"q": "KEEP-PUB-OK"}, headers=h.h("R5"))
    assert [i["product_id"] for i in sp_ok.json()["local_public_projection_items"]] == [pid_ok]

    # Reconciliation task exists and stays FAILED on retry while outage persists.
    tasks = h.api("R4", "GET", "/api/reconciliation").json()
    assert any(t["product_id"] == pid and t["status"] == "FAILED" for t in tasks["mismatches"])
    tid = next(t["task_id"] for t in tasks["items"] if t["product_id"] == pid and t["status"] == "FAILED")
    r_rt = h.api("R4", "POST", f"/api/reconciliation/{tid}/resolve", {"resolution": "retry", "reason": "故障持续重试", "confirm": True})
    assert r_rt.status_code == 200 and r_rt.json()["status"] == "FAILED"
    assert proj.get_public(pid) is None

    # manual_resolved alone must NOT clear MISMATCH or make product publicly readable again.
    r_mr = h.api("R4", "POST", f"/api/reconciliation/{tid}/resolve", {"resolution": "manual_resolved", "reason": "线下核查中未确认上游撤下", "confirm": True})
    assert r_mr.status_code == 200 and r_mr.json()["status"] == "MANUAL_RESOLVED"
    d_mr = h.api("R5", "GET", f"/api/products/{pid}").json()["product"]
    assert d_mr["last_publication_sync"] == "MISMATCH"
    assert proj.get_public(pid) is None
    sp_mr = h.client.get("/api/business-api/search-preview", params={"q": mpn}, headers=h.h("R5"))
    assert sp_mr.json()["local_public_projection_items"] == []

    # Outage resolved: retry succeeds and sync returns to SYNCED, yet non-L6 stage still blocks public reads.
    proj.fail_actions.clear()
    r_ok = h.api("R4", "POST", f"/api/reconciliation/{tid}/resolve", {"resolution": "retry", "reason": "上游恢复重试", "confirm": True})
    assert r_ok.status_code == 200 and r_ok.json()["status"] == "SUCCESS"
    d_fin = h.api("R5", "GET", f"/api/products/{pid}").json()
    assert d_fin["product"]["last_publication_sync"] == "SYNCED"
    assert proj.contains_public(pid) is False
    assert d_fin["public_visibility"]["publicly_readable"] is False
    assert proj.get_public(pid) is None


def test_f03_l6_mismatch_without_stage_change_is_not_publicly_readable(make_harness):
    proj = LocalPublicProjection()
    h = make_harness(projection=proj)
    pid = create_product(h, mpn="L6-MISMATCH-MPN", brand="TI")
    advance_to_stage(h, pid, "L6", doc_id="DOC-L6MM")
    assert proj.get_public(pid) is not None

    # Simulate document withdrawal re-evaluation failing so stage stays L6, sync becomes MISMATCH, item stays in raw projection.
    proj.fail_actions.add("doc_visibility_reevaluation")
    doc = h.api("R2", "GET", "/api/documents").json()["items"]
    target = next(d for d in doc if d["document_id"] == "DOC-L6MM")
    vid = target["versions"][0]["version_id"]
    r = h.api("R2", "POST", f"/api/documents/DOC-L6MM/versions/{vid}/state", {"target_state": "WITHDRAWN", "reason": "文档撤回模拟投影同步失败"})
    assert r.status_code == 200 and pid in r.json()["re_evaluated_product_ids"]

    detail = h.api("R5", "GET", f"/api/products/{pid}").json()
    assert detail["product"]["lifecycle_stage"] == "L6"
    assert detail["product"]["last_publication_sync"] == "MISMATCH"
    assert detail["public_visibility"]["present_in_local_public_projection"] is True
    assert detail["public_visibility"]["publicly_readable"] is False

    assert proj.get_public(pid) is None
    assert proj.search_public(None, None) == []
    sp = h.client.get("/api/business-api/search-preview", params={"q": "L6-MISMATCH-MPN"}, headers=h.h("R5"))
    assert sp.json()["local_public_projection_items"] == []


# ---------------- F-04: document validity follows current_version_id ----------------


def test_f04_has_valid_doc_checks_current_version_not_historical_versions(h):
    pid = create_product(h, mpn="DOC-CUR-1", brand="TI")
    confirm_identity_for(h, pid)

    # v1 VALID
    doc = register_doc(h, "DOC-CUR", make_valid=True, version="v1")
    assert doc["current_version_id"] == doc["versions"][0]["version_id"]
    link_doc(h, pid, "DOC-CUR")

    # v2 added as REGISTERED (not VALID, supersede_previous=False) -> current_version_id moves to v2
    r = h.api("R2", "POST", "/api/documents/DOC-CUR/versions", {
        "document_version": "v2",
        "file_sha256": "f" * 64,
        "make_valid": False,
        "supersede_previous": False,
    })
    assert r.status_code == 201
    body = r.json()
    v2 = next(v for v in body["versions"] if v["document_version"] == "v2")
    assert body["current_version_id"] == v2["version_id"]
    # v1 is still VALID in history, but current is v2 REGISTERED -> completeness must FAIL now
    r_sub = act(h, "R2", pid, "submit_review")
    assert r_sub.status_code == 409 and r_sub.json()["error"]["code"] == "REQUIRED_DOCUMENT_MISSING"

    # Promote v2 to VALID -> current version is VALID -> submit_review succeeds
    h.api("R2", "POST", f"/api/documents/DOC-CUR/versions/{v2['version_id']}/state", {"target_state": "VALID"})
    assert act(h, "R2", pid, "submit_review").status_code == 200

    # Reject back to L3, add v3 VALID -> current becomes v3 VALID -> passes again
    assert act(h, "R3", pid, "review_reject", reason="补新版测试", confirm=True).status_code == 200
    r = h.api("R2", "POST", "/api/documents/DOC-CUR/versions", {
        "document_version": "v3", "file_sha256": "e" * 64, "make_valid": True, "supersede_previous": False,
    })
    assert r.status_code == 201 and r.json()["current_version_id"] != v2["version_id"]
    assert act(h, "R2", pid, "submit_review").status_code == 200


# ---------------- F-05: reject duplicate q / brand / limit / cursor parameters ----------------


@pytest.mark.parametrize("qs", [
    "q=ONE&q=TWO",
    "q=ONE&q=ONE",
    "q=ONE&limit=5&limit=10",
    "q=ONE&cursor=abc&cursor=def",
    "q=ONE&brand=TI&brand=TI",
])
def test_f05_duplicate_query_parameters_rejected(h, qs):
    r = h.client.get(f"/api/business-api/search-preview?{qs}", headers=h.h("R5"))
    assert r.status_code == 422, (qs, r.status_code, r.text)
    assert r.json()["error"]["code"] == "VALIDATION_ERROR"


def test_f05_pure_function_validator_also_rejects_list_values():
    with pytest.raises(Exception):
        validate_public_search_params({"q": ["ONE", "TWO"]})
    with pytest.raises(Exception):
        validate_public_search_params({"q": "ONE", "limit": ["5", "10"]})
    ok = validate_public_search_params({"q": "ONE", "limit": "20", "cursor": "opaqueToken!123"})
    assert ok.mpn == "ONE" and ok.limit == 20 and ok.cursor == "opaqueToken!123"
