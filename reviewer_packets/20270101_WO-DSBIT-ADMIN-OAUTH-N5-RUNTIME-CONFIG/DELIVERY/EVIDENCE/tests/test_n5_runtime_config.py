"""N5 runtime config tests: fake/in-memory stores only, no PG, no network server, no real secrets."""
from __future__ import annotations

import importlib.util
import json
import urllib.parse
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from dsbit_admin.admin_oidc import OidcTokenClient
from dsbit_admin.app import create_admin_app
from dsbit_admin.audit import InMemoryAuditSink
from dsbit_admin.config import AdminSettings, OidcClientConfig
from dsbit_admin.errors import AdminError
from dsbit_admin.models import AdminUser
from dsbit_admin.pilot_db import PILOT_ADMIN_ROLE, PILOT_DATABASE_NAME
from dsbit_admin.pilot_runtime import (
    DEFAULT_PILOT_ADMIN_PORT,
    LOCAL_TEST_AUTH_SIMULATION_ONLY,
    REAL_OIDC_DEFAULT_PORT,
    REAL_OIDC_PKCE_MFA,
    build_pilot_admin_app,
    build_pilot_admin_settings,
    default_pilot_storage_root,
    parse_pilot_flag,
)
from dsbit_admin.store import InMemoryAdminStore

LOCAL_ISSUER = "http://127.0.0.1:8081/realms/dsbit-business-api-local"
PILOT_DB_URL = f"postgresql://{PILOT_ADMIN_ROLE}@127.0.0.1:5432/{PILOT_DATABASE_NAME}"


class RecordingStore(InMemoryAdminStore):
    def __init__(self) -> None:
        super().__init__()
        self.create_calls: list[AdminUser] = []

    def create_user(self, user: AdminUser, *args, **kwargs):
        self.create_calls.append(user)
        return super().create_user(user, *args, **kwargs)


@pytest.fixture
def fake_pilot_pg(monkeypatch):
    stores: list[RecordingStore] = []

    class FakePilotDb:
        def __init__(self, url, *, expected_username=None):
            self.url = url
            self.expected_username = expected_username

    def make_store(_db):
        s = RecordingStore()
        stores.append(s)
        return s

    import dsbit_admin.pilot_runtime as pr

    monkeypatch.setattr(pr, "PilotPostgresDatabase", FakePilotDb)
    monkeypatch.setattr(pr, "PostgresAdminStore", make_store)
    monkeypatch.setattr(pr, "PostgresAuditSink", lambda _db: InMemoryAuditSink())
    return stores


def _real_env(**extra: str) -> dict[str, str]:
    env = {
        "DS_PILOT_LOCAL_TEST_AUTH_ENABLED": "false",
        "DS_PILOT_OIDC_ISSUER": LOCAL_ISSUER,
        "DS_PILOT_OIDC_CLIENT_ID": "dsbit-admin-login",
        "DS_PILOT_OIDC_REDIRECT_URI": "http://127.0.0.1:8090/api/auth/oidc/callback",
        "DS_PILOT_OIDC_CLIENT_SECRET_FILE": r"E:\fake-secrets\dsbit-admin-login.secret",
    }
    env.update(extra)
    return env


def test_default_simulated_settings_backward_compatible(tmp_path):
    s = build_pilot_admin_settings(storage_root=default_pilot_storage_root())
    assert s.local_test_auth_enabled is True
    assert s.bind_host == "127.0.0.1"
    assert s.bind_port == DEFAULT_PILOT_ADMIN_PORT == 8092
    assert s.oidc == OidcClientConfig()
    assert s.oidc.client_secret_file is None


@pytest.mark.parametrize("raw,expected", [
    ("true", True), ("TRUE", True), ("1", True), ("yes", True),
    ("false", False), ("False", False), ("0", False), ("no", False),
])
def test_parse_pilot_flag_valid(raw, expected):
    assert parse_pilot_flag(raw, True) is expected


def test_parse_pilot_flag_blank_and_invalid():
    assert parse_pilot_flag(None, True) is True
    assert parse_pilot_flag("  ", True) is True
    with pytest.raises(ValueError):
        parse_pilot_flag("sometimes", True)


