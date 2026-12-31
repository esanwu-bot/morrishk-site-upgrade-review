"""Local pilot Business API v1 launcher (L2).

Exposes API-01..06 and Parser Run History over real PostgreSQL through the
read-only ``dsbit_business_read`` role.  Authentication is explicitly
``LOCAL_SYNTHETIC_AUTH_ONLY`` (opaque synthetic tokens loaded from a local
JSON map); this is NOT a Keycloak/OAuth integration.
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

from dsbit_admin.business_read.config import load_settings_from_env  # noqa: E402
from dsbit_admin.pilot_db import PILOT_BUSINESS_READ_ROLE, validate_pilot_database_url  # noqa: E402
from dsbit_admin.pilot_runtime import (  # noqa: E402
    DEFAULT_PILOT_BUSINESS_API_PORT,
    LOCAL_PILOT_SYNTHETIC_AUTH_ONLY,
    build_pilot_business_api_app,
    load_pilot_tokens_from_env,
)


def main() -> None:
    settings = load_settings_from_env()
    if settings.read_database_url is None:
        raise SystemExit("DSBIT_V1_READ_DATABASE_URL is required (dsbit_business_read role, local pilot DB only)")
    url = settings.read_database_url.get_secret_value()
    validate_pilot_database_url(url, expected_username=PILOT_BUSINESS_READ_ROLE)
    settings.validate_runtime()
    tokens = load_pilot_tokens_from_env()
    app = build_pilot_business_api_app(settings=settings, tokens=tokens)
    port = int(os.environ.get("DS_PILOT_BUSINESS_API_PORT", str(DEFAULT_PILOT_BUSINESS_API_PORT)))
    print("=" * 72)
    print("Ds Bit Business API v1 · 本地生产试点环境（非生产）")
    print(f"URL: http://127.0.0.1:{port}/")
    print("数据库: dsbit_production_pilot_local (role=dsbit_business_read, READ ONLY)")
    print(f"认证边界: {LOCAL_PILOT_SYNTHETIC_AUTH_ONLY}（本地合成 token，不是真实 OAuth/Keycloak）")
    print("=" * 72)
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")


if __name__ == "__main__":
    main()
