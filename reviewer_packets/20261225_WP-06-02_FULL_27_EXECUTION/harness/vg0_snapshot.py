from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True

VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def list_files(root: Path) -> list[tuple[str, Path]]:
    files: list[tuple[str, Path]] = []
    for p in root.rglob("*"):
        if p.is_file() and p.name != "baseline_manifest.sha256":
            rel = p.relative_to(root).as_posix()
            files.append((rel, p))
    files.sort(key=lambda x: x[0].encode("ascii"))
    return files


def write_manifest(root: Path) -> dict:
    manifest_path = root / "baseline_manifest.json"
    if manifest_path.exists():
        manifest_path.unlink()
    files = list_files(root)
    entries = []
    total = 0
    for rel, p in files:
        if not p.resolve().is_relative_to(root.resolve()):
            raise RuntimeError(f"file escapes snapshot root: {p}")
        size = p.stat().st_size
        total += size
        entries.append({"path": rel, "size": size, "sha256": sha256_file(p)})
    manifest = {
        "case_id": "VG0-SYNTHETIC-BASELINE",
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": "writes-stopped + sqlite3 wal_checkpoint(TRUNCATE) + file-level copy",
        "snapshot_root": str(root),
        "file_count": len(entries),
        "total_bytes": total,
        "files": entries,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    # Include manifest.json itself in the sha256 list, excluding the sha256 list file.
    all_for_manifest = list_files(root)
    lines = [f"{sha256_file(p)}  {rel}" for rel, p in all_for_manifest]
    (root / "baseline_manifest.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return manifest


def verify_snapshot(root: Path) -> dict:
    manifest_path = root / "baseline_manifest.json"
    sha_path = root / "baseline_manifest.sha256"
    if not manifest_path.exists() or not sha_path.exists():
        raise RuntimeError("manifest files missing")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors = []
    for entry in manifest["files"]:
        p = root / entry["path"]
        if not p.is_file():
            errors.append(f"missing:{entry['path']}")
            continue
        if p.stat().st_size != entry["size"]:
            errors.append(f"size:{entry['path']}")
        if sha256_file(p) != entry["sha256"]:
            errors.append(f"sha256:{entry['path']}")
    # Verify sha256 manifest lines against actual files.
    seen = set()
    for line in sha_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, rel = line.split("  ", 1)
        p = root / rel
        if not p.is_file():
            errors.append(f"sha_list_missing:{rel}")
        elif sha256_file(p) != expected:
            errors.append(f"sha_list_mismatch:{rel}")
        seen.add(rel)
    actual = {rel for rel, _ in list_files(root)}
    expected_set = seen | {"baseline_manifest.sha256"}
    missing_in_manifest = sorted(actual - expected_set)
    if missing_in_manifest:
        errors.append("unlisted:" + ",".join(missing_in_manifest))
    return {
        "ok": not errors,
        "errors": errors,
        "snapshot_root": str(root),
        "manifest_file_count": manifest["file_count"],
        "manifest_total_bytes": manifest["total_bytes"],
        "sha_list_entries": len(seen),
    }


def create_from_data(target: Path) -> dict:
    if target.exists():
        raise RuntimeError(f"target already exists: {target}")
    db_src = VERIFY_ROOT / "data" / "db" / "baseline.sqlite3"
    obj_src = VERIFY_ROOT / "data" / "objects" / "baseline"
    if not db_src.is_file() or not obj_src.is_dir():
        raise RuntimeError("synthetic baseline source missing")
    (target / "db").mkdir(parents=True)
    shutil.copy2(db_src, target / "db" / "baseline.sqlite3")
    shutil.copytree(obj_src, target / "objects")
    manifest = write_manifest(target)
    return {"created": str(target), "file_count": manifest["file_count"], "total_bytes": manifest["total_bytes"]}


def copy_snapshot(src: Path, dst: Path) -> dict:
    if dst.exists():
        raise RuntimeError(f"destination already exists: {dst}")
    if not src.is_dir():
        raise RuntimeError(f"source snapshot missing: {src}")
    v = verify_snapshot(src)
    if not v["ok"]:
        raise RuntimeError(f"source snapshot verification failed: {v}")
    shutil.copytree(src, dst)
    v2 = verify_snapshot(dst)
    if not v2["ok"]:
        raise RuntimeError(f"copied snapshot verification failed: {v2}")
    return {"source": str(src), "destination": str(dst), "source_verify": v, "destination_verify": v2}


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_create = sub.add_parser("create")
    p_create.add_argument("target")
    p_copy = sub.add_parser("copy")
    p_copy.add_argument("src")
    p_copy.add_argument("dst")
    p_verify = sub.add_parser("verify")
    p_verify.add_argument("target")
    args = ap.parse_args()
    if args.cmd == "create":
        result = create_from_data(Path(args.target))
    elif args.cmd == "copy":
        result = copy_snapshot(Path(args.src), Path(args.dst))
    else:
        result = verify_snapshot(Path(args.target))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if (args.cmd != "verify" or result.get("ok")) else 1


if __name__ == "__main__":
    raise SystemExit(main())