def test_real_oidc_settings_reads_env_fields(tmp_path):
    s = build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env=_real_env())
    assert s.local_test_auth_enabled is False
    assert s.bind_port == REAL_OIDC_DEFAULT_PORT == 8090
    assert s.oidc.issuer == LOCAL_ISSUER
    assert s.oidc.client_id == "dsbit-admin-login"
    assert s.oidc.redirect_uri == "http://127.0.0.1:8090/api/auth/oidc/callback"
    assert s.oidc.client_secret_file == r"E:\fake-secrets\dsbit-admin-login.secret"
    assert s.oidc.mfa_acr_values == ("2",)

    with pytest.raises(ValueError):
        build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env=_real_env(DS_PILOT_ADMIN_PORT="8095"))
    s2 = build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env=_real_env(DS_PILOT_ADMIN_PORT="8090"))
    assert s2.bind_port == 8090


def test_reads_os_environ_when_env_not_passed(tmp_path, monkeypatch):
    monkeypatch.setenv("DS_PILOT_LOCAL_TEST_AUTH_ENABLED", "false")
    monkeypatch.setenv("DS_PILOT_OIDC_ISSUER", LOCAL_ISSUER)
    monkeypatch.setenv("DS_PILOT_OIDC_CLIENT_ID", "dsbit-admin-login")
    s = build_pilot_admin_settings(storage_root=default_pilot_storage_root())
    assert s.local_test_auth_enabled is False
    assert s.oidc.issuer == LOCAL_ISSUER and s.oidc.client_id == "dsbit-admin-login"


def test_build_pilot_admin_app_real_mode_skips_seed_and_sets_mode(tmp_path, fake_pilot_pg):
    app = build_pilot_admin_app(
        PILOT_DB_URL, storage_root=default_pilot_storage_root(), env=_real_env()
    )
    assert app.state.pilot_auth_mode == REAL_OIDC_PKCE_MFA
    store = fake_pilot_pg[-1]
    assert store.create_calls == []
    assert store.list_users() == []


def test_build_pilot_admin_app_simulated_mode_keeps_seed_and_mode(tmp_path, fake_pilot_pg):
    app = build_pilot_admin_app(
        PILOT_DB_URL, storage_root=default_pilot_storage_root(), env={}
    )
    assert app.state.pilot_auth_mode == LOCAL_TEST_AUTH_SIMULATION_ONLY
    store = fake_pilot_pg[-1]
    assert store.create_calls, "simulated pilot keeps default seed behavior"
    assert store.get_user("SEED-PROD_MGR") is not None


def test_create_admin_app_seed_test_users_parameter(tmp_path):
    st_default = InMemoryAdminStore()
    create_admin_app(AdminSettings(artifact_storage_root=str(default_pilot_storage_root())), store=st_default)
    assert st_default.get_user("SEED-PROD_MGR") is not None

    st_no_seed = RecordingStore()
    create_admin_app(AdminSettings(artifact_storage_root=str(default_pilot_storage_root())), store=st_no_seed, seed_test_users=False)
    assert st_no_seed.create_calls == []
    assert st_no_seed.list_users() == []


def test_g9_real_mode_blocks_simulated_and_serves_oidc_start(tmp_path):
    s = build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env=_real_env())
    app = create_admin_app(s, seed_test_users=False)
    client = TestClient(app, follow_redirects=False)

    assert client.get("/api/auth/local/test-users").status_code == 403
    assert client.post("/api/auth/local-login", json={"username": "prod_mgr", "test_password": "whatever"}).status_code == 403
    assert client.post("/api/auth/local/simulate-oidc-code", json={"username": "prod_mgr", "state": "s" * 12}).status_code == 403
    assert client.get("/api/auth/oidc/login-url").status_code == 403
    assert client.post("/api/auth/oidc/callback", json={"code": "c" * 12, "state": "s" * 12}).status_code == 403

    r = client.get("/api/auth/oidc/start")
    assert r.status_code == 302
    assert r.headers.get("cache-control") == "no-store"
    loc = r.headers["location"]
    u = urllib.parse.urlsplit(loc)
    assert loc.startswith(LOCAL_ISSUER + "/protocol/openid-connect/auth?")
    qs = urllib.parse.parse_qs(u.query)
    assert qs["client_id"] == ["dsbit-admin-login"]
    assert qs["redirect_uri"] == ["http://127.0.0.1:8090/api/auth/oidc/callback"]
    assert qs["code_challenge_method"] == ["S256"] and qs["code_challenge"]
    claims_req = json.loads(qs["claims"][0])
    assert claims_req["id_token"]["acr"] == {"essential": True, "values": ["2"]}


