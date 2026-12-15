import hashlib
import json
import pathlib
import subprocess
import tarfile

uploads = pathlib.Path('/opt/mailhelp/uploads')
meta = json.loads((uploads / 'candidate-961.json').read_text())
release = meta['release']
assert release.startswith('9.6.1-candidate-') and '/' not in release
archive = uploads / (release + '.tar.gz')
assert hashlib.sha256(archive.read_bytes()).hexdigest() == meta['sha256']
target = pathlib.Path('/opt/mailhelp/releases') / release
target.mkdir(exist_ok=True)
with tarfile.open(archive) as tar:
    assert sorted(tar.getnames()) == sorted(meta['files'])
    tar.extractall(target, filter='data')
for name, digest in meta['files'].items():
    assert hashlib.sha256((target / name).read_bytes()).hexdigest() == digest, name
print('SOURCE_VERIFIED', release, meta['sha256'], flush=True)
build = ['docker', 'build', '--pull', '--label', 'org.opencontainers.image.version=9.6.1']
if 'revision' in meta:
    revision = meta['revision']
    assert len(revision) == 40 and all(c in '0123456789abcdef' for c in revision)
    build += ['--label', 'org.opencontainers.image.revision=' + revision]
build += ['-t', 'mailhelp-production:9.6.1', str(target)]
subprocess.run(build, check=True, stdin=subprocess.DEVNULL)
subprocess.run(['docker', 'run', '--rm', '--network', 'none', '--entrypoint', 'python',
                'mailhelp-production:9.6.1', '-c',
                'import mailhelp; from mailhelp.helpdocs import load; '
                'assert mailhelp.__version__=="9.6.1"; load(); '
                'import mailhelp.reports.render; print("IMAGE_VERSION_AND_HELP_OK",mailhelp.__version__)'],
               check=True, stdin=subprocess.DEVNULL)
subprocess.run(['docker', 'run', '--rm', '--network', 'none',
                '-v', '/opt/mailhelp/runtime:/config:ro', 'mailhelp-production:9.6.1',
                '--config-directory', '/config', '--log-directory', '/tmp/mailhelp-961-check', '--check'],
               check=True, stdin=subprocess.DEVNULL)
print('BUILD_AND_OFFLINE_CHECK_OK', release, flush=True)
