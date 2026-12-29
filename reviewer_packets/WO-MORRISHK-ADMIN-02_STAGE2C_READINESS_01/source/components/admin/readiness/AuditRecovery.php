<?php

namespace app\components\admin\readiness;

/**
 * Test/readiness recovery coordinator:
 * - global recovery lock serializes recovery runs;
 * - per-product lock serializes against product writes;
 * - re-reads audit inside lock before appending terminal status;
 * - revision unchanged => failed; matches expected_after => committed;
 * - anything else => recovery_unresolved (never auto-release);
 * - manual_resolution is persisted append-only and attributable.
 */
class AuditRecovery
{
    private $helper;
    private $gate;
    private $lockDir;
    private $globalLockWaitMs;
    private $productLockWaitMs;

    public function __construct(
        PersistenceHelper $helper,
        AuditGate $gate,
        $lockDir,
        $options = []
    ) {
        $this->helper = $helper;
        $this->gate = $gate;
        $this->lockDir = rtrim((string) $lockDir, "/\\");
        $this->globalLockWaitMs = isset($options['global_lock_wait_ms']) ? (int) $options['global_lock_wait_ms'] : 1000;
        $this->productLockWaitMs = isset($options['product_lock_wait_ms']) ? (int) $options['product_lock_wait_ms'] : 1000;
        if (!is_dir($this->lockDir) && !@mkdir($this->lockDir, 0700, true) && !is_dir($this->lockDir)) {
            throw new AuditGateUnavailableException('Unable to create recovery lock directory.');
        }
    }

    public function recoveryLockPath()
    {
        return $this->lockDir . DIRECTORY_SEPARATOR . 'recovery.lock';
    }

    public function productLockPath($productId)
    {
        return $this->lockDir . DIRECTORY_SEPARATOR . 'product-' . (int) $productId . '.lock';
    }

    /**
     * Recover all open operations that are not already recovery_unresolved.
     *
     * @param callable $revisionResolver function($productId, array $operation): string
     * @return array summary
     */
    public function recoverAll(callable $revisionResolver)
    {
        try {
            $globalLock = ProcessLock::acquire($this->recoveryLockPath(), $this->globalLockWaitMs);
        } catch (LockTimeoutException $e) {
            throw new AuditGateUnavailableException('Recovery lock unavailable: ' . $e->getMessage(), $e);
        }

        $appended = [];
        $skipped = [];
        try {
            $summary = $this->safeScan();
            foreach ($summary['open_operations'] as $opId => $op) {
                if ($op['unresolved']) {
                    $skipped[] = ['operation_id' => $opId, 'reason' => 'already_recovery_unresolved'];
                    continue;
                }
                $productId = (int) $op['product_id'];
                try {
                    $productLock = ProcessLock::acquire($this->productLockPath($productId), $this->productLockWaitMs);
                } catch (LockTimeoutException $e) {
                    throw new AuditGateUnavailableException(
                        'Product lock unavailable for product ' . $productId . ': ' . $e->getMessage(),
                        $e
                    );
                }
                try {
                    // Re-read within product lock: the operation may have closed.
                    $fresh = $this->safeScan();
                    if (!isset($fresh['open_operations'][$opId]) || $fresh['open_operations'][$opId]['unresolved']) {
                        $skipped[] = ['operation_id' => $opId, 'reason' => 'closed_or_unresolved_before_append'];
                        continue;
                    }
                    $freshOp = $fresh['open_operations'][$opId];
                    $currentRevision = (string) call_user_func($revisionResolver, $productId, $freshOp);

                    if ($currentRevision === $freshOp['before_revision']) {
                        $event = 'failed';
                        $reason = 'revision_matches_before';
                        $extra = [];
                    } elseif ($currentRevision === $freshOp['expected_after_revision']) {
                        $event = 'committed';
                        $reason = 'revision_matches_expected_after';
                        $extra = [];
                    } else {
                        $event = 'recovery_unresolved';
                        $reason = 'revision_neither_before_nor_expected_after';
                        $extra = ['current_revision' => $currentRevision];
                    }

                    $record = array_merge([
                        'event' => $event,
                        'operation_id' => $opId,
                        'product_id' => $productId,
                        'before_revision' => $freshOp['before_revision'],
                        'expected_after_revision' => $freshOp['expected_after_revision'],
                        'recovery_reason' => $reason,
                        'recovered_by' => 'AuditRecovery.recoverAll',
                        'recovered_at' => gmdate('Y-m-d\TH:i:s\Z'),
                    ], $extra);
                    if ($event !== 'recovery_unresolved') {
                        $record['current_revision'] = $currentRevision;
                    }
                    $persisted = $this->helper->append($record);
                    $appended[] = [
                        'operation_id' => $opId,
                        'product_id' => $productId,
                        'event' => $event,
                        'record_id' => $persisted['record_id'],
                    ];
                } finally {
                    $productLock->release();
                }
            }
        } finally {
            $globalLock->release();
        }

        return [
            'appended' => $appended,
            'skipped' => $skipped,
            'summary_after' => $this->gate->summary(),
        ];
    }

