<?php

namespace app\components\admin\readiness;

class PersistenceException extends ReadinessException
{
    public function __construct($message, $previous = null)
    {
        parent::__construct($message, 'PERSISTENCE_FAILURE', 50302, $previous);
    }
}