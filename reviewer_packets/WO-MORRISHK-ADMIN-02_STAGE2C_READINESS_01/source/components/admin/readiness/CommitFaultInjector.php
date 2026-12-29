<?php

namespace app\components\admin\readiness;

/**
 * Test-only COMMIT outcome injector used to validate explicit success,
 * confirmed non-commit, and unknown driver outcome classification.
 */
class CommitFaultInjector
{
    const MODE_SUCCESS = 'success';
    const MODE_CONFIRMED_FAILURE = 'confirmed_failure';
    const MODE_LOST_AFTER_COMMIT = 'lost_after_commit';
    const MODE_LOST_BEFORE_COMMIT = 'lost_before_commit';

    /**
     * @param \PDO $pdo
     * @param string $mode
     * @return string 'committed' or 'failed'
     * @throws CommitResponseUnknownException on unknown outcome
     * @throws ReadinessException on invalid mode
     */
    public function finish(\PDO $pdo, $mode)
    {
        if ($mode === self::MODE_SUCCESS) {
            $pdo->commit();
            return 'committed';
        }
        if ($mode === self::MODE_CONFIRMED_FAILURE) {
            $pdo->rollBack();
            return 'failed';
        }
        if ($mode === self::MODE_LOST_AFTER_COMMIT) {
            // COMMIT was actually applied, but the caller never receives a reliable response.
            $pdo->commit();
            throw new CommitResponseUnknownException('simulated connection loss after COMMIT was sent');
        }
        if ($mode === self::MODE_LOST_BEFORE_COMMIT) {
            // Driver gives no reliable response; connection rollback leaves DB unchanged.
            if ($pdo->inTransaction()) {
                $pdo->rollBack();
            }
            throw new CommitResponseUnknownException('simulated driver no-response; transaction not committed');
        }
        throw new ReadinessException('Unsupported fault mode: ' . $mode, 'VALIDATION_ERROR');
    }
}