    /**
     * Append a persistent, attributable manual resolution record.
     * Does not modify or delete prior audit records.
     *
     * @return array persisted record
     */
    public function manualResolve(
        $operationId,
        $productId,
        $operator,
        $reason,
        $resolvedAs,
        callable $revisionResolver = null
    ) {
        $operationId = trim((string) $operationId);
        $operator = trim((string) $operator);
        $reason = trim((string) $reason);
        if ($operationId === '') {
            throw new ReadinessException('operation_id is required', 'VALIDATION_ERROR');
        }
        if ($operator === '') {
            throw new ReadinessException('operator is required', 'VALIDATION_ERROR');
        }
        if ($reason === '') {
            throw new ReadinessException('reason is required', 'VALIDATION_ERROR');
        }
        if (!in_array($resolvedAs, ['committed', 'failed'], true)) {
            throw new ReadinessException('resolved_as must be committed or failed', 'VALIDATION_ERROR');
        }

        try {
            $productLock = ProcessLock::acquire($this->productLockPath($productId), $this->productLockWaitMs);
        } catch (LockTimeoutException $e) {
            throw new AuditGateUnavailableException('Product lock unavailable for manual resolution: ' . $e->getMessage(), $e);
        }
        try {
            $summary = $this->safeScan();
            if (!isset($summary['operations'][$operationId])) {
                throw new ReadinessException('Unknown operation_id: ' . $operationId, 'VALIDATION_ERROR');
            }
            $op = $summary['operations'][$operationId];
            if ((int) $op['product_id'] !== (int) $productId) {
                throw new ReadinessException('operation_id/product_id mismatch', 'VALIDATION_ERROR');
            }
            if (!$op['open']) {
                throw new ReadinessException('Operation is already closed', 'VALIDATION_ERROR');
            }

            if ($revisionResolver !== null) {
                $currentRevision = (string) call_user_func($revisionResolver, (int) $productId, $op);
            } else {
                $currentRevision = isset($op['unresolved_current_revision'])
                    ? $op['unresolved_current_revision']
                    : 'not_evaluated_by_manual_cli';
            }

            $record = $this->helper->append([
                'event' => 'manual_resolution',
                'operation_id' => $operationId,
                'product_id' => (int) $productId,
                'before_revision' => $op['before_revision'],
                'expected_after_revision' => $op['expected_after_revision'],
                'current_revision' => $currentRevision,
                'resolved_as' => $resolvedAs,
                'operator' => $operator,
                'reason' => $reason,
                'resolved_at' => gmdate('Y-m-d\TH:i:s\Z'),
            ]);
            return $record;
        } finally {
            $productLock->release();
        }
    }

    private function safeScan()
    {
        try {
            return $this->gate->scan();
        } catch (ReadinessException $e) {
            throw new AuditGateUnavailableException('Audit scan unavailable: ' . $e->getMessage(), $e);
        } catch (\Throwable $e) {
            throw new AuditGateUnavailableException('Audit scan failed: ' . $e->getMessage(), $e);
        }
    }
}