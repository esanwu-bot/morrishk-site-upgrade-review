<?php

namespace app\components\admin\readiness;

class RevisionConflictException extends ReadinessException
{
    public function __construct($message = 'REVISION_CONFLICT', $previous = null)
    {
        parent::__construct($message, 'REVISION_CONFLICT', 40903, $previous);
    }
}