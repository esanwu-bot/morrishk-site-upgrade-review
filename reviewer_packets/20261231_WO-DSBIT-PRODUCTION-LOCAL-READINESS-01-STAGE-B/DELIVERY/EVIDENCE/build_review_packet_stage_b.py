from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

EVID = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b")
REVIEW_WT = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b-review")
PKT = REVIEW_WT / "reviewer_packets" / "20261231_WO-DSBIT-PRODUCTION-LOCAL-READINESS-01-STAGE-B"
DELIVERY = PKT / "DELIVERY"

if PKT.exists():
    shutil.rmtree(PKT)
DELIVERY.mkdir(parents=True)

(PKT / ".gitattributes").write_text("* -text\n", encoding="utf-8")

sha_lines = (EVID / "LOCAL_READINESS_STAGE_B_SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
copied = []
for line in sha_lines:
    if not line.strip():
        continue
    digest, rel = line.split("  ", 1)
    src = EVID / rel
    if not src.is_file():
        raise FileNotFoundError(src)
    if rel.startswith("packet_src/"):
        name = src.name
        if name == "REVIEW_REQUEST.md":
            target = PKT / "REVIEW_REQUEST.md"
        elif name == "WORK_ORDER.md":
            target = DELIVERY / "WORK_ORDER.md"
        elif name == "COMMANDS_AND_EXIT_CODES.txt":
            target = DELIVERY / "COMMANDS_AND_EXIT_CODES.txt"
        elif name == "GIT_STATE.txt":
            target = DELIVERY / "GIT_STATE.txt"
        else:
            raise RuntimeError(f"unexpected packet_src file: {rel}")
    elif rel.startswith("LOCAL_READINESS_") and rel.endswith((".md", "_SHA256SUMS.txt")):
        target = DELIVERY / "REPORTS" / rel
    else:
        target = DELIVERY / "EVIDENCE" / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, target)
    actual = hashlib.sha256(target.read_bytes()).hexdigest()
    if actual != digest:
        raise RuntimeError(f"copy hash mismatch: {rel}")
    copied.append(rel)

print(f"copied {len(copied)} evidence files -> {PKT}")
