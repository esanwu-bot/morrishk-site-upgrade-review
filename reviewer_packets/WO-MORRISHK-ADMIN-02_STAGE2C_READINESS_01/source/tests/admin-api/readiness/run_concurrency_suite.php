<?php
require __DIR__ . '/lib.php';

use app\components\admin\readiness\PersistenceHelper;
use app\components\admin\readiness\ProductWriteHarness;

$workDir = readiness_suite_start('concurrency', $argv);
$repo = dirname(__DIR__, 3);
$envFile = $repo . '/tools/admin-api/.env.local';
$php = readiness_php_binary();
$workerDir = __DIR__ . '/workers';
$appPdo = readiness_pdo_from_admin_env($envFile);
$rootPdo = readiness_pdo_from_root_env($envFile);
$revisionResolver = readiness_revision_resolver_from_pdo($appPdo);
$harness = new ProductWriteHarness($rootPdo, new PersistenceHelper($workDir . '/harness_audit'), new \app\components\admin\readiness\AuditGate(new PersistenceHelper($workDir . '/harness_audit')), 'concurrency-suite');

$snap10003 = $harness->snapshotProduct(10003);
$snap10004 = $harness->snapshotProduct(10004);
$snap10005 = $harness->snapshotProduct(10005);

function conc_worker_start($php, $worker, $envFile, $auditDir, $productId, $revision, array $extra)
{
    $args = [
        $php,
        $worker,
        '--env-file=' . $envFile,
        '--audit-dir=' . $auditDir,
        '--product-id=' . $productId,
        '--revision=' . $revision,
    ];
    foreach ($extra as $k => $v) {
        $args[] = '--' . $k . '=' . $v;
    }
    return readiness_proc_start($args, dirname(__DIR__, 3));
}

function conc_collect_worker($proc, $resultFile, $timeout = 20)
{
    $wait = readiness_proc_wait($proc, $timeout);
    $res = is_file($resultFile) ? json_decode(file_get_contents($resultFile), true) : null;
    return ['wait' => $wait, 'result' => $res];
}

