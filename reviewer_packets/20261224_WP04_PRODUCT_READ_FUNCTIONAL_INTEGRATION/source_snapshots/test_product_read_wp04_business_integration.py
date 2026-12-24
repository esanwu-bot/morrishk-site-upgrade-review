"""WP-04 local synthetic business integration runner pytest wrapper."""

from __future__ import annotations

from pathlib import Path

from tools.wp04_business_integration import run


def test_wp04_business_integration_runner_all_checks_pass(tmp_path: Path) -> None:
    result = run(tmp_path)
    assert result["all_pass"] is True
    assert result["execution_scope"] == "LOCAL_SYNTHETIC_LOOPBACK_ONLY"
    assert len(result["mapping_cases"]) == 8
    assert all(item["pass"] for item in result["mapping_cases"])
    assert len(result["business_cases"]) == 15
    assert all(item["pass"] for item in result["business_cases"])
    assert len(result["client_checks"]) == 6
    assert all(item["pass"] for item in result["client_checks"])
    assert result["boundary_info"]["auth_no_repo_probe"]["pass"] is True
    assert (
        result["boundary_info"]["db_unavailable"]["probe_connections_after_request"]
        == 1
    )
    assert result["boundary_info"]["jwks_unavailable"]["probe_connections"] == 0
    assert result["boundary_info"]["audit_write_failure"]["pass"] is True
    assert result["readonly_evidence"]["rows_unchanged"] is True
    assert result["readonly_evidence"]["write_probe_pass"] is True
    assert result["audit_evidence"]["allowed_keys_only"] is True
    assert result["audit_evidence"]["no_secret_values"] is True
    assert (tmp_path / "wp04_results.json").is_file()
    assert (tmp_path / "wp04_business_audit.jsonl").is_file()
    assert (tmp_path / "wp04_readonly_snapshot.json").is_file()