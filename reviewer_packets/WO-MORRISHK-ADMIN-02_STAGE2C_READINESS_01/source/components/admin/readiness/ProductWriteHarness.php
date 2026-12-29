<?php

namespace app\components\admin\readiness;

use app\components\admin\ProductRevision;
use PDO;
use PDOException;

/**
 * Test-only database execution path for readiness verification.
 *
 * NOT a product business service: no HTTP route/controller uses this class.
 * It refuses to run outside the isolated morrishk_admin_test database and
 * refuses non-InnoDB product/search tables.
 */
class ProductWriteHarness
{
    const TEST_DB = 'morrishk_admin_test';

    private $pdo;
    private $helper;
    private $gate;
    private $injector;
    private $actor;

    public function __construct(PDO $pdo, PersistenceHelper $helper, AuditGate $gate, $actor = 'readiness-harness')
    {
        $this->pdo = $pdo;
        $this->helper = $helper;
        $this->gate = $gate;
        $this->injector = new CommitFaultInjector();
        $this->actor = (string) $actor;
        $this->assertTestDatabase();
    }

    public function assertTestDatabase()
    {
        $db = (string) $this->pdo->query('SELECT DATABASE()')->fetchColumn();
        if ($db !== self::TEST_DB) {
            throw new ReadinessException('Refusing non-test database: ' . $db, 'SCOPE_VIOLATION');
        }
        $stmt = $this->pdo->query(
            "SELECT TABLE_NAME, ENGINE FROM information_schema.TABLES "
            . "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME IN ('snsii_product','snsii_product_search')"
        );
        $engines = [];
        foreach ($stmt->fetchAll(PDO::FETCH_ASSOC) as $row) {
            $engines[$row['TABLE_NAME']] = strtoupper((string) $row['ENGINE']);
        }
        foreach (['snsii_product', 'snsii_product_search'] as $table) {
            if (!isset($engines[$table])) {
                throw new ReadinessException('Missing required test table: ' . $table, 'SCOPE_VIOLATION');
            }
            if ($engines[$table] !== 'INNODB') {
                throw new ReadinessException('Required test table is not InnoDB: ' . $table . '=' . $engines[$table], 'SCOPE_VIOLATION');
            }
        }
        return true;
    }

    public function snapshotProduct($id)
    {
        $this->assertTestDatabase();
        $stmt = $this->pdo->prepare('SELECT * FROM `snsii_product` WHERE `id` = :id');
        $stmt->execute([':id' => (int) $id]);
        $main = $stmt->fetch(PDO::FETCH_ASSOC);
        if (!$main) {
            throw new ReadinessException('Synthetic product not found: ' . (int) $id, 'VALIDATION_ERROR');
        }
        $stmt2 = $this->pdo->prepare('SELECT * FROM `snsii_product_search` WHERE `id` = :id');
        $stmt2->execute([':id' => (int) $id]);
        $search = $stmt2->fetch(PDO::FETCH_ASSOC);
        if (!$search) {
            throw new ReadinessException('Synthetic product_search row not found: ' . (int) $id, 'VALIDATION_ERROR');
        }
        return ['main' => $main, 'search' => $search];
    }

    public function restoreProduct($id, array $snapshot)
    {
        $this->assertTestDatabase();
        $main = $snapshot['main'];
        $search = $snapshot['search'];
        $columns = [
            'PartNumber', 'PartUrl', 'BigCat', 'SmallCat', 'Mid', 'Description', 'Quantity',
            'InStock', 'UnitPrice', 'ImgId', 'PdfId', 'DataAttr', 'PriceNew', 'Md5', 'Image', 'Pdf',
            'IsPut', 'Lifecycle', 'RoHS',
        ];
        $sets = [];
        $params = [':id' => (int) $id];
        foreach ($columns as $col) {
            $sets[] = '`' . $col . '` = :' . $col;
            $params[':' . $col] = $main[$col];
        }
        $sql = 'UPDATE `snsii_product` SET ' . implode(', ', $sets) . ' WHERE `id` = :id';
        $this->pdo->prepare($sql)->execute($params);

        $this->pdo->prepare(
            'UPDATE `snsii_product_search` SET `PartNumber`=:PartNumber, `BigCat`=:BigCat, `SmallCat`=:SmallCat, `Mid`=:Mid WHERE `id`=:id'
        )->execute([
            ':PartNumber' => $search['PartNumber'],
            ':BigCat' => $search['BigCat'],
            ':SmallCat' => $search['SmallCat'],
            ':Mid' => $search['Mid'],
            ':id' => (int) $id,
        ]);
        return true;
    }

