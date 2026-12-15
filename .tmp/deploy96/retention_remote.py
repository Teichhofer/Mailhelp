import json, pathlib, re, shutil, tarfile
root=pathlib.Path('/opt/mailhelp/backups').resolve()
assert root==pathlib.Path('/opt/mailhelp/backups')
patterns=[r'upgrade-[0-9.]+-(\d{8}T\d{6}Z)',r'kunde-upgrade-[0-9.]+-(\d{8}T\d{6}Z)',r'auth-(?:upgrade|host-maintenance)-[0-9.]+-(\d{8}T\d{6}Z)']
result={'kept':[],'deleted':[],'verified_archives':[]}
for pattern in patterns:
    groups=[]
    for path in root.iterdir():
        match=re.fullmatch(pattern,path.name)
        if match:
            assert path.is_dir() and not path.is_symlink() and path.resolve().parent==root
            groups.append((match[1],path))
    groups.sort(reverse=True)
    assert len(groups)>=3
    for _,path in groups[:3]:
        archives=list(path.glob('*.tar.gz'))
        assert archives
        for archive in archives:
            assert not archive.is_symlink()
            with tarfile.open(archive) as tar:
                assert tar.getmembers()
            result['verified_archives'].append(str(archive))
        result['kept'].append(path.name)
    for _,path in groups[3:]:
        # Never resolve computed deletion paths outside this exact backup root.
        assert path.resolve().parent==root and not path.is_symlink()
        shutil.rmtree(path)
        result['deleted'].append(path.name)
        if path.name.startswith('kunde-upgrade-'):
            version=path.name.removeprefix('kunde-upgrade-').rsplit('-',1)[0]
            extra=pathlib.Path('/opt/mailhelp-kunde')/('compose.yaml.before-'+version)
            if extra.exists():
                assert not extra.is_symlink() and extra.resolve().parent==pathlib.Path('/opt/mailhelp-kunde')
                extra.unlink()
                result['deleted'].append(str(extra))
pathlib.Path('/opt/mailhelp/uploads/retention-961.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
