from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
EVID = ROOT / "evidence"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_sums(target: Path, base: Path, exclude: Path, include_files: list[Path]) -> None:
    lines = []
    for p in sorted(include_files, key=lambda x: x.relative_to(base).as_posix().encode("ascii")):
        if p.resolve() == exclude.resolve() or not p.is_file():
            continue
        lines.append(f"{sha(p)}  {p.relative_to(base).as_posix()}")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


vg0_files = list((EVID / "VG0").rglob("*"))
write_sums(EVID / "VG0" / "EVIDENCE_SHA256SUMS.txt", EVID, EVID / "VG0" / "EVIDENCE_SHA256SUMS.txt", vg0_files)

all_files = list(EVID.rglob("*"))
write_sums(EVID / "EVIDENCE_SHA256SUMS.txt", EVID, EVID / "EVIDENCE_SHA256SUMS.txt", all_files)
print("VG0 entries:", len((EVID / "VG0" / "EVIDENCE_SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()))
print("Evidence entries:", len((EVID / "EVIDENCE_SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()))
print("VG0 SHA256:", sha(EVID / "VG0" / "EVIDENCE_SHA256SUMS.txt"))
print("Evidence SHA256:", sha(EVID / "EVIDENCE_SHA256SUMS.txt"))