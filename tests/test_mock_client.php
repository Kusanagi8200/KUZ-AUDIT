<?php
declare(strict_types=1);
require __DIR__ . '/../app/mock_client.php';

$count = 0;
function check(bool $ok): void {
    global $count;
    if (!$ok) throw new RuntimeException('TEST_FAILED_' . ($count + 1));
    $count++;
}
function denied(callable $fn): bool {
    try { $fn(); } catch (RuntimeException $error) { return true; }
    return false;
}

$server = ['REMOTE_USER'=>'fixture-admin', 'KUZ_AUDIT_ADMIN'=>'fixture-admin',
    'HTTPS'=>'on', 'KUZ_AUDIT_MOCK_UI'=>'1'];
check(adminAllowed($server));
check(!adminAllowed(array_replace($server, ['HTTPS'=>'off'])));
check(!adminAllowed(array_replace($server, ['REMOTE_USER'=>'other'])));
check(!adminAllowed(array_replace($server, ['KUZ_AUDIT_MOCK_UI'=>'0'])));
check(!adminAllowed(['HTTP_REMOTE_USER'=>'fixture-admin', 'KUZ_AUDIT_ADMIN'=>'fixture-admin',
    'HTTPS'=>'on', 'KUZ_AUDIT_MOCK_UI'=>'1']));
$id = requestId();
check(validId($id) && $id !== requestId());
check(!validId('../etc'));
$csrf = str_repeat('a',64);
$post = ['action'=>'submit','csrf'=>$csrf,'repository'=>'Mini-Kuzai','operation'=>'AUDIT_CODE',
    'request_id'=>$id,'confirmed'=>'1'];
check(postRequest($post,$csrf)['confirmed'] === true);
check(denied(fn()=>postRequest(array_replace($post,['csrf'=>'bad']),$csrf)));
check(denied(fn()=>postRequest(array_replace($post,['confirmed'=>'0']),$csrf)));
check(denied(fn()=>postRequest(array_replace($post,['repository'=>'../etc']),$csrf)));
check(denied(fn()=>postRequest(array_replace($post,['operation'=>'EXEC']),$csrf)));
check(denied(fn()=>postRequest($post+['path'=>'/etc'],$csrf)));
check(postRequest(['action'=>'cancel','csrf'=>$csrf,'job_id'=>$id],$csrf)['job_id']===$id);
check(reportRequest(['action'=>'report','job_id'=>$id,'format'=>'json'])['format']==='json');
check(denied(fn()=>reportRequest(['action'=>'report','job_id'=>$id,'format'=>'html'])));
check(denied(fn()=>reportRequest(['action'=>'report','job_id'=>'../etc','format'=>'txt'])));
check(h('<script>') === '&lt;script&gt;');
check(denied(fn()=>validateStatus(['ok'=>true,'mock_only'=>false])));
check(!jobValid(['id'=>$id,'repository'=>'Mini-Kuzai','operation'=>'EXEC']));
echo "PHP_CLIENT_TESTS=" . $count . "_PASS\n";