def test_g9_simulated_mode_blocks_real_oidc_and_allows_local(tmp_path):
    s = build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env={})
    app = create_admin_app(s)
    client = TestClient(app, follow_redirects=False)
    assert client.get("/api/auth/local/test-users").status_code == 200
    assert client.get("/api/auth/oidc/start").status_code == 403
    assert client.get("/api/auth/oidc/login-url").status_code == 200


def test_real_oidc_login_end_to_end_with_non_seed_user_id_and_zero_user_creation(tmp_path):
    s = build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env=_real_env())
    store = RecordingStore()
    store.create_user(AdminUser(user_id="PG-USER-0001", username="prod_mgr", display_name="Prod Mgr", roles=["R2"]))
    creates_before_build = len(store.create_calls)

    app = create_admin_app(s, store=store, seed_test_users=False)
    assert len(store.create_calls) == creates_before_build

    svc = app.state.oidc_login_service
    svc.token_client = SimpleNamespace(exchange_code=lambda code, cv: {"id_token": "stub-id-token"})
    svc.verifier = SimpleNamespace(
        verify=lambda token, expected_nonce=None: {
            "sub": "kc-sub-1",
            "dsbit_admin_user_id": "PG-USER-0001",
            "acr": "2",
            "nonce": expected_nonce,
        }
    )
    client = TestClient(app, follow_redirects=False)
    r_start = client.get("/api/auth/oidc/start")
    qs = urllib.parse.parse_qs(urllib.parse.urlsplit(r_start.headers["location"]).query)
    state = qs["state"][0]

    r_cb = client.get(f"/api/auth/oidc/callback?code=code-12345678&state={urllib.parse.quote(state)}")
    assert r_cb.status_code == 302
    assert r_cb.headers.get("cache-control") == "no-store"
    assert "set-cookie" not in {k.lower() for k in r_cb.headers.keys()}
    loc = r_cb.headers["location"]
    assert loc.startswith("http://127.0.0.1:8090/#login_ticket=")
    assert "?" not in urllib.parse.urlsplit(loc).fragment
    frag = urllib.parse.urlsplit(loc).fragment
    ticket = urllib.parse.parse_qs(frag)["login_ticket"][0]

    r_ex = client.post("/api/auth/session/exchange", json={"ticket": ticket})
    assert r_ex.status_code == 200
    assert r_ex.headers.get("cache-control") == "no-store"
    token = r_ex.json()["access_token"]

    r_me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r_me.status_code == 200
    me = r_me.json()
    assert me["username"] == "prod_mgr" and me["user_id"] == "PG-USER-0001"
    assert "R2" in me["roles"]

    assert client.post("/api/auth/session/exchange", json={"ticket": ticket}).status_code == 401
    assert client.get(f"/api/auth/oidc/callback?code=code-12345678&state={urllib.parse.quote(state)}").status_code == 401
    assert len(store.create_calls) == creates_before_build, "login must never create users"


@pytest.mark.parametrize("bad_issuer", [
    "http://localhost:8081/realms/dsbit-business-api-local",
    "http://127.0.0.1:8080/realms/dsbit-business-api-local",
    "http://192.168.1.20:8081/realms/dsbit-business-api-local",
])
def test_invalid_issuer_rejected_at_app_build(tmp_path, bad_issuer):
    s = build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env=_real_env(DS_PILOT_OIDC_ISSUER=bad_issuer))
    with pytest.raises(ValueError):
        create_admin_app(s, seed_test_users=False)


