<?php
declare(strict_types=1);
require __DIR__ . '/../app/mock_client.php';

header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
header('X-Frame-Options: DENY');
header("Content-Security-Policy: default-src 'none'; style-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
header('Referrer-Policy: no-referrer');

if (!adminAllowed($_SERVER)) {
    http_response_code(403);
    exit('Access denied.');
}

session_name('KUZ_AUDIT_MOCK');
if (!session_start(['use_strict_mode'=>1, 'use_only_cookies'=>1,
    'cookie_secure'=>true, 'cookie_httponly'=>true, 'cookie_samesite'=>'Strict'])) {
    http_response_code(503);
    exit('Session unavailable.');
}
if (($_SESSION['operator'] ?? null) !== $_SERVER['REMOTE_USER']) {
    if (!session_regenerate_id(true)) {
        http_response_code(503);
        exit('Session unavailable.');
    }
    $_SESSION = ['operator'=>$_SERVER['REMOTE_USER'], 'csrf'=>bin2hex(random_bytes(32))];
}
$csrf = $_SESSION['csrf'] ?? null;
if (!is_string($csrf) || strlen($csrf) !== 64) {
    http_response_code(403);
    exit('Session invalid.');
}
$method = $_SERVER['REQUEST_METHOD'] ?? '';
if (!in_array($method, ['GET','POST'], true)) {
    http_response_code(405);
    exit('Method not allowed.');
}

if ($method === 'POST') {
    try {
        if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 4096 || $_GET !== []) {
            throw new RuntimeException('INVALID_REQUEST');
        }
        $request = postRequest($_POST, $csrf);
        $result = mockRequest($request);
        $_SESSION['notice'] = ($result['ok'] === true && jobValid($result['job'] ?? null))
            ? 'Demande simulée enregistrée.' : 'Demande refusée par le backend simulé.';
    } catch (RuntimeException $error) {
        $_SESSION['notice'] = 'Demande refusée ou backend indisponible.';
    }
    session_write_close();
    header('Location: index.php', true, 303);
    exit;
}

if ($_GET !== []) {
    try {
        $request = reportRequest($_GET);
        session_write_close();
        $result = mockRequest($request);
        if (!$result['ok'] || ($result['job_id'] ?? null) !== $request['job_id']
            || ($result['format'] ?? null) !== $request['format']
            || !is_string($result['content'] ?? null) || strlen($result['content']) > 4096) {
            throw new RuntimeException('REPORT_UNAVAILABLE');
        }
        $mime = ['txt'=>'text/plain', 'md'=>'text/plain', 'json'=>'application/json'];
        header('Content-Type: ' . $mime[$request['format']] . '; charset=UTF-8');
        header('Content-Disposition: attachment; filename="mock-' . $request['job_id'] . '.' . $request['format'] . '"');
        echo $result['content'];
    } catch (RuntimeException $error) {
        http_response_code(404);
        echo 'Rapport simulé indisponible.';
    }
    exit;
}

$notice = $_SESSION['notice'] ?? '';
unset($_SESSION['notice']);
session_write_close();
$status = null;
try {
    $status = validateStatus(mockRequest(['action'=>'list']));
} catch (RuntimeException $error) {
    // Fail closed; do not reveal internal paths or system diagnostics.
}
$active = $status['active'] ?? true;
$jobs = $status['jobs'] ?? [];
?>
<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KUZ-AUDIT | THE KUZ NETWORK</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top">
<div><span class="brand">THE KUZ NETWORK</span><h1>KUZ-AUDIT</h1></div>
<span class="mode">MODE SIMULATION</span>
</header>
<main>
<section class="overview">
<div><span>Backend local</span><strong><?= $status !== null ? 'Connecté' : 'Indisponible' ?></strong></div>
<div><span>Dépôts inventoriés</span><strong><?= count(KUZ_REPOS) ?></strong></div>
<div><span>File SQLite</span><strong><?= $status === null ? 'Non vérifiée' : ($active ? 'Occupée' : 'Disponible') ?></strong></div>
<div><span>Extensa / Qwen4</span><strong>Non sollicité</strong></div>
</section>
<?php if ($notice !== ''): ?><p class="notice" role="status"><?= h($notice) ?></p><?php endif; ?>
<?php if ($status === null): ?><p class="notice" role="status">Backend de test non actif. Les opérations sont désactivées.</p><?php endif; ?>
<section>
<div class="section-head"><h2>DÉPÔTS SOURCES</h2><a class="button" href="index.php">ACTUALISER</a></div>
<div class="table-wrap">
<table><thead><tr><th>Dépôt</th><th>Copie locale</th><th>Commit source</th><th>Dernière acquisition (UTC)</th><th>Opérations</th></tr></thead><tbody>
<?php foreach (KUZ_REPOS as $name):
    $repo = $status['repositories'][$name] ?? null;
    $enabled = $repo !== null && $repo['mock_enabled'] && !$active;
    $acquired = $repo['mock_acquired'] ?? false;
