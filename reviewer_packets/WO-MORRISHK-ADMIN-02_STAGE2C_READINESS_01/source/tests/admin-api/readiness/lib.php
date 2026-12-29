<?php

require dirname(__DIR__, 3) . '/tools/admin-api/readiness_bootstrap.php';

$GLOBALS['readiness_passed'] = 0;
$GLOBALS['readiness_failed'] = 0;
$GLOBALS['readiness_suite'] = 'unknown';

function readiness_suite_start($name, $argv)
{
    $GLOBALS['readiness_suite'] = $name;
    $args = readiness_parse_cli_args($argv);
    $workDir = isset($args['work-dir'])
        ? (string) $args['work-dir']
        : (dirname(__DIR__, 3) . '/runtime/admin-api/readiness/' . $name . '-' . date('Ymd-His') . '-' . getmypid());
    if (!is_dir($workDir) && !mkdir($workDir, 0700, true) && !is_dir($workDir)) {
        fwrite(STDERR, "Unable to create work dir: {$workDir}\n");
        exit(2);
    }
    echo "SUITE {$name}\n";
    echo "WORK_DIR {$workDir}\n";
    echo "PHP_VERSION " . PHP_VERSION . "\n";
    echo "PHP_SAPI " . PHP_SAPI . "\n";
    return $workDir;
}

function check($condition, $label, $detail = '')
{
    if ($condition) {
        $GLOBALS['readiness_passed']++;
        echo "PASS {$label}\n";
    } else {
        $GLOBALS['readiness_failed']++;
        echo "FAIL {$label}" . ($detail !== '' ? " :: {$detail}" : '') . "\n";
    }
    return (bool) $condition;
}

function check_throws($callable, $expectedClass, $label)
{
    try {
        call_user_func($callable);
        check(false, $label, 'no exception thrown');
        return null;
    } catch (Throwable $e) {
        $ok = $e instanceof $expectedClass;
        check($ok, $label, 'got ' . get_class($e) . ': ' . $e->getMessage());
        return $e;
    }
}

function readiness_finish()
{
    $passed = $GLOBALS['readiness_passed'];
    $failed = $GLOBALS['readiness_failed'];
    echo "SUMMARY passed={$passed} failed={$failed}\n";
    exit($failed > 0 ? 1 : 0);
}

function readiness_proc_start(array $cmd, $cwd, array $env = [])
{
    $descriptors = [
        0 => ['pipe', 'r'],
        1 => ['pipe', 'w'],
        2 => ['pipe', 'w'],
    ];
    $fullEnv = getenv();
    foreach ($env as $k => $v) {
        $fullEnv[$k] = (string) $v;
    }
    $process = proc_open($cmd, $descriptors, $pipes, $cwd, $fullEnv);
    if (!is_resource($process)) {
        throw new RuntimeException('Unable to start process: ' . implode(' ', $cmd));
    }
    fclose($pipes[0]);
    stream_set_blocking($pipes[1], false);
    stream_set_blocking($pipes[2], false);
    return ['process' => $process, 'pipes' => $pipes];
}

function readiness_proc_poll($proc)
{
    $stdout = stream_get_contents($proc['pipes'][1]);
    $stderr = stream_get_contents($proc['pipes'][2]);
    $status = proc_get_status($proc['process']);
    return [
        'running' => $status['running'],
        'exit_code' => $status['exitcode'],
        'stdout' => $stdout === false ? '' : $stdout,
        'stderr' => $stderr === false ? '' : $stderr,
    ];
}

function readiness_proc_wait($proc, $timeoutSeconds = 20)
{
    $stdout = '';
    $stderr = '';
    $deadline = microtime(true) + $timeoutSeconds;
    while (true) {
        $stdout .= stream_get_contents($proc['pipes'][1]);
        $stderr .= stream_get_contents($proc['pipes'][2]);
        $status = proc_get_status($proc['process']);
        if (!$status['running']) {
            $stdout .= stream_get_contents($proc['pipes'][1]);
            $stderr .= stream_get_contents($proc['pipes'][2]);
            fclose($proc['pipes'][1]);
            fclose($proc['pipes'][2]);
            proc_close($proc['process']);
            return ['exit_code' => $status['exitcode'], 'stdout' => $stdout, 'stderr' => $stderr];
        }
        if (microtime(true) >= $deadline) {
            proc_terminate($proc['process']);
            usleep(100000);
            $stdout .= stream_get_contents($proc['pipes'][1]);
            $stderr .= stream_get_contents($proc['pipes'][2]);
            fclose($proc['pipes'][1]);
            fclose($proc['pipes'][2]);
            proc_close($proc['process']);
            return ['exit_code' => -999, 'stdout' => $stdout, 'stderr' => $stderr, 'timeout' => true];
        }
        usleep(20000);
    }
}

function readiness_proc_kill($proc)
{
    proc_terminate($proc['process']);
    // Give Windows a brief moment, then ensure termination.
    usleep(200000);
    $status = proc_get_status($proc['process']);
    if ($status['running']) {
        proc_terminate($proc['process'], 9);
        usleep(100000);
    }
    $stdout = stream_get_contents($proc['pipes'][1]);
    $stderr = stream_get_contents($proc['pipes'][2]);
    @fclose($proc['pipes'][1]);
    @fclose($proc['pipes'][2]);
    @proc_close($proc['process']);
    return ['stdout' => $stdout, 'stderr' => $stderr];
}

function readiness_php_binary()
{
    $env = getenv('MORRISHK_TEST_PHP_BINARY');
    return $env && is_file($env) ? $env : PHP_BINARY;
}

function readiness_join_path()
{
    $parts = func_get_args();
    return implode(DIRECTORY_SEPARATOR, array_map(static function ($p) {
        return trim((string) $p, "/\\");
    }, $parts));
}

function readiness_file_sha256($path)
{
    return hash_file('sha256', $path);
}

function readiness_dir_list($dir)
{
    $out = [];
    foreach (scandir($dir) as $entry) {
        if ($entry === '.' || $entry === '..') {
            continue;
        }
        $out[] = $entry;
    }
    sort($out);
    return $out;
}