def test_missing_client_secret_lazy_503_without_network_or_secret_leak(tmp_path):
    calls: list[str] = []

    def handler(request):
        calls.append(str(request.url))
        return httpx.Response(200, json={})

    token_url = LOCAL_ISSUER + "/protocol/openid-connect/token"
    client = OidcTokenClient(token_url=token_url, client_id="dsbit-admin-login", redirect_uri="http://127.0.0.1:8090/api/auth/oidc/callback", client_secret_file=None, transport=httpx.MockTransport(handler))
    with pytest.raises(AdminError) as exc1:
        client.exchange_code("c" * 12, "v" * 48)
    assert exc1.value.status_code == 503 and calls == []

    missing_path = tmp_path / "absent-secret-file.txt"
    client2 = OidcTokenClient(token_url=token_url, client_id="dsbit-admin-login", redirect_uri="http://127.0.0.1:8090/api/auth/oidc/callback", client_secret_file=str(missing_path), transport=httpx.MockTransport(handler))
    with pytest.raises(AdminError) as exc2:
        client2.exchange_code("c" * 12, "v" * 48)
    assert exc2.value.status_code == 503 and str(missing_path) not in str(exc2.value) and calls == []

    # Full app flow: builds fine without secret, callback returns 503 and creates no session/ticket.
    s = build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env=_real_env(DS_PILOT_OIDC_CLIENT_SECRET_FILE=""))
    s = s.model_copy(update={"oidc": s.oidc.model_copy(update={"client_secret_file": None})})
    app = create_admin_app(s, seed_test_users=False)
    store: InMemoryAdminStore = app.state.store
    store.create_user(AdminUser(user_id="PG-USER-0001", username="prod_mgr", display_name="Prod Mgr", roles=["R2"]))
    svc = app.state.oidc_login_service
    svc.verifier = SimpleNamespace(verify=lambda token, expected_nonce=None: pytest.fail("verifier must not be called without secret"))
    tc = TestClient(app, follow_redirects=False)
    r0 = tc.get("/api/auth/oidc/start")
    state = urllib.parse.parse_qs(urllib.parse.urlsplit(r0.headers["location"]).query)["state"][0]
    r_cb = tc.get(f"/api/auth/oidc/callback?code=code-12345678&state={urllib.parse.quote(state)}")
    assert r_cb.status_code == 503
    assert "set-cookie" not in {k.lower() for k in r_cb.headers.keys()}


def _load_run_pilot_admin_module():
    script = Path(__file__).resolve().parents[1] / "run_pilot_admin.py"
    spec = importlib.util.spec_from_file_location("dsbit_run_pilot_admin_n5_test", script)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_run_pilot_admin_port_resolution_and_dynamic_banner():
    mod = _load_run_pilot_admin_module()
    assert mod.resolve_bind_port({}) == 8092
    assert mod.resolve_bind_port({"DS_PILOT_LOCAL_TEST_AUTH_ENABLED": "false"}) == 8090
    assert mod.resolve_bind_port({"DS_PILOT_LOCAL_TEST_AUTH_ENABLED": "true"}) == 8092
    assert mod.resolve_bind_port({"DS_PILOT_LOCAL_TEST_AUTH_ENABLED": "false", "DS_PILOT_ADMIN_PORT": "8094"}) == 8094

    sim_line = mod.auth_boundary_banner_line(LOCAL_TEST_AUTH_SIMULATION_ONLY)
    assert "本地测试身份模拟（LOCAL_TEST_IDENTITY_SIMULATION_ONLY，非真实 OIDC）" in sim_line
    real_line = mod.auth_boundary_banner_line(REAL_OIDC_PKCE_MFA)
    assert "真实 Keycloak OIDC" in real_line and REAL_OIDC_PKCE_MFA in real_line and "非真实 OIDC" not in real_line


@pytest.mark.parametrize("override", [
    {},  # only flag false, no issuer / client id at all
    {"DS_PILOT_OIDC_CLIENT_ID": "dsbit-admin-login"},  # missing issuer
    {"DS_PILOT_OIDC_ISSUER": LOCAL_ISSUER},  # missing client_id
    {"DS_PILOT_OIDC_ISSUER": "", "DS_PILOT_OIDC_CLIENT_ID": "dsbit-admin-login"},
    {"DS_PILOT_OIDC_ISSUER": "   ", "DS_PILOT_OIDC_CLIENT_ID": "dsbit-admin-login"},
    {"DS_PILOT_OIDC_ISSUER": LOCAL_ISSUER, "DS_PILOT_OIDC_CLIENT_ID": ""},
    {"DS_PILOT_OIDC_ISSUER": LOCAL_ISSUER, "DS_PILOT_OIDC_CLIENT_ID": "   "},
])
def test_r1_real_mode_rejects_missing_issuer_or_client_id(override):
    env = {"DS_PILOT_LOCAL_TEST_AUTH_ENABLED": "false", **override}
    with pytest.raises(ValueError):
        build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env=env)


