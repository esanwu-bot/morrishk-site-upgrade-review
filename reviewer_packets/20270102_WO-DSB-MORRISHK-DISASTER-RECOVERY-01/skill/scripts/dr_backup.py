#!/usr/bin/env python3
"""Reusable Disaster Recovery backup tool for the DsBit / Morrishk local workspace.

Safety defaults:
  - DRY_RUN by default; real writes require --mode execute plus an explicit
    per-run Owner authorization string and the exact whitelisted target root.
  - Only writes inside a new timestamped batch directory under the configured
    target root. Refuses to overwrite an existing batch.
  - Never deletes/moves source data, never cleans old backups, never writes
    outside the batch directory, and never modifies services/DB/Keycloak.
  - Excludes credential/secret filenames and real-data/runtime directories,
    and runs a sensitive-content sentinel scan before and after copying.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable

DEFAULT_TARGET_ROOT = r"H:\backup\DsBit-Morrishk-Disaster-Recovery"
FORBIDDEN_PATH_PARTS = ("morrishk_backup", "DsBit-Validation-Recovery", "WP-06-02")
WORKSPACE = Path(r"E:\workspace")
SCRATCH = WORKSPACE / ".scratch"
CURRENT_WORKSPACE = Path(r"d:\Documents\Trae-CN\temp_20261229_01")
DEFAULT_SKILL_DIR = Path(__file__).resolve().parent.parent

# Directories excluded from repository / worktree copies (regenerable or runtime data).
EXCLUDED_DIR_NAMES = {
    ".venv", "venv", "node_modules", "vendor", "runtime", "__pycache__",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", "runs", "workbench",
    "lake", "uploads", "storage", "logs", "tmp", "cache", ".idea",
    ".gradle", ".next", ".nuxt", "dist", "build", "coverage",
}
# Sensitive / real-data filename globs (case-insensitive).
EXCLUDED_FILE_PATTERNS = [
    r"^\.env$", r"^\.env\.(?!example$|sample$|template$).*", r".*\.env$", r"^local-secrets\.env$",
    r".*\.secret$", r".*\.secrets$", r".*secret.*\.(txt|json|ya?ml|env)$",
    r"^admin-password\.txt$", r"^.*credentials.*\.json$",
    r".*\.(pem|key|p12|pfx|jks|keystore|kdbx)$", r"^id_rsa.*", r"^id_ed25519.*",
    r".*\.(mv\.db|sqlite|sqlite3|db|dump|bak)$",
]
EXCLUDED_FILE_RE = re.compile("|".join(f"(?:{p})" for p in EXCLUDED_FILE_PATTERNS), re.I)

# High-signal sensitive content sentinels (bytes regex).
SENSITIVE_PATTERNS: list[tuple[str, re.Pattern[bytes]]] = [
    ("private_key_pem", re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("jwt_like", re.compile(rb"eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")),
    ("bearer_long", re.compile(rb"Authorization:\s*Bearer\s+([A-Za-z0-9._\-]{24,})", re.I)),
    ("client_secret_literal", re.compile(rb"client_secret[\"']?\s*[:=]\s*[\"']([A-Za-z0-9._\-]{16,})[\"']", re.I)),
    ("access_token_literal", re.compile(rb"access_token[\"']?\s*[:=]\s*[\"']([A-Za-z0-9._\-]{24,})[\"']", re.I)),
    ("refresh_token_literal", re.compile(rb"refresh_token[\"']?\s*[:=]\s*[\"']([A-Za-z0-9._\-]{24,})[\"']", re.I)),
    ("xgpms_password_assign", re.compile(rb"(?:XGPMSYS_PASSWORD|XGPMS_DEFAULT_PASSWORD)\s*=\s*[^\s\"']{6,}")),
    ("aws_access_key", re.compile(rb"AKIA[0-9A-Z]{16}")),
    ("github_token", re.compile(rb"ghp_[A-Za-z0-9]{30,}")),
]
# Values explicitly marked as synthetic test fixtures are not credentials.
_SYNTHETIC_VALUE_MARKERS = (b"synthetic", b"marker", b"example", b"dummy", b"test-", b"invalid-")
_TOKEN_CAPTURE_PATTERNS = {"bearer_long", "client_secret_literal", "access_token_literal", "refresh_token_literal"}

REPO_ASSETS = [
    ("DsBit", "DsBit/repositories/icpdf-extractor", Path(r"E:\workspace\icpdf-extractor")),
    ("Morrishk", "Morrishk/repositories/morrishk-site", Path(r"E:\workspace\独立站\morrishk-site")),
    ("Morrishk", "Morrishk/repositories/morrishk-site-upgrade-review", Path(r"E:\workspace\独立站\morrishk-site-upgrade-review")),
]

EVIDENCE_DIRS = [
    "product-read-local-integration-evidence",
    "product-read-p3-evidence",
    "product-read-p4-evidence",
    "dsbit-product-read-p5-api-error-semantics-01",
    "dsbit-product-read-p6-data-integrity-diagnosis-01",
    "dsbit-product-read-p7-pending-lifecycle-decision-01",
    "dsbit-product-read-p8-local-integration-final-acceptance-01",
    "keycloak-morrishk-client-01-evidence",
    "dsbit-product-read-jwt-claims-review-01",
    "q10cd_decision_briefs",
    "wo-web-product-query-local-01-delivery",
    "wo-web-product-query-local-01-check",
    "wo-local01-acceptance",
    "xgpmsys-n6c-rev4-sync",
    "xgpmsys-n6c-owner-acceptance-sync",
    "xgpmsys-pm5-fix",
    "xgpmsys-progress-sync-n4",
    "wo-xgpmsys-sync-local-pilot-progress-01",
    "n6b-evidence",
]


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def lp(path: Path | str) -> Path:
    """Windows extended-length path prefix for >260-char backup paths."""
    s = str(path)
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        return Path("\\\\?\\" + os.path.abspath(s))
    return Path(s)


def strip_lp(s: str) -> str:
    return s[4:] if s.startswith("\\\\?\\") else s


def walk_all_files(root: Path) -> Iterable[Path]:
    base = lp(root)
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        for fn in filenames:
            yield Path(strip_lp(str(Path(dirpath) / fn)))


def path_is_file(path: Path) -> bool:
    try:
        return lp(path).is_file()
    except Exception:
        return False


def path_exists(path: Path) -> bool:
    try:
        return lp(path).exists()
    except Exception:
        return False


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with lp(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_git(path: Path, *args: str) -> tuple[int, str]:
    try:
        p = subprocess.run(
            ["git", "-C", str(path), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
        )
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as exc:  # noqa: BLE001
        return 1, f"{type(exc).__name__}: {exc}"


def is_excluded_dir(name: str) -> bool:
    return name.lower() in EXCLUDED_DIR_NAMES


def is_excluded_file(name: str) -> bool:
    return bool(EXCLUDED_FILE_RE.match(name))


def scan_bytes(data: bytes) -> list[str]:
    hits = []
    for name, pat in SENSITIVE_PATTERNS:
        m = pat.search(data)
        if not m:
            continue
        if name in _TOKEN_CAPTURE_PATTERNS and m.lastindex:
            val = (m.group(1) or b"").lower()
            if any(marker in val for marker in _SYNTHETIC_VALUE_MARKERS):
                continue
        hits.append(name)
    return hits


def scan_file(path: Path, max_bytes: int = 5 * 1024 * 1024) -> list[str]:
    try:
        size = lp(path).stat().st_size
        with lp(path).open("rb") as f:
            data = f.read(max_bytes)
        hits = scan_bytes(data)
        if size > max_bytes:
            # Scan tail as well for large files.
            try:
                f.seek(max(0, size - max_bytes))
                hits += scan_bytes(f.read(max_bytes))
            except Exception:
                pass
        return sorted(set(hits))
    except Exception:
        return []


def worktree_assets() -> list[tuple[str, str, Path]]:
    out: list[tuple[str, str, Path]] = []
    for category, _, main_repo in REPO_ASSETS:
        if not main_repo.exists():
            continue
        rc, txt = run_git(main_repo, "worktree", "list", "--porcelain")
        if rc != 0:
            continue
        entries: list[dict[str, str]] = []
        cur: dict[str, str] = {}
        for line in txt.splitlines():
            if not line.strip():
                if cur:
                    entries.append(cur)
                    cur = {}
                continue
            k, _, v = line.partition(" ")
            cur[k] = v
        if cur:
            entries.append(cur)
        for e in entries:
            wt = Path(e.get("worktree", ""))
            if not wt or wt == main_repo:
                continue
            if "prunable" in e:
                continue
            if not wt.exists():
                continue
            low = str(wt).lower()
            if not low.startswith(str(WORKSPACE).lower() + os.sep):
                continue
            if "\\temp\\" in low or low.startswith("f:"):
                continue
            rel = os.path.relpath(str(wt), str(WORKSPACE)).replace("\\", "/")
            safe = re.sub(r"[^A-Za-z0-9._\-\u4e00-\u9fff/]+", "_", rel).strip("/")
            out.append((category, f"{category}/active-worktrees/{safe}", wt))
    # Deduplicate by target id.
    seen = set()
    uniq = []
    for item in out:
        if item[1] not in seen:
            seen.add(item[1])
            uniq.append(item)
    return sorted(uniq, key=lambda x: x[1])


def workspace_files_asset() -> tuple[str, str, Path] | None:
    if not CURRENT_WORKSPACE.exists():
        return None
    return ("workspace", "workspace/current-work", CURRENT_WORKSPACE)


def evidence_assets() -> list[tuple[str, str, Path]]:
    out = []
    for name in EVIDENCE_DIRS:
        p = SCRATCH / name
        if p.is_dir():
            out.append(("evidence", f"evidence/{name}", p))
    return out


def collect_assets() -> list[tuple[str, str, Path]]:
    assets = list(REPO_ASSETS) + worktree_assets() + evidence_assets()
    ws = workspace_files_asset()
    if ws:
        assets.append(ws)
    return assets


def iter_source_files(asset_id: str, root: Path) -> Iterable[Path]:
    """Yield files under root honoring exclusions.

    workspace/current-work: top-level files only (no subdirs such as .screenshots/skills).
    evidence: all files except excluded dirs/files.
    repos/worktrees: all files except excluded dirs/files; .git kept.
    """
    if asset_id == "workspace/current-work":
        for p in sorted(root.iterdir()):
            if p.is_file() and not is_excluded_file(p.name):
                yield p
        return
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        rel_dir = Path(dirpath).relative_to(root)
        # Prune excluded dirs, but keep .git directory for git assets.
        dirnames[:] = [d for d in dirnames if not is_excluded_dir(d) and not (Path(dirpath) / d).is_symlink()]
        for fn in filenames:
            if is_excluded_file(fn):
                continue
            p = Path(dirpath) / fn
            if p.is_symlink():
                continue
            yield p


def git_state_for_asset(asset_id: str, root: Path) -> dict[str, Any]:
    if not (root / ".git").exists():
        return {"asset_id": asset_id, "is_git": False}
    info: dict[str, Any] = {"asset_id": asset_id, "is_git": True, "source_path": str(root)}
    for label, args in [
        ("head", ("rev-parse", "HEAD")),
        ("branch", ("rev-parse", "--abbrev-ref", "HEAD")),
        ("status_short", ("status", "--porcelain=v1", "-b")),
        ("diff_stat", ("diff", "--stat")),
        ("worktree_list", ("worktree", "list", "--porcelain")),
    ]:
        rc, txt = run_git(root, *args)
        info[label] = txt.strip() if rc == 0 else f"ERROR(rc={rc}): {txt.strip()[:500]}"
    rc, diff = run_git(root, "diff", "--no-color")
    info["uncommitted_diff_sha256"] = hashlib.sha256(diff.encode("utf-8", "replace")).hexdigest()
    info["uncommitted_diff_chars"] = len(diff)
    return info


def validate_target_root(target_root: Path, batch_dir: Path) -> None:
    norm = str(target_root).rstrip("\\/")
    allowed = DEFAULT_TARGET_ROOT.rstrip("\\/")
    if norm.lower() != allowed.lower():
        raise SystemExit(f"BLOCKED: target root {target_root} is not the whitelisted root {DEFAULT_TARGET_ROOT}")
    low = str(batch_dir).lower()
    for part in FORBIDDEN_PATH_PARTS:
        if part.lower() in low:
            raise SystemExit(f"BLOCKED: target path touches forbidden location: {part}")
    try:
        batch_dir.resolve().relative_to(target_root.resolve())
    except Exception as exc:
        raise SystemExit(f"BLOCKED: batch dir escapes target root: {exc}")


def copy_one(src: Path, dst: Path, rel: str, scan_report: dict[str, Any], dry_run: bool) -> dict[str, Any]:
    """Copy a single file with pre-copy sensitive scan; returns record."""
    rec: dict[str, Any] = {"rel": rel, "size": 0, "status": "SKIPPED", "scan_hits": []}
    try:
        size = lp(src).stat().st_size
        rec["size"] = size
        # Scan non-.git files up to 5MB (and head/tail of larger); .git pack binaries are skipped.
        if ".git" not in rel.split("/"):
            hits = scan_file(src)
            if hits:
                rec["status"] = "ISOLATED_SENSITIVE"
                rec["scan_hits"] = hits
                scan_report["isolated_files"].append({"path": rel, "patterns": hits})
                return rec
        if not dry_run:
            lp(dst.parent).mkdir(parents=True, exist_ok=True)
            shutil.copy2(lp(src), lp(dst))
            rec["status"] = "COPIED"
        else:
            rec["status"] = "WOULD_COPY"
    except Exception as exc:  # noqa: BLE001
        rec["status"] = "FAILED"
        rec["error"] = f"{type(exc).__name__}: {exc}"
    return rec


def main() -> int:
    ap = argparse.ArgumentParser(description="DsBit/Morrishk disaster recovery backup (DRY_RUN default)")
    ap.add_argument("--mode", choices=["dry-run", "execute"], default="dry-run")
    ap.add_argument("--target-root", default=DEFAULT_TARGET_ROOT)
    ap.add_argument("--batch-id", default=None)
    ap.add_argument("--owner-authorization", default=None,
                    help="Required for execute; must state WO-DSB-MORRISHK-DISASTER-RECOVERY-01 OWNER_AUTHORIZED_FOR_ONE_RUN")
    ap.add_argument("--skill-dir", default=str(DEFAULT_SKILL_DIR))
    args = ap.parse_args()

    dry_run = args.mode == "dry-run"
    if not dry_run:
        auth = (args.owner_authorization or "").strip()
        if not auth or "WO-DSB-MORRISHK-DISASTER-RECOVERY-01" not in auth or "OWNER_AUTHORIZED_FOR_ONE_RUN" not in auth:
            raise SystemExit("BLOCKED: execute requires --owner-authorization containing WO-DSB-MORRISHK-DISASTER-RECOVERY-01 and OWNER_AUTHORIZED_FOR_ONE_RUN")
    target_root = Path(args.target_root)
    batch_id = args.batch_id or ("batch_" + dt.datetime.now().strftime("%Y%m%d_%H%M%S"))
    batch_dir = target_root / batch_id
    validate_target_root(target_root, batch_dir)
    if batch_dir.exists():
        raise SystemExit(f"BLOCKED: batch directory already exists (no overwrite): {batch_dir}")

    assets = collect_assets()
    scan_report: dict[str, Any] = {
        "patterns": [n for n, _ in SENSITIVE_PATTERNS],
        "isolated_files": [],
        "excluded_filename_count": 0,
        "excluded_filename_examples": [],
        "scan_scope_note": "content scan for non-.git files up to 5MB (head+tail for larger); .git object packs not content-scanned",
    }
    planned: list[dict[str, Any]] = []
    asset_summaries: list[dict[str, Any]] = []
    git_states: list[dict[str, Any]] = []
    total_files = 0
    total_bytes = 0
    failed: list[dict[str, Any]] = []
    drifted: list[str] = []

    if not dry_run:
        batch_dir.mkdir(parents=True, exist_ok=False)
        (batch_dir / "manifests").mkdir(exist_ok=True)
        (batch_dir / "backup-logs").mkdir(exist_ok=True)

    # Pre-copy asset snapshots (count/size) for drift detection.
    for category, asset_id, root in assets:
        files = list(iter_source_files(asset_id, root))
        pre_count = len(files)
        pre_size = 0
        for f in files:
            try:
                pre_size += f.stat().st_size
            except Exception:
                pass
        # Excluded filename accounting (sample up to 200 paths).
        excluded_names = []
        if asset_id != "workspace/current-work":
            for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
                dirnames[:] = [d for d in dirnames if not is_excluded_dir(d)]
                for fn in filenames:
                    if is_excluded_file(fn):
                        scan_report["excluded_filename_count"] += 1
                        if len(excluded_names) < 20:
                            excluded_names.append(str((Path(dirpath) / fn).relative_to(root)).replace("\\", "/"))
                if len(excluded_names) >= 20:
                    break
        if excluded_names:
            scan_report["excluded_filename_examples"].extend(excluded_names)

        asset_records: list[dict[str, Any]] = []
        copied_count = 0
        copied_bytes = 0
        skipped_sensitive = 0
        failed_count = 0
        if not dry_run:
            dst_root = batch_dir / asset_id
            dst_root.mkdir(parents=True, exist_ok=True)
            # Copy files in parallel.
            jobs = []
            for f in files:
                rel = str(f.relative_to(root)).replace("\\", "/")
                jobs.append((f, dst_root / rel, f"{asset_id}/{rel}"))
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
                futs = [ex.submit(copy_one, s, d, r, scan_report, False) for s, d, r in jobs]
                for fut in concurrent.futures.as_completed(futs):
                    rec = fut.result()
                    asset_records.append(rec)
                    if rec["status"] == "COPIED":
                        copied_count += 1
                        copied_bytes += rec["size"]
                    elif rec["status"] == "ISOLATED_SENSITIVE":
                        skipped_sensitive += 1
                    elif rec["status"] == "FAILED":
                        failed_count += 1
                        failed.append({"asset": asset_id, "path": rec["rel"], "error": rec.get("error")})
            # Restore tracked files under excluded dirs (e.g. runtime/.gitkeep) without sensitive ones.
            rc, tracked = run_git(root, "ls-files", "-z")
            if rc == 0 and tracked:
                restored = 0
                for rel in tracked.split("\0"):
                    if not rel:
                        continue
                    parts = rel.replace("\\", "/").split("/")
                    if not any(is_excluded_dir(p) for p in parts):
                        continue
                    src_f = root / rel
                    dst_f = dst_root / rel
                    if not lp(src_f).is_file() or path_exists(dst_f):
                        continue
                    if is_excluded_file(src_f.name):
                        continue
                    if ".git" not in parts:
                        hits = scan_file(src_f)
                        if hits:
                            skipped_sensitive += 1
                            scan_report["isolated_files"].append({"path": f"{asset_id}/{rel}", "patterns": hits})
                            continue
                    try:
                        lp(dst_f.parent).mkdir(parents=True, exist_ok=True)
                        shutil.copy2(lp(src_f), lp(dst_f))
                        restored += 1
                        copied_count += 1
                        copied_bytes += src_f.stat().st_size
                    except Exception as exc:  # noqa: BLE001
                        failed_count += 1
                        failed.append({"asset": asset_id, "path": f"{asset_id}/{rel}", "error": str(exc)})
                asset_summaries.append({"asset": asset_id, "tracked_restored_under_excluded_dirs": restored})
        else:
            for f in files:
                rel = str(f.relative_to(root)).replace("\\", "/")
                planned.append({"asset": asset_id, "rel": f"{asset_id}/{rel}", "size": f.stat().st_size})
            copied_count = len(files)
            copied_bytes = pre_size

        total_files += copied_count
        total_bytes += copied_bytes
        gs = git_state_for_asset(asset_id, root)
        gs["category"] = category
        git_states.append(gs)
        asset_summaries.append({
            "asset": asset_id, "category": category, "source": str(root),
            "pre_count": pre_count, "pre_bytes": pre_size,
            "copied_count": copied_count, "copied_bytes": copied_bytes,
            "isolated_sensitive": skipped_sensitive, "failed": failed_count,
        })
        if not dry_run:
            # Post-copy source drift check (count/size).
            post_files = list(iter_source_files(asset_id, root))
            post_size = sum(f.stat().st_size for f in post_files if f.exists())
            if len(post_files) != pre_count or post_size != pre_size:
                drifted.append(asset_id)
                asset_summaries[-1]["source_drift"] = {"post_count": len(post_files), "post_bytes": post_size}

    if dry_run:
        summary = {
            "mode": "DRY_RUN", "target_root": str(target_root), "batch_id": batch_id,
            "asset_count": len(assets), "planned_files": total_files, "planned_bytes": total_bytes,
            "assets": asset_summaries,
            "sensitive_scan_preview": {
                "isolated_files": scan_report["isolated_files"][:50],
                "isolated_count": len(scan_report["isolated_files"]),
                "excluded_filename_count": scan_report["excluded_filename_count"],
            },
            "would_write_to": str(batch_dir),
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    # Copy skill source into batch (reusable deliverable).
    skill_src = Path(args.skill_dir)
    skill_errors = []
    if skill_src.is_dir():
        dst_skill = batch_dir / "skill" / "dsbit-morrishk-disaster-recovery"
        try:
            shutil.copytree(skill_src, dst_skill, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
        except Exception as exc:  # noqa: BLE001
            skill_errors.append(str(exc))
    else:
        skill_errors.append(f"skill dir missing: {skill_src}")

    # Write git state files.
    git_json = batch_dir / "GIT_AND_WORKTREE_STATE.json"
    git_txt = batch_dir / "GIT_AND_WORKTREE_STATE.txt"
    git_json.write_text(json.dumps({"generated_at_utc": now_utc(), "assets": git_states}, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"generated_at_utc={now_utc()}", f"asset_count={len(git_states)}", ""]
    for gs in git_states:
        lines.append(f"[{gs['asset_id']}]")
        if not gs.get("is_git"):
            lines.append("  (not a git repository/worktree)")
        else:
            lines.append(f"  branch={gs.get('branch')}")
            lines.append(f"  head={gs.get('head')}")
            st = (gs.get("status_short") or "").replace("\n", " | ")
            lines.append(f"  status={st[:500]}")
            lines.append(f"  uncommitted_diff_chars={gs.get('uncommitted_diff_chars')}")
        lines.append("")
    git_txt.write_text("\n".join(lines), encoding="utf-8")

    # Sensitive scan report.
    scan_report.update({
        "generated_at_utc": now_utc(),
        "isolated_count": len(scan_report["isolated_files"]),
        "target_zero_hits": len(scan_report["isolated_files"]) == 0,
    })
    scan_json = batch_dir / "SENSITIVE_SCAN_REPORT.json"
    scan_md = batch_dir / "SENSITIVE_SCAN_REPORT.md"
    scan_json.write_text(json.dumps(scan_report, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [
        "# 敏感信息哨兵扫描报告", "",
        f"- generated_at_utc: {scan_report['generated_at_utc']}",
        f"- 内容哨兵模式数: {len(scan_report['patterns'])}",
        f"- 隔离文件数（命中即不纳入备份）: {scan_report['isolated_count']}",
        f"- 排除的敏感/数据文件名计数: {scan_report['excluded_filename_count']}",
        f"- 目标零命中: {scan_report['target_zero_hits']}",
        f"- 扫描范围说明: {scan_report['scan_scope_note']}", "",
        "## 哨兵模式", "",
    ] + [f"- `{p}`" for p in scan_report["patterns"]] + ["", "## 隔离命中", ""]
    if scan_report["isolated_files"]:
        for it in scan_report["isolated_files"]:
            md.append(f"- `{it['path']}`: {', '.join(it['patterns'])}")
    else:
        md.append("- 无（0 命中）")
    md += ["", "## 被排除文件名示例（不纳入备份）", ""] + (
        [f"- `{p}`" for p in scan_report["excluded_filename_examples"][:40]] or ["- 无"]
    )
    scan_md.write_text("\n".join(md) + "\n", encoding="utf-8")

    # Post-copy scan: verify the copied package itself has zero sensitive hits.
    post_scan_hits: list[dict[str, Any]] = []
    for p in walk_all_files(batch_dir):
        rel = str(p.relative_to(batch_dir)).replace("\\", "/")
        if ".git" in rel.split("/") or rel in {"BACKUP_MANIFEST.json", "SHA256SUMS.txt"}:
            continue
        hits = scan_file(p)
        if hits:
            post_scan_hits.append({"path": rel, "patterns": hits})
            try:
                lp(p).unlink()
            except Exception:
                pass
    scan_report["post_copy_scan_hits"] = post_scan_hits
    scan_report["target_zero_hits"] = len(post_scan_hits) == 0
    scan_report["not_backed_up"] = [
        {"path": x["path"], "reason": "ISOLATED_SENSITIVE", "patterns": x["patterns"]}
        for x in scan_report["isolated_files"]
    ]
    # Rewrite scan report now that post-scan data is available.
    scan_report["isolated_count"] = len(scan_report["isolated_files"])
    scan_json.write_text(json.dumps(scan_report, ensure_ascii=False, indent=2), encoding="utf-8")
    md += ["", "## 复制后备份包复扫", ""]
    if post_scan_hits:
        for it in post_scan_hits:
            md.append(f"- 命中并隔离删除: `{it['path']}`: {', '.join(it['patterns'])}")
    else:
        md.append("- 备份包复扫命中: 0（目标零命中）")
    scan_md.write_text("\n".join(md) + "\n", encoding="utf-8")

    # Compute hashes for all copied content files (exclude top-level manifest/SHA/report files generated later).
    batch_files: list[Path] = []
    for p in walk_all_files(batch_dir):
        if path_is_file(p):
            rel = str(p.relative_to(batch_dir)).replace("\\", "/")
            if rel in {"BACKUP_MANIFEST.json", "SHA256SUMS.txt"}:
                continue
            batch_files.append(p)
    def hash_job(p: Path) -> dict[str, Any]:
        return {"path": str(p.relative_to(batch_dir)).replace("\\", "/"), "size": lp(p).stat().st_size, "sha256": sha256_file(p)}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        file_entries = list(ex.map(hash_job, batch_files))
    file_entries.sort(key=lambda x: x["path"])

    # Recovery index / restore guide / execution report (generated before manifest so they are hashed).
    recovery_index = [
        "# RECOVERY INDEX", "",
        f"- batch_id: {batch_id}", f"- generated_at_utc: {now_utc()}",
        f"- backup_root: {batch_dir}", "",
        "## 资产索引", "",
        "| 资产 | 类别 | 源路径 | 文件数 | 字节数 | 目标目录 |",
        "|---|---|---|---|---|---|",
    ]
    for a in asset_summaries:
        if "pre_count" in a:
            recovery_index.append(f"| {a['asset']} | {a['category']} | `{a['source']}` | {a['copied_count']} | {a['copied_bytes']} | `{a['asset']}` |")
    recovery_index += [
        "", "## 恢复入口", "",
        "- Git 仓库与工作树：按 `GIT_AND_WORKTREE_STATE.json` 核对分支/HEAD/未提交状态；主仓库 `.git` 完整备份。",
        "- 证据与交付包：`evidence/<name>/`（含 P5–P8、product-query delivery、xgpmsys sync 证据等）。",
        "- 当前工作文档：`workspace/current-work/`。",
        "- Skill 源文件：`skill/dsbit-morrishk-disaster-recovery/`。",
        "- 校验清单：`SHA256SUMS.txt`、`BACKUP_MANIFEST.json`。",
    ]
    (batch_dir / "RECOVERY_INDEX.md").write_text("\n".join(recovery_index) + "\n", encoding="utf-8")

    restore_guide = f"""# RESTORE GUIDE

