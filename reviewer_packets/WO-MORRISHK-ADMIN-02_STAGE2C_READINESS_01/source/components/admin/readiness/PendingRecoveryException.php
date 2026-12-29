<?php

namespace app\components\admin\readiness;

class PendingRecoveryException extends ReadinessException
{
    public function __construct($message = 'PENDING_RECOVERY', $previous = null)
    {
        parent::__construct($message, 'PENDING_RECOVERY', 40905, $previous);
    }
}