@pytest.mark.parametrize("call_kwargs,env_extra", [
    ({"bind_port": 8095}, {}),
    ({"bind_port": 8092}, {}),
    ({}, {"DS_PILOT_ADMIN_PORT": "8095"}),
    ({}, {"DS_PILOT_ADMIN_PORT": "8092"}),
    ({"bind_port": 8095}, {"DS_PILOT_ADMIN_PORT": "8090"}),
])
def test_r1_real_mode_rejects_non_8090_port_in_settings(call_kwargs, env_extra):
    env = _real_env(**env_extra)
    with pytest.raises(ValueError):
        build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env=env, **call_kwargs)


def test_r1_real_mode_non_8090_app_build_fails_before_store_creation(fake_pilot_pg):
    with pytest.raises(ValueError):
        build_pilot_admin_app(
            PILOT_DB_URL,
            env=_real_env(DS_PILOT_ADMIN_PORT="8095"),
        )
    assert fake_pilot_pg == [], "non-8090 must fail in settings stage before store creation"


def test_r1_real_mode_default_and_explicit_8090_and_lazy_secret_allowed():
    s_default = build_pilot_admin_settings(
        storage_root=default_pilot_storage_root(), env=_real_env(DS_PILOT_OIDC_CLIENT_SECRET_FILE="")
    )
    assert s_default.bind_port == 8090
    assert s_default.oidc.redirect_uri == "http://127.0.0.1:8090/api/auth/oidc/callback"
    assert s_default.oidc.client_secret_file is None

    s_explicit = build_pilot_admin_settings(
        bind_port=8090,
        storage_root=default_pilot_storage_root(),
        env=_real_env(DS_PILOT_OIDC_ISSUER=LOCAL_ISSUER, DS_PILOT_OIDC_CLIENT_ID="dsbit-admin-login", DS_PILOT_OIDC_REDIRECT_URI=""),
    )
    assert s_explicit.bind_port == 8090
    assert s_explicit.oidc.issuer == LOCAL_ISSUER and s_explicit.oidc.client_id == "dsbit-admin-login"


def test_r1_simulated_mode_keeps_port_override_and_placeholder_defaults():
    s_env_port = build_pilot_admin_settings(storage_root=default_pilot_storage_root(), env={"DS_PILOT_ADMIN_PORT": "8095"})
    assert s_env_port.local_test_auth_enabled is True and s_env_port.bind_port == 8095

    s_arg_port = build_pilot_admin_settings(bind_port=8093, storage_root=default_pilot_storage_root(), env={})
    assert s_arg_port.local_test_auth_enabled is True and s_arg_port.bind_port == 8093
    assert s_arg_port.oidc == OidcClientConfig()


@pytest.mark.parametrize("env_port", ["8095", "8092", "abc"])
def test_r2_real_rejects_non_8090_env_even_when_bind_port_8090(env_port):
    # Exact direction flagged by Owner review: explicit bind_port=8090 must not mask non-8090 env
    with pytest.raises(ValueError):
        build_pilot_admin_settings(
            bind_port=8090,
            storage_root=default_pilot_storage_root(),
            env=_real_env(DS_PILOT_ADMIN_PORT=env_port),
        )


def test_r2_both_explicit_8090_ok_and_simulated_bind_port_priority_preserved():
    s_real = build_pilot_admin_settings(
        bind_port=8090,
        storage_root=default_pilot_storage_root(),
        env=_real_env(DS_PILOT_ADMIN_PORT="8090"),
    )
    assert s_real.local_test_auth_enabled is False and s_real.bind_port == 8090

    s_sim = build_pilot_admin_settings(
        bind_port=8090,
        storage_root=default_pilot_storage_root(),
        env={"DS_PILOT_ADMIN_PORT": "8095"},
    )
    assert s_sim.local_test_auth_enabled is True and s_sim.bind_port == 8090
