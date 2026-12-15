import datetime
import json
import os
import pathlib
import shutil
import subprocess
import time
import urllib.request
import yaml

os.umask(0o077)
root = pathlib.Path('/opt/mailhelp/uploads')
meta = json.loads((root / 'candidate-961.json').read_text())
source = pathlib.Path('/opt/mailhelp/releases') / meta['release']
stable = pathlib.Path('/opt/mailhelp/releases/9.6.1')
shutil.copytree(source, stable, dirs_exist_ok=True)
targets = [('/opt/mailhelp/compose.setup.yaml', 'mailhelp-update', 'mailhelp', 'mailhelp-update-mailhelp-1'),
           ('/opt/mailhelp-demo/compose.yaml', 'mailhelp-demo', 'mailhelp-demo', 'mailhelp-demo-mailhelp-demo-1'),
           ('/opt/mailhelp-kunde/compose.yaml', 'mailhelp-kunde', 'mailhelp', 'mailhelp-kunde-mailhelp-1')]
def run(args):
    return subprocess.check_output(args, text=True, stdin=subprocess.DEVNULL).strip()
def compose(path, project, *args):
    return run(['docker', 'compose', '-p', project, '-f', path, *args])
subprocess.run(['docker', 'start', 'inboxstride-auth-auth-1'], check=True, stdin=subprocess.DEVNULL)
for path, project, service, container in targets:
    file = pathlib.Path(path)
    document = yaml.safe_load(file.read_text())
    document['services'][service]['image'] = 'mailhelp-production:9.6.1'
    if path == targets[0][0]:
        document['services'][service]['build']['context'] = str(stable)
    temporary = file.with_name(file.name + '.961.tmp')
    temporary.write_text(yaml.safe_dump(document, sort_keys=False))
    os.chmod(temporary, file.stat().st_mode & 0o777)
    os.replace(temporary, file)
    compose(path, project, 'config', '--quiet')
    print('COMPOSE_VALID', project, flush=True)
for path, project, service, container in targets:
    print(compose(path, project, 'up', '-d', '--no-build', '--no-deps', service), flush=True)
urls = ['https://stefan.inboxstride.de/health', 'https://stefan.inboxstride.de/anmelden',
        'https://demo.inboxstride.de/health', 'https://kunde.inboxstride.de/health',
        'https://kunde.inboxstride.de/anmelden', 'https://auth.inboxstride.de/health',
        'https://inboxstride.de/', 'https://inboxstride.de/en/',
        'https://inboxstride.de/datenschutz/', 'https://inboxstride.de/en/privacy/']
for attempt in range(45):
    try:
        codes = {}
        for url in urls:
            with urllib.request.urlopen(url, timeout=5) as response:
                assert response.status == 200
                codes[url] = response.status
        break
    except Exception:
        if attempt == 44:
            raise
        time.sleep(2)
result = {'version': '9.6.1', 'checked_at': datetime.datetime.now(datetime.UTC).isoformat(),
          'source_release': meta['release'], 'source_sha256': meta['sha256'], 'https': codes, 'containers': {}}
for path, project, service, container in targets:
    version = run(['docker', 'exec', container, 'python', '-c', 'import mailhelp;print(mailhelp.__version__)'])
    assert version == '9.6.1', (container, version)
    data = json.loads(run(['docker', 'inspect', container]))[0]
    assert data['State']['Running'] and not data['State']['OOMKilled']
    result['containers'][container] = {'version': version, 'image': data['Config']['Image'],
                                      'image_id': data['Image'], 'restart_count': data['RestartCount'],
                                      'health': data['State'].get('Health', {}).get('Status', 'https-verified')}
with urllib.request.urlopen('https://kunde.inboxstride.de/anmelden', timeout=10) as response:
    assert 'Mit Einladung anmelden' in response.read().decode()
with urllib.request.urlopen('https://kunde.inboxstride.de/anmelden/einladung', timeout=10) as response:
    text = response.read().decode()
    assert 'Einladung best' in text and response.headers['Cache-Control'] == 'no-store'
with urllib.request.urlopen('https://kunde.inboxstride.de/static/invitation.js', timeout=10) as response:
    assert b'replaceState' in response.read()
with urllib.request.urlopen('https://stefan.inboxstride.de/berichte/absender-pdf', timeout=10) as response:
    assert response.geturl().endswith('/anmelden')
result['trial_update'] = run(['/usr/local/sbin/mailhelp-trial', 'set-image', 'mailhelp-production:9.6.1'])
result['kernel'] = run(['uname', '-r'])
result['reboot_required'] = pathlib.Path('/var/run/reboot-required').exists()
assert not result['reboot_required']
subprocess.run(['nginx', '-t'], check=True, stdin=subprocess.DEVNULL)
result['nginx_binary'] = os.readlink('/proc/' + pathlib.Path('/run/nginx.pid').read_text().strip() + '/exe')
assert '(deleted)' not in result['nginx_binary']
(root / 'deployment-961-result.json').write_text(json.dumps(result, indent=2) + '\n')
print('ROLLOUT_VERIFIED', json.dumps(result), flush=True)
