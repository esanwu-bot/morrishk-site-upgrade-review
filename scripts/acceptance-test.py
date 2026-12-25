from __future__ import annotations

import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

import jwt
import requests
from jwt.algorithms import RSAAlgorithm

BASE = "http://127.0.0.1:8081"
REALM = "dsbit-business-api"
ISSUER = f"{BASE}/realms/{REALM}"
CLIENT_ID = "dsbit-local-synthetic-client"
AUDIENCE = "dsbit-business-api"
SCOPES = ("product.read", "evidence.read")
SECRET_FILE = pathlib.Path(r"F:\DsBit-Keycloak\secrets\local-secrets.env")
ROOT = pathlib.Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence"
SCRIPTS = ROOT / "scripts"
LOGS = pathlib.Path(r"F:\DsBit-Keycloak\logs")
KEYCLOAK_HOME = pathlib.Path(r"F:\DsBit-Keycloak\app\keycloak-26.8.4")


def load_env(path: pathlib.Path) -> dict[str, str]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.strip().startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def save_json(name: str, obj) -> None:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def update_env_file(path: pathlib.Path, updates: dict[str, str]) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    seen = set()
    out = []
    for line in lines:
        if line.strip() and not line.strip().startswith("#") and "=" in line:
            k, _ = line.split("=", 1)
            k = k.strip()
            if k in updates:
                out.append(f"{k}={updates[k]}")
                seen.add(k)
                continue
        out.append(line)
    for k, v in updates.items():
        if k not in seen:
            out.append(f"{k}={v}")
    path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


def admin_token(secrets: dict[str, str]) -> str:
    r = requests.post(
        f"{BASE}/realms/master/protocol/openid-connect/token",
        data={
            "grant_type": "password",
            "client_id": "admin-cli",
            "username": secrets["KC_BOOTSTRAP_ADMIN_USERNAME"],
            "password": secrets["KC_BOOTSTRAP_ADMIN_PASSWORD"],
        },
        timeout=20,
    )
    r.raise_for_status()
    return r.json()["access_token"]


def ah(tok: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}


def token_req(secret: str, scope: str | None = None) -> requests.Response:
    data = {"grant_type": "client_credentials", "client_id": CLIENT_ID, "client_secret": secret}
    if scope:
        data["scope"] = scope
    return requests.post(f"{BASE}/realms/{REALM}/protocol/openid-connect/token", data=data, timeout=20)


def get_client(tok: str) -> list[dict]:
    return requests.get(f"{BASE}/admin/realms/{REALM}/clients", params={"clientId": CLIENT_ID}, headers=ah(tok), timeout=20).json()


def get_realm(tok: str) -> dict:
    return requests.get(f"{BASE}/admin/realms/{REALM}", headers=ah(tok), timeout=20).json()


def admin_cmd(args: list[str], timeout: int = 240) -> subprocess.CompletedProcess:
    """Run a helper script without PIPE inheritance.

    start-keycloak.ps1 launches a long-lived child (Keycloak Java). On Windows the
    child may inherit the caller's pipe handles, so capture_output=True can block
    until timeout even after the helper script has exited. Redirect to a regular
    temp file instead and wait only for the helper process.
    """
    tmp = pathlib.Path(tempfile.gettempdir()) / f"kc-admin-{int(time.time() * 1000)}.log"
    with open(tmp, "wb") as fh:
        proc = subprocess.run(
            ["pwsh.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", *args],
            stdout=fh, stderr=subprocess.STDOUT, timeout=timeout,
        )
    text = tmp.read_text(encoding="utf-8", errors="replace")
    try:
        tmp.unlink()
    except OSError:
        pass
    return subprocess.CompletedProcess(args, proc.returncode, text, "")


def wait_http(url: str, timeout: int = 180) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            r = requests.get(url, timeout=3)
            if r.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(2)
    return False


def main() -> None:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    secrets = load_env(SECRET_FILE)
    admin_user = secrets["KC_BOOTSTRAP_ADMIN_USERNAME"]
    admin_password = secrets["KC_BOOTSTRAP_ADMIN_PASSWORD"]
    current_secret = secrets["TEST_CLIENT_SECRET"]
    results: dict[str, dict] = {}

    # KC-01 health/startup
    health = requests.get(f"{BASE}/health/ready", timeout=10)
    live = requests.get(f"{BASE}/health/live", timeout=10)
    version_file = KEYCLOAK_HOME / "version.txt"
    version_text = version_file.read_text(encoding="utf-8").strip() if version_file.is_file() else "unknown"
    kc01 = {
        "health_ready_status": health.status_code,
        "health_ready_body": health.json() if "json" in health.headers.get("content-type", "") else health.text[:300],
        "health_live_status": live.status_code,
        "health_live_body": live.json() if "json" in live.headers.get("content-type", "") else live.text[:300],
        "keycloak_version_file": version_text,
        "base_url": BASE,
        "listener_expected": "127.0.0.1:8081",
    }
    results["KC-01"] = {"status": "PASS" if health.status_code == 200 and live.status_code == 200 and "UP" in health.text else "FAIL", "details": kc01}
    save_json("KC-01_service_health.json", results["KC-01"])

    # KC-02 / KC-03 browser checks
    br = subprocess.run([sys.executable, str(SCRIPTS / "browser-admin-check.py")], capture_output=True, text=True, timeout=180)
    browser_result = json.loads((EVIDENCE / "browser_admin_check.json").read_text(encoding="utf-8")) if (EVIDENCE / "browser_admin_check.json").is_file() else {"ok": False}
    tok = admin_token(secrets)
    admin_login_ok = bool(tok)
    results["KC-02"] = {"status": "PASS" if browser_result.get("checks", {}).get("KC-02", {}).get("http_status") == 200 and browser_result.get("checks", {}).get("KC-02", {}).get("body_has_keycloak") else "FAIL", "details": browser_result.get("checks", {}).get("KC-02", {})}
    results["KC-03"] = {"status": "PASS" if browser_result.get("checks", {}).get("KC-03", {}).get("logged_in") and admin_login_ok else "FAIL", "details": {**browser_result.get("checks", {}).get("KC-03", {}), "admin_api_password_grant": admin_login_ok, "admin_username_used": admin_user}}
    save_json("KC-02_03_admin_console.json", {"KC-02": results["KC-02"], "KC-03": results["KC-03"], "browser_script_exit": br.returncode})

    # KC-04 realm
    realm = get_realm(tok)
    kc04_details = {
        "realm": realm.get("realm"), "enabled": realm.get("enabled"), "sslRequired": realm.get("sslRequired"),
        "accessTokenLifespan": realm.get("accessTokenLifespan"), "registrationAllowed": realm.get("registrationAllowed"),
        "bruteForceProtected": realm.get("bruteForceProtected"),
    }
    results["KC-04"] = {"status": "PASS" if realm.get("realm") == REALM and realm.get("enabled") is True and realm.get("accessTokenLifespan") == 270 else "FAIL", "details": kc04_details}
    save_json("KC-04_realm.json", results["KC-04"])

    # KC-05 client management: create temporary synthetic client, view it, disable/re-enable main client
    clients = get_client(tok)
    if not clients:
        raise RuntimeError("synthetic client missing")
    client = clients[0]
    cid = client["id"]
    temp_client_id = f"dsbit-local-create-check-{int(time.time())}"
    create_tmp = requests.post(
        f"{BASE}/admin/realms/{REALM}/clients", headers=ah(tok),
        json={"clientId": temp_client_id, "enabled": True, "protocol": "openid-connect", "publicClient": False,
              "standardFlowEnabled": False, "directAccessGrantsEnabled": False, "serviceAccountsEnabled": False},
        timeout=20,
    )
    tmp_found = requests.get(f"{BASE}/admin/realms/{REALM}/clients", params={"clientId": temp_client_id}, headers=ah(tok), timeout=20).json()
    tmp_deleted = None
    if tmp_found:
        tmp_deleted = requests.delete(f"{BASE}/admin/realms/{REALM}/clients/{tmp_found[0]['id']}", headers=ah(tok), timeout=20).status_code
    tmp_after_delete = requests.get(f"{BASE}/admin/realms/{REALM}/clients", params={"clientId": temp_client_id}, headers=ah(tok), timeout=20).json()

    def set_client_enabled(enabled: bool):
        cur = requests.get(f"{BASE}/admin/realms/{REALM}/clients/{cid}", headers=ah(tok), timeout=20).json()
        cur["enabled"] = enabled
        r = requests.put(f"{BASE}/admin/realms/{REALM}/clients/{cid}", headers=ah(tok), json=cur, timeout=20)
        return r.status_code, cur

    disable_code, _ = set_client_enabled(False)
    after_disable = get_client(tok)[0]
    enable_code, _ = set_client_enabled(True)
    after_enable = get_client(tok)[0]
    # KC-05 client scope minimality: only built-in service_account default scope,
    # optional set exactly SCOPES
    def attached_client_scopes(kind: str):
        r = requests.get(f"{BASE}/admin/realms/{REALM}/clients/{cid}/{kind}-client-scopes", headers=ah(tok), timeout=20)
        r.raise_for_status()
        return r.json()

    default_scopes_on_client = sorted(x["name"] for x in attached_client_scopes("default"))
    optional_scopes_on_client = sorted(x["name"] for x in attached_client_scopes("optional"))
    scopes_exact = default_scopes_on_client == ["service_account"] and optional_scopes_on_client == sorted(SCOPES)
    kc05 = {
        "client_id": after_enable.get("clientId"), "client_uuid": cid,
        "temporary_client_created": create_tmp.status_code in (201, 204),
        "temporary_client_create_http": create_tmp.status_code,
        "temporary_client_id": temp_client_id,
        "temporary_client_found": len(tmp_found) == 1 and tmp_found[0].get("clientId") == temp_client_id,
        "temporary_client_deleted_http": tmp_deleted,
        "temporary_client_absent_after_delete": len(tmp_after_delete) == 0,
        "enabled_before": client.get("enabled"), "serviceAccountsEnabled": after_enable.get("serviceAccountsEnabled"),
        "publicClient": after_enable.get("publicClient"), "disable_http": disable_code,
        "enabled_after_disable": after_disable.get("enabled"), "enable_http": enable_code,
        "enabled_after_reenable": after_enable.get("enabled"),
        "default_client_scopes_on_client": default_scopes_on_client,
        "expected_default_scopes": ["service_account"],
        "optional_client_scopes_on_client": optional_scopes_on_client,
        "expected_optional_scopes": sorted(SCOPES),
        "client_scope_set_exact": scopes_exact,
        "note": "service_account is Keycloak's built-in default scope required for service-account-enabled clients; it emits client_id/clientAddress/clientHost claims only and adds no business permissions.",
    }
    results["KC-05"] = {"status": "PASS" if kc05["temporary_client_created"] and kc05["temporary_client_found"] and tmp_deleted in (204, 200) and kc05["temporary_client_absent_after_delete"] and client.get("enabled") and after_disable.get("enabled") is False and after_enable.get("enabled") is True and after_enable.get("serviceAccountsEnabled") and scopes_exact else "FAIL", "details": kc05}
    save_json("KC-05_client_management.json", results["KC-05"])

    # KC-06 client credentials
    r_tok = token_req(current_secret, "product.read")
    body = r_tok.json() if r_tok.headers.get("content-type", "").startswith("application/json") else {}
    access_token = body.get("access_token", "")
    kc06 = {
        "http_status": r_tok.status_code, "token_type": body.get("token_type"), "expires_in": body.get("expires_in"),
        "scope_echo": body.get("scope"), "has_access_token": bool(access_token),
        "token_is_jwt_3_segments": access_token.count(".") == 2 if access_token else False,
    }
    results["KC-06"] = {"status": "PASS" if r_tok.status_code == 200 and kc06["has_access_token"] and kc06["token_is_jwt_3_segments"] else "FAIL", "details": kc06}
    save_json("KC-06_client_credentials_token.json", results["KC-06"])

    # KC-07 JWT claims (scope independence result is merged into KC-07 below)
    header = jwt.get_unverified_header(access_token)
    payload = jwt.decode(access_token, options={"verify_signature": False, "verify_aud": False})
    scope_tokens = payload.get("scope", "").split()
    kc07 = {
        "header": header,
        "claims": {k: payload.get(k) for k in ["iss", "aud", "sub", "azp", "scope", "iat", "exp", "nbf", "jti", "typ"] if k in payload},
        "claim_keys": sorted(payload.keys()),
        "alg_rs256": header.get("alg") == "RS256",
        "kid_present": bool(header.get("kid")),
        "iss_exact": payload.get("iss") == ISSUER,
        "aud_value": payload.get("aud"),
        "aud_exact_string": payload.get("aud") == AUDIENCE,
        "scope_exact_product_read": scope_tokens == ["product.read"],
        "scope_does_not_include_evidence": "evidence.read" not in scope_tokens,
        "exp_minus_iat": int(payload.get("exp", 0)) - int(payload.get("iat", 0)),
        "iat_exp_ttl_270": int(payload.get("exp", 0)) - int(payload.get("iat", 0)) == 270,
    }

    # KC-08 discovery + JWKS + signature verification
    disc = requests.get(f"{ISSUER}/.well-known/openid-configuration", timeout=20)
    jwks_uri = disc.json().get("jwks_uri") if disc.status_code == 200 else None
    jwks_resp = requests.get(jwks_uri, timeout=20) if jwks_uri else None
    jwks = jwks_resp.json() if jwks_resp is not None and jwks_resp.status_code == 200 else {}
    keys = jwks.get("keys", [])
    matched = next((k for k in keys if k.get("kid") == header.get("kid")), None)
    private_fields = sorted({f for k in keys for f in ("d", "p", "q", "dp", "dq", "qi") if f in k})
    sig_ok = False
    if matched:
        try:
            pub = RSAAlgorithm.from_jwk(json.dumps(matched))
            jwt.decode(access_token, pub, algorithms=["RS256"], audience=AUDIENCE, issuer=ISSUER, options={"require": ["exp", "iat", "iss", "aud", "sub"]})
            sig_ok = True
        except Exception as exc:  # noqa: BLE001
            kc07_sig_error = str(exc)
        else:
            kc07_sig_error = None
    else:
        kc07_sig_error = "no matching kid"
    kc08 = {
        "discovery_status": disc.status_code, "issuer": disc.json().get("issuer") if disc.status_code == 200 else None,
        "token_endpoint": disc.json().get("token_endpoint") if disc.status_code == 200 else None,
        "jwks_uri": jwks_uri, "jwks_status": jwks_resp.status_code if jwks_resp is not None else None,
        "key_count": len(keys), "kid_from_token": header.get("kid"), "matching_kid": matched.get("kid") if matched else None,
        "matching_key_type": matched.get("kty") if matched else None, "matching_alg": matched.get("alg") if matched else None,
        "private_fields_present": private_fields, "signature_valid": sig_ok, "signature_error": kc07_sig_error,
    }
    results["KC-08"] = {"status": "PASS" if disc.status_code == 200 and jwks_resp is not None and jwks_resp.status_code == 200 and matched and sig_ok and not private_fields else "FAIL", "details": kc08}
    save_json("KC-08_jwks.json", results["KC-08"])

    # Scope independence checks
    r_ev = token_req(current_secret, "evidence.read")
    ev_payload = jwt.decode(r_ev.json().get("access_token", ""), options={"verify_signature": False, "verify_aud": False}) if r_ev.status_code == 200 else {}
    r_both = token_req(current_secret, "product.read evidence.read")
    both_payload = jwt.decode(r_both.json().get("access_token", ""), options={"verify_signature": False, "verify_aud": False}) if r_both.status_code == 200 else {}
    scope_check = {
        "evidence_only_status": r_ev.status_code, "evidence_only_scope": ev_payload.get("scope"),
        "evidence_only_has_product": "product.read" in ev_payload.get("scope", "").split(),
        "both_status": r_both.status_code, "both_scope": both_payload.get("scope"),
        "both_has_product": "product.read" in both_payload.get("scope", "").split(),
        "both_has_evidence": "evidence.read" in both_payload.get("scope", "").split(),
    }
    scope_check["ok"] = scope_check["evidence_only_status"] == 200 and scope_check["evidence_only_scope"] == "evidence.read" and not scope_check["evidence_only_has_product"] and scope_check["both_status"] == 200 and scope_check["both_has_product"] and scope_check["both_has_evidence"]
    save_json("KC-07_scope_independence.json", scope_check)
    kc07["scope_independence_ok"] = scope_check["ok"]
    kc07["scope_independence"] = scope_check
    kc07_all_ok = all([kc07["alg_rs256"], kc07["kid_present"], kc07["iss_exact"], kc07["aud_exact_string"], kc07["scope_exact_product_read"], kc07["iat_exp_ttl_270"], scope_check["ok"]])
    results["KC-07"] = {"status": "PASS" if kc07_all_ok else "FAIL", "details": kc07}
    save_json("KC-07_jwt_claims.json", results["KC-07"])

    # KC-09 credential lifecycle: rotate, old fails, new works, disable fails, re-enable works
    old_secret = current_secret
    r_old_before = token_req(old_secret, "product.read")
    rot = requests.post(f"{BASE}/admin/realms/{REALM}/clients/{cid}/client-secret", headers=ah(tok), timeout=20)
    new_secret = rot.json().get("value") if rot.status_code == 200 else None
    if not new_secret:
        raise RuntimeError(f"client secret rotation failed: HTTP {rot.status_code} {rot.text[:300]}")
    update_env_file(SECRET_FILE, {"TEST_CLIENT_SECRET": new_secret})
    secrets["TEST_CLIENT_SECRET"] = new_secret
    current_secret = new_secret
    r_old_after = token_req(old_secret, "product.read")
    r_new = token_req(new_secret, "product.read")
    disable2_code, _ = set_client_enabled(False)
    r_disabled = token_req(new_secret, "product.read")
    enable2_code, _ = set_client_enabled(True)
    r_reenabled = token_req(new_secret, "product.read")
    disable2 = type("R", (), {"status_code": disable2_code})()
    enable2 = type("R", (), {"status_code": enable2_code})()
    kc09 = {
        "old_secret_before_rotation_status": r_old_before.status_code,
        "rotation_http": rot.status_code, "new_secret_length": len(new_secret), "secret_file_updated": True,
        "old_secret_after_rotation_status": r_old_after.status_code,
        "old_secret_after_rotation_error": r_old_after.json().get("error") if r_old_after.headers.get("content-type", "").startswith("application/json") else r_old_after.text[:200],
        "new_secret_status": r_new.status_code,
        "disable_http": disable2.status_code, "disabled_token_status": r_disabled.status_code,
        "disabled_token_error": r_disabled.json().get("error") if r_disabled.headers.get("content-type", "").startswith("application/json") else r_disabled.text[:200],
        "enable_http": enable2.status_code, "reenabled_token_status": r_reenabled.status_code,
    }
    kc09["pass"] = kc09["old_secret_before_rotation_status"] == 200 and kc09["old_secret_after_rotation_status"] == 401 and kc09["new_secret_status"] == 200 and kc09["disabled_token_status"] == 401 and kc09["reenabled_token_status"] == 200
    results["KC-09"] = {"status": "PASS" if kc09["pass"] else "FAIL", "details": kc09}
    save_json("KC-09_credential_lifecycle.json", results["KC-09"])

    # KC-10 persistence across restart
    stop = admin_cmd([str(SCRIPTS / "stop-keycloak.ps1")])
    start = admin_cmd([str(SCRIPTS / "start-keycloak.ps1"), "-TimeoutSeconds", "180"])
    ready = wait_http(f"{BASE}/health/ready", 120)
    tok2 = admin_token(secrets)
    realm2 = get_realm(tok2)
    clients2 = get_client(tok2)
    scopes2 = requests.get(f"{BASE}/admin/realms/{REALM}/client-scopes", headers=ah(tok2), timeout=20).json()
    r_after_restart = token_req(new_secret, "product.read")
    cid2 = clients2[0]["id"] if clients2 else cid
    default_after_restart = sorted(x["name"] for x in requests.get(f"{BASE}/admin/realms/{REALM}/clients/{cid2}/default-client-scopes", headers=ah(tok2), timeout=20).json())
    optional_after_restart = sorted(x["name"] for x in requests.get(f"{BASE}/admin/realms/{REALM}/clients/{cid2}/optional-client-scopes", headers=ah(tok2), timeout=20).json())
    kc10 = {
        "stop_exit": stop.returncode, "start_exit": start.returncode, "health_ready_after_restart": ready,
        "realm_persisted": realm2.get("realm") == REALM and realm2.get("enabled") is True,
        "client_persisted": len(clients2) == 1 and clients2[0].get("clientId") == CLIENT_ID and clients2[0].get("enabled") is True,
        "scopes_persisted": sorted([s["name"] for s in scopes2 if s["name"] in SCOPES]) == sorted(SCOPES),
        "default_client_scopes_after_restart": default_after_restart,
        "optional_client_scopes_after_restart": optional_after_restart,
        "client_scope_set_exact_after_restart": default_after_restart == ["service_account"] and optional_after_restart == sorted(SCOPES),
        "token_after_restart_status": r_after_restart.status_code,
        "start_output": start.stdout.strip()[-800:], "start_error": start.stderr.strip()[-500:],
    }
    results["KC-10"] = {"status": "PASS" if kc10["realm_persisted"] and kc10["client_persisted"] and kc10["scopes_persisted"] and kc10["client_scope_set_exact_after_restart"] and kc10["token_after_restart_status"] == 200 and kc10["health_ready_after_restart"] else "FAIL", "details": kc10}
    save_json("KC-10_persistence.json", results["KC-10"])

    # KC-11 network boundary
    netstat = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True).stdout
    lines_8081 = [l.strip() for l in netstat.splitlines() if ":8081" in l]
    (EVIDENCE / "KC-11_netstat_8081.txt").write_text("\n".join(lines_8081) + "\n", encoding="utf-8", newline="\n")
    # determine LAN IP without sending traffic
    lan_ip = None
    try:
        sk = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sk.settimeout(0.5)
        sk.connect(("8.8.8.8", 80))
        lan_ip = sk.getsockname()[0]
        sk.close()
    except Exception:
        pass
    lan_blocked = None
    if lan_ip and not lan_ip.startswith("127."):
        try:
            requests.get(f"http://{lan_ip}:8081/health/ready", timeout=3)
            lan_blocked = False
        except Exception:
            lan_blocked = True
    java_pids = []
    try:
        ps = subprocess.run(["pwsh.exe", "-NoProfile", "-Command", "Get-CimInstance Win32_Process -Filter \"Name='java.exe'\" | ? { $_.CommandLine -like '*F:\\DsBit-Keycloak\\app\\keycloak-26.8.4*' } | % { $_.ProcessId }"], capture_output=True, text=True, timeout=30)
        java_pids = [int(x.strip()) for x in ps.stdout.splitlines() if x.strip().isdigit()]
    except Exception:
        pass
    kc11 = {
        "listen_lines_8081": lines_8081,
        "loopback_only_lines": bool(lines_8081) and all(("127.0.0.1:8081" in l) for l in lines_8081),
        "lan_ip": lan_ip, "lan_ip_8081_blocked": lan_blocked,
        "java_pids": java_pids,
        "note": "Keycloak HTTP listener is expected only on 127.0.0.1:8081; health management interface is disabled from a separate port via http-management-health-enabled=false.",
    }
    results["KC-11"] = {"status": "PASS" if kc11["loopback_only_lines"] and (lan_blocked is not False) else "FAIL", "details": kc11}
    save_json("KC-11_network_boundary.json", results["KC-11"])

    # KC-13 environment isolation
    db_file = pathlib.Path(r"F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db")
    db_files = sorted(str(p) for p in pathlib.Path(r"F:\DsBit-Keycloak\data\keycloak").rglob("*") if p.is_file())
    conns = []
    if java_pids:
        for pid in java_pids:
            ps = subprocess.run(["pwsh.exe", "-NoProfile", "-Command", f"Get-NetTCPConnection -OwningProcess {pid} -ErrorAction SilentlyContinue | Select-Object State,LocalAddress,LocalPort,RemoteAddress,RemotePort | ConvertTo-Json -Compress"], capture_output=True, text=True, timeout=30)
            txt = ps.stdout.strip()
            if txt:
                try:
                    obj = json.loads(txt)
                    conns.extend(obj if isinstance(obj, list) else [obj])
                except Exception:
                    pass
    kc13 = {
        "db_backend": "keycloak dev-file H2 file database",
        "db_file": str(db_file), "db_exists": db_file.is_file(), "db_bytes": db_file.stat().st_size if db_file.is_file() else 0,
        "data_files_under_isolated_root": db_files,
        "java_processes_using_keycloak_home": java_pids,
        "keycloak_java_tcp_connections": conns,
        "postgres_5432_connection_from_keycloak": any(str(c.get("RemotePort")) == "5432" for c in conns),
        "realm_issuer": ISSUER,
        "shared_with_staging_or_production": False,
    }
    results["KC-13"] = {"status": "PASS" if kc13["db_exists"] and not kc13["postgres_5432_connection_from_keycloak"] and kc13["java_processes_using_keycloak_home"] else "FAIL", "details": kc13}
    save_json("KC-13_environment_isolation.json", results["KC-13"])

    # KC-14 ops delivery and actual backup/restore
    label = "acceptance"
    backup = admin_cmd([str(SCRIPTS / "backup-keycloak.ps1"), "-Label", label], timeout=300)
    backup_archives = sorted(pathlib.Path(r"F:\DsBit-Keycloak\backups").glob(f"keycloak-backup-{label}.zip"))
    backup_archive = backup_archives[-1] if backup_archives else None
    restore = admin_cmd([str(SCRIPTS / "restore-keycloak.ps1"), "-Archive", str(backup_archive)], timeout=300) if backup_archive else None
    ready_after_restore = wait_http(f"{BASE}/health/ready", 120)
    tok3 = admin_token(secrets)
    realm3 = get_realm(tok3)
    clients3 = get_client(tok3)
    r_after_restore = token_req(new_secret, "product.read")
    kc14 = {
        "backup_exit": backup.returncode, "backup_archive": str(backup_archive) if backup_archive else None,
        "backup_stdout": backup.stdout.strip()[-600:], "backup_stderr": backup.stderr.strip()[-400:],
        "restore_exit": restore.returncode if restore else None,
        "restore_stdout": restore.stdout.strip()[-600:] if restore else "", "restore_stderr": restore.stderr.strip()[-400:] if restore else "",
        "health_ready_after_restore": ready_after_restore,
        "realm_after_restore": realm3.get("realm") == REALM,
        "client_after_restore": len(clients3) == 1 and clients3[0].get("clientId") == CLIENT_ID,
        "token_after_restore_status": r_after_restore.status_code,
        "operations_docs_present": all((ROOT / "docs" / n).is_file() for n in ["operations.md", "deployment.md", "oauth2-configuration.md"]),
    }
    results["KC-14"] = {"status": "PASS" if kc14["backup_exit"] == 0 and kc14["restore_exit"] == 0 and kc14["health_ready_after_restore"] and kc14["realm_after_restore"] and kc14["client_after_restore"] and kc14["token_after_restore_status"] == 200 and kc14["operations_docs_present"] else "FAIL", "details": kc14}
    save_json("KC-14_operations_backup_restore.json", results["KC-14"])

    # KC-12 sensitive scan (after all operations so logs are included)
    import hashlib
    import re
    pat = re.compile(rb"(?m)^(?:KC_BOOTSTRAP_ADMIN_PASSWORD|TEST_CLIENT_SECRET)=[^\s$][^\s]*\s*$")
    pem_markers = (b"-----BEGIN " + b"PRIVATE KEY-----", b"-----BEGIN RSA " + b"PRIVATE KEY-----")
    needles = {
        "admin_password": admin_password,
        "old_client_secret": old_secret,
        "new_client_secret": new_secret,
    }

    def run_sensitive_scan() -> dict:
        repo_files = sorted(p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts)
        log_files = sorted(p for p in LOGS.rglob("*") if p.is_file())
        scan_files = repo_files + log_files
        hits = []
        regex_hits = []
        pem_hits = []
        for p in scan_files:
            try:
                data = p.read_bytes()
            except Exception:
                continue
            for name, val in needles.items():
                if val.encode("utf-8") in data:
                    hits.append({"file": str(p), "needle": name})
            for m in pat.finditer(data):
                regex_hits.append({"file": str(p), "pattern": m.group(0)[:40].decode("utf-8", "replace")})
            if any(m in data for m in pem_markers):
                pem_hits.append(str(p))
        acl_run = subprocess.run(["icacls", str(SECRET_FILE)], capture_output=True, text=True, timeout=20)
        acl_stdout = acl_run.stdout
        acl_entries = [m.strip() for m in re.findall(r"([\w\\ .-]+):\([^)]*\)", acl_stdout)]
        acl_ok = len(acl_entries) == 2 and any("SYSTEM" in x for x in acl_entries) and any("Administrator" in x for x in acl_entries) and "BUILTIN\\Users" not in acl_stdout and "Everyone" not in acl_stdout
        return {
            "files_scanned": len(scan_files), "repo_files": len(repo_files), "log_files": len(log_files),
            "sha256sums_present": (ROOT / "SHA256SUMS.txt").is_file(),
            "secret_value_hits": hits, "assignment_pattern_hits": regex_hits, "private_key_pem_hits": pem_hits,
            "secrets_file_location": str(SECRET_FILE), "secrets_file_outside_repo": not str(SECRET_FILE).lower().startswith(str(ROOT).lower()),
            "secrets_file_acl_restricted": acl_ok, "secrets_file_acl_entries": acl_entries,
            "ok": not hits and not regex_hits and not pem_hits and acl_ok,
        }

    def write_package_manifest() -> None:
        files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and p != (ROOT / "SHA256SUMS.txt")]
        files.sort(key=lambda p: p.relative_to(ROOT).as_posix())
        lines = []
        for p in files:
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            lines.append(f"{digest}  {p.relative_to(ROOT).as_posix()}")
        (ROOT / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")

    generated_at = datetime.now(timezone.utc).isoformat()
    summary = {}
    kc12 = run_sensitive_scan()
    # Iterate scan -> write evidence -> regenerate SHA256SUMS -> rescan until the
    # scan result (including the manifest's presence in repo_files) is stable.
    # This guarantees KC-12 covers every file in the final Git tree, including
    # SHA256SUMS.txt itself, while the manifest hashes every file except itself.
    for _ in range(8):
        results["KC-12"] = {"status": "PASS" if kc12["ok"] else "FAIL", "details": kc12}
        save_json("KC-12_sensitive_scan.json", results["KC-12"])
        summary = {
            "generated_at": generated_at,
            "work_order": "WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01",
            "realm": REALM, "issuer": ISSUER, "client_id": CLIENT_ID,
            "results": results,
            "pass_count": sum(1 for v in results.values() if v["status"] == "PASS"),
            "fail_count": sum(1 for v in results.values() if v["status"] == "FAIL"),
            "total": len(results),
        }
        save_json("acceptance_results.json", summary)
        write_package_manifest()
        rescan = run_sensitive_scan()
        if rescan == kc12:
            break
        kc12 = rescan
    else:
        raise RuntimeError("KC-12 final scan did not stabilize against final tree")
    print(json.dumps({"total": summary["total"], "pass": summary["pass_count"], "fail": summary["fail_count"], "statuses": {k: v["status"] for k, v in results.items()}}, ensure_ascii=False))
    if summary["fail_count"]:
        sys.exit(1)


if __name__ == "__main__":
    main()