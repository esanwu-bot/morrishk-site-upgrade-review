<?php

namespace app\components\admin\readiness;

class CommitResponseUnknownException extends ReadinessException
{
    public function __construct($message = 'COMMIT_RESULT_UNKNOWN', $previous = null)
    {
        parent::__construct($message, 'COMMIT_RESULT_UNKNOWN', 50301, $previous);
    }
}