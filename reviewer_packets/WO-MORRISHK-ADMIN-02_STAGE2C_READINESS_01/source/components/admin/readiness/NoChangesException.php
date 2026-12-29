<?php

namespace app\components\admin\readiness;

class NoChangesException extends ReadinessException
{
    public function __construct($message = 'NO_CHANGES', $previous = null)
    {
        parent::__construct($message, 'NO_CHANGES', 42202, $previous);
    }
}