    /**
     * Execute a test-only product update with transaction, row lock, revision
     * check, search-index sync, pending audit and fault-injected commit.
     *
     * @param int $id
     * @param string $expectedRevision
     * @param array $changes allowed: Description, Quantity, UnitPrice, Mid, SmallCat
     * @param array $options skip_gate, lock_timeout_seconds, pre_commit_delay_ms,
     *                       commit_mode, inject_rollback_before_pending, hold_after_update_ms
     * @return array
     */
    public function updateProduct($id, $expectedRevision, array $changes, array $options = [])
    {
        $this->assertTestDatabase();
        $id = (int) $id;
        if (empty($options['skip_gate'])) {
            $this->gate->assertProductWritable($id);
        }

        if (isset($options['lock_timeout_seconds'])) {
            $timeout = max(1, (int) $options['lock_timeout_seconds']);
            $this->pdo->exec('SET SESSION innodb_lock_wait_timeout = ' . $timeout);
        }

        $operationId = isset($options['operation_id'])
            ? (string) $options['operation_id']
            : ('op-' . bin2hex(random_bytes(8)));
        $commitMode = isset($options['commit_mode']) ? (string) $options['commit_mode'] : CommitFaultInjector::MODE_SUCCESS;

        $this->pdo->beginTransaction();
        try {
            $mainRow = $this->selectForUpdate('snsii_product', $id);
            if (!$mainRow) {
                throw new ReadinessException('Synthetic product not found: ' . $id, 'VALIDATION_ERROR');
            }
            $currentRevision = ProductRevision::fromRow($mainRow);
            if (!hash_equals($currentRevision, (string) $expectedRevision)) {
                throw new RevisionConflictException('Stale revision for product ' . $id);
            }

            $allowed = ['Description', 'Quantity', 'UnitPrice', 'Mid', 'SmallCat'];
            foreach ($changes as $field => $value) {
                if (!in_array($field, $allowed, true)) {
                    throw new ReadinessException('Field not allowed in test harness: ' . $field, 'VALIDATION_ERROR');
                }
            }
            if (!$changes) {
                throw new NoChangesException('No changes supplied');
            }

            $new = $this->normalizeChanges($mainRow, $changes);
            $changed = false;
            foreach ($new as $field => $value) {
                if ((string) $mainRow[$field] !== (string) $value) {
                    $changed = true;
                    break;
                }
            }
            if (!$changed) {
                throw new NoChangesException('Submitted values equal current row');
            }

            $sets = [];
            $params = [':id' => $id];
            foreach ($new as $field => $value) {
                $sets[] = '`' . $field . '` = :' . $field;
                $params[':' . $field] = $value;
            }
            $sql = 'UPDATE `snsii_product` SET ' . implode(', ', $sets) . ' WHERE `id` = :id';
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute($params);
            if ($stmt->rowCount() !== 1) {
                throw new ReadinessException('Expected exactly one main product row updated.', 'DATA_INTEGRITY_ERROR');
            }

            // Lock and verify search-index test row, then sync within same transaction.
            $searchRow = $this->selectForUpdate('snsii_product_search', $id);
            if (!$searchRow) {
                throw new ReadinessException('Search-index test row missing for product ' . $id, 'DATA_INTEGRITY_ERROR');
            }
            $updatedMain = $this->selectRow('snsii_product', $id);
            $searchStmt = $this->pdo->prepare(
                'UPDATE `snsii_product_search` SET `PartNumber`=:PartNumber, `BigCat`=:BigCat, `SmallCat`=:SmallCat, `Mid`=:Mid WHERE `id`=:id'
            );
            $searchStmt->execute([
                ':PartNumber' => $updatedMain['PartNumber'],
                ':BigCat' => $updatedMain['BigCat'],
                ':SmallCat' => $updatedMain['SmallCat'],
                ':Mid' => $updatedMain['Mid'],
                ':id' => $id,
            ]);

            $expectedAfterRevision = ProductRevision::fromRow($updatedMain);

            if (!empty($options['inject_rollback_before_pending'])) {
                $this->pdo->rollBack();
                throw new ReadinessException('INJECTED_TRANSACTION_FAILURE', 'INJECTED_TRANSACTION_FAILURE');
            }

            if (!empty($options['lock_hold_before_pending_ms'])) {
                usleep(((int) $options['lock_hold_before_pending_ms']) * 1000);
            }

            $pending = $this->helper->append([
                'event' => 'pending_commit',
                'operation_id' => $operationId,
                'product_id' => $id,
                'before_revision' => $currentRevision,
                'expected_after_revision' => $expectedAfterRevision,
                'changed_fields' => array_values(array_keys($new)),
                'actor' => $this->actor,
            ]);

            if (!empty($options['pre_commit_delay_ms'])) {
                usleep(((int) $options['pre_commit_delay_ms']) * 1000);
            }
            if (!empty($options['hold_after_update_ms'])) {
                usleep(((int) $options['hold_after_update_ms']) * 1000);
            }

            $outcome = $this->injector->finish($this->pdo, $commitMode);
            if ($outcome === 'committed' && !empty($options['omit_terminal_audit'])) {
                return [
                    'operation_id' => $operationId,
                    'product_id' => $id,
                    'outcome' => $outcome,
                    'before_revision' => $currentRevision,
                    'expected_after_revision' => $expectedAfterRevision,
                    'pending_record_id' => $pending['record_id'],
                    'terminal_record_id' => null,
                    'terminal_audit_omitted' => true,
                ];
            }
            $terminalRecord = $this->helper->append([
                'event' => $outcome,
                'operation_id' => $operationId,
                'product_id' => $id,
                'before_revision' => $currentRevision,
                'expected_after_revision' => $expectedAfterRevision,
                'current_revision' => $expectedAfterRevision,
                'actor' => $this->actor,
            ]);

            return [
                'operation_id' => $operationId,
                'product_id' => $id,
                'outcome' => $outcome,
                'before_revision' => $currentRevision,
                'expected_after_revision' => $expectedAfterRevision,
                'pending_record_id' => $pending['record_id'],
                'terminal_record_id' => $terminalRecord['record_id'],
            ];
        } catch (RevisionConflictException $e) {
            $this->rollbackIfNeeded();
            throw $e;
        } catch (NoChangesException $e) {
            $this->rollbackIfNeeded();
            throw $e;
        } catch (PendingRecoveryException $e) {
            $this->rollbackIfNeeded();
            throw $e;
        } catch (CommitResponseUnknownException $e) {
            // Unknown outcome: never roll back/commit or append terminal record here.
            throw $e;
        } catch (DatabaseLockException $e) {
            $this->rollbackIfNeeded();
            throw $e;
        } catch (PDOException $e) {
            $this->rollbackIfNeeded();
            $driverCode = (int) $e->getCode();
            $sqlState = isset($e->errorInfo[0]) ? (string) $e->errorInfo[0] : (string) $e->getCode();
            if (isset($e->errorInfo[1])) {
                $driverCode = (int) $e->errorInfo[1];
            }
            if ($driverCode === 1205 || $driverCode === 1213) {
                throw new DatabaseLockException(
                    'MySQL lock error ' . $driverCode . ': ' . $e->getMessage(),
                    $sqlState,
                    $driverCode,
                    $e
                );
            }
            throw new ReadinessException('Database error: ' . $e->getMessage(), 'DATABASE_ERROR', 500, $e);
        } catch (\Throwable $e) {
            $this->rollbackIfNeeded();
            throw $e;
        }
    }

