import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

WORK = Path(r'E:\workspace\.scratch\wo-morrishk-dsbit-p8-a1-recovery-readiness-remediation-01')
SANDBOX = WORK / 'sandbox'
SCRIPTS = WORK / 'scripts'
F_ROOT = SANDBOX / 'F'
BACKUPS = SANDBOX / 'backups'
PKG = SANDBOX / 'pkg'
FAKE_JAVA_HOME = SANDBOX / 'fake-java'
RESULTS = []
LOG_LINES = []


def log(msg):
    print(msg)
    LOG_LINES.append(str(msg))


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def run_ps(script, args, timeout=120):
    env = os.environ.copy()
    env['JAVA_HOME'] = str(FAKE_JAVA_HOME)
    cmd = ['powershell.exe', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', str(SCRIPTS / script)] + [str(a) for a in args]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    log(f'--- {script} args={args} exit={p.returncode}')
    if p.stdout.strip():
        log(p.stdout.strip())
    if p.stderr.strip():
        log('STDERR: ' + p.stderr.strip())
    return p.returncode, p.stdout, p.stderr


def run_ps_command(command, timeout=60):
    env = os.environ.copy()
    env['JAVA_HOME'] = str(FAKE_JAVA_HOME)
    p = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-Command', command], capture_output=True, text=True, timeout=timeout, env=env)
    log(f'--- ps-command exit={p.returncode}')
    if p.stdout.strip():
        log(p.stdout.strip())
    if p.stderr.strip():
        log('STDERR: ' + p.stderr.strip())
    return p.returncode, p.stdout, p.stderr


def assert_true(cond, name, detail=''):
    if cond:
        RESULTS.append((name, 'PASS', detail))
        log(f'[PASS] {name} {detail}')
    else:
        RESULTS.append((name, 'FAIL', detail))
        log(f'[FAIL] {name} {detail}')
        raise AssertionError(f'{name} {detail}')


def setup_fake_java_home():
    (FAKE_JAVA_HOME / 'bin').mkdir(parents=True, exist_ok=True)
    shutil.copy2(F_ROOT / 'bin' / 'fakejava.exe', FAKE_JAVA_HOME / 'bin' / 'java.exe')


def write_root_files(valid_h2=True):
    for d in ['app/keycloak-26.8.4/bin', 'app/keycloak-26.8.4/conf', 'app/keycloak-26.8.4/lib', 'data/keycloak', 'run', 'secrets', 'logs']:
        (F_ROOT / d).mkdir(parents=True, exist_ok=True)
    (F_ROOT / 'app/keycloak-26.8.4/version.txt').write_text('Keycloak 26.8.4\n', encoding='utf-8')
    (F_ROOT / 'app/keycloak-26.8.4/bin/kc.bat').write_text('@echo off\r\necho mock placeholder\r\n', encoding='ascii')
    (F_ROOT / 'app/keycloak-26.8.4/conf/keycloak.conf').write_text('# synthetic test config\n', encoding='utf-8')
    (F_ROOT / 'app/keycloak-26.8.4/lib/fake.jar').write_bytes(b'SYNTHETIC-APP-FILE')
    if valid_h2:
        (F_ROOT / 'data/keycloak/dsbit_auth.mv.db').write_bytes(b'SYNTHETIC-H2-DATA-' * 64)
        (F_ROOT / 'data/keycloak/dsbit_auth.trace.db').write_bytes(b'SYNTHETIC-TRACE-' * 8)
    (F_ROOT / 'run/bootstrap.done').write_text('done\n', encoding='utf-8')
    (F_ROOT / 'secrets/local-secrets.env').write_text('KC_BOOTSTRAP_ADMIN_USERNAME=synthetic-admin\nKC_BOOTSTRAP_ADMIN_PASSWORD=synthetic-password\n', encoding='utf-8')
    (F_ROOT / 'logs/keycloak.log').write_text('synthetic log\n', encoding='utf-8')


def setup_package():
    if PKG.exists():
        shutil.rmtree(PKG)
    (PKG / 'scripts').mkdir(parents=True, exist_ok=True)
    (PKG / 'docs').mkdir(parents=True, exist_ok=True)
    (PKG / 'scripts/common.ps1').write_text('# synthetic package common\n', encoding='utf-8')
    (PKG / 'docs/operations.md').write_text('# synthetic operations\n', encoding='utf-8')
    entries = []
    for p in sorted(PKG.rglob('*')):
        if p.is_file() and p.name != 'SHA256SUMS.txt':
            rel = p.relative_to(PKG).as_posix()
            entries.append(f'{sha256_file(p)} *{rel}')
    (PKG / 'SHA256SUMS.txt').write_text('\n'.join(entries) + '\n', encoding='utf-8')


def wait_port_free(port, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        s = socket.socket()
        try:
            s.bind(('127.0.0.1', port))
            s.close()
            return True
        except OSError:
            s.close()
            time.sleep(0.2)
    return False


def wait_http(url, timeout=15):
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.2)
    return False


def spawn_fake(exe_name, marker):
    creationflags = getattr(subprocess, 'CREATE_NEW_CONSOLE', 0) | getattr(subprocess, 'CREATE_NEW_PROCESS_GROUP', 0)
    exe = F_ROOT / 'bin' / exe_name
    p = subprocess.Popen([str(exe), str(marker)], creationflags=creationflags)
    end = time.time() + 10
    while time.time() < end:
        if Path(str(marker) + '.started').exists():
            return p
        time.sleep(0.1)
    raise RuntimeError('fake process did not start: ' + exe_name)


def kill_proc(p):
    if p and p.poll() is None:
        try:
            p.kill()
        except Exception:
            pass
        try:
            p.wait(timeout=5)
        except Exception:
            pass


def main():
    if SANDBOX.exists():
        # preserve bin fixtures and mock_keycloak.py; clean everything else under F and backups/pkg
        pass
    (F_ROOT / 'bin').mkdir(parents=True, exist_ok=True)
    setup_fake_java_home()
    # clean previous mutable state
    for d in ['app', 'data', 'run', 'secrets', 'logs']:
        p = F_ROOT / d
        if p.exists():
            shutil.rmtree(p)
    for d in [BACKUPS, PKG]:
        if d.exists():
            shutil.rmtree(d)
    BACKUPS.mkdir(parents=True, exist_ok=True)
    write_root_files()
    setup_package()

    # T1 preflight missing H2
    h2 = F_ROOT / 'data/keycloak/dsbit_auth.mv.db'
    h2_saved = h2.read_bytes()
    h2.unlink()
    code, out, err = run_ps('preflight-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'fakejava.exe', '-Port', '18084', '-TestSkipSecretAclCheck'])
    assert_true(code != 0 and 'H2 database not found' in out, 'T1_preflight_missing_h2_blocks', 'exit=' + str(code))
    h2.write_bytes(h2_saved)

    # T2 preflight occupied port
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(('127.0.0.1', 18083))
    srv.listen(1)
    code, out, err = run_ps('preflight-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'fakejava.exe', '-Port', '18083', '-TestSkipSecretAclCheck'])
    srv.close()
    assert_true(code != 0 and 'already in use' in out, 'T2_preflight_port_occupied_blocks', 'exit=' + str(code))

    # T3 preflight valid
    code, out, err = run_ps('preflight-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'fakejava.exe', '-Port', '18084', '-TestSkipSecretAclCheck'])
    data = json.loads(out)
    assert_true(code == 0 and data.get('ok') is True and data.get('info', {}).get('baseline_realm') == 'dsbit-business-api', 'T3_preflight_valid_sandbox_ok', 'exit=' + str(code))

    # T3b preflight rejects -local baseline realm
    code, out, err = run_ps('preflight-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'fakejava.exe', '-Port', '18084', '-BaselineRealm', 'dsbit-business-api-local', '-TestSkipSecretAclCheck'])
    assert_true(code != 0 and '-local' in out, 'T3b_preflight_rejects_local_baseline', 'exit=' + str(code))

    # T3c preflight fails closed on broad secret ACL without test override
    code, out, err = run_ps('preflight-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'fakejava.exe', '-Port', '18084'])
    assert_true(code != 0 and 'Secret ACL contains broad principal' in out, 'T3c_preflight_secret_acl_fail_closed', 'exit=' + str(code))

    # T4 stop graceful
    marker = F_ROOT / 'run/fakejava-marker'
    for ext in ['.started', '.graceful']:
        p = Path(str(marker) + ext)
        if p.exists():
            p.unlink()
    proc = spawn_fake('fakejava.exe', marker)
    code, out, err = run_ps('stop-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'fakejava.exe', '-Port', '18084', '-TimeoutSeconds', '15'])
    assert_true(code == 0 and 'graceful_shutdown_ok=True' in out and 'sent_ctrl_break_target_pid=' in out and Path(str(marker) + '.graceful').exists() and proc.poll() is not None, 'T4_stop_graceful_via_powershell_host', 'exit=' + str(code))
    kill_proc(proc)

    # T5 stop stubborn default no force
    marker2 = F_ROOT / 'run/stubborn-marker'
    for ext in ['.started']:
        p = Path(str(marker2) + ext)
        if p.exists():
            p.unlink()
    proc = spawn_fake('fakejava-stubborn.exe', marker2)
    code, out, err = run_ps('stop-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'fakejava-stubborn.exe', '-Port', '18084', '-TimeoutSeconds', '3'])
    assert_true(code == 2 and 'graceful_shutdown_incomplete_no_force_fallback=true' in out and proc.poll() is None, 'T5_stop_no_default_force_fallback', 'exit=' + str(code))
    kill_proc(proc)
    marker3 = F_ROOT / 'run/stubborn-marker-force'
    if Path(str(marker3) + '.started').exists():
        Path(str(marker3) + '.started').unlink()
    proc = spawn_fake('fakejava-stubborn.exe', marker3)
    code, out, err = run_ps('stop-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'fakejava-stubborn.exe', '-Port', '18084', '-TimeoutSeconds', '3', '-AllowForceFallback'])
    assert_true(code == 0 and 'graceful_shutdown_incomplete_fallback_force=true' in out and proc.poll() is not None, 'T5b_stop_explicit_force_fallback', 'exit=' + str(code))
    kill_proc(proc)

    # T6 baseline discovery function against mock valid and local
    mock_valid = subprocess.Popen([sys.executable, str(F_ROOT / 'mock_keycloak.py'), '--port', '18085', '--realm', 'dsbit-business-api', '--mode', 'valid'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert_true(wait_http('http://127.0.0.1:18085/realms/master/.well-known/openid-configuration'), 'T6_mock_valid_started')
    cmd = f". '{SCRIPTS / 'common.ps1'}' -Root '{F_ROOT}' -ProcessName 'fakejava.exe' -Port 18085 -BaselineRealm 'dsbit-business-api'; $r = Test-KeycloakBaselineDiscovery -BaseUrl 'http://127.0.0.1:18085'; Write-Output \"issuer=$($r.Issuer) keys=$($r.JwksKeyCount)\""
    code, out, err = run_ps_command(cmd)
    assert_true(code == 0 and 'issuer=http://127.0.0.1:18085/realms/dsbit-business-api' in out and 'keys=2' in out, 'T6_baseline_discovery_exact_issuer_and_jwks', 'exit=' + str(code))
    mock_valid.terminate()
    mock_valid.wait(timeout=5)

    mock_local = subprocess.Popen([sys.executable, str(F_ROOT / 'mock_keycloak.py'), '--port', '18086', '--realm', 'dsbit-business-api', '--mode', 'local'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert_true(wait_http('http://127.0.0.1:18086/realms/master/.well-known/openid-configuration'), 'T6b_mock_local_started')
    cmd = f". '{SCRIPTS / 'common.ps1'}' -Root '{F_ROOT}' -ProcessName 'fakejava.exe' -Port 18086 -BaselineRealm 'dsbit-business-api'; try {{ Test-KeycloakBaselineDiscovery -BaseUrl 'http://127.0.0.1:18086' | Out-Null; Write-Output 'unexpected_success' }} catch {{ Write-Output \"rejected=$($_.Exception.Message)\" }}"
    code, out, err = run_ps_command(cmd)
    assert_true('rejected=Baseline issuer mismatch' in out and 'unexpected_success' not in out, 'T6b_baseline_rejects_local_issuer', out.strip())
    mock_local.terminate()
    mock_local.wait(timeout=5)

    # T7 mock start/status/stop end-to-end
    kc_bat = F_ROOT / 'app/keycloak-26.8.4/bin/kc.bat'
    kc_bat.write_text(f'@echo off\r\n"{sys.executable}" "{F_ROOT / "mock_keycloak.py"}" --port 18082 --realm dsbit-business-api --mode valid\r\n', encoding='ascii')
    code, out, err = run_ps('start-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'python.exe', '-Port', '18082', '-TimeoutSeconds', '30', '-TestSkipSecretAclCheck'], timeout=90)
    assert_true(code == 0 and 'baseline_verified=true' in out and 'baseline_issuer=http://127.0.0.1:18082/realms/dsbit-business-api' in out, 'T7_start_mock_baseline_verified', 'exit=' + str(code))
    code, out, err = run_ps('status-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'python.exe', '-Port', '18082'])
    assert_true(code == 0 and 'baseline_verified=true' in out and 'owned_by_keycloak=True' in out, 'T7_status_mock_baseline_verified', 'exit=' + str(code))
    code, out, err = run_ps('stop-keycloak.ps1', ['-Root', F_ROOT, '-ProcessName', 'python.exe', '-Port', '18082', '-TimeoutSeconds', '15'])
    assert_true(code == 0 and 'graceful_shutdown_ok=True' in out, 'T7_stop_mock_graceful', 'exit=' + str(code))
    assert_true(wait_port_free(18082, 10), 'T7_port_released_after_stop')
    # restore placeholder kc.bat for backup copies
    kc_bat.write_text('@echo off\r\necho mock placeholder\r\n', encoding='ascii')

    # T8 cold backup complete
    label = 'test-001'
    batch = BACKUPS / f'keycloak-cold-backup-{label}'
    secret_dir = BACKUPS / f'keycloak-secrets-{label}'
    code, out, err = run_ps('backup-keycloak.ps1', ['-Root', F_ROOT, '-BackupRoot', BACKUPS, '-DeliveryPackage', PKG, '-Label', label, '-ProcessName', 'fakejava.exe', '-Port', '18084', '-StabilitySeconds', '1', '-IncludeSecrets', '-SecretsSource', F_ROOT / 'secrets/local-secrets.env', '-TestSkipSecretAclCheck', '-TestSkipDestinationAclCheck', '-TestSkipDeliveryGitCheck'], timeout=180)
    assert_true(code == 0 and 'backup_verified=true' in out and 'backup_after_last_h2_write=true' in out and 'stop_graceful=true' in out and batch.exists(), 'T8_cold_backup_complete_verified', 'exit=' + str(code))
    manifest = json.loads((batch / 'backup_manifest.json').read_text(encoding='utf-8-sig'))
    assert_true(manifest['h2_sha256'] == sha256_file(F_ROOT / 'data/keycloak/dsbit_auth.mv.db'), 'T8_manifest_h2_hash_matches')
    sum_ok = True
    for line in (batch / 'SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():
            continue
        h, rel = line.strip().split(' *', 1)
        fp = batch / rel.replace('/', '\\')
        if not fp.exists() or sha256_file(fp) != h:
            sum_ok = False
            break
    assert_true(sum_ok, 'T8_generated_sha256sums_all_match')
    secret_src = F_ROOT / 'secrets/local-secrets.env'
    assert_true(secret_dir.exists() and (secret_dir / 'local-secrets.env').exists() and sha256_file(secret_dir / 'local-secrets.env') == sha256_file(secret_src), 'T8_secret_separate_copy_hash_match')
    ordinary_text = (batch / 'backup_manifest.json').read_text(encoding='utf-8-sig') + (batch / 'SHA256SUMS.txt').read_text(encoding='utf-8-sig')
    assert_true('local-secrets.env' not in ordinary_text and 'secrets' not in [e.get('component') for e in manifest['files']], 'T8_secret_not_in_ordinary_manifest')
    # refuse overwrite same label
    code, out, err = run_ps('backup-keycloak.ps1', ['-Root', F_ROOT, '-BackupRoot', BACKUPS, '-DeliveryPackage', PKG, '-Label', label, '-ProcessName', 'fakejava.exe', '-Port', '18084', '-StabilitySeconds', '1', '-IncludeSecrets', '-SecretsSource', secret_src, '-TestSkipSecretAclCheck', '-TestSkipDestinationAclCheck', '-TestSkipDeliveryGitCheck'])
    assert_true(code != 0 and 'already exists' in (out + err), 'T8b_refuse_overwrite_existing_backup', 'exit=' + str(code))

    # T8c destination ACL broad fails closed without test override
    code, out, err = run_ps('backup-keycloak.ps1', ['-Root', F_ROOT, '-BackupRoot', BACKUPS, '-DeliveryPackage', PKG, '-Label', 'test-acl', '-ProcessName', 'fakejava.exe', '-Port', '18084', '-StabilitySeconds', '1', '-TestSkipSecretAclCheck', '-TestSkipDeliveryGitCheck'], timeout=90)
    assert_true(code != 0 and 'Destination ACL contains broad principals' in (out + err), 'T8c_backup_destination_acl_fail_closed', 'exit=' + str(code))

    # T9 backup aborts when graceful stop fails (no force fallback)
    marker4 = F_ROOT / 'run/stubborn-backup-marker'
    if Path(str(marker4) + '.started').exists():
        Path(str(marker4) + '.started').unlink()
    proc = spawn_fake('fakejava-stubborn.exe', marker4)
    code, out, err = run_ps('backup-keycloak.ps1', ['-Root', F_ROOT, '-BackupRoot', BACKUPS, '-DeliveryPackage', PKG, '-Label', 'test-stubborn', '-ProcessName', 'fakejava-stubborn.exe', '-Port', '18084', '-StabilitySeconds', '1', '-StopTimeoutSeconds', '3', '-TestSkipSecretAclCheck', '-TestSkipDestinationAclCheck', '-TestSkipDeliveryGitCheck'], timeout=60)
    kill_proc(proc)
    assert_true(code != 0 and not (BACKUPS / 'keycloak-cold-backup-test-stubborn').exists(), 'T9_backup_aborts_on_graceful_stop_failure', 'exit=' + str(code))

    # T10 restore from complete cold backup
    h2_orig_hash = sha256_file(F_ROOT / 'data/keycloak/dsbit_auth.mv.db')
    with open(F_ROOT / 'data/keycloak/dsbit_auth.mv.db', 'ab') as f:
        f.write(b'MUTATED-AFTER-BACKUP')
    mutated_hash = sha256_file(F_ROOT / 'data/keycloak/dsbit_auth.mv.db')
    code, out, err = run_ps('restore-keycloak.ps1', ['-Root', F_ROOT, '-BackupDir', batch, '-ProcessName', 'fakejava.exe', '-Port', '18084', '-TestSkipSecretAclCheck'], timeout=120)
    assert_true(code == 0 and 'restore_verified=true' in out and sha256_file(F_ROOT / 'data/keycloak/dsbit_auth.mv.db') == h2_orig_hash, 'T10_restore_verified_hash_match', 'exit=' + str(code))
    pre_dirs = sorted((F_ROOT / 'data').glob('keycloak.pre-restore-*'))
    assert_true(len(pre_dirs) == 1 and sha256_file(pre_dirs[0] / 'dsbit_auth.mv.db') == mutated_hash, 'T10_pre_restore_preserved_mutated_data')
    # tampered backup aborts before modification
    tampered = BACKUPS / 'tampered-backup'
    if tampered.exists():
        shutil.rmtree(tampered)
    shutil.copytree(batch, tampered)
    with open(tampered / 'data/keycloak/dsbit_auth.mv.db', 'ab') as f:
        f.write(b'TAMPERED')
    before_hash = sha256_file(F_ROOT / 'data/keycloak/dsbit_auth.mv.db')
    code, out, err = run_ps('restore-keycloak.ps1', ['-Root', F_ROOT, '-BackupDir', tampered, '-ProcessName', 'fakejava.exe', '-Port', '18084', '-TestSkipSecretAclCheck'], timeout=120)
    assert_true(code != 0 and 'hash mismatch' in (out + err) and sha256_file(F_ROOT / 'data/keycloak/dsbit_auth.mv.db') == before_hash, 'T10b_restore_tampered_backup_aborts', 'exit=' + str(code))
    # missing secret aborts before modification
    secret_bak = secret_src.with_name('local-secrets.env.bak')
    secret_src.rename(secret_bak)
    code, out, err = run_ps('restore-keycloak.ps1', ['-Root', F_ROOT, '-BackupDir', batch, '-ProcessName', 'fakejava.exe', '-Port', '18084', '-TestSkipSecretAclCheck'], timeout=120)
    assert_true(code != 0 and 'Secret file missing' in (out + err) and sha256_file(F_ROOT / 'data/keycloak/dsbit_auth.mv.db') == before_hash, 'T10c_restore_missing_secret_aborts', 'exit=' + str(code))
    secret_bak.rename(secret_src)

    # T11 H2 exclusive lock causes backup abort
    lock_ps = f"$fs=[System.IO.File]::Open('{h2}','Open','Read','None'); Start-Sleep -Seconds 12; $fs.Close()"
    lock_proc = subprocess.Popen(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', lock_ps], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    code, out, err = run_ps('backup-keycloak.ps1', ['-Root', F_ROOT, '-BackupRoot', BACKUPS, '-DeliveryPackage', PKG, '-Label', 'test-locked', '-ProcessName', 'fakejava.exe', '-Port', '18084', '-StabilitySeconds', '1', '-TestSkipSecretAclCheck', '-TestSkipDestinationAclCheck', '-TestSkipDeliveryGitCheck'], timeout=60)
    kill_proc(lock_proc)
    assert_true(code != 0 and not (BACKUPS / 'keycloak-cold-backup-test-locked').exists(), 'T11_backup_aborts_on_locked_h2', 'exit=' + str(code))

    # T12 delivery package tamper abort
    pkg_bad = SANDBOX / 'pkg-bad'
    if pkg_bad.exists():
        shutil.rmtree(pkg_bad)
    shutil.copytree(PKG, pkg_bad)
    with open(pkg_bad / 'scripts/common.ps1', 'a', encoding='utf-8') as f:
        f.write('\nTAMPER\n')
    code, out, err = run_ps('backup-keycloak.ps1', ['-Root', F_ROOT, '-BackupRoot', BACKUPS, '-DeliveryPackage', pkg_bad, '-Label', 'test-badpkg', '-ProcessName', 'fakejava.exe', '-Port', '18084', '-StabilitySeconds', '1', '-TestSkipSecretAclCheck', '-TestSkipDestinationAclCheck', '-TestSkipDeliveryGitCheck'], timeout=60)
    assert_true(code != 0 and 'hash mismatch' in (out + err), 'T12_delivery_package_tamper_aborts', 'exit=' + str(code))

    summary = {
        'total': len(RESULTS),
        'passed': sum(1 for _, s, _ in RESULTS if s == 'PASS'),
        'failed': sum(1 for _, s, _ in RESULTS if s == 'FAIL'),
        'tests': [{'name': n, 'status': s, 'detail': d} for n, s, d in RESULTS],
    }
    (WORK / 'evidence' / 'isolated_test_results.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    (WORK / 'evidence' / 'isolated_test_raw.log').write_text('\n'.join(LOG_LINES) + '\n', encoding='utf-8')
    log('SUMMARY ' + json.dumps(summary, ensure_ascii=False))
    if summary['failed'] > 0:
        sys.exit(1)


if __name__ == '__main__':
    main()
