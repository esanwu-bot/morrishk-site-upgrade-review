"""Playwright browser UI smoke against the live local-pilot Admin service.

Scope: local loopback Admin only (default http://127.0.0.1:8092).  No cloud
server, production credential or customer data.  Uses the Admin local test
identity simulation, which is explicitly not real OIDC/Keycloak.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright


def main() -> int:
    base = os.environ.get("DS_PILOT_ADMIN_URL", "http://127.0.0.1:8092").rstrip("/")
    target = json.loads(os.environ["DS_PILOT_SMOKE_TARGET"])
    pid = target["product_id"]
    mpn = target.get("mpn", "")
    doc_id = target["document_id"]
    ver_v1 = target["version_id_v1"]
    run_id = target["parser_run_id"]
    shots_dir = Path(os.environ.get("DS_PILOT_UI_SHOTS_DIR", "."))
    shots_dir.mkdir(parents=True, exist_ok=True)
    output = Path(os.environ.get("DS_PILOT_UI_OUTPUT", shots_dir / "ui_smoke_summary.json"))

    result: dict = {"base_url": base, "checks": {}, "screenshots": []}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(base + "/", wait_until="networkidle")
        page.wait_for_selector('button[data-login="prod_mgr"]', timeout=15000)
        login_html = page.locator("#login-view").inner_text()
        assert "本地生产试点环境" in login_html or "环境" in login_html
        result["checks"]["login_page_loaded"] = True

        page.click('button[data-login="prod_mgr"]')
        page.wait_for_selector("#app-view:not(.hidden)", timeout=15000)
        body_text = page.locator("body").inner_text()
        assert "本地生产试点环境" in body_text
        assert "本地合成测试数据" in body_text
        result["checks"]["env_label_visible"] = True

        # Products page + filter + detail
        page.click('#sidenav button:has-text("产品主档")')
        page.wait_for_selector("h2.page-title:has-text('产品主档')", timeout=15000)
        page.wait_for_selector(f"#prod-list table", timeout=15000)
        if mpn:
            page.fill("#flt-mpn", mpn)
            page.click("#btn-filter")
            page.wait_for_timeout(500)
        prod_text = page.locator("#prod-list").inner_text()
        assert pid in prod_text, prod_text[:500]
        assert "L6" in prod_text
        assert "SYNCED" in prod_text
        page.click(f'#prod-list button[data-detail="{pid}"]')
        page.wait_for_selector("#prod-detail:not(:empty)", timeout=15000)
        page.wait_for_function(
            "() => document.querySelector('#prod-detail') && document.querySelector('#prod-detail').innerText.includes('公开查询实际可读')",
            timeout=15000,
        )
        detail_text = page.locator("#prod-detail").inner_text()
        assert "公开查询实际可读" in detail_text and "true" in detail_text
        page.screenshot(path=str(shots_dir / "admin_ui_products.png"), full_page=True)
        result["screenshots"].append("admin_ui_products.png")
        result["checks"]["products_filter_detail_visible"] = True

        # Documents and versions
        page.click('#sidenav button:has-text("文档与版本")')
        page.wait_for_selector("h2.page-title:has-text('文档版本与可用状态')", timeout=15000)
        page.wait_for_function(
            f"() => document.body.innerText.includes('{doc_id}')", timeout=15000
        )
        docs_text = page.locator("#page-body").inner_text()
        assert doc_id in docs_text and "v1" in docs_text and "v2" in docs_text
        result["checks"]["documents_versions_visible"] = True

        # Artifacts page: select canonical v1 and verify six classes + run id
        page.click('#sidenav button:has-text("PDF 产物追溯")')
        page.wait_for_selector("h2.page-title:has-text('PDF 产物追溯')", timeout=15000)
        option_value = f"{doc_id}@@{ver_v1}"
        page.wait_for_selector("#art-select", timeout=15000)
        page.select_option("#art-select", option_value)
        page.wait_for_function(
            f"() => document.querySelector('#page-body').innerText.includes('{run_id}')"
            " && document.querySelector('#page-body').innerText.includes('SOURCE_PDF')"
            " && document.querySelector('#page-body').innerText.includes('DERIVED_PDF')",
            timeout=20000,
        )
        art_text = page.locator("#page-body").inner_text()
        for t in ("SOURCE_PDF", "PARSE_JSON", "PARSE_PARQUET", "QC_REPORT", "RUN_MANIFEST", "DERIVED_PDF"):
            assert t in art_text, t
        assert "PASS_WITH_WARNINGS" in art_text
        # click a verify button and confirm backend verification enables UI without crash
        verify_btn = page.locator("button[data-verify-art]").first
        verify_btn.click()
        page.wait_for_timeout(800)
        page.screenshot(path=str(shots_dir / "admin_ui_artifacts.png"), full_page=True)
        result["screenshots"].append("admin_ui_artifacts.png")
        result["checks"]["artifacts_six_types_and_run_visible"] = True

        # Parser runs page
        page.click('#sidenav button:has-text("解析任务与审核")')
        page.wait_for_selector("h2.page-title:has-text('解析任务与人工审核')", timeout=15000)
        page.wait_for_selector("#pr-version-select", timeout=15000)
        page.select_option("#pr-version-select", f"{doc_id}@@{ver_v1}")
        page.wait_for_function(
            f"() => document.body.innerText.includes('{run_id}')", timeout=60000
        )
        run_text = page.locator("#page-body").inner_text()
        assert "COMPLETED" in run_text and "PASS_WITH_WARNINGS" in run_text
        page.screenshot(path=str(shots_dir / "admin_ui_parser_runs.png"), full_page=True)
        result["screenshots"].append("admin_ui_parser_runs.png")
        result["checks"]["parser_runs_page_visible"] = True

        # Reload / refresh: backend-persisted data still visible after re-login if needed
        page.reload(wait_until="networkidle")
        page.wait_for_timeout(500)
        if not page.locator("#app-view").is_visible():
            page.click('button[data-login="prod_mgr"]')
            page.wait_for_selector("#app-view:not(.hidden)", timeout=15000)
        page.click('#sidenav button:has-text("产品主档")')
        page.wait_for_selector("#prod-list table", timeout=15000)
        assert pid in page.locator("#prod-list").inner_text()
        result["checks"]["reload_persistence_visible"] = True

        # Viewer role: read-only UI (no create draft control), documents/artifacts still readable
        if page.locator("#btn-logout").count() > 0:
            page.click("#btn-logout")
        page.wait_for_selector('button[data-login="viewer"]', timeout=15000)
        page.click('button[data-login="viewer"]')
        page.wait_for_selector("#app-view:not(.hidden)", timeout=15000)
        page.click('#sidenav button:has-text("产品主档")')
        page.wait_for_selector("h2.page-title:has-text('产品主档')", timeout=15000)
        assert page.locator("#btn-create-prod").count() == 0
        page.click('#sidenav button:has-text("文档与版本")')
        page.wait_for_selector("h2.page-title:has-text('文档版本与可用状态')", timeout=15000)
        assert doc_id in page.locator("#page-body").inner_text()
        result["checks"]["viewer_readonly_ui"] = True

        browser.close()

    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "checks": result["checks"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
