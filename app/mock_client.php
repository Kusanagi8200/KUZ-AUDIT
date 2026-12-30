<?php
declare(strict_types=1);

const KUZ_SOCKET = '/run/kuz-audit/mock-queue.sock';
const KUZ_REPOS = ['Mini-Kuzai', 'KUZAI-AGENTS', 'KUZAI-TRAIN', 'KUZ-TENSA',
    'KUZAI-CHAT', 'KUZAI-MONITOR', 'KUZAI.ORG-VS2', 'KUZ-DIN',
    'Mini-Kuzai_YOUTUBE', 'KUZ-TERMUX-RESULTS', 'KUZCOIN'];
const KUZ_OPS = ['CLONE', 'SYNC_GITHUB', 'AUDIT_CODE'];
const KUZ_FORMATS = ['txt', 'md', 'json'];

function h(string $value): string {
    return htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function adminAllowed(array $server): bool {
    $user = $server['REMOTE_USER'] ?? null;
    $admin = $server['KUZ_AUDIT_ADMIN'] ?? null;
    return ($server['KUZ_AUDIT_MOCK_UI'] ?? '') === '1'
        && ($server['HTTPS'] ?? '') === 'on'
        && is_string($user) && is_string($admin)
        && $user !== '' && $admin !== '' && hash_equals($admin, $user);
}

function validId(mixed $id): bool {
    return is_string($id) &&
        preg_match('/\A[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\z/', $id) === 1;
}

function requestId(): string {
    $bytes = random_bytes(16);
    $bytes[6] = chr((ord($bytes[6]) & 15) | 64);
    $bytes[8] = chr((ord($bytes[8]) & 63) | 128);
    return vsprintf('%s%s-%s-%s-%s-%s%s%s', str_split(bin2hex($bytes), 4));
}

function keysMatch(array $data, array $expected): bool {
    $actual = array_keys($data);
    sort($actual);
    sort($expected);
    return $actual === $expected;
}

function postRequest(array $post, string $csrf): array {
    if (!is_string($post['csrf'] ?? null) || !hash_equals($csrf, $post['csrf'])) {
        throw new RuntimeException('CSRF_DENIED');
    }
    if (($post['action'] ?? '') === 'submit'
        && keysMatch($post, ['action','csrf','repository','operation','request_id','confirmed'])
        && in_array($post['repository'], KUZ_REPOS, true)
        && in_array($post['operation'], KUZ_OPS, true)
        && validId($post['request_id']) && $post['confirmed'] === '1') {
        return ['action'=>'submit', 'repository'=>$post['repository'],
            'operation'=>$post['operation'], 'request_id'=>$post['request_id'], 'confirmed'=>true];
    }
    if (($post['action'] ?? '') === 'cancel'
        && keysMatch($post, ['action','csrf','job_id']) && validId($post['job_id'])) {
        return ['action'=>'cancel', 'job_id'=>$post['job_id']];
    }
    throw new RuntimeException('INVALID_REQUEST');
}

function reportRequest(array $get): array {
    if (!keysMatch($get, ['action','job_id','format']) || $get['action'] !== 'report'
        || !validId($get['job_id']) || !in_array($get['format'], KUZ_FORMATS, true)) {
        throw new RuntimeException('INVALID_REPORT_ID');
    }
    return ['action'=>'report','job_id'=>$get['job_id'],'format'=>$get['format']];
}

function mockRequest(array $request, string $socketPath = KUZ_SOCKET): array {
    // The alternate socket is for CLI integration tests only, never HTTP input.
    if ($socketPath !== KUZ_SOCKET && PHP_SAPI !== 'cli') {
        throw new RuntimeException('BACKEND_UNAVAILABLE');
    }
    $body = json_encode($request, JSON_THROW_ON_ERROR) . "\n";
    if (strlen($body) > 8192) {
        throw new RuntimeException('INVALID_REQUEST');
    }
    $conn = @stream_socket_client('unix://' . $socketPath, $errno, $errstr, 3.0);
    if ($conn === false) {
        throw new RuntimeException('BACKEND_UNAVAILABLE');
    }
    try {
        stream_set_timeout($conn, 3);
        $deadline = microtime(true) + 4.0;
        $offset = 0;
        while ($offset < strlen($body)) {
            if (microtime(true) > $deadline) {
                throw new RuntimeException('BACKEND_TIMEOUT');
            }
            $sent = @fwrite($conn, substr($body, $offset));
            if ($sent === false || $sent === 0) {
                throw new RuntimeException('BACKEND_UNAVAILABLE');
            }
            $offset += $sent;
        }
        if (!stream_socket_shutdown($conn, STREAM_SHUT_WR)) {
            throw new RuntimeException('BACKEND_UNAVAILABLE');
        }
        $reply = '';
        while (!feof($conn)) {
            if (microtime(true) > $deadline || strlen($reply) > 65536) {
                throw new RuntimeException('BACKEND_TIMEOUT');
            }
            $part = @fread($conn, 4096);
            if ($part === false || stream_get_meta_data($conn)['timed_out']) {
                throw new RuntimeException('BACKEND_UNAVAILABLE');
            }
            $reply .= $part;
        }
        if (strlen($reply) > 65536 || !str_ends_with($reply, "\n")
            || substr_count($reply, "\n") !== 1) {
            throw new RuntimeException('BACKEND_INVALID');
        }
        $decoded = json_decode($reply, true, 16, JSON_THROW_ON_ERROR);
        if (!is_array($decoded) || ($decoded['mock_only'] ?? null) !== true
            || !is_bool($decoded['ok'] ?? null)) {
            throw new RuntimeException('BACKEND_INVALID');
        }
        return $decoded;
    } catch (JsonException $error) {
        throw new RuntimeException('BACKEND_INVALID');
    } finally {
        fclose($conn);
    }
}

function jobValid(mixed $job): bool {
    if (!is_array($job)) return false;
    return validId($job['id'] ?? null)
        && in_array($job['repository'] ?? null, KUZ_REPOS, true)
        && in_array($job['operation'] ?? null, KUZ_OPS, true)
        && in_array($job['state'] ?? null, ['QUEUED','RUNNING','CANCEL_REQUESTED',
            'RECOVERY_REQUIRED','CANCELLED','COMPLETE','FAILED'], true)
        && is_string($job['created'] ?? null) && is_string($job['updated'] ?? null);
}

function validateStatus(array $result): array {
    if (($result['ok'] ?? false) !== true || ($result['mock_only'] ?? false) !== true
        || ($result['source_network_enabled'] ?? true) !== false
        || ($result['inference_enabled'] ?? true) !== false
        || !is_bool($result['active'] ?? null) || !is_array($result['repositories'] ?? null)
        || !is_array($result['jobs'] ?? null) || count($result['jobs']) > 50
        || count($result['repositories']) !== count(KUZ_REPOS)) {
        throw new RuntimeException('BACKEND_INVALID');
    }
    $records = [];
    foreach ($result['repositories'] as $repo) {
        if (!is_array($repo) || !in_array($repo['id'] ?? null, KUZ_REPOS, true)
            || isset($records[$repo['id']]) || !is_bool($repo['mock_enabled'] ?? null)
            || !is_bool($repo['mock_acquired'] ?? null)
            || !array_key_exists('source_commit', $repo) || $repo['source_commit'] !== null
            || !array_key_exists('last_mock_acquisition', $repo)
            || ($repo['last_mock_acquisition'] !== null && !is_string($repo['last_mock_acquisition']))) {
            throw new RuntimeException('BACKEND_INVALID');
        }
        $records[$repo['id']] = $repo;
    }
    foreach ($result['jobs'] as $job) {
        if (!jobValid($job)) throw new RuntimeException('BACKEND_INVALID');
    }
    $result['repositories'] = $records;
    return $result;
}
