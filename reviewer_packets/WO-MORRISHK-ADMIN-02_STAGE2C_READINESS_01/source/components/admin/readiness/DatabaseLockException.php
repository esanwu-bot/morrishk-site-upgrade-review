<?php

namespace app\components\admin\readiness;

class DatabaseLockException extends ReadinessException
{
    private $sqlState;
    private $driverCode;

    public function __construct($message, $sqlState = '', $driverCode = 0, $previous = null)
    {
        parent::__construct($message, 'DATABASE_LOCK_ERROR', 40902, $previous);
        $this->sqlState = (string) $sqlState;
        $this->driverCode = (int) $driverCode;
    }

    public function getSqlState()
    {
        return $this->sqlState;
    }

    public function getDriverCode()
    {
        return $this->driverCode;
    }
}