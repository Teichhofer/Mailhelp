import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

root = Path('.tmp/deploy96')
names = subprocess.check_output(['git', 'ls-files', '-z']).decode().split('\0')
selected = [name for name in names if name and (name in [
    'Dockerfile', '.dockerignore', 'README.md', 'CHANGELOG.md', 'pyproject.toml',
    'requirements.lock', 'AGENTS.md', 'Mailhelp-Projektspezifikation.md']
    or name.startswith(('src/', 'ops/', 'devtools/', 'docs/', 'landing/')))]
index = subprocess.check_output(['git', 'ls-files', '-s', '-z']).decode().split('\0')
blobs = {record.split('\t', 1)[1]: record.split()[1] for record in index if record}
output = subprocess.check_output(['git', 'cat-file', '--batch'], input=('\n'.join(blobs[name] for name in selected)+'\n').encode())
files = {}
position = 0
for name in selected:
    end = output.index(b'\n', position)
    header = output[position:end].split()
    assert header[1] == b'blob'
    size = int(header[2])
    files[name] = output[end+1:end+1+size]
    position = end+size+2
assert not any(name.endswith(('.env', '.pem', '.key')) for name in files)
digests = {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}
identifier = hashlib.sha256(json.dumps(digests, sort_keys=True).encode()).hexdigest()[:12]
release = '9.6.1-candidate-' + identifier
archive = root / (release + '.tar.gz')
with tarfile.open(archive, 'w:gz') as tar:
    for name, data in sorted(files.items()):
        info = tarfile.TarInfo(name)
        info.size, info.mode, info.mtime = len(data), 0o644, 0
        tar.addfile(info, io.BytesIO(data))
meta = {'release': release, 'sha256': hashlib.sha256(archive.read_bytes()).hexdigest(), 'files': digests}
(root / 'candidate.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
print(release, meta['sha256'], len(files), 'files', archive.stat().st_size, 'bytes')
