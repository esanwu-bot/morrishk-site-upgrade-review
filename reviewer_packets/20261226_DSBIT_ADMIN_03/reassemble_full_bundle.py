"""Reassemble WO-DSB-ADMIN-03 full-history bundle from 2 MiB parts and verify SHA-256.

Usage (from this directory, no extra dependencies):
    python reassemble_full_bundle.py
Then clone directly:
    git clone dsbit-admin-wo03-full-history.bundle src
"""
from pathlib import Path
import hashlib

HERE = Path(__file__).resolve().parent
EXPECTED = "c3cd9f219f8a7b426bbe35e66df437232e5b98699e52e6c57b982aa2c1f592c8"

parts = sorted((HERE / "full_bundle_parts").glob("part-*.part"))
assert len(parts) == 24, f"expected 24 parts, found {len(parts)}"
blob = b"".join(p.read_bytes() for p in parts)
actual = hashlib.sha256(blob).hexdigest()
assert actual == EXPECTED, f"SHA-256 mismatch: {actual} != {EXPECTED}"
out = HERE / "dsbit-admin-wo03-full-history.bundle"
out.write_bytes(blob)
print(f"OK {len(blob)} bytes -> {out} (SHA-256 {actual})")
