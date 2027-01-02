"""Tests for the reusable DsBit/Morrishk disaster recovery skill (stdlib + pytest)."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "dr_backup.py"
spec = importlib.util.spec_from_file_location("dr_backup", SCRIPT)
dr = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(dr)

AUTH = "WO-DSB-MORRISHK-DISASTER-RECOVERY-01 OWNER_AUTHORIZED_FOR_ONE_RUN"


def _setup_sandbox(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, files: dict[str, bytes] | None = None):
    allowed = tmp_path / "allowed-root"
    allowed.mkdir()
    src = tmp_path / "src-repo"
    src.mkdir()
    for rel, content in (files or {"README.md": b"hello", "src/app.py": b"print('x')\n"}).items():
        p = src / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content)
    skill_dir = tmp_path / "skill-src"
    (skill_dir / "scripts").mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("skill test", encoding="utf-8")
    monkeypatch.setattr(dr, "DEFAULT_TARGET_ROOT", str(allowed))
    monkeypatch.setattr(dr, "collect_assets", lambda: [("test", "test/repo", src)])
    return allowed, src, skill_dir


def _run_main(monkeypatch: pytest.MonkeyPatch, argv: list[str]) -> int:
    monkeypatch.setattr(sys, "argv", ["dr_backup.py", *argv])
    return dr.main()


def test_dry_run_default_writes_nothing(tmp_path, monkeypatch):
    allowed, src, skill_dir = _setup_sandbox(tmp_path, monkeypatch)
    rc = _run_main(monkeypatch, ["--mode", "dry-run", "--batch-id", "b1", "--skill-dir", str(skill_dir)])
    assert rc == 0
    assert not (allowed / "b1").exists()
    assert list(allowed.iterdir()) == []


def test_execute_requires_owner_authorization(tmp_path, monkeypatch):
    allowed, src, skill_dir = _setup_sandbox(tmp_path, monkeypatch)
    with pytest.raises(SystemExit) as exc:
        _run_main(monkeypatch, ["--mode", "execute", "--batch-id", "b1", "--skill-dir", str(skill_dir)])
    assert "BLOCKED" in str(exc.value)
    assert not (allowed / "b1").exists()


def test_execute_rejects_non_whitelisted_target(tmp_path, monkeypatch):
    _, src, skill_dir = _setup_sandbox(tmp_path, monkeypatch)
    other = tmp_path / "other-root"
    other.mkdir()
    with pytest.raises(SystemExit) as exc:
        _run_main(monkeypatch, ["--mode", "execute", "--batch-id", "b1", "--target-root", str(other),
                                "--owner-authorization", AUTH, "--skill-dir", str(skill_dir)])
    assert "BLOCKED" in str(exc.value)
    assert not (other / "b1").exists()


def test_forbidden_paths_rejected(tmp_path, monkeypatch):
    allowed, _, _ = _setup_sandbox(tmp_path, monkeypatch)
    with pytest.raises(SystemExit):
        dr.validate_target_root(Path(r"H:\backup\DsBit-Morrishk-Disaster-Recovery"), Path(r"H:\morrishk_backup\batch"))
    with pytest.raises(SystemExit):
        dr.validate_target_root(Path(r"H:\backup\DsBit-Morrishk-Disaster-Recovery"),
                                Path(r"H:\backup\DsBit-Morrishk-Disaster-Recovery\WP-06-02\batch"))
    # Valid whitelisted target + batch passes.
    dr.validate_target_root(allowed, allowed / "b1")


def test_existing_batch_is_not_overwritten(tmp_path, monkeypatch):
    allowed, src, skill_dir = _setup_sandbox(tmp_path, monkeypatch)
    existing = allowed / "b1"
    existing.mkdir()
    sentinel = existing / "keep.txt"
    sentinel.write_text("do not overwrite", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        _run_main(monkeypatch, ["--mode", "execute", "--batch-id", "b1", "--owner-authorization", AUTH,
                                "--skill-dir", str(skill_dir)])
    assert "already exists" in str(exc.value)
    assert sentinel.read_text(encoding="utf-8") == "do not overwrite"


def test_execute_success_manifest_and_sha_verified(tmp_path, monkeypatch):
    allowed, src, skill_dir = _setup_sandbox(tmp_path, monkeypatch,
                                              {"README.md": b"hello", "src/app.py": b"print('x')\n",
                                               ".env.example": b"EXAMPLE_ONLY=1\n"})
    rc = _run_main(monkeypatch, ["--mode", "execute", "--batch-id", "b_ok", "--owner-authorization", AUTH,
                                 "--skill-dir", str(skill_dir)])
    assert rc == 0
    batch = allowed / "b_ok"
    for name in ("BACKUP_MANIFEST.json", "SHA256SUMS.txt", "SENSITIVE_SCAN_REPORT.md",
                 "GIT_AND_WORKTREE_STATE.json", "RECOVERY_INDEX.md", "RESTORE_GUIDE.md",
                 "BACKUP_EXECUTION_REPORT.md"):
        assert (batch / name).is_file(), name
    manifest = json.loads((batch / "BACKUP_MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "BACKUP_VERIFIED"
    assert manifest["verification"]["all_ok"] is True
    assert (batch / "test/repo/README.md").read_bytes() == b"hello"
    assert (batch / "test/repo/.env.example").read_bytes() == b"EXAMPLE_ONLY=1\n"
    assert (batch / "skill/dsbit-morrishk-disaster-recovery/SKILL.md").read_text(encoding="utf-8") == "skill test"
    # Verify every SHA256SUMS entry independently.
    lines = (batch / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    assert lines
    for line in lines:
        h, rel = line.split("  ", 1)
        assert dr.sha256_file(batch / rel) == h, rel


def test_sensitive_files_and_content_are_isolated(tmp_path, monkeypatch):
    # Build sentinel literals dynamically so this test source itself is scan-clean.
    files = {
        "README.md": b"ok",
        "local-secrets.env": ("XGPMS_DEFAULT_" + "PASSWORD=supersecret123").encode(),
        "notes.txt": ("prefix\n-----BEGIN " + "PRIVATE KEY-----\nMIIE...\n").encode(),
    }
    allowed, src, skill_dir = _setup_sandbox(tmp_path, monkeypatch, files)
    rc = _run_main(monkeypatch, ["--mode", "execute", "--batch-id", "b_sens", "--owner-authorization", AUTH,
                                 "--skill-dir", str(skill_dir)])
    assert rc == 0
    batch = allowed / "b_sens"
    assert not (batch / "test/repo/local-secrets.env").exists()
    assert not (batch / "test/repo/notes.txt").exists()
    scan = json.loads((batch / "SENSITIVE_SCAN_REPORT.json").read_text(encoding="utf-8"))
    assert scan["isolated_count"] >= 1
    assert scan["target_zero_hits"] is True  # copied package itself has zero hits
    assert any(it["path"].endswith("notes.txt") for it in scan["isolated_files"])
    manifest = json.loads((batch / "BACKUP_MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "BACKUP_VERIFIED"
    assert any(it["path"].endswith("notes.txt") and it["reason"] == "ISOLATED_SENSITIVE"
               for it in manifest["not_backed_up"])


def test_sensitive_scan_patterns(tmp_path):
    f = tmp_path / "sample.txt"
    payload = (
        "Authorization: Bearer " + "abcdefghijklmnopqrstuvwxyz123456\n"
        + "eyJhbGciOiJSUzI1NiJ9." + "eyJzdWIiOiIxMjM0NTY3ODkwIn0." + "c2lnbmF0dXJlMTIzNDU2\n"
        + "client_" + "secret = \"abcdefghijklmnopqrstuvwx\"\n"
    )
    f.write_text(payload, encoding="utf-8")
    hits = dr.scan_file(f)
    assert "bearer_long" in hits
    assert "jwt_like" in hits
    assert "client_secret_literal" in hits


def test_failed_copy_blocks_without_scope_expansion(tmp_path, monkeypatch):
    allowed, src, skill_dir = _setup_sandbox(tmp_path, monkeypatch, {"a.txt": b"a", "b.txt": b"b"})
    real_copy = dr.shutil.copy2

    def flaky_copy(s, d, *args, **kwargs):
        if Path(s).name == "b.txt":
            raise PermissionError("simulated read failure")
        return real_copy(s, d, *args, **kwargs)

    monkeypatch.setattr(dr.shutil, "copy2", flaky_copy)
    rc = _run_main(monkeypatch, ["--mode", "execute", "--batch-id", "b_fail", "--owner-authorization", AUTH,
                                 "--skill-dir", str(skill_dir)])
    assert rc == 2
    batch = allowed / "b_fail"
    manifest = json.loads((batch / "BACKUP_MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "BLOCKED"
    assert any(item["path"].endswith("b.txt") for item in manifest["failed_files"])
    # Only the batch directory was created under allowed root.
    assert [p.name for p in allowed.iterdir()] == ["b_fail"]


def test_git_state_and_uncommitted_work_backed_up(tmp_path, monkeypatch):
    allowed, src, skill_dir = _setup_sandbox(tmp_path, monkeypatch, {"README.md": b"v1\n"})
    subprocess.run(["git", "-C", str(src), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(src), "config", "user.email", "test@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(src), "config", "user.name", "Test"], check=True)
    subprocess.run(["git", "-C", str(src), "add", "."], check=True)
    subprocess.run(["git", "-C", str(src), "commit", "-q", "-m", "init"], check=True)
    (src / "README.md").write_text("v2-uncommitted\n", encoding="utf-8")
    (src / "untracked.txt").write_text("new work\n", encoding="utf-8")
    rc = _run_main(monkeypatch, ["--mode", "execute", "--batch-id", "b_git", "--owner-authorization", AUTH,
                                 "--skill-dir", str(skill_dir)])
    assert rc == 0
    batch = allowed / "b_git"
    gs = json.loads((batch / "GIT_AND_WORKTREE_STATE.json").read_text(encoding="utf-8"))
    entry = next(a for a in gs["assets"] if a["asset_id"] == "test/repo")
    assert entry["is_git"] is True
    assert len(entry["head"]) == 40
    assert "README.md" in entry["status_short"]
    assert "untracked.txt" in entry["status_short"]
    assert (batch / "test/repo/README.md").read_text(encoding="utf-8") == "v2-uncommitted\n"
    assert (batch / "test/repo/untracked.txt").read_text(encoding="utf-8") == "new work\n"
