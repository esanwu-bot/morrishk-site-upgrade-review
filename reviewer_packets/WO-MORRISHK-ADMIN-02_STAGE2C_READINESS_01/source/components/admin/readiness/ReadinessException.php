<?php

namespace app\components\admin\readiness;

use RuntimeException;

/**
 * Base exception for Stage 2-C readiness test-only components.
 */
class ReadinessException extends RuntimeException
{
    private $errorCodeName;

    public function __construct($message, $errorCodeName = 'READINESS_ERROR', $code = 0, $previous = null)
    {
        parent::__construct($message, $code, $previous);
        $this->errorCodeName = (string) $errorCodeName;
    }

    public function getErrorCodeName()
    {
        return $this->errorCodeName;
    }
}