try {
    // R12: stale revision rejected under row lock.
    echo "=== R12 Revision conflict ===\n";
    $r12Dir = $workDir . '/r12_audit';
    $rev0 = $revisionResolver(10003);
    $r12ResultA = $workDir . '/r12_a.json';
    $r12ResultB = $workDir . '/r12_b.json';
    $procA = conc_worker_start($php, $workerDir . '/db_update_worker.php', $envFile, $r12Dir, 10003, $rev0, [
        'new-description' => 'R12 first update',
        'lock-hold-before-pending-ms' => '600',
        'result-file' => $r12ResultA,
    ]);
    usleep(150000);
    $procB = conc_worker_start($php, $workerDir . '/db_update_worker.php', $envFile, $r12Dir, 10003, $rev0, [
        'new-description' => 'R12 stale update',
        'result-file' => $r12ResultB,
    ]);
    $resA12 = conc_collect_worker($procA, $r12ResultA, 20);
    $resB12 = conc_collect_worker($procB, $r12ResultB, 20);
    check($resA12['wait']['exit_code'] === 0 && !empty($resA12['result']['ok']) && $resA12['result']['result']['outcome'] === 'committed', 'R12_first_update_commits');
    check($resB12['wait']['exit_code'] === 0 && empty($resB12['result']['ok']) && isset($resB12['result']['error_code']) && $resB12['result']['error_code'] === 'REVISION_CONFLICT', 'R12_stale_revision_rejected_40903', json_encode($resB12['result']));
    $after12 = $harness->snapshotProduct(10003);
    check($after12['main']['Description'] === 'R12 first update', 'R12_db_keeps_first_update_no_silent_overwrite', $after12['main']['Description']);
    $r12Records = (new PersistenceHelper($r12Dir, ['initialize' => false, 'create_dir' => false]))->readAll();
    check(count($r12Records) === 2 && $r12Records[0]['event'] === 'pending_commit' && $r12Records[1]['event'] === 'committed', 'R12_only_successful_update_audited');
    $harness->restoreProduct(10003, $snap10003);

    // R13: row lock serialization and lock timeout handling.
    echo "=== R13 Row locking ===\n";
    $r13Dir = $workDir . '/r13_audit';
    $rev13 = $revisionResolver(10003);
    $r13ResA = $workDir . '/r13_a.json';
    $r13ResB = $workDir . '/r13_b.json';
    $t0 = microtime(true);
    $pA = conc_worker_start($php, $workerDir . '/db_update_worker.php', $envFile, $r13Dir, 10003, $rev13, [
        'new-description' => 'R13 lock holder update',
        'lock-hold-before-pending-ms' => '600',
        'result-file' => $r13ResA,
    ]);
    usleep(120000);
    $pB = conc_worker_start($php, $workerDir . '/db_update_worker.php', $envFile, $r13Dir, 10003, $rev13, [
        'new-description' => 'R13 competing update',
        'result-file' => $r13ResB,
    ]);
    $a13 = conc_collect_worker($pA, $r13ResA, 20);
    $b13StartWait = microtime(true);
    $b13 = conc_collect_worker($pB, $r13ResB, 20);
    $bWaitMs = (int) ((microtime(true) - $t0) * 1000);
    check(!empty($a13['result']['ok']) && $a13['result']['result']['outcome'] === 'committed', 'R13_lock_holder_commits');
    check(empty($b13['result']['ok']) && $b13['result']['error_code'] === 'REVISION_CONFLICT', 'R13_competing_update_waited_then_rejected_by_revision');
    check($bWaitMs >= 350, 'R13_competing_update_waited_on_row_lock', 'elapsed_ms=' . $bWaitMs);
    $after13 = $harness->snapshotProduct(10003);
    check($after13['main']['Description'] === 'R13 lock holder update', 'R13_no_lost_update_after_lock_wait');
    $harness->restoreProduct(10003, $snap10003);

    // Lock timeout: holder keeps row lock longer than waiter timeout.
    $r13TimeoutDir = $workDir . '/r13_timeout_audit';
    $revTimeout = $revisionResolver(10003);
    $toResA = $workDir . '/r13_timeout_a.json';
    $toResB = $workDir . '/r13_timeout_b.json';
    $pToA = conc_worker_start($php, $workerDir . '/db_update_worker.php', $envFile, $r13TimeoutDir, 10003, $revTimeout, [
        'new-description' => 'R13 timeout holder rollback',
        'lock-hold-before-pending-ms' => '1800',
        'commit-mode' => 'confirmed_failure',
        'result-file' => $toResA,
    ]);
    usleep(150000);
    $pToB = conc_worker_start($php, $workerDir . '/db_update_worker.php', $envFile, $r13TimeoutDir, 10003, $revTimeout, [
        'new-description' => 'R13 timeout waiter',
        'lock-timeout-seconds' => '1',
        'result-file' => $toResB,
    ]);
    $toA = conc_collect_worker($pToA, $toResA, 20);
    $toB = conc_collect_worker($pToB, $toResB, 20);
    check(!empty($toA['result']['ok']) && $toA['result']['result']['outcome'] === 'failed', 'R13_timeout_holder_completes_confirmed_failure');
    check(empty($toB['result']['ok']) && isset($toB['result']['driver_code']) && (int) $toB['result']['driver_code'] === 1205, 'R13_lock_wait_timeout_safely_reported_1205', json_encode($toB['result']));
    $afterTo = $harness->snapshotProduct(10003);
    check($afterTo['main']['Description'] === $snap10003['main']['Description'], 'R13_lock_timeout_leaves_db_unchanged');
    $harness->restoreProduct(10003, $snap10003);

    // Deadlock: two workers lock rows in opposite order; InnoDB aborts one safely.
    echo "=== R13 Deadlock ===\n";
    $deadDir = $workDir . '/r13_deadlock_audit';
    $readyA = $workDir . '/deadlock_a.ready';
    $readyB = $workDir . '/deadlock_b.ready';
    @unlink($readyA);
    @unlink($readyB);
    $deadResA = $workDir . '/deadlock_a.json';
    $deadResB = $workDir . '/deadlock_b.json';
    $pDeadA = readiness_proc_start([
        $php, $workerDir . '/db_deadlock_worker.php',
        '--env-file=' . $envFile,
        '--audit-dir=' . $deadDir,
        '--first-id=10004',
        '--second-id=10005',
        '--own-ready=' . $readyA,
        '--peer-ready=' . $readyB,
        '--result-file=' . $deadResA,
    ], $repo);
    $pDeadB = readiness_proc_start([
        $php, $workerDir . '/db_deadlock_worker.php',
        '--env-file=' . $envFile,
        '--audit-dir=' . $deadDir,
        '--first-id=10005',
        '--second-id=10004',
        '--own-ready=' . $readyB,
        '--peer-ready=' . $readyA,
        '--result-file=' . $deadResB,
    ], $repo);
    $deadA = conc_collect_worker($pDeadA, $deadResA, 15);
    $deadB = conc_collect_worker($pDeadB, $deadResB, 15);
    $deadCodes = [];
    foreach ([$deadA, $deadB] as $d) {
        if (!empty($d['result']['driver_code'])) {
            $deadCodes[] = (int) $d['result']['driver_code'];
        }
    }
    check(in_array(1213, $deadCodes, true), 'R13_real_deadlock_detected_and_reported_1213', json_encode($deadCodes));
    check($deadA['wait']['exit_code'] === 0 && $deadB['wait']['exit_code'] === 0, 'R13_deadlock_workers_handled_safely_exit_0');
    $afterDead4 = $harness->snapshotProduct(10004);
    $afterDead5 = $harness->snapshotProduct(10005);
    check($afterDead4['main'] === $snap10004['main'] && $afterDead5['main'] === $snap10005['main'], 'R13_deadlock_probe_wrote_no_data');

    // R14: transaction failure rolls back main and search changes.
    echo "=== R14 Transaction rollback ===\n";
    $r14Dir = $workDir . '/r14_audit';
    $rev14 = $revisionResolver(10004);
    $r14Result = $workDir . '/r14.json';
    $p14 = conc_worker_start($php, $workerDir . '/db_update_worker.php', $envFile, $r14Dir, 10004, $rev14, [
        'new-description' => 'R14 must roll back description',
        'inject-rollback' => '1',
        'result-file' => $r14Result,
    ]);
    $r14 = conc_collect_worker($p14, $r14Result, 20);
    check(empty($r14['result']['ok']) && isset($r14['result']['error_code']) && $r14['result']['error_code'] === 'INJECTED_TRANSACTION_FAILURE', 'R14_injected_failure_reported');
    $after14 = $harness->snapshotProduct(10004);
    check($after14['main']['Description'] === $snap10004['main']['Description'], 'R14_main_row_rolled_back');
    check($after14['search'] === $snap10004['search'], 'R14_search_row_rolled_back');
    $r14Records = (new PersistenceHelper($r14Dir, ['initialize' => false, 'create_dir' => false]))->readAll();
    check(count($r14Records) === 0, 'R14_no_pending_audit_left_for_pre_pending_failure');

    // R15: search-index precondition and consistency.
    echo "=== R15 Search index consistency ===\n";
    $infoStmt = $rootPdo->query(
        "SELECT TABLE_NAME, ENGINE FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'snsii_product_search'"
    );
    $info = $infoStmt->fetch(PDO::FETCH_ASSOC);
    check($info && strtoupper($info['ENGINE']) === 'INNODB', 'R15_search_table_exists_and_innodb', json_encode($info));
    $cols = $rootPdo->query('SHOW COLUMNS FROM `snsii_product_search`')->fetchAll(PDO::FETCH_COLUMN, 0);
    check($cols === ['id', 'PartNumber', 'BigCat', 'SmallCat', 'Mid'], 'R15_search_table_columns_match_expected', json_encode($cols));
    $appSearchCount = (int) $appPdo->query('SELECT COUNT(*) FROM `snsii_product_search`')->fetchColumn();
    check($appSearchCount === 5000, 'R15_existing_authorized_test_credential_can_read_search_table', 'count=' . $appSearchCount);
    $preCond = $harness->snapshotProduct(10004);
    check((string) $preCond['main']['Mid'] === (string) $preCond['search']['Mid'] && $preCond['main']['PartNumber'] === $preCond['search']['PartNumber'], 'R15_pre_condition_main_and_search_consistent');
    $newMid = ((int) $snap10004['main']['Mid'] === 1) ? 2 : 1;
    $r15Dir = $workDir . '/r15_audit';
    $rev15 = $revisionResolver(10004);
    $r15Result = $workDir . '/r15_update.json';
    $p15 = conc_worker_start($php, $workerDir . '/db_update_worker.php', $envFile, $r15Dir, 10004, $rev15, [
        'new-mid' => (string) $newMid,
        'new-description' => 'R15 transaction consistency update',
        'result-file' => $r15Result,
    ]);
    $r15 = conc_collect_worker($p15, $r15Result, 20);
    check(!empty($r15['result']['ok']) && $r15['result']['result']['outcome'] === 'committed', 'R15_committed_update_succeeded');
    $after15 = $harness->snapshotProduct(10004);
    check((string) $after15['main']['Mid'] === (string) $newMid && (string) $after15['search']['Mid'] === (string) $newMid, 'R15_main_and_search_updated_consistently');
    check($after15['main']['PartNumber'] === $after15['search']['PartNumber'] && $after15['main']['SmallCat'] === $after15['search']['SmallCat'] && $after15['main']['BigCat'] === $after15['search']['BigCat'], 'R15_all_shared_search_fields_consistent');
    $harness->restoreProduct(10004, $snap10004);

    // Rollback of Mid change in both tables.
    $r15RollbackDir = $workDir . '/r15_rollback_audit';
    $rev15b = $revisionResolver(10005);
    $r15bResult = $workDir . '/r15_rollback.json';
    $newMid5 = ((int) $snap10005['main']['Mid'] === 1) ? 2 : 1;
    $p15b = conc_worker_start($php, $workerDir . '/db_update_worker.php', $envFile, $r15RollbackDir, 10005, $rev15b, [
        'new-mid' => (string) $newMid5,
        'inject-rollback' => '1',
        'result-file' => $r15bResult,
    ]);
    $r15b = conc_collect_worker($p15b, $r15bResult, 20);
    $after15b = $harness->snapshotProduct(10005);
    check($after15b['main']['Mid'] === $snap10005['main']['Mid'] && $after15b['search']['Mid'] === $snap10005['search']['Mid'], 'R15_rollback_keeps_main_and_search_consistent');
} catch (Throwable $e) {
    check(false, 'SUITE_UNCAUGHT_EXCEPTION', get_class($e) . ': ' . $e->getMessage());
    fwrite(STDERR, $e->getTraceAsString() . "\n");
} finally {
    try {
        $harness->restoreProduct(10003, $snap10003);
        $harness->restoreProduct(10004, $snap10004);
        $harness->restoreProduct(10005, $snap10005);
        $post = $harness->snapshotProduct(10003);
        check($post['main']['Description'] === $snap10003['main']['Description'], 'FINAL_synthetic_products_restored');
    } catch (Throwable $e) {
        check(false, 'FINAL_restore_failed', $e->getMessage());
    }
}

readiness_finish();