    /**
     * Lock two rows in caller-specified order to provoke a real InnoDB deadlock.
     * No data is written; transaction always rolls back.
     */
    public function deadlockProbe($firstId, $secondId, $ownReadyFile, $peerReadyFile, $timeoutSeconds = 5)
    {
        $this->assertTestDatabase();
        if (file_exists($ownReadyFile)) {
            @unlink($ownReadyFile);
        }
        $this->pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        try {
            $this->pdo->beginTransaction();
            $this->selectForUpdate('snsii_product', (int) $firstId);
            file_put_contents($ownReadyFile, 'ready');
            $deadline = microtime(true) + (float) $timeoutSeconds;
            while (!file_exists($peerReadyFile) && microtime(true) < $deadline) {
                usleep(20000);
            }
            if (!file_exists($peerReadyFile)) {
                throw new ReadinessException('Peer did not reach deadlock barrier.', 'LOCK_TIMEOUT');
            }
            // Small asymmetric delay improves deterministic overlap.
            usleep(100000);
            $this->selectForUpdate('snsii_product', (int) $secondId);
            if ($this->pdo->inTransaction()) {
                $this->pdo->rollBack();
            }
            return ['deadlock' => false, 'message' => 'second lock acquired without deadlock'];
        } catch (PDOException $e) {
            $this->rollbackIfNeeded();
            $driverCode = isset($e->errorInfo[1]) ? (int) $e->errorInfo[1] : 0;
            $sqlState = isset($e->errorInfo[0]) ? (string) $e->errorInfo[0] : '';
            if ($driverCode === 1213 || $driverCode === 1205) {
                throw new DatabaseLockException($e->getMessage(), $sqlState, $driverCode, $e);
            }
            throw new ReadinessException('Deadlock probe DB error: ' . $e->getMessage(), 'DATABASE_ERROR', 500, $e);
        } catch (\Throwable $e) {
            $this->rollbackIfNeeded();
            throw $e;
        }
    }

