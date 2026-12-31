"""One-command local pilot Admin launcher (L3).

Binds only 127.0.0.1 and refuses to start unless the configured database is
the isolated local pilot database ``dsbit_production_pilot_local`` accessed by
the existing local ``dsbit_admin_app`` role.  No in-memory fallback is used.
"""

from __future__ import annotations

import os
from pathlib import Path
import sys

ADMIN_DIR = Path(__file__).resolve().parent
REPO_ROOT = ADMIN_DIR.parent
for p in (str(ADMIN_DIR / "src"), str(REPO_ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

import uvicorn  # noqa: E402

from dsbit_admin.pilot_db import PILOT_ADMIN_ROLE, validate_pilot_database_url  # noqa: E402
from dsbit_admin.pilot_runtime import (  # noqa: E402
    DEFAULT_PILOT_ADMIN_PORT,
    build_pilot_admin_app,
)


def main() -> None:
    url = (
        os.environ.get("DS_PILOT_ADMIN_DATABASE_URL", "").strip()
        or os.environ.get("DS_PILOT_DATABASE_URL", "").strip()
    )
    if not url:
        raise SystemExit("DS_PILOT_ADMIN_DATABASE_URL is required (dsbit_admin_app role, local pilot DB only)")
    validate_pilot_database_url(url, expected_username=PILOT_ADMIN_ROLE)
    port = int(os.environ.get("DS_PILOT_ADMIN_PORT", str(DEFAULT_PILOT_ADMIN_PORT)))
    app = build_pilot_admin_app(url, expected_username=PILOT_ADMIN_ROLE, bind_port=port)
    print("=" * 72)
    print("Ds Bit Admin · 本地生产试点环境（本地合成测试数据，非生产）")
    print(f"URL: http://127.0.0.1:{port}/")
    print("数据库: dsbit_production_pilot_local (role=dsbit_admin_app, loopback only)")
    print("认证边界: 本地测试身份模拟（LOCAL_TEST_IDENTITY_SIMULATION_ONLY，非真实 OIDC）")
    print("=" * 72)
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")


if __name__ == "__main__":
    main()
