import hashlib
import json
import os
import pathlib
import subprocess

root = pathlib.Path('/opt/mailhelp/uploads')
meta = json.loads((root / 'backup-961.json').read_text())
for name, digest in meta['sha256'].items():
    assert hashlib.sha256(pathlib.Path(name).read_bytes()).hexdigest() == digest, name
environment = {**os.environ, 'DEBIAN_FRONTEND': 'noninteractive', 'NEEDRESTART_MODE': 'a'}
with (root / 'apt-961.log').open('w') as log:
    for args in [['apt-get', '-o', 'DPkg::Lock::Timeout=180', 'update'],
                 ['apt-get', '-o', 'DPkg::Lock::Timeout=180', '-o',
                  'Dpkg::Options::=--force-confold', '-o',
                  'APT::Get::Always-Include-Phased-Updates=true', 'upgrade', '-y']]:
        subprocess.run(args, env=environment, stdout=log, stderr=subprocess.STDOUT,
                       stdin=subprocess.DEVNULL, check=True)
subprocess.run(['nginx', '-t'], check=True, stdin=subprocess.DEVNULL)
pid = pathlib.Path('/run/nginx.pid').read_text().strip()
binary = os.readlink('/proc/' + pid + '/exe')
if '(deleted)' in binary:
    subprocess.run(['systemctl', 'restart', 'nginx'], check=True, stdin=subprocess.DEVNULL)
    pid = pathlib.Path('/run/nginx.pid').read_text().strip()
    binary = os.readlink('/proc/' + pid + '/exe')
assert '(deleted)' not in binary
subprocess.run(['docker', 'pull', 'certbot/certbot:v5.10.0'], check=True, stdin=subprocess.DEVNULL)
print('HOST_UPDATE_OK', 'nginx_binary=' + binary,
      'reboot_required=' + str(pathlib.Path('/var/run/reboot-required').exists()), flush=True)
print(subprocess.check_output(['apt-mark', 'showhold'], text=True, stdin=subprocess.DEVNULL))
