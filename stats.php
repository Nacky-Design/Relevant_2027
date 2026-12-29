<?php
declare(strict_types=1);
ini_set('display_errors','0');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

function fail(int $code): void {
    http_response_code($code);
    echo '{"error":"statistics unavailable"}';
    exit;
}
function validChoices($values): bool {
    if (!is_array($values) || array_keys($values) !== range(0,7)) return false;
    foreach ($values as $i => $v) {
        if (!is_int($v) || $v < 0 || $v > (($i === 4 || $i === 5) ? 3 : 2)) return false;
    }
    return true;
}
$method = $_SERVER['REQUEST_METHOD'];
if ($method !== 'GET' && $method !== 'POST') fail(405);
if ($method === 'POST') {
    if (($_SERVER['HTTP_SEC_FETCH_SITE'] ?? 'same-origin') === 'cross-site') fail(403);
    if (trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0]) !== 'application/json') fail(415);
    $raw = file_get_contents('php://input',false,null,0,513);
    if (strlen($raw)>512) fail(413);
    $input = json_decode($raw);
    if (!is_string($input->id ?? null) || !preg_match('/^[a-f0-9]{32}$/D',$input->id)
        || !validChoices($input->choices ?? null)) fail(400);
    $key = hash('sha256',$input->id);
}
try {
    umask(0077);
    $root = realpath($_SERVER['DOCUMENT_ROOT']);
    if (!$root || $root === '/') fail(503);
    $dir = getenv('RELEVANT_STATS_DIR') ?: dirname($root).'/relevant-2027-private';
    if (!is_dir($dir) && !@mkdir($dir,0700,true) && !is_dir($dir)) fail(503);
    $dir = realpath($dir);
    if (!$dir || strpos($dir.'/',$root.'/')===0) fail(503);
    $path = $dir.'/stats.json';
    $lock = fopen($dir.'/stats.lock','c');
    if (!$lock || !flock($lock,$method==='POST'?LOCK_EX:LOCK_SH)) fail(503);
    $votes = file_exists($path) ? json_decode(file_get_contents($path),true,8,JSON_THROW_ON_ERROR) : [];
    if (!is_array($votes)) fail(503);
    $changed = $method==='POST' && ($votes[$key] ?? null)!==$input->choices;
    if ($changed) $votes[$key]=$input->choices;

    $totals = [];
    foreach ([3,3,3,3,4,4,3,3] as $size) $totals[]=array_fill(0,$size,0);
    $facts = [0,0,0];
    foreach ($votes as $row) {
        if (!validChoices($row)) fail(503);
        foreach ($row as $i=>$v) $totals[$i][$v]++;
        if ($row[1]===2 && $row[6]===2) $facts[0]++;
        if ($row[0]===2 && $row[5]===1) $facts[1]++;
        if ($row===[2,2,2,2,3,3,2,2]) $facts[2]++;
    }
    if ($changed) {
        $json = json_encode($votes,JSON_THROW_ON_ERROR);
        $tmp = tempnam($dir,'vote-');
        if (!$tmp || file_put_contents($tmp,$json)!==strlen($json) || !rename($tmp,$path)) {
            if ($tmp) @unlink($tmp);
            fail(503);
        }
    }
    fclose($lock);
    echo json_encode(['count'=>count($votes),'totals'=>$totals,'facts'=>$facts]);
} catch (Throwable $e) {
    error_log('Relevant stats: '.$e->getMessage());
    fail(503);
}
