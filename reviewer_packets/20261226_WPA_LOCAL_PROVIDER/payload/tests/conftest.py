"""Pytest configuration: force network block and load real candidate OpenAPI."""

import hashlib
import json
import os
from pathlib import Path
import socket
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in (ROOT / "src", ROOT / "tests"):
    if str(sub) not in sys.path:
        sys.path.insert(0, str(sub))

DEFAULT_OPENAPI_PATH = (
    r"E:\workspace\.scratch\morrishk-dsbit-admin-planning-01-review"
    r"\12_dsbit_business_api_integration_design\contract\openapi.candidate.v1.json"
)
EXPECTED_OPENAPI_SHA256 = "fdeec48ecf44439776e61245ca7b98fc94f7ce0d481a7c9aea639900f1e71023"


@pytest.fixture(autouse=True)
def forbid_network(monkeypatch):
    """Fail immediately on any socket-level network access during any test."""

    def _blocked(*args, **kwargs):
        raise AssertionError("FORBIDDEN: network access attempted in local-only Provider tests")

    monkeypatch.setattr(socket, "socket", _blocked)
    monkeypatch.setattr(socket, "create_connection", _blocked)
    monkeypatch.setattr(socket, "getaddrinfo", _blocked)


@pytest.fixture(scope="session")
def openapi_path() -> str:
    return os.environ.get("CANDIDATE_OPENAPI_PATH", DEFAULT_OPENAPI_PATH)


@pytest.fixture(scope="session")
def openapi_spec(openapi_path: str) -> dict:
    raw = Path(openapi_path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == EXPECTED_OPENAPI_SHA256, (
        f"Candidate OpenAPI SHA-256 mismatch: {digest} != {EXPECTED_OPENAPI_SHA256}"
    )
    spec = json.loads(raw.decode("utf-8"))
    assert spec["info"]["version"] == "1.0.0-candidate"
    assert "NOT A FROZEN CONTRACT" in spec["info"]["summary"]
    return spec


@pytest.fixture
def check_schema(openapi_spec):
    from schema_validator import assert_valid_schema

    def _check(instance, schema_name: str) -> None:
        assert_valid_schema(instance, schema_name, openapi_spec)

    return _check
