<?php
require __DIR__ . '/lib.php';

$workDir = readiness_suite_start('permission', $argv);
$repo = dirname(__DIR__, 3);
$envFile = $repo . '/tools/admin-api/.env.local';
$appPdo = readiness_pdo_from_admin_env($envFile);
$rootPdo = readiness_pdo_from_root_env($envFile);

echo "=== R16 Least privilege ===\n";
$userRows = $rootPdo->query(
    "SELECT User, Host FROM mysql.user WHERE User = 'morrishk_admin_test' ORDER BY Host"
)->fetchAll(PDO::FETCH_ASSOC);
check(count($userRows) === 2, 'R16_app_account_exists_for_loopback_hosts', json_encode($userRows));

$allGrants = [];
foreach ($userRows as $u) {
    $host = $u['Host'];
    $stmt = $rootPdo->query("SHOW GRANTS FOR 'morrishk_admin_test'@'" . str_replace("'", "''", $host) . "'");
    $grants = [];
    foreach ($stmt->fetchAll(PDO::FETCH_NUM) as $row) {
        $grants[] = $row[0];
    }
    $allGrants[$host] = $grants;
    echo "R16_GRANTS_{$host} " . json_encode($grants, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n";
}

$allowedSelectTables = ['snsii_manage', 'snsii_product', 'snsii_product_search', 'snsii_product_category'];
$grantsConform = true;
$reason = '';
foreach ($allGrants as $host => $grants) {
    $seenTables = [];
    foreach ($grants as $line) {
        if (preg_match('/^GRANT USAGE ON \*\.\* TO /', $line)) {
            continue;
        }
        if (preg_match('/^GRANT SELECT ON `morrishk_admin_test`\.`([^`]+)` TO /', $line, $m)) {
            $seenTables[] = $m[1];
            continue;
        }
        $grantsConform = false;
        $reason = 'unexpected grant: ' . $line;
    }
    sort($seenTables);
    $expected = $allowedSelectTables;
    sort($expected);
    if ($seenTables !== $expected) {
        $grantsConform = false;
        $reason = 'table set mismatch for ' . $host . ': ' . json_encode($seenTables);
    }
}
check($grantsConform, 'R16_app_grants_select_only_on_four_isolated_tables', $reason);

$allGrantText = strtolower(implode("\n", array_merge(...array_values($allGrants))));
foreach (['insert', 'update', 'delete', 'create', 'drop', 'alter', 'all privileges', 'grant option'] as $bad) {
    check(strpos($allGrantText, $bad) === false, 'R16_no_' . str_replace(' ', '_', $bad) . '_grant');
}
$hasMorrisGrant = false;
foreach ($allGrants as $grants) {
    foreach ($grants as $line) {
        if (preg_match('/\bON\s+`?morris`?\./i', $line)) {
            $hasMorrisGrant = true;
        }
    }
}
check(!$hasMorrisGrant, 'R16_no_morris_grant');

$schemaPrivs = $rootPdo->query(
    "SELECT COUNT(*) FROM information_schema.SCHEMA_PRIVILEGES WHERE GRANTEE LIKE '''morrishk_admin_test''%'"
)->fetchColumn();
check((int) $schemaPrivs === 0, 'R16_no_schema_level_privileges');
$tablePrivs = $rootPdo->query(
    "SELECT TABLE_SCHEMA, TABLE_NAME, PRIVILEGE_TYPE, GRANTEE FROM information_schema.TABLE_PRIVILEGES "
    . "WHERE GRANTEE LIKE '''morrishk_admin_test''%' ORDER BY GRANTEE, TABLE_NAME, PRIVILEGE_TYPE"
)->fetchAll(PDO::FETCH_ASSOC);
$tablePrivOk = count($tablePrivs) === 8;
foreach ($tablePrivs as $p) {
    if ($p['TABLE_SCHEMA'] !== 'morrishk_admin_test' || $p['PRIVILEGE_TYPE'] !== 'SELECT' || !in_array($p['TABLE_NAME'], $allowedSelectTables, true)) {
        $tablePrivOk = false;
    }
}
check($tablePrivOk, 'R16_information_schema_table_privileges_only_select_on_four_tables', json_encode($tablePrivs));

$counts = [];
foreach ($allowedSelectTables as $t) {
    try {
        $counts[$t] = (int) $appPdo->query('SELECT COUNT(*) FROM `' . $t . '`')->fetchColumn();
    } catch (Throwable $e) {
        $counts[$t] = 'ERROR: ' . $e->getMessage();
    }
}
foreach ($allowedSelectTables as $t) {
    check(is_int($counts[$t]), 'R16_app_select_allowed_' . $t, isset($counts[$t]) ? (string) $counts[$t] : '');
}
echo "R16_APP_SELECT_COUNTS " . json_encode($counts, JSON_UNESCAPED_UNICODE) . "\n";

// Attempt writes as the read-only application account inside a transaction; must be denied and leave no data.
$writeDenied = false;
$writeError = '';
try {
    $appPdo->beginTransaction();
    $appPdo->exec("UPDATE `snsii_product` SET `Description` = 'R16 SHOULD FAIL' WHERE `id` = 10001");
    $appPdo->rollBack();
} catch (Throwable $e) {
    $writeDenied = true;
    $writeError = get_class($e) . ': ' . $e->getMessage();
    if ($appPdo->inTransaction()) {
        $appPdo->rollBack();
    }
}
check($writeDenied, 'R16_app_update_denied', $writeError);
$insertDenied = false;
$insertError = '';
try {
    $appPdo->beginTransaction();
    $appPdo->exec("INSERT INTO `snsii_product_search` (`id`,`PartNumber`,`BigCat`,`SmallCat`,`Mid`) VALUES (999999,'R16-SHOULD-FAIL',1,5,1)");
    $appPdo->rollBack();
} catch (Throwable $e) {
    $insertDenied = true;
    $insertError = get_class($e) . ': ' . $e->getMessage();
    if ($appPdo->inTransaction()) {
        $appPdo->rollBack();
    }
}
check($insertDenied, 'R16_app_insert_denied', $insertError);
$descAfterAttempt = $rootPdo->query("SELECT `Description` FROM `snsii_product` WHERE `id` = 10001")->fetchColumn();
check($descAfterAttempt !== 'R16 SHOULD FAIL', 'R16_denied_write_attempt_did_not_change_data');
$badRow = $rootPdo->query("SELECT COUNT(*) FROM `snsii_product_search` WHERE `id` = 999999")->fetchColumn();
check((int) $badRow === 0, 'R16_denied_insert_attempt_did_not_create_row');

$currentUser = $rootPdo->query('SELECT CURRENT_USER()')->fetchColumn();
check(is_string($currentUser) && strpos($currentUser, 'root@') === 0, 'R16_test_write_credential_is_existing_local_root_disclosed', $currentUser);
echo "R16_DISCLOSURE_APP_ACCOUNT_SELECT_ONLY_NO_WRITE_GRANTS_ADDED\n";
echo "R16_DISCLOSURE_EXISTING_LOCAL_ROOT_USED_ONLY_FOR_SYNTHETIC_TEST_DB_WRITES\n";
echo "R16_UNPERFORMED_CREATE_USER_ALTER_USER_GRANT_REVOKE_PASSWORD_RESET\n";

readiness_finish();