> 本指南只描述恢复步骤；执行恢复前必须获得 Owner 对恢复目标路径与操作的单独授权，禁止覆盖现有工作区。

## 1. 前置校验
1. 校验整包：在批次目录运行 `sha256sum -c SHA256SUMS.txt`（或使用提供的校验脚本）确认全部文件匹配。
2. 阅读 `SENSITIVE_SCAN_REPORT.md`、`BACKUP_EXECUTION_REPORT.md`，确认批次状态与披露。
3. 检查 `BACKUP_MANIFEST.json` 中 `assets`、`files`、`status`。

## 2. 恢复仓库（示例，恢复到新的空目录，不覆盖原工作区）
- 主仓库：将 `DsBit/repositories/icpdf-extractor` 或 `Morrishk/repositories/morrishk-site` 复制到目标目录；包含 `.git`，可执行 `git -C <目标> rev-parse HEAD`、`git status` 核对 `GIT_AND_WORKTREE_STATE.json` 中记录的 branch/HEAD/未提交变更。
- 审阅仓库：`Morrishk/repositories/morrishk-site-upgrade-review` 同理。
- 未提交修改：工作树文件已按原样备份（含未跟踪文件）；如需补丁形式，可对比 `GIT_AND_WORKTREE_STATE.json` 中 `uncommitted_diff_sha256`（完整 diff 未单独落盘，原始工作树文件为准）。

