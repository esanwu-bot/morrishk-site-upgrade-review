from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
SRC = VERIFY_ROOT / "src-a250c59"
for p in (SRC / "src", SRC):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import icpdf  # noqa: E402

out = {
    "recorded_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "cwd": str(Path.cwd()),
    "cwd_inside_verify_root": Path.cwd().resolve().is_relative_to(VERIFY_ROOT.resolve()),
    "verify_root": str(VERIFY_ROOT),
    "PYTHONPATH": os.environ.get("PYTHONPATH"),
    "PYTHONDONTWRITEBYTECODE": os.environ.get("PYTHONDONTWRITEBYTECODE"),
    "python_executable": sys.executable,
    "python_version": sys.version.split()[0],
    "icpdf_file": str(Path(icpdf.__file__).resolve()),
    "icpdf_import_within_source_copy": str(Path(icpdf.__file__).resolve()).lower().startswith(str(SRC.resolve()).lower()),
    "harness_files": sorted(p.name for p in (VERIFY_ROOT / "harness").iterdir() if p.is_file()),
}
(VERIFY_ROOT / "evidence" / "VG0" / "HARNESS_RUNTIME_CONTEXT.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
)
print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))