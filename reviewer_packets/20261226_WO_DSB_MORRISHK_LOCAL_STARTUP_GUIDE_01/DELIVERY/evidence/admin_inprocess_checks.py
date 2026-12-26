"""In-process checks for Ds Bit Admin settings (no sockets, no subprocess)."""
import sys

sys.path.insert(0, r"E:\workspace\.scratch\dsbit-admin-03-dev\admin\src")
sys.path.insert(0, r"E:\workspace\.scratch\dsbit-admin-03-dev\src")

from fastapi.testclient import TestClient
from dsbit_admin.app import create_admin_app
from dsbit_admin.config import AdminSettings

try:
    AdminSettings(bind_host="0.0.0.0")
    print("non-loopback bind_host=0.0.0.0: UNEXPECTEDLY_ALLOWED")
except Exception as exc:
    print(f"non-loopback bind_host=0.0.0.0: REJECTED ({type(exc).__name__})")

app = create_admin_app(AdminSettings(local_test_auth_enabled=False))
with TestClient(app) as client:
    print("local_test_auth_enabled=False health:", client.get("/api/health").status_code)
    print("local_test_auth_enabled=False test-users:", client.get("/api/auth/local/test-users").status_code)
    print(
        "local_test_auth_enabled=False local-login:",
        client.post("/api/auth/local-login", json={"username": "admin_sys"}).status_code,
    )
    print(
        "local_test_auth_enabled=False simulate-oidc-code:",
        client.post(
            "/api/auth/local/simulate-oidc-code",
            json={"username": "admin_sys", "state": "test-state-12345"},
        ).status_code,
    )