?>
<tr>
<th scope="row"><?= h($name) ?></th>
<td><?= $repo === null ? 'Non vérifiée' : ($repo['mock_enabled'] ? ($acquired ? 'Acquise (simulation)' : 'Non acquise') : 'Non habilitée') ?></td>
<td>Non applicable</td>
<td><?= h($repo['last_mock_acquisition'] ?? 'Non applicable') ?></td>
<td>
<form method="post" class="actions">
<input type="hidden" name="action" value="submit">
<input type="hidden" name="csrf" value="<?= h($csrf) ?>">
<input type="hidden" name="repository" value="<?= h($name) ?>">
<input type="hidden" name="request_id" value="<?= h(requestId()) ?>">
<label><input type="checkbox" name="confirmed" value="1" required <?= !$enabled ? 'disabled' : '' ?>> Confirmer la simulation</label>
<div class="buttons">
<button name="operation" value="CLONE" <?= (!$enabled || $acquired) ? 'disabled' : '' ?>>CLONE</button>
<button name="operation" value="SYNC_GITHUB" <?= (!$enabled || !$acquired) ? 'disabled' : '' ?>>SYNC GITHUB</button>
<button name="operation" value="AUDIT_CODE" <?= (!$enabled || !$acquired) ? 'disabled' : '' ?>>AUDIT CODE</button>
</div>
</form>
</td></tr>
<?php endforeach; ?>
</tbody></table>
</div>
</section>
<section>
<div class="section-head"><h2>HISTORIQUE DES TÂCHES SIMULÉES</h2></div>
<?php if ($jobs === []): ?><p class="empty">Aucune tâche affichable.</p><?php else: ?>
<div class="table-wrap"><table><thead><tr><th>Dépôt / ID</th><th>Opération</th><th>État</th><th>Mis à jour (UTC)</th><th>Actions / rapports</th></tr></thead><tbody>
<?php foreach ($jobs as $job): ?>
<tr><td><?= h($job['repository']) ?><small><?= h($job['id']) ?></small></td>
<td><?= h($job['operation']) ?></td><td><?= h($job['state']) ?></td><td><?= h($job['updated']) ?></td><td>
<?php if (in_array($job['state'], ['QUEUED','RUNNING'], true)): ?>
<form method="post">
<input type="hidden" name="action" value="cancel">
<input type="hidden" name="csrf" value="<?= h($csrf) ?>">
<input type="hidden" name="job_id" value="<?= h($job['id']) ?>">
<button>ANNULER</button>
</form>
<?php elseif ($job['state'] === 'COMPLETE' && $job['operation'] === 'AUDIT_CODE'): ?>
<div class="buttons"><?php foreach (KUZ_FORMATS as $fmt): ?>
<a class="button" href="?action=report&amp;job_id=<?= h($job['id']) ?>&amp;format=<?= h($fmt) ?>"><?= h(strtoupper($fmt)) ?></a>
<?php endforeach; ?></div>
<?php else: ?>Non disponible<?php endif; ?>
</td></tr>
<?php endforeach; ?>
</tbody></table></div>
<?php endif; ?>
</section>
</main>
<footer>KUZNETWORK KUSANAGI 2026</footer>
</body>
</html>
