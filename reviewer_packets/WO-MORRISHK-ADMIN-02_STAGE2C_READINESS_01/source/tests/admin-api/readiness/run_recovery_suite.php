<?php
require __DIR__ . '/lib.php';

use app\components\admin\readiness\AuditGate;
use app\components\admin\readiness\AuditRecovery;
use app\components\admin\readiness\AuditGateUnavailableException;
use app\components\admin\readiness\CommitFaultInjector;
use app\components\admin\readiness\CommitResponseUnknownException;
use app\components\admin\readiness\CorruptAuditException;
use app\components\admin\readiness\PendingRecoveryException;
use app\components\admin\readiness\PersistenceHelper;
use app\components\admin\readiness\ProductRevision;
use app\components\admin\readiness\ProductWriteHarness;

$workDir = readiness_suite_start('recovery', $argv);
$repo = dirname(__DIR__, 3);
$envFile = $repo . '/tools/admin-api/.env.local';
$php = readiness_php_binary();
$envFileArg = '--env-file=' . $envFile;
$appPdo = readiness_pdo_from_admin_env($envFile);
$revisionResolver = readiness_revision_resolver_from_pdo($appPdo);
$workerDir = __DIR__ . '/workers';
$toolsDir = $repo . '/tools/admin-api';

function rev_for_product(PDO $pdo, $id)
{
    return readiness_revision_resolver_from_pdo($pdo)($id);
}

function run_cli($php, $script, array $args)
{
    $cmd = array_merge([$php, $script], $args);
    $proc = readiness_proc_start($cmd, dirname(__DIR__, 3));
    return readiness_proc_wait($proc, 20);
}

// R08: pending_commit blocks affected product only; persists across new instances.
echo "=== R08 pending_commit gate ===\n";
$r08Dir = $workDir . '/r08_audit';
$h8 = new PersistenceHelper($r08Dir);
$h8->append([
    'event' => 'pending_commit',
    'operation_id' => 'op-r08',
    'product_id' => 10001,
    'before_revision' => 'sha256-' . str_repeat('a', 64),
    'expected_after_revision' => 'sha256-' . str_repeat('b', 64),
]);
$g8 = new AuditGate($h8);
$e8 = null;
try {
    $g8->assertProductWritable(10001);
} catch (Throwable $e) {
    $e8 = $e;
}
check($e8 instanceof PendingRecoveryException && $e8->getErrorCodeName() === 'PENDING_RECOVERY', 'R08_pending_commit_blocks_product_40905');
$allowedOther = true;
try {
    $g8->assertProductWritable(10002);
} catch (Throwable $e) {
    $allowedOther = false;
}
check($allowedOther, 'R08_unrelated_product_not_blocked');
$summary8 = $g8->summary();
check($summary8['open_operation_count'] === 1 && $summary8['blocked_products'] === [10001], 'R08_scan_reports_open_operation_and_blocked_product');
$g8restart = new AuditGate(new PersistenceHelper($r08Dir, ['initialize' => false, 'create_dir' => false]));
$restartBlocked = false;
try {
    $g8restart->assertProductWritable(10001);
} catch (PendingRecoveryException $e) {
    $restartBlocked = true;
}
check($restartBlocked, 'R08_pending_survives_new_instance_restart');

