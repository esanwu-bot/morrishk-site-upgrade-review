<?php

namespace app\components\admin\readiness;

class CorruptAuditException extends ReadinessException
{
    public function __construct($message, $previous = null)
    {
        parent::__construct($message, 'AUDIT_CORRUPT', 50302, $previous);
    }
}