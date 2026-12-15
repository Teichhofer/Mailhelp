import datetime
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import tarfile

os.umask(0o077)
stamp = datetime.datetime.now(datetime.UTC).strftime('%Y%m%dT%H%M%SZ')
base = pathlib.Path('/opt/mailhelp/backups')
containers = ['mailhelp-update-mailhelp-1', 'mailhelp-demo-mailhelp-demo-1',
              'mailhelp-kunde-mailhelp-1', 'inboxstride-auth-auth-1']
def command(args):
    return subprocess.check_output(args, text=True, stdin=subprocess.DEVNULL).strip()
before = {}
for name in containers:
    row = json.loads(command(['docker', 'inspect', name]))[0]
    assert row['State']['Running'], name
    before[name] = {'image': row['Config']['Image'], 'id': row['Image']}
group = base / ('upgrade-9.6.1-' + stamp)
kunde = base / ('kunde-upgrade-9.6.1-' + stamp)
auth = base / ('auth-host-maintenance-9.6.1-' + stamp)
for path in [group, kunde, auth]:
    path.mkdir(mode=0o700)
def archive(target, sources):
    with tarfile.open(target, 'w:gz', compresslevel=3) as tar:
        for path, name in sources:
            tar.add(path, arcname=name)
    os.chmod(target, 0o600)
    with tarfile.open(target) as tar:
        assert tar.getmembers()
    return hashlib.sha256(target.read_bytes()).hexdigest()
subprocess.run(['docker', 'stop', '--time', '45', *containers], check=True, stdin=subprocess.DEVNULL)
try:
    for source, target in [('/opt/mailhelp/compose.setup.yaml', group / 'production-compose.yaml'),
                           ('/opt/mailhelp-demo/compose.yaml', group / 'demo-compose.yaml'),
                           ('/opt/mailhelp-kunde/compose.yaml', kunde / 'compose.yaml')]:
        shutil.copy2(source, target)
    hashes = {}
    hashes[str(group / 'production-runtime.tar.gz')] = archive(group / 'production-runtime.tar.gz',
        [('/opt/mailhelp/runtime', 'runtime')])
    hashes[str(group / 'demo-runtime.tar.gz')] = archive(group / 'demo-runtime.tar.gz',
        [('/var/lib/docker/volumes/mailhelp-demo-runtime/_data', 'runtime')])
    hashes[str(kunde / 'mailhelp-kunde.tar.gz')] = archive(kunde / 'mailhelp-kunde.tar.gz',
        [('/opt/mailhelp-kunde', 'mailhelp-kunde')])
    authroot = pathlib.Path('/opt/inboxstride-auth')
    public = [(str(authroot / n), n) for n in ['state', 'logs', 'compose.yaml'] if (authroot / n).exists()]
    private = [(str(authroot / n), n) for n in ['secrets', '.env'] if (authroot / n).exists()]
    hashes[str(auth / 'auth-state-and-compose.tar.gz')] = archive(auth / 'auth-state-and-compose.tar.gz', public)
    hashes[str(auth / 'auth-secrets-separate.tar.gz')] = archive(auth / 'auth-secrets-separate.tar.gz', private)
    meta = {'version': '9.6.1', 'created_at': stamp, 'before': before,
            'group': str(group), 'kunde': str(kunde), 'auth': str(auth), 'sha256': hashes}
    for path in [group, kunde, auth]:
        (path / 'deployment.json').write_text(json.dumps(meta, indent=2) + '\n')
    pathlib.Path('/opt/mailhelp/uploads/backup-961.json').write_text(json.dumps(meta, indent=2) + '\n')
    print('CONSISTENT_BACKUPS_OK', json.dumps(meta), flush=True)
finally:
    subprocess.run(['docker', 'start', *containers], check=True, stdin=subprocess.DEVNULL)
