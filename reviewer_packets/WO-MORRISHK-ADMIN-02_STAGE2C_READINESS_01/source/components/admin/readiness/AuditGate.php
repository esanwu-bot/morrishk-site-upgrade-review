<?php

namespace app\components\admin\readiness;

/**
 * Derives product-level pending/recovery write gates from the append-only audit.
 *
 * This class is test/readiness infrastructure only; it exposes no HTTP route.
 */
class AuditGate
{
    private $helper;

    public function __construct(PersistenceHelper $helper)
    {
        $this->helper = $helper;
    }

    public function helper()
    {
        return $this->helper;
    }

    /**
     * Scan all audit files and compute open operations + blocked products.
     * Any failure is surfaced; callers must fail closed.
     *
     * @return array
     */
    public function scan()
    {
        $records = $this->helper->readAll();
        $operations = [];
        $blockedProducts = [];

        foreach ($records as $record) {
            $opId = $record['operation_id'];
            $productId = $record['product_id'];
            $event = $record['event'];

            if ($event === 'pending_commit') {
                if (isset($operations[$opId]) && $operations[$opId]['open']) {
                    throw new CorruptAuditException('Duplicate open pending_commit for operation ' . $opId);
                }
                $operations[$opId] = [
                    'operation_id' => $opId,
                    'product_id' => $productId,
                    'before_revision' => $record['before_revision'],
                    'expected_after_revision' => $record['expected_after_revision'],
                    'open' => true,
                    'unresolved' => false,
                    'resolved_as' => null,
                    'pending_record' => $record,
                ];
                $blockedProducts[$productId] = true;
                continue;
            }

            if (!isset($operations[$opId])) {
                throw new CorruptAuditException('Audit close event without pending operation: ' . $opId);
            }
            if (!$operations[$opId]['open']) {
                // A second close event is not trusted; fail closed.
                throw new CorruptAuditException('Audit operation closed more than once: ' . $opId);
            }
            if ($operations[$opId]['product_id'] !== $productId) {
                throw new CorruptAuditException('Audit product_id mismatch for operation: ' . $opId);
            }

            if ($event === 'committed' || $event === 'failed') {
                $operations[$opId]['open'] = false;
                $operations[$opId]['resolved_as'] = $event;
                $operations[$opId]['unresolved'] = false;
                continue;
            }

            if ($event === 'recovery_unresolved') {
                $operations[$opId]['unresolved'] = true;
                $operations[$opId]['unresolved_current_revision'] = $record['current_revision'];
                // Still open -> product remains blocked.
                continue;
            }

            if ($event === 'manual_resolution') {
                $operations[$opId]['open'] = false;
                $operations[$opId]['unresolved'] = false;
                $operations[$opId]['resolved_as'] = $record['resolved_as'];
                $operations[$opId]['manual_resolution'] = $record;
                continue;
            }

            throw new CorruptAuditException('Unsupported audit state transition: ' . $event);
        }

        $openOperations = [];
        $blockedProducts = [];
        $unresolvedOperations = [];
        foreach ($operations as $opId => $op) {
            if ($op['open']) {
                $openOperations[$opId] = $op;
                $blockedProducts[$op['product_id']] = true;
                if ($op['unresolved']) {
                    $unresolvedOperations[$opId] = $op;
                }
            }
        }

        return [
            'records' => $records,
            'operations' => $operations,
            'open_operations' => $openOperations,
            'unresolved_operations' => $unresolvedOperations,
            'blocked_products' => array_values(array_map('intval', array_keys($blockedProducts))),
        ];
    }

    public function isProductBlocked($productId)
    {
        $summary = $this->scan();
        return in_array((int) $productId, $summary['blocked_products'], true);
    }

    /**
     * Fail-closed product write gate: 40905 for blocked product, 50302 if audit
     * store cannot be scanned completely.
     *
     * @param int $productId
     * @return bool
     */
    public function assertProductWritable($productId)
    {
        try {
            $summary = $this->scan();
        } catch (ReadinessException $e) {
            throw new AuditGateUnavailableException(
                'AUDIT_GATE_UNAVAILABLE: ' . $e->getMessage(),
                $e
            );
        } catch (\Throwable $e) {
            throw new AuditGateUnavailableException(
                'AUDIT_GATE_UNAVAILABLE: ' . $e->getMessage(),
                $e
            );
        }
        if (in_array((int) $productId, $summary['blocked_products'], true)) {
            throw new PendingRecoveryException('PENDING_RECOVERY');
        }
        return true;
    }

    public function summary()
    {
        $summary = $this->scan();
        return [
            'record_count' => count($summary['records']),
            'open_operation_count' => count($summary['open_operations']),
            'unresolved_operation_count' => count($summary['unresolved_operations']),
            'blocked_products' => $summary['blocked_products'],
            'open_operations' => array_map(static function ($op) {
                return [
                    'operation_id' => $op['operation_id'],
                    'product_id' => $op['product_id'],
                    'before_revision' => $op['before_revision'],
                    'expected_after_revision' => $op['expected_after_revision'],
                    'unresolved' => $op['unresolved'],
                ];
            }, array_values($summary['open_operations'])),
        ];
    }
}