// R09: recovery_unresolved stays blocked; auto recovery does not clear; manual resolution clears.
echo "=== R09 recovery_unresolved gate ===\n";
$r09Dir = $workDir . '/r09_audit';
$r09Lock = $workDir . '/r09_locks';
$h9 = new PersistenceHelper($r09Dir);
$h9->append([
    'event' => 'pending_commit',
    'operation_id' => 'op-r09',
    'product_id' => 10003,
    'before_revision' => 'sha256-' . str_repeat('a', 64),
    'expected_after_revision' => 'sha256-' . str_repeat('b', 64),
]);
$h9->append([
    'event' => 'recovery_unresolved',
    'operation_id' => 'op-r09',
    'product_id' => 10003,
    'before_revision' => 'sha256-' . str_repeat('a', 64),
    'expected_after_revision' => 'sha256-' . str_repeat('b', 64),
    'current_revision' => 'sha256-' . str_repeat('c', 64),
    'recovery_reason' => 'revision_neither_before_nor_expected_after',
]);
$g9 = new AuditGate($h9);
$e9 = null;
try {
    $g9->assertProductWritable(10003);
} catch (Throwable $e) {
    $e9 = $e;
}
check($e9 instanceof PendingRecoveryException, 'R09_recovery_unresolved_blocks_product');
$rec9 = new AuditRecovery($h9, $g9, $r09Lock, ['global_lock_wait_ms' => 500, 'product_lock_wait_ms' => 500]);
$auto = $rec9->recoverAll(static function () {
    return 'sha256-' . str_repeat('b', 64);
});
check(count($auto['appended']) === 0 && count($auto['skipped']) === 1, 'R09_auto_recovery_does_not_clear_unresolved');
$stillBlocked = false;
try {
    $g9->assertProductWritable(10003);
} catch (PendingRecoveryException $e) {
    $stillBlocked = true;
}
check($stillBlocked, 'R09_unresolved_still_blocked_after_auto_scan');
$invalidManual = null;
try {
    $rec9->manualResolve('op-r09', 10003, 'operator1', 'reason', 'invalid_status');
} catch (Throwable $e) {
    $invalidManual = $e;
}
check($invalidManual !== null, 'R09_manual_resolution_rejects_invalid_resolved_as');
$manualRecord = $rec9->manualResolve('op-r09', 10003, 'operator1', 'manual verification complete', 'failed', $revisionResolver);
check($manualRecord['event'] === 'manual_resolution' && $manualRecord['resolved_as'] === 'failed' && isset($manualRecord['record_id']), 'R09_manual_resolution_appended');
$g9after = new AuditGate(new PersistenceHelper($r09Dir, ['initialize' => false, 'create_dir' => false]));
$allowedAfter9 = true;
try {
    $g9after->assertProductWritable(10003);
} catch (Throwable $e) {
    $allowedAfter9 = false;
}
check($allowedAfter9, 'R09_manual_resolution_clears_gate_after_restart');
$records9 = $h9->readAll();
check(count($records9) === 3 && $records9[0]['event'] === 'pending_commit' && $records9[1]['event'] === 'recovery_unresolved' && $records9[2]['event'] === 'manual_resolution', 'R09_original_pending_and_unresolved_retained_append_only');

