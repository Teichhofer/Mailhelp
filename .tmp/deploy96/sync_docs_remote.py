import datetime,hashlib,json,os,pathlib,shutil,subprocess
root=pathlib.Path('/opt/mailhelp')
meta=json.loads((root/'uploads/candidate-961.json').read_text())
revision=meta['revision']
assert len(revision)==40 and all(c in '0123456789abcdef' for c in revision)
source=root/'releases/9.6.1'
names=['AGENTS.md','README.md','CHANGELOG.md','ops/auth/Dockerfile',
'docs/Architektur.md','docs/Betrieb.md','docs/Serverhandbuch.md','docs/README.md',
'docs/Version-9.6.md','docs/Web-Einstellungen.md','docs/en/Betrieb.md','docs/en/Web-Einstellungen.md']
names += ['docs/Planung-'+v+'.md' for v in ['9.1','9.2','9.3','9.4','9.5','9.6']]
names += ['docs/Release-'+v+'.md' for v in ['9.1','9.2','9.3']]
names += [n for n in meta['files'] if n.startswith('ops/server/')]
assert len(names)==len(set(names))
stage=root/'server-docs.next-961'
assert not stage.exists()
stage.mkdir(mode=0o755)
manifest={'version':'9.6.1','git_revision':revision,'created_at':datetime.datetime.now(datetime.UTC).isoformat(),
'source_archive_sha256':meta['sha256'],'files':{}}
for name in sorted(names):
    assert name in meta['files'] and not name.endswith(('.env','.pem','.key'))
    data=(source/name).read_bytes()
    digest=hashlib.sha256(data).hexdigest()
    assert digest==meta['files'][name],name
    target=stage/name
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(data);os.chmod(target,0o644)
    manifest['files'][name]=digest
manifest['image_id']=subprocess.check_output(['docker','image','inspect','--format','{{.Id}}','mailhelp-production:9.6.1'],text=True,stdin=subprocess.DEVNULL).strip()
(stage/'MANIFEST.txt').write_text(json.dumps(manifest,indent=2)+'\n')
current=root/'server-docs'
previous=root/('server-docs.previous-'+datetime.datetime.now(datetime.UTC).strftime('%Y%m%dT%H%M%SZ'))
if current.exists(): current.rename(previous)
stage.rename(current)
for name,digest in manifest['files'].items():
    assert hashlib.sha256((current/name).read_bytes()).hexdigest()==digest
assert '/opt/mailhelp/server-docs' in pathlib.Path('/etc/mailhelp-backup/config.yaml').read_text()
subprocess.run(['systemctl','start','mailhelp-dropbox-backup.timer'],check=True,stdin=subprocess.DEVNULL)
assert subprocess.check_output(['systemctl','is-active','mailhelp-dropbox-backup.timer'],text=True,stdin=subprocess.DEVNULL).strip()=='active'
print('SERVER_DOCS_VERIFIED',revision,len(names),'files',manifest['image_id'])
print('DAILY_BACKUP_INCLUDES_DOCS_TIMER_ACTIVE')
