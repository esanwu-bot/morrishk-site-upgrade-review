<?php

namespace app\components\admin\readiness;

class AuditGateUnavailableException extends ReadinessException
{
    public function __construct($message, $previous = null)
    {
        parent::__construct($message, 'AUDIT_GATE_UNAVAILABLE', 50302, $previous);
    }
}