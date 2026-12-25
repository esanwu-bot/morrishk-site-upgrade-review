from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence"
NODE_SCRIPT = ROOT / "scripts" / "browser-admin-check.mjs"


def main() -> None:
    # The actual browser automation lives in browser-admin-check.mjs and uses an
    # existing local Playwright Core + Chromium headless shell installation.
    proc = subprocess.run(["node", str(NODE_SCRIPT)], capture_output=True, text=True, timeout=180)
    if proc.returncode != 0:
        print(proc.stdout[-1000:])
        print(proc.stderr[-2000:], file=sys.stderr)
        sys.exit(proc.returncode)
    result_path = EVIDENCE / "browser_admin_check.json"
    if not result_path.is_file():
        print("browser_admin_check.json was not produced", file=sys.stderr)
        sys.exit(2)
    result = json.loads(result_path.read_text(encoding="utf-8"))
    print(json.dumps({"ok": result.get("ok"), "kc02_status": result.get("checks", {}).get("KC-02", {}).get("http_status"), "kc03_logged_in": result.get("checks", {}).get("KC-03", {}).get("logged_in")}, ensure_ascii=False))
    if not result.get("ok"):
        sys.exit(1)


if __name__ == "__main__":
    main()