// R10: CLI manual resolution persistent + attributable + survives restart.
echo "=== R10 manual resolution via CLI ===\n";
$r10Dir = $workDir . '/r10_audit';
$r10Lock = $workDir . '/r10_locks';
$h10 = new PersistenceHelper($r10Dir);
$h10->append([
    'event' => 'pending_commit',
    'operation_id' => 'op-r10',
    'product_id' => 10004,
    'before_revision' => 'sha256-' . str_repeat('1', 64),
    'expected_after_revision' => 'sha256-' . str_repeat('2', 64),
]);
$h10->append([
    'event' => 'recovery_unresolved',
    'operation_id' => 'op-r10',
    'product_id' => 10004,
    'before_revision' => 'sha256-' . str_repeat('1', 64),
    'expected_after_revision' => 'sha256-' . str_repeat('2', 64),
    'current_revision' => 'sha256-' . str_repeat('3', 64),
]);
$cli10 = run_cli($php, $toolsDir . '/audit_manual_resolve.php', [
    $envFileArg,
    '--audit-dir=' . $r10Dir,
    '--lock-dir=' . $r10Lock,
    '--operation-id=op-r10',
    '--product-id=10004',
    '--operator=readiness-operator',
    '--reason=synthetic manual verification',
    '--resolved-as=failed',
]);
check($cli10['exit_code'] === 0, 'R10_manual_resolve_cli_exit_0', $cli10['stderr']);
$cli10Json = json_decode(trim($cli10['stdout']), true);
check(is_array($cli10Json) && !empty($cli10Json['ok']) && $cli10Json['record']['operator'] === 'readiness-operator' && $cli10Json['record']['reason'] === 'synthetic manual verification', 'R10_manual_resolution_record_attributable');
$gateCheck10 = run_cli($php, $toolsDir . '/audit_gate_check.php', [
    '--audit-dir=' . $r10Dir,
    '--product-id=10004',
]);
$gateCheck10Json = json_decode(trim($gateCheck10['stdout']), true);
check($gateCheck10['exit_code'] === 0 && !empty($gateCheck10Json['allowed']), 'R10_manual_resolution_survives_fresh_process_restart');
$records10 = $h10->readAll();
check(count($records10) === 3 && $records10[2]['event'] === 'manual_resolution' && $records10[2]['operator'] === 'readiness-operator', 'R10_persisted_manual_resolution_present_after_restart');
echo "R10_AUDIT_RECORDS " . json_encode($records10, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n";

// R07: corrupt / incomplete / missing audit fail closed.
echo "=== R07 corrupt and incomplete audit ===\n";
$r07Cases = [
    'missing_newline' => "{\"schema\":\"morrishk.admin.audit.v1\",\"event\":\"pending_commit\"",
    'empty_line' => "\n",
    'invalid_json' => "{not-json}\n",
    'bad_checksum' => json_encode([
        'schema' => 'morrishk.admin.audit.v1',
        'record_id' => 'rec-bad',
        'recorded_at' => '2026-12-29T00:00:00.000000Z',
        'event' => 'pending_commit',
        'operation_id' => 'op-bad',
        'product_id' => 10001,
        'before_revision' => 'sha256-' . str_repeat('a', 64),
        'expected_after_revision' => 'sha256-' . str_repeat('b', 64),
        'record_sha256' => str_repeat('0', 64),
    ]) . "\n",
];
foreach ($r07Cases as $case => $content) {
    $dir = $workDir . '/r07_' . $case;
    mkdir($dir, 0700, true);
    file_put_contents($dir . '/audit.jsonl', $content);
    $h = new PersistenceHelper($dir, ['initialize' => false, 'create_dir' => false]);
    $g = new AuditGate($h);
    $threw = false;
    $errName = '';
    try {
        $g->assertProductWritable(10001);
    } catch (Throwable $e) {
        $threw = true;
        $errName = method_exists($e, 'getErrorCodeName') ? $e->getErrorCodeName() : get_class($e);
    }
    check($threw && $errName === 'AUDIT_GATE_UNAVAILABLE', 'R07_' . $case . '_fails_closed_50302', $errName);
}
$missingDir = $workDir . '/r07_missing_active';
mkdir($missingDir, 0700, true);
$gMissing = new AuditGate(new PersistenceHelper($missingDir, ['initialize' => false, 'create_dir' => false]));
$missingErr = null;
try {
    $gMissing->assertProductWritable(10001);
} catch (Throwable $e) {
    $missingErr = $e;
}
check($missingErr instanceof AuditGateUnavailableException, 'R07_missing_active_file_fails_closed_50302');

// R06: crash during append, restart with pending, recovery lock contention, repeated recovery.
echo "=== R06 process crash and restart recovery ===\n";
$r06CrashDir = $workDir . '/r06_crash_audit';
$h6c = new PersistenceHelper($r06CrashDir);
$marker = $workDir . '/r06_partial.marker';
$crashProc = readiness_proc_start([
    $php,
    $workerDir . '/crash_partial_write.php',
    '--audit-dir=' . $r06CrashDir,
    '--marker=' . $marker,
], $repo);
$deadline = microtime(true) + 5;
while (!file_exists($marker) && microtime(true) < $deadline) {
    usleep(20000);
}
check(file_exists($marker), 'R06_partial_write_worker_reached_marker');
readiness_proc_kill($crashProc);
$g6c = new AuditGate(new PersistenceHelper($r06CrashDir, ['initialize' => false, 'create_dir' => false]));
$crashErr = null;
try {
    $g6c->assertProductWritable(10001);
} catch (Throwable $e) {
    $crashErr = $e;
}
check($crashErr !== null && $crashErr->getErrorCodeName() === 'AUDIT_GATE_UNAVAILABLE', 'R06_crash_partial_append_causes_fail_closed_gate');
check(substr(file_get_contents($r06CrashDir . '/audit.jsonl'), -1) !== "\n", 'R06_partial_line_has_no_newline_after_kill');

$r06PendingDir = $workDir . '/r06_pending_audit';
$h6p = new PersistenceHelper($r06PendingDir);
$current10005 = rev_for_product($appPdo, 10005);
$h6p->append([
    'event' => 'pending_commit',
    'operation_id' => 'op-r06-pending',
    'product_id' => 10005,
    'before_revision' => $current10005,
    'expected_after_revision' => 'sha256-' . str_repeat('9', 64),
]);
$checkBefore = run_cli($php, $toolsDir . '/audit_gate_check.php', [
    '--audit-dir=' . $r06PendingDir,
    '--product-id=10005',
]);
check($checkBefore['exit_code'] === 10, 'R06_fresh_process_blocks_pending_before_recovery', 'exit=' . $checkBefore['exit_code']);
$r06LockDir = $workDir . '/r06_locks';
$recover6 = run_cli($php, $toolsDir . '/audit_recover.php', [
    $envFileArg,
    '--audit-dir=' . $r06PendingDir,
    '--lock-dir=' . $r06LockDir,
]);
check($recover6['exit_code'] === 0, 'R06_recovery_cli_completes_pending_scan', $recover6['stderr']);
$rec6Json = json_decode(trim($recover6['stdout']), true);
$r06Summary = json_decode(trim(run_cli($php, $toolsDir . '/audit_gate_check.php', [
    '--audit-dir=' . $r06PendingDir,
    '--product-id=10005',
])['stdout']), true);
check(!empty($r06Summary['allowed']), 'R06_restart_after_recovery_allows_product');
$records6p = $h6p->readAll();
check(count($records6p) === 2 && $records6p[1]['event'] === 'failed', 'R06_recovery_classified_current_revision_as_failed');

// Recovery lock contention: fail closed, then retry succeeds.
$r06ContendDir = $workDir . '/r06_contend_audit';
$r06ContendLocks = $workDir . '/r06_contend_locks';
$h6l = new PersistenceHelper($r06ContendDir);
$current10006 = rev_for_product($appPdo, 10006);
$h6l->append([
    'event' => 'pending_commit',
    'operation_id' => 'op-r06-contend',
    'product_id' => 10006,
    'before_revision' => $current10006,
    'expected_after_revision' => 'sha256-' . str_repeat('8', 64),
]);
if (!is_dir($r06ContendLocks)) {
    mkdir($r06ContendLocks, 0700, true);
}
$holderReady = $workDir . '/r06_lock_holder.ready';
$holderProc = readiness_proc_start([
    $php,
    $workerDir . '/lock_holder.php',
    '--lock-file=' . $r06ContendLocks . '/recovery.lock',
    '--ready-file=' . $holderReady,
    '--hold-ms=1200',
], $repo);
$deadline = microtime(true) + 5;
while (!file_exists($holderReady) && microtime(true) < $deadline) {
    usleep(20000);
}
check(file_exists($holderReady), 'R06_recovery_lock_holder_ready');
$recoverContended = run_cli($php, $toolsDir . '/audit_recover.php', [
    $envFileArg,
    '--audit-dir=' . $r06ContendDir,
    '--lock-dir=' . $r06ContendLocks,
    '--global-lock-wait-ms=200',
]);
check($recoverContended['exit_code'] !== 0, 'R06_recovery_lock_timeout_fails_closed', 'exit=' . $recoverContended['exit_code']);
$recordsBeforeRetry = $h6l->readAll();
check(count($recordsBeforeRetry) === 1, 'R06_lock_timeout_leaves_pending_record_intact');
$holderWait = readiness_proc_wait($holderProc, 5);
check($holderWait['exit_code'] === 0, 'R06_lock_holder_exits_cleanly');
$recoverRetry = run_cli($php, $toolsDir . '/audit_recover.php', [
    $envFileArg,
    '--audit-dir=' . $r06ContendDir,
    '--lock-dir=' . $r06ContendLocks,
]);
check($recoverRetry['exit_code'] === 0, 'R06_recovery_retry_after_lock_release_succeeds', $recoverRetry['stderr']);
$countAfterFirstRecovery = count($h6l->readAll());
$recoverRepeat = run_cli($php, $toolsDir . '/audit_recover.php', [
    $envFileArg,
    '--audit-dir=' . $r06ContendDir,
    '--lock-dir=' . $r06ContendLocks,
]);
$repeatJson = json_decode(trim($recoverRepeat['stdout']), true);
check($recoverRepeat['exit_code'] === 0 && empty($repeatJson['result']['appended']) && count($h6l->readAll()) === $countAfterFirstRecovery, 'R06_repeated_recovery_is_idempotent');

// Real DB process termination after commit, then recovery reconciles pending.
$rootPdo = readiness_pdo_from_root_env($envFile);
$harness = new ProductWriteHarness($rootPdo, new PersistenceHelper($workDir . '/unused_audit'), new AuditGate(new PersistenceHelper($workDir . '/unused_audit')), 'recovery-suite');
$snap10001 = $harness->snapshotProduct(10001);
$r06DbDir = $workDir . '/r06_db_audit';
$h6db = new PersistenceHelper($r06DbDir);
$gate6db = new AuditGate($h6db);
$rev10001 = rev_for_product($appPdo, 10001);
$resultFile6db = $workDir . '/r06_db_worker_result.json';
$dbCrashProc = readiness_proc_start([
    $php,
    $workerDir . '/db_update_worker.php',
    $envFileArg,
    '--audit-dir=' . $r06DbDir,
    '--product-id=10001',
    '--revision=' . $rev10001,
    '--new-description=R06 post-commit crash synthetic',
    '--omit-terminal-audit=1',
    '--result-file=' . $resultFile6db,
], $repo);
$dbCrashWait = readiness_proc_wait($dbCrashProc, 20);
$dbCrashRes = is_file($resultFile6db) ? json_decode(file_get_contents($resultFile6db), true) : null;
check($dbCrashWait['exit_code'] === 0 && is_array($dbCrashRes) && !empty($dbCrashRes['ok']) && !empty($dbCrashRes['result']['terminal_audit_omitted']), 'R06_db_worker_committed_without_terminal_audit');
$gate6dbBefore = new AuditGate(new PersistenceHelper($r06DbDir, ['initialize' => false, 'create_dir' => false]));
$blockedDbBefore = false;
try {
    $gate6dbBefore->assertProductWritable(10001);
} catch (PendingRecoveryException $e) {
    $blockedDbBefore = true;
}
check($blockedDbBefore, 'R06_db_commit_without_terminal_audit_blocks_product');
$r06DbRecover = run_cli($php, $toolsDir . '/audit_recover.php', [
    $envFileArg,
    '--audit-dir=' . $r06DbDir,
    '--lock-dir=' . $workDir . '/r06_db_locks',
]);
$r06DbRecoverJson = json_decode(trim($r06DbRecover['stdout']), true);
check($r06DbRecover['exit_code'] === 0 && isset($r06DbRecoverJson['result']['appended'][0]['event']) && $r06DbRecoverJson['result']['appended'][0]['event'] === 'committed', 'R06_db_crash_recovery_classifies_committed');
$records6db = $h6db->readAll();
check(count($records6db) === 2 && $records6db[1]['event'] === 'committed', 'R06_db_crash_audit_has_pending_then_committed');

// R11: unknown COMMIT fault injection.
echo "=== R11 Unknown COMMIT ===\n";
$snap10002Initial = $harness->snapshotProduct(10002);
function run_r11_case($case, $commitMode)
{
    global $workDir, $envFile, $php, $workerDir, $repo, $rootPdo, $appPdo, $toolsDir, $harness;
    $dir = $workDir . '/r11_' . $case . '_audit';
    $locks = $workDir . '/r11_' . $case . '_locks';
    $h = new PersistenceHelper($dir);
    $g = new AuditGate($h);
    $snap = $harness->snapshotProduct(10002);
    $revBefore = rev_for_product($appPdo, 10002);
    $resultFile = $workDir . '/r11_' . $case . '_result.json';
    $proc = readiness_proc_start([
        $php,
        $workerDir . '/db_update_worker.php',
        '--env-file=' . $envFile,
        '--audit-dir=' . $dir,
        '--product-id=10002',
        '--revision=' . $revBefore,
        '--new-description=R11 synthetic ' . $case,
        '--commit-mode=' . $commitMode,
        '--result-file=' . $resultFile,
    ], $repo);
    $wait = readiness_proc_wait($proc, 20);
    $res = is_file($resultFile) ? json_decode(file_get_contents($resultFile), true) : null;
    return ['dir' => $dir, 'locks' => $locks, 'helper' => $h, 'gate' => $g, 'snapshot' => $snap, 'proc' => $wait, 'worker' => $res, 'rev_before' => $revBefore, 'result_file' => $resultFile];
}

// Case 1: explicit success.
$c1 = run_r11_case('success', CommitFaultInjector::MODE_SUCCESS);
$r1 = $c1['worker'];
$snapAfter1 = $harness->snapshotProduct(10002);
check(!empty($r1['ok']) && $r1['result']['outcome'] === 'committed', 'R11_explicit_success_classified_committed');
check($snapAfter1['main']['Description'] === 'R11 synthetic success', 'R11_explicit_success_db_changed');
check($snapAfter1['main']['Mid'] === $snapAfter1['search']['Mid'], 'R11_explicit_success_search_consistent');
$rec1 = $c1['helper']->readAll();
check(count($rec1) === 2 && $rec1[0]['event'] === 'pending_commit' && $rec1[1]['event'] === 'committed', 'R11_explicit_success_audit_pending_and_committed');
$harness->restoreProduct(10002, $c1['snapshot']);

// Case 2: confirmed non-commit.
$c2 = run_r11_case('confirmed_failure', CommitFaultInjector::MODE_CONFIRMED_FAILURE);
$r2 = $c2['worker'];
$snapAfter2 = $harness->snapshotProduct(10002);
check(!empty($r2['ok']) && $r2['result']['outcome'] === 'failed', 'R11_confirmed_non_commit_classified_failed');
check($snapAfter2['main']['Description'] === $c2['snapshot']['main']['Description'], 'R11_confirmed_non_commit_db_unchanged');
$rec2 = $c2['helper']->readAll();
check(count($rec2) === 2 && $rec2[1]['event'] === 'failed', 'R11_confirmed_non_commit_audit_pending_and_failed');
$harness->restoreProduct(10002, $c2['snapshot']);

// Case 3: connection loss after COMMIT sent (actually committed).
$c3 = run_r11_case('lost_after_commit', CommitFaultInjector::MODE_LOST_AFTER_COMMIT);
$r3 = $c3['worker'];
$snapAfter3 = $harness->snapshotProduct(10002);
check(empty($r3['ok']) && isset($r3['error_code']) && $r3['error_code'] === 'COMMIT_RESULT_UNKNOWN', 'R11_lost_after_commit_reported_unknown_not_success_or_failure');
check($snapAfter3['main']['Description'] === 'R11 synthetic lost_after_commit', 'R11_lost_after_commit_db_actually_committed');
$rec3 = $c3['helper']->readAll();
check(count($rec3) === 1 && $rec3[0]['event'] === 'pending_commit', 'R11_lost_after_commit_leaves_only_pending_audit');
$blocked3 = false;
try {
    $c3['gate']->assertProductWritable(10002);
} catch (PendingRecoveryException $e) {
    $blocked3 = true;
}
check($blocked3, 'R11_unknown_outcome_keeps_product_gate_blocked');
$recover3 = run_cli($php, $toolsDir . '/audit_recover.php', [
    '--env-file=' . $envFile,
    '--audit-dir=' . $c3['dir'],
    '--lock-dir=' . $c3['locks'],
]);
$recover3Json = json_decode(trim($recover3['stdout']), true);
check($recover3['exit_code'] === 0 && !empty($recover3Json['result']['appended'][0]['event']) && $recover3Json['result']['appended'][0]['event'] === 'committed', 'R11_unknown_committed_outcome_reconciled_to_committed');
$rec3b = $c3['helper']->readAll();
check(count($rec3b) === 2 && $rec3b[1]['event'] === 'committed', 'R11_recovery_appends_committed_after_pending');
$gate3After = new AuditGate(new PersistenceHelper($c3['dir'], ['initialize' => false, 'create_dir' => false]));
$allowed3 = true;
try {
    $gate3After->assertProductWritable(10002);
} catch (Throwable $e) {
    $allowed3 = false;
}
check($allowed3, 'R11_gate_released_after_recovery_reconcile');
$harness->restoreProduct(10002, $c3['snapshot']);

// Case 4: no reliable driver response, uncommitted.
$c4 = run_r11_case('lost_before_commit', CommitFaultInjector::MODE_LOST_BEFORE_COMMIT);
$r4 = $c4['worker'];
$snapAfter4 = $harness->snapshotProduct(10002);
check(empty($r4['ok']) && isset($r4['error_code']) && $r4['error_code'] === 'COMMIT_RESULT_UNKNOWN', 'R11_driver_no_response_reported_unknown');
check($snapAfter4['main']['Description'] === $c4['snapshot']['main']['Description'], 'R11_uncommitted_unknown_db_unchanged');
$rec4 = $c4['helper']->readAll();
check(count($rec4) === 1 && $rec4[0]['event'] === 'pending_commit', 'R11_uncommitted_unknown_leaves_only_pending_audit');
$blocked4 = false;
try {
    $c4['gate']->assertProductWritable(10002);
} catch (PendingRecoveryException $e) {
    $blocked4 = true;
}
check($blocked4, 'R11_uncommitted_unknown_gate_blocked');
$recover4 = run_cli($php, $toolsDir . '/audit_recover.php', [
    '--env-file=' . $envFile,
    '--audit-dir=' . $c4['dir'],
    '--lock-dir=' . $c4['locks'],
]);
$recover4Json = json_decode(trim($recover4['stdout']), true);
check($recover4['exit_code'] === 0 && !empty($recover4Json['result']['appended'][0]['event']) && $recover4Json['result']['appended'][0]['event'] === 'failed', 'R11_unknown_uncommitted_outcome_reconciled_to_failed');
$rec4b = $c4['helper']->readAll();
check(count($rec4b) === 2 && $rec4b[1]['event'] === 'failed', 'R11_recovery_appends_failed_after_pending');
$harness->restoreProduct(10002, $c4['snapshot']);

// Product gate blocks a subsequent write while pending, before recovery reconciles.
$c5 = run_r11_case('gate_block_retry', CommitFaultInjector::MODE_LOST_AFTER_COMMIT);
$gate5 = new AuditGate(new PersistenceHelper($c5['dir'], ['initialize' => false, 'create_dir' => false]));
$secondBlocked = false;
try {
    $gate5->assertProductWritable(10002);
} catch (PendingRecoveryException $e) {
    $secondBlocked = true;
}
check($secondBlocked, 'R11_pending_gate_blocks_second_write_attempt');
$harness->restoreProduct(10002, $c5['snapshot']);

// Always restore synthetic product snapshots.
$harness->restoreProduct(10001, $snap10001);
$afterRestore = $harness->snapshotProduct(10001);
check($afterRestore['main']['Description'] === $snap10001['main']['Description'] && $afterRestore['main']['Mid'] === $snap10001['main']['Mid'], 'R11_synthetic_product_10001_restored_to_snapshot');
$harness->restoreProduct(10002, $snap10002Initial);
$afterRestore2 = $harness->snapshotProduct(10002);
check($afterRestore2['main']['Description'] === $snap10002Initial['main']['Description'] && $afterRestore2['main']['Mid'] === $snap10002Initial['main']['Mid'] && $afterRestore2['search']['Mid'] === $snap10002Initial['search']['Mid'], 'R11_synthetic_product_10002_restored_to_snapshot');

readiness_finish();