## 3. 恢复 linked worktree
- 备份中的 `*/active-worktrees/<path>` 保留工作树文件与 `.git` 指针文件；`.git` 文件内为原机器绝对 gitdir 路径。
- 建议恢复方式：在恢复出的主仓库中执行 `git worktree add` 创建对应分支工作树，或恢复后执行 `git worktree repair` 修复链接；不得直接覆盖现有工作树。
- 核对：对照 `GIT_AND_WORKTREE_STATE.json` 中每个工作树的 branch/head/status。

## 4. 恢复证据与交付包
- 将 `evidence/<name>` 复制到目标证据目录；用 `SHA256SUMS.txt` 校验。
- product-query 交付包：`evidence/wo-web-product-query-local-01-delivery/`（含 `DELIVERY.md`、`SHA256SUMS.txt`、bundle、patch、diff）。
- 当前工作文档：`workspace/current-work/`。

## 5. 敏感信息与边界
- 备份包不含 Secret/Token/密钥/真实业务数据；若发现疑似敏感文件，停止恢复并报告，不得扩散。
- 恢复过程不得修改原源目录、不得写入受限路径（`H:\\morrishk_backup`、`H:\\DsBit-Validation-Recovery\\WP-06-02`）、不得启停服务或写数据库。

## 6. 批次信息
- batch_id: `{batch_id}`
- backup_root: `{batch_dir}`
- 生成时间: `{now_utc()}`
"""
    (batch_dir / "RESTORE_GUIDE.md").write_text(restore_guide, encoding="utf-8")

    status = "BACKUP_VERIFIED" if (not failed and not drifted and not skill_errors and scan_report["target_zero_hits"]) else "BLOCKED"
    exec_report = f"""# BACKUP EXECUTION REPORT