    private function normalizeChanges(array $mainRow, array $changes)
    {
        $result = [];
        if (array_key_exists('Description', $changes)) {
            $result['Description'] = (string) $changes['Description'];
        }
        if (array_key_exists('Quantity', $changes)) {
            if (!is_int($changes['Quantity']) && !(is_string($changes['Quantity']) && preg_match('/^-?[0-9]+$/', $changes['Quantity']))) {
                throw new ReadinessException('Invalid Quantity', 'VALIDATION_ERROR');
            }
            $result['Quantity'] = (int) $changes['Quantity'];
        }
        if (array_key_exists('UnitPrice', $changes)) {
            $result['UnitPrice'] = ProductRevision::normalizeDecimal($changes['UnitPrice']);
        }
        if (array_key_exists('Mid', $changes)) {
            $mid = (int) $changes['Mid'];
            if ($mid < 1) {
                throw new ReadinessException('Invalid Mid', 'VALIDATION_ERROR');
            }
            $result['Mid'] = $mid;
        }
        if (array_key_exists('SmallCat', $changes)) {
            $smallCat = (int) $changes['SmallCat'];
            $stmt = $this->pdo->prepare('SELECT `Pid` FROM `snsii_product_category` WHERE `id` = :id');
            $stmt->execute([':id' => $smallCat]);
            $pid = $stmt->fetchColumn();
            if ($pid === false) {
                throw new ReadinessException('Unknown SmallCat in test category fixture: ' . $smallCat, 'VALIDATION_ERROR');
            }
            $result['SmallCat'] = $smallCat;
            $result['BigCat'] = (int) $pid;
        }
        return $result;
    }

    private function selectForUpdate($table, $id)
    {
        $allowed = ['snsii_product', 'snsii_product_search'];
        if (!in_array($table, $allowed, true)) {
            throw new ReadinessException('Unsupported table', 'VALIDATION_ERROR');
        }
        $stmt = $this->pdo->prepare('SELECT * FROM `' . $table . '` WHERE `id` = :id FOR UPDATE');
        $stmt->execute([':id' => (int) $id]);
        $row = $stmt->fetch(PDO::FETCH_ASSOC);
        return $row ?: null;
    }

    private function selectRow($table, $id)
    {
        $allowed = ['snsii_product', 'snsii_product_search'];
        if (!in_array($table, $allowed, true)) {
            throw new ReadinessException('Unsupported table', 'VALIDATION_ERROR');
        }
        $stmt = $this->pdo->prepare('SELECT * FROM `' . $table . '` WHERE `id` = :id');
        $stmt->execute([':id' => (int) $id]);
        $row = $stmt->fetch(PDO::FETCH_ASSOC);
        return $row ?: null;
    }

    private function rollbackIfNeeded()
    {
        if ($this->pdo->inTransaction()) {
            try {
                $this->pdo->rollBack();
            } catch (\Throwable $ignored) {
            }
        }
    }
}