from __future__ import annotations

import hashlib
from pathlib import Path

PKT = Path(r"E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b-review\reviewer_packets\20261231_WO-DSBIT-PRODUCTION-LOCAL-READINESS-01-STAGE-B")
DELIVERY = PKT / "DELIVERY"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


excluded_manifest = {"00_FILE_MANIFEST.md", "SHA256SUMS.txt", "SHA256SUMS_VERIFICATION.txt"}
files = sorted(
    (p for p in DELIVERY.rglob("*") if p.is_file() and p.relative_to(DELIVERY).as_posix() not in excluded_manifest),
    key=lambda p: p.relative_to(DELIVERY).as_posix(),
)
groups: dict[str, list[Path]] = {}
for p in files:
    rel = p.relative_to(DELIVERY).as_posix()
    group = rel.split("/", 1)[0] if "/" in rel else "根目录文档"
    groups.setdefault(group, []).append(p)
lines = ["# DELIVERY 文件清单", ""]
lines.append(f"- 文件总数（不含本清单与 SHA-256 文件）：{len(files)}")
lines.append(f"- 合计字节：{sum(p.stat().st_size for p in files)}")
lines.append("")
for group in sorted(groups):
    gfiles = groups[group]
    title = "根目录文档" if group == "根目录文档" else group
    lines.append(f"## {title}（{len(gfiles)} 个文件，{sum(p.stat().st_size for p in gfiles)} bytes）")
    lines.append("")
    lines.append("| 文件 | 大小(bytes) |")
    lines.append("|---|---:|")
    for p in gfiles:
        lines.append(f"| `{p.relative_to(DELIVERY).as_posix()}` | {p.stat().st_size} |")
    lines.append("")
(DELIVERY / "00_FILE_MANIFEST.md").write_text("\n".join(lines), encoding="utf-8")

delivery_hash_excluded = {"SHA256SUMS.txt", "SHA256SUMS_VERIFICATION.txt"}
delivery_files = sorted(
    (p for p in DELIVERY.rglob("*") if p.is_file() and p.relative_to(DELIVERY).as_posix() not in delivery_hash_excluded),
    key=lambda p: p.relative_to(DELIVERY).as_posix(),
)
delivery_sums = []
for p in delivery_files:
    rel = p.relative_to(DELIVERY).as_posix()
    delivery_sums.append(f"{sha(p)}  {rel}")
(DELIVERY / "SHA256SUMS.txt").write_text("\n".join(delivery_sums) + "\n", encoding="utf-8")
ver = []
for line in delivery_sums:
    digest, rel = line.split("  ", 1)
    ok = "OK" if sha(DELIVERY / rel) == digest else "BAD"
    ver.append(f"{ok}  {rel}")
(DELIVERY / "SHA256SUMS_VERIFICATION.txt").write_text("\n".join(ver) + "\n", encoding="utf-8")

root_excluded = {"SHA256SUMS.txt", "SHA256SUMS_VERIFICATION.txt"}
root_files = sorted(
    (p for p in PKT.rglob("*") if p.is_file() and p.relative_to(PKT).as_posix() not in root_excluded),
    key=lambda p: p.relative_to(PKT).as_posix(),
)
root_sums = []
for p in root_files:
    rel = p.relative_to(PKT).as_posix()
    root_sums.append(f"{sha(p)}  {rel}")
(PKT / "SHA256SUMS.txt").write_text("\n".join(root_sums) + "\n", encoding="utf-8")
rver = []
for line in root_sums:
    digest, rel = line.split("  ", 1)
    ok = "OK" if sha(PKT / rel) == digest else "BAD"
    rver.append(f"{ok}  {rel}")
(PKT / "SHA256SUMS_VERIFICATION.txt").write_text("\n".join(rver) + "\n", encoding="utf-8")

print("manifest_files", len(files))
print("delivery_sha_lines", len(delivery_sums), "bad", sum(1 for x in ver if not x.startswith("OK")))
print("root_sha_lines", len(root_sums), "bad", sum(1 for x in rver if not x.startswith("OK")))