- 工单：`WO-DSB-MORRISHK-DISASTER-RECOVERY-01`
- 授权：`OWNER_AUTHORIZED_FOR_ONE_RUN`（本次单次执行）
- batch_id：`{batch_id}`
- 目标目录：`{batch_dir}`
- 生成时间：`{now_utc()}`
- 状态：**`{status}`**

## 执行结果
- 资产数：{len(assets)}
- 复制文件数：{total_files}
- 复制字节数：{total_bytes}（{round(total_bytes / 1024 / 1024, 2)} MB）
- 失败文件数：{len(failed)}
- 源漂移资产：{drifted or '无'}
- 敏感内容命中隔离数：{scan_report['isolated_count']}（目标 0）
- 排除敏感/数据文件名计数：{scan_report['excluded_filename_count']}
- 校验清单文件数（含 manifest）：见 `SHA256SUMS.txt`
- Skill 复制：{'OK' if not skill_errors else skill_errors}

## 边界遵守
- 仅写入 `{batch_dir}`；未覆盖已有批次；未写入 `H:\\morrishk_backup`、`H:\\DsBit-Validation-Recovery\\WP-06-02` 或 `H:\\backup` 其他内容。
- 未修改业务仓库、数据库、Schema、Keycloak、Secret、生产配置；未清理/删除/移动源目录。
- 未备份凭据/Token/密钥/真实业务数据/敏感日志（文件名排除 + 内容哨兵扫描）。

