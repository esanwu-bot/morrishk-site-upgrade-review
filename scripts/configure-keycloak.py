from __future__ import annotations

import argparse
import json
import pathlib
import sys

import requests

BASE = "http://127.0.0.1:8081"
REALM = "dsbit-business-api"
CLIENT_ID = "dsbit-local-synthetic-client"
SCOPES = ("product.read", "evidence.read")
AUDIENCE = "dsbit-business-api"


def load_env(path: pathlib.Path) -> dict[str, str]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.strip().startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def admin_token(s: requests.Session, secrets: dict[str, str]) -> str:
    r = s.post(
        f"{BASE}/realms/master/protocol/openid-connect/token",
        data={
            "grant_type": "password",
            "client_id": "admin-cli",
            "username": secrets["KC_BOOTSTRAP_ADMIN_USERNAME"],
            "password": secrets["KC_BOOTSTRAP_ADMIN_PASSWORD"],
        },
        timeout=20,
    )
    if r.status_code != 200:
        raise RuntimeError(f"admin token request failed: HTTP {r.status_code} {r.text[:300]}")
    return r.json()["access_token"]


def h(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def main() -> None:
    global BASE
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default=BASE)
    ap.add_argument("--secret-file", default=r"F:\DsBit-Keycloak\secrets\local-secrets.env")
    ap.add_argument("--summary-out", default=str(pathlib.Path(__file__).resolve().parent.parent / "evidence" / "configuration_summary.json"))
    args = ap.parse_args()
    BASE = args.base_url.rstrip("/")
    secrets = load_env(pathlib.Path(args.secret_file))
    client_id = secrets.get("TEST_CLIENT_ID", CLIENT_ID)
    client_secret = secrets["TEST_CLIENT_SECRET"]

    s = requests.Session()
    tok = admin_token(s, secrets)

    # Realm
    rr = s.get(f"{BASE}/admin/realms/{REALM}", headers=h(tok), timeout=20)
    realm_body = {
        "realm": REALM,
        "enabled": True,
        "sslRequired": "none",
        "registrationAllowed": False,
        "loginWithEmailAllowed": True,
        "duplicateEmailsAllowed": False,
        "resetPasswordAllowed": False,
        "editUsernameAllowed": False,
        "accessTokenLifespan": 270,
        "accessTokenLifespanForImplicitFlow": 270,
        "bruteForceProtected": True,
    }
    if rr.status_code == 404:
        cr = s.post(f"{BASE}/admin/realms", headers=h(tok), json=realm_body, timeout=20)
        if cr.status_code not in (201, 204):
            raise RuntimeError(f"create realm failed: HTTP {cr.status_code} {cr.text[:500]}")
    elif rr.status_code == 200:
        ur = s.put(f"{BASE}/admin/realms/{REALM}", headers=h(tok), json=realm_body, timeout=20)
        if ur.status_code not in (204, 200):
            raise RuntimeError(f"update realm failed: HTTP {ur.status_code} {ur.text[:500]}")
    else:
        raise RuntimeError(f"get realm failed: HTTP {rr.status_code} {rr.text[:300]}")

    # Client scopes
    scopes = {}
    existing_scopes = s.get(f"{BASE}/admin/realms/{REALM}/client-scopes", headers=h(tok), timeout=20).json()
    by_name = {x["name"]: x for x in existing_scopes}
    for name in SCOPES:
        body = {
            "name": name,
            "description": f"DsBit independent OAuth2 scope: {name}",
            "protocol": "openid-connect",
            "attributes": {
                "include.in.token.scope": "true",
                "display.on.consent.screen": "false",
                "consent.screen.text": "",
            },
        }
        if name in by_name:
            sid = by_name[name]["id"]
            ur = s.put(f"{BASE}/admin/realms/{REALM}/client-scopes/{sid}", headers=h(tok), json=body, timeout=20)
            if ur.status_code not in (204, 200):
                raise RuntimeError(f"update scope {name} failed: HTTP {ur.status_code} {ur.text[:300]}")
            scopes[name] = sid
        else:
            cr = s.post(f"{BASE}/admin/realms/{REALM}/client-scopes", headers=h(tok), json=body, timeout=20)
            if cr.status_code not in (201, 204):
                raise RuntimeError(f"create scope {name} failed: HTTP {cr.status_code} {cr.text[:300]}")
            found = [x for x in s.get(f"{BASE}/admin/realms/{REALM}/client-scopes", headers=h(tok), timeout=20).json() if x["name"] == name]
            if not found:
                raise RuntimeError(f"scope {name} not found after creation")
            scopes[name] = found[0]["id"]

    # Client
    clients = s.get(f"{BASE}/admin/realms/{REALM}/clients", params={"clientId": client_id}, headers=h(tok), timeout=20).json()
    client_repr = {
        "clientId": client_id,
        "name": "DsBit local synthetic OAuth2 test client (no business access)",
        "description": "Local synthetic client for WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01; no production or business API access.",
        "enabled": True,
        "protocol": "openid-connect",
        "publicClient": False,
        "clientAuthenticatorType": "client-secret",
        "serviceAccountsEnabled": True,
        "standardFlowEnabled": False,
        "implicitFlowEnabled": False,
        "directAccessGrantsEnabled": False,
        "authorizationServicesEnabled": False,
        "fullScopeAllowed": False,
        "attributes": {"access.token.lifespan": "270"},
    }
    if not clients:
        client_repr["secret"] = client_secret
        cr = s.post(f"{BASE}/admin/realms/{REALM}/clients", headers=h(tok), json=client_repr, timeout=20)
        if cr.status_code not in (201, 204):
            raise RuntimeError(f"create client failed: HTTP {cr.status_code} {cr.text[:500]}")
        clients = s.get(f"{BASE}/admin/realms/{REALM}/clients", params={"clientId": client_id}, headers=h(tok), timeout=20).json()
    if not clients:
        raise RuntimeError("client not found after creation")
    client_uuid = clients[0]["id"]
    # Do not overwrite an existing secret during reconfiguration; update non-secret fields only.
    update_repr = {k: v for k, v in client_repr.items() if k != "secret"}
    ur = s.put(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}", headers=h(tok), json=update_repr, timeout=20)
    if ur.status_code not in (204, 200):
        raise RuntimeError(f"update client failed: HTTP {ur.status_code} {ur.text[:300]}")

    # Keep Optional scopes limited to the two custom scopes. For Default scopes,
    # Keycloak requires its built-in service_account scope on service-account
    # clients (it only emits client_id/clientAddress/clientHost claims); remove
    # every other default scope and make sure service_account is attached.
    BUILTIN_SERVICE_ACCOUNT_SCOPE = "service_account"
    def attached(kind: str):
        r = s.get(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}/{kind}-client-scopes", headers=h(tok), timeout=20)
        r.raise_for_status()
        return r.json()

    for sc in attached("default"):
        if sc["name"] == BUILTIN_SERVICE_ACCOUNT_SCOPE:
            continue
        dr = s.delete(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}/default-client-scopes/{sc['id']}", headers=h(tok), timeout=20)
        if dr.status_code not in (204, 200):
            raise RuntimeError(f"remove default scope {sc['name']} failed: HTTP {dr.status_code}")
    realm_scopes = s.get(f"{BASE}/admin/realms/{REALM}/client-scopes", headers=h(tok), timeout=20).json()
    sa_scope = next((x for x in realm_scopes if x["name"] == BUILTIN_SERVICE_ACCOUNT_SCOPE), None)
    if not sa_scope:
        raise RuntimeError(f"built-in {BUILTIN_SERVICE_ACCOUNT_SCOPE} client scope not found in realm")
    if sa_scope["id"] not in {x["id"] for x in attached("default")}:
        pr = s.put(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}/default-client-scopes/{sa_scope['id']}", headers=h(tok), timeout=20)
        if pr.status_code not in (204, 200):
            raise RuntimeError(f"attach built-in {BUILTIN_SERVICE_ACCOUNT_SCOPE} default scope failed: HTTP {pr.status_code} {pr.text[:300]}")
    target_scope_names = set(scopes.keys())
    for sc in attached("optional"):
        if sc["name"] not in target_scope_names:
            dr = s.delete(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}/optional-client-scopes/{sc['id']}", headers=h(tok), timeout=20)
            if dr.status_code not in (204, 200):
                raise RuntimeError(f"remove extra optional scope {sc['name']} failed: HTTP {dr.status_code}")
    current_optional = {x["id"] for x in attached("optional")}
    for name, sid in scopes.items():
        if sid not in current_optional:
            pr = s.put(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}/optional-client-scopes/{sid}", headers=h(tok), timeout=20)
            if pr.status_code not in (204, 200):
                raise RuntimeError(f"add optional scope {name} failed: HTTP {pr.status_code} {pr.text[:300]}")
    final_default_names = sorted(x["name"] for x in attached("default"))
    final_optional_names = sorted(x["name"] for x in attached("optional"))
    if final_default_names != [BUILTIN_SERVICE_ACCOUNT_SCOPE]:
        raise RuntimeError(f"client default client scopes mismatch: expected={[BUILTIN_SERVICE_ACCOUNT_SCOPE]} actual={final_default_names}")
    if final_optional_names != sorted(target_scope_names):
        raise RuntimeError(f"client optional client scopes mismatch: expected={sorted(target_scope_names)} actual={final_optional_names}")

    # Audience mapper: hardcoded aud claim for synthetic local client only.
    mappers = s.get(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}/protocol-mappers/models", headers=h(tok), timeout=20).json()
    mapper = {
        "name": "dsbit-audience",
        "protocol": "openid-connect",
        "protocolMapper": "oidc-hardcoded-claim-mapper",
        "consentRequired": False,
        "config": {
            "claim.name": "aud",
            "claim.value": AUDIENCE,
            "jsonType.label": "String",
            "id.token.claim": "false",
            "access.token.claim": "true",
            "userinfo.token.claim": "false",
            "introspection.token.claim": "true",
            "lightweight.access.token.claim": "true",
        },
    }
    existing = [m for m in mappers if m["name"] == "dsbit-audience"]
    if existing:
        mapper["id"] = existing[0]["id"]
        mr = s.put(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}/protocol-mappers/models/{existing[0]['id']}", headers=h(tok), json=mapper, timeout=20)
    else:
        mr = s.post(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}/protocol-mappers/models", headers=h(tok), json=mapper, timeout=20)
    if mr.status_code not in (201, 204):
        raise RuntimeError(f"upsert audience mapper failed: HTTP {mr.status_code} {mr.text[:300]}")

    svc = s.get(f"{BASE}/admin/realms/{REALM}/clients/{client_uuid}/service-account-user", headers=h(tok), timeout=20)
    svc_user = svc.json() if svc.status_code == 200 else None

    summary = {
        "base_url": BASE,
        "realm": REALM,
        "realm_settings": {
            "enabled": True,
            "ssl_required": "none (local loopback only; not for production)",
            "access_token_lifespan_seconds": 270,
            "client_access_token_lifespan_seconds": 270,
            "registration_allowed": False,
        },
        "client": {
            "client_id": client_id,
            "uuid": client_uuid,
            "enabled": True,
            "public_client": False,
            "service_accounts_enabled": True,
            "standard_flow_enabled": False,
            "direct_access_grants_enabled": False,
            "full_scope_allowed": False,
            "secret_location": r"F:\DsBit-Keycloak\secrets\local-secrets.env (outside repository; secret not recorded here)",
        },
        "client_scopes": {name: {"id": sid, "optional": True} for name, sid in scopes.items()},
        "default_client_scopes_on_client": final_default_names,
        "optional_client_scopes_on_client": final_optional_names,
        "protocol_mapper": mapper,
        "service_account_user": {"id": svc_user.get("id"), "username": svc_user.get("username")} if svc_user else None,
        "issuer": f"{BASE}/realms/{REALM}",
        "token_endpoint": f"{BASE}/realms/{REALM}/protocol/openid-connect/token",
        "jwks_uri": f"{BASE}/realms/{REALM}/protocol/openid-connect/certs",
    }
    out = pathlib.Path(args.summary_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": True, "summary": str(out), "client_uuid": client_uuid, "scopes": scopes}, ensure_ascii=False))


if __name__ == "__main__":
    main()