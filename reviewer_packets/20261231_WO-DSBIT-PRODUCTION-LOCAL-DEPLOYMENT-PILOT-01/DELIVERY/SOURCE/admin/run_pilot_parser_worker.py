"""Local pilot Parser worker launcher (L4).

Uses the isolated local pilot database through the least-privilege
``dsbit_parser_local`` role.  It serves the existing Admin parser endpoints
only for local pilot execution; it does not touch cloud servers or production.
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

from dsbit_admin.pilot_db import PILOT_PARSER_ROLE, validate_pilot_database_url  # noqa: E402
from dsbit_admin.pilot_runtime import (  # noqa: E402
    DEFAULT_PILOT_PARSER_PORT,
    build_pilot_admin_app,
)


def main() -> None:
    url = os.environ.get("DS_PILOT_PARSER_DATABASE_URL", "").strip()
    if not url:
        raise SystemExit("DS_PILOT_PARSER_DATABASE_URL is required (dsbit_parser_local role, local pilot DB only)")
    validate_pilot_database_url(url, expected_username=PILOT_PARSER_ROLE)
    port = int(os.environ.get("DS_PILOT_PARSER_PORT", str(DEFAULT_PILOT_PARSER_PORT)))
    app = build_pilot_admin_app(url, expected_username=PILOT_PARSER_ROLE, bind_port=port)
    print("=" * 72)
    print("Ds Bit Parser Worker · 本地生产试点环境（非生产）")
    print(f"URL: http://127.0.0.1:{port}/")
    print("数据库: dsbit_production_pilot_local (role=dsbit_parser_local, loopback only)")
    print("Parser: 单任务串行、本地合成测试 PDF、本地文件存储")
    print("=" * 72)
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")


if __name__ == "__main__":
    main()