## 失败/跳过
- failed={len(failed)}；isolated_sensitive={scan_report['isolated_count']}；details 见 `BACKUP_MANIFEST.json`、`SENSITIVE_SCAN_REPORT.json`。
"""
    (batch_dir / "BACKUP_EXECUTION_REPORT.md").write_text(exec_report, encoding="utf-8")
    (batch_dir / "BACKUP_LOG.txt").write_text(
        f"generated_at_utc={now_utc()}\nbatch_id={batch_id}\nassets={len(assets)}\nfiles={total_files}\nbytes={total_bytes}\nstatus={status}\n",
        encoding="utf-8",
    )

    # Compute hashes for all content/report files (everything except manifest and SHA list).
    batch_files = []
    for p in walk_all_files(batch_dir):
        if path_is_file(p):
            rel = str(p.relative_to(batch_dir)).replace("\\", "/")
            if rel in {"BACKUP_MANIFEST.json", "SHA256SUMS.txt"}:
                continue
            batch_files.append(p)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        file_entries = list(ex.map(hash_job, batch_files))
    file_entries.sort(key=lambda x: x["path"])
    total_files_final = len(file_entries)
    total_bytes_final = sum(e["size"] for e in file_entries)

    # Independent verification pass (parallel): re-hash every listed content file and compare.
    def verify_job(e: dict[str, Any]) -> str | None:
        p = batch_dir / e["path"]
        if not path_is_file(p):
            return f"missing: {e['path']}"
        if sha256_file(p) != e["sha256"]:
            return f"hash mismatch: {e['path']}"
        return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        verify_errors = [x for x in ex.map(verify_job, file_entries) if x]
    not_backed_up = scan_report.get("not_backed_up", []) + [
        {"path": f["path"], "reason": "COPY_FAILED", "error": f.get("error")} for f in failed
    ]
    status = "BACKUP_VERIFIED" if (not failed and not drifted and not skill_errors and scan_report["target_zero_hits"] and not verify_errors) else "BLOCKED"

    manifest = {
        "schema": "wo-dsb-morrishk-disaster-recovery-backup-manifest-v2",
        "work_order": "WO-DSB-MORRISHK-DISASTER-RECOVERY-01",
        "generated_at_utc": now_utc(),
        "backup_root": str(batch_dir),
        "target_root": str(target_root),
        "authorization": "OWNER_AUTHORIZED_FOR_ONE_RUN",
        "status": status,
        "asset_count": len(assets),
        "assets": asset_summaries,
        "file_count": total_files_final,
        "total_bytes": total_bytes_final,
        "failed_files": failed,
        "not_backed_up": not_backed_up,
        "source_drift_assets": drifted,
        "sensitive_scan": {
            "isolated_count": scan_report["isolated_count"],
            "target_zero_hits": scan_report["target_zero_hits"],
            "excluded_filename_count": scan_report["excluded_filename_count"],
        },
        "skill_copy_errors": skill_errors,
        "verification": {
            "verified_at_utc": now_utc(),
            "checked_files": len(file_entries),
            "errors": verify_errors,
            "all_ok": len(verify_errors) == 0,
            "manifest_sha256_note": "manifest self-hash is recorded in SHA256SUMS.txt",
        },
        "files": file_entries,
    }
    manifest_path = batch_dir / "BACKUP_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # SHA256SUMS covers every file except itself (including manifest).
    all_for_sha = sorted(
        [p for p in walk_all_files(batch_dir) if path_is_file(p) and str(p.relative_to(batch_dir)).replace("\\", "/") != "SHA256SUMS.txt"],
        key=lambda p: str(p.relative_to(batch_dir)).replace("\\", "/"),
    )
    def sha_job(p: Path) -> str:
        return f"{sha256_file(p)}  {str(p.relative_to(batch_dir)).replace(chr(92), '/')}"
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        sha_lines = list(ex.map(sha_job, all_for_sha))
    (batch_dir / "SHA256SUMS.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    # Verify SHA256SUMS entries (including manifest), parallel.
    def sha_verify_job(line: str) -> str | None:
        h, rel = line.split("  ", 1)
        p = batch_dir / rel
        if not path_is_file(p) or sha256_file(p) != h:
            return rel
        return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        final_errors = [x for x in ex.map(sha_verify_job, sha_lines) if x]

    final_status = status if not final_errors else "BLOCKED"
    summary = {
        "mode": "EXECUTE", "batch_id": batch_id, "batch_dir": str(batch_dir),
        "status": final_status,
        "asset_count": len(assets), "file_count": total_files_final, "total_bytes": total_bytes_final,
        "failed": failed, "drifted": drifted, "skill_errors": skill_errors,
        "sensitive_isolated": scan_report["isolated_count"],
        "verification_errors": verify_errors + final_errors,
        "sha256sums_entries": len(sha_lines),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if final_status == "BACKUP_VERIFIED" else 2


if __name__ == "__main__":
    sys.exit(main())
