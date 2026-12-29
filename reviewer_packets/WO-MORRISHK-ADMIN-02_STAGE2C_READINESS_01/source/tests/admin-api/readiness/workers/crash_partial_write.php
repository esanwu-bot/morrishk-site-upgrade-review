<?php
$args = [];
foreach (array_slice($argv, 1) as $arg) {
    if (strncmp($arg, '--', 2) === 0) {
        $arg = substr($arg, 2);
        $pos = strpos($arg, '=');
        if ($pos !== false) {
            $args[substr($arg, 0, $pos)] = substr($arg, $pos + 1);
        }
    }
}
$auditDir = (string) ($args['audit-dir'] ?? '');
$marker = (string) ($args['marker'] ?? '');
if ($auditDir === '' || $marker === '') {
    fwrite(STDERR, "Invalid crash partial worker args\n");
    exit(2);
}
$active = rtrim($auditDir, "/\\") . DIRECTORY_SEPARATOR . 'audit.jsonl';
$fh = fopen($active, 'ab');
if (!is_resource($fh)) {
    fwrite(STDERR, "Unable to open active audit file\n");
    exit(1);
}
// Deliberately write an incomplete JSON line and flush it before parent kills this process.
fwrite($fh, '{"schema":"morrishk.admin.audit.v1","event":"pending_commit","operation_id":"crash-partial",');
fflush($fh);
file_put_contents($marker, 'partial-written');
sleep(60);