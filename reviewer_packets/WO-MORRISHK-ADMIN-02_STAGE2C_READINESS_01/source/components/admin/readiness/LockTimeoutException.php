<?php

namespace app\components\admin\readiness;

class LockTimeoutException extends ReadinessException
{
    public function __construct($message, $previous = null)
    {
        parent::__construct($message, 'LOCK_TIMEOUT', 50302, $previous);
    }
}