"""Run the installer through sh in a temp tree, without modifying a running receiver."""
from pathlib import Path
import tempfile, subprocess, zipfile, configparser, json
from online_package import BASE, PLUGIN
with tempfile.TemporaryDirectory() as work:
    d=Path(work)
    root=d/BASE
    root.mkdir(parents=True)
    dist=Path('packages')
    full=next(dist.glob('*FULL.zip'))
    (d/full.name).write_bytes(full.read_bytes())
    original=(dist/'installer.sh').read_text()
    assert original==Path('installer.sh').read_text()
    # Redirect the receiver filesystem and simulate only the external platform.
    script=original.replace("ROOT=Path('/')/BASE","ROOT=Path(%r)/BASE"%str(d))
    script=script.replace("Path('/usr/bin/enigma2')","Path(%r)"%str(d/'enigma2'))
    script=script.replace("os.geteuid()==0","True").replace("open('/dev/tty',","open(%r,"%str(d/'answer'))
    script=script.replace("if __name__=='__main__':\n    try:main()", """if __name__=='__main__':
    running=lambda:False
    missing=lambda: [] if (ROOT/'deps-ready').exists() else ['python3-requests','python3-pillow']
    def simulated_packages(pkgs):
        if pkgs:
            assert pkgs==['python3-requests','python3-pillow']
            if not (ROOT/'feed').exists():raise RuntimeError('No feed')
            (ROOT/'deps-ready').touch()
    dependencies=simulated_packages
    try:main()""")
    assert 'simulated_packages' in script
    (d/'installer.sh').write_text(script)
    (d/'answer').write_text('YES\n')
    def cmd(action,ok=True):
        result=subprocess.run(['sh','installer.sh',action],cwd=d,text=True,capture_output=True)
        assert (result.returncode==0)==ok,(action,result.stdout,result.stderr)
        return result.stdout+result.stderr
    assert 'Enigma2 is required' in cmd('install',False)
    (d/'enigma2').touch()
    for n in ('Components/config','Screens/Screen','Plugins/Plugin','Components/Renderer/Renderer','Components/Converter/Converter'):
        f=root/(n+'.py')
        f.parent.mkdir(parents=True,exist_ok=True)
        f.touch()
    settings=d/'etc/enigma2/settings'
    settings.parent.mkdir(parents=True)
    fixture=b'config.plugins.speedy_xtraEvent.tmdbAPI=test-only\n'
    settings.write_bytes(fixture)
    assert 'No feed' in cmd('install',False)
    assert not (root/PLUGIN).exists()
    (root/'feed').touch()
    cmd('check')
    assert not any('speedy' in f.name for f in root.rglob('*'))
    cmd('install')
    with zipfile.ZipFile(full) as z:
        assert len(z.namelist())==181
        for n in z.namelist():
            assert (d/n).read_bytes()==z.read(n),n
    cmd('check')
    p=root/PLUGIN
    languages=configparser.ConfigParser(interpolation=None)
    languages.read(p/'speedy_xtraEvent.languages',encoding='utf-8')
    codes=set('de en it es fr pt tr el ar pl ru'.split())
    assert set(languages.sections())==codes==set(json.loads((p/'update.json').read_bytes()))
    assert set(json.loads((p/'changelog.json').read_bytes())[(p/'version').read_text().strip()])==codes
    assert len(list((root/'Components/Renderer').glob('speedy*.py')))==19
    assert len(list((root/'Components/Converter').glob('speedy*.py')))==2
    for theme,suffix in [('atlas',''),('studio','_2'),('neon','_neon'),('cinema','_cinema')]:
        for tag in ('','-art'):
            assert (p/('pic/'+theme+tag+'.png')).read_bytes().startswith(b'\x89PNG')
        for height in (720,1080,1440):
            for screen in ('','Downloads','ManualSearch','Bouquets'):
                for variant in ('','Transparent'):
                    assert (p/('skins/speedy_xtraEvent%s_%s%s%s.xml'%(screen,height,suffix,variant))).is_file()
    assert settings.read_bytes()==fixture
    cmd('rollback')
    assert settings.read_bytes()==fixture
    assert not any(f.is_file() for f in p.rglob('*'))
    print('Isolated sh test: missing Enigma2 and failed feed rejected, fresh FULL without prior plugin, 181 files, 19 renderers, 2 converters, 96 layouts, 4 skin asset pairs, 11 languages, settings and rollback OK. Platform, package feeds and GUI simulated.')

    # openATV 8.1.0: the plugin directory is gone, but shared files and
    # a completed online-update transaction are still on the receiver.
    import os,shutil,hashlib,runpy
    from online_package import load
    shutil.rmtree(p)
    store=root/'.speedy_xtraEvent-updates'
    state=store/'state.json'
    target=load(full)
    versions={v:load(Path('qa/speedy_xtraEvent-'+v+'-FULL.zip')) for v in ('8.4','8.5','8.6','8.7','8.8','8.9','9.0','9.1','9.2')}
    external=sorted(n for n in target if not n.startswith(PLUGIN))
    assert len(external)==22 and 'Tools/speedy_xtraTool.py' in external
    tool=root/'Tools/speedy_xtraTool.py'
    def put(mapping):
        for n,b in mapping.items():
            f=root/n
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(b)
    def snap():
        return {f.relative_to(root).as_posix():(f.read_bytes(),f.stat().st_mode,f.stat().st_ino)
                for f in root.rglob('*') if f.is_file()}
    def unchanged_failure(action,why):
        before=snap()
        msg=cmd(action,False)
        assert why in msg,msg
        assert snap()==before
    def verify_original(mapping):
        assert not any(f.is_file() for f in p.rglob('*'))
        assert {n:(root/n).read_bytes() for n in external}==mapping
        assert state.read_bytes()==prior
        assert all((root/n).read_bytes()==b for n,b in archives.items())
        assert settings.read_bytes()==fixture
    # Create real backup metadata using the original updater, not a fake last ticket.
    put(versions['8.5'])
    g=runpy.run_path(str(p/'online_update.py'))['install'].__globals__
    with g['_lock']():
        initial=g['_local']()
        g['_commit'](initial,{n:versions['8.6'][n] for n in initial},None)
    assert g['rollback_version']()=='8.5'
    shutil.rmtree(p)
    prior=json.dumps(dict(json.loads(state.read_bytes()),pending=False),indent=2).encode()
    state.write_bytes(prior)
    archives={f.relative_to(root).as_posix():f.read_bytes() for f in store.rglob('*')
              if f.is_file() and f!=state}
    for v in ('9.2','9.1','9.0','8.9','8.8','8.7','8.6','8.5','8.4'):
        shared={n:versions[v][n] for n in external}
        put(shared)
        diff=sum(shared[n]!=target[n] for n in external)
        before=snap()
        assert 'Known external files: 22 to replace: '+str(diff) in cmd('check')
        assert snap()==before
        cmd('install')
        cmd('check')
        assert all((root/n).read_bytes()==b for n,b in target.items())
        assert json.loads(state.read_bytes())=={'last':None}
        marker=root/'.speedy-fresh-9.3.json'
        record=json.loads(marker.read_bytes())
        assert len(record['saved'])==23
        folder=store/record['folder']
        for n,h in record['saved'].items():
            b=(folder/hashlib.sha256(n.encode()).hexdigest()).read_bytes()
            assert hashlib.sha256(b).hexdigest()==h and b==before[n][0]
        if v=='8.4':
            saved=folder/hashlib.sha256(external[0].encode()).hexdigest()
            buf=saved.read_bytes()
            saved.write_bytes(b'broken')
            unchanged_failure('rollback','Backup checksum failed')
            saved.write_bytes(buf)
            tool.write_bytes(b'private')
            unchanged_failure('rollback','Unknown SHA-256, preserving Tools/speedy_xtraTool.py')
            tool.write_bytes(target['Tools/speedy_xtraTool.py'])
        cmd('rollback')
        verify_original(shared)
        assert g['rollback_version']()=='8.5'
        print('openATV 8.1.0 fixture',v,'19 renderers + 2 converters + tool, pending False,',
              diff,'replacements, all backups and exact rollback OK')
    for raw in (b'{"pending":true}',b'{"pending":{}}',b'{"pending":0}',b'{"pending":"False"}',
                b'{"pending":true,"pending":false}',b'{"unknown":false}',b'{'):
        state.write_bytes(raw)
        unchanged_failure('install','STOP:')
    state.write_bytes(prior)
    tool.write_bytes(b'private')
    unchanged_failure('install','Unknown SHA-256')
    tool.write_bytes(shared[external[0]])
    unchanged_failure('install','Unknown SHA-256')
    tool.unlink()
    tool.symlink_to(settings)
    unchanged_failure('install','Unsafe path')
    tool.unlink()
    os.link(settings,tool)
    unchanged_failure('install','STOP:')
    tool.unlink()
    put(shared)
    # Fail after shared files and state have changed, then simulate process death.
    for stop in ("raise OSError('injected')","os._exit(79)"):
        modified=script.replace('                os.link(tmp,path(n))',
            '                if n==P+"version":'+stop+'\n                os.link(tmp,path(n))')
        assert modified!=script
        (d/'installer.sh').write_text(modified)
        cmd('install',False)
        (d/'installer.sh').write_text(script)
        if 'exit' in stop:
            unchanged_failure('install','Interrupted installation')
            cmd('recover')
        verify_original(shared)
    print('Unknown/wrong-path hashes, links, pending and malformed journals, tampered backup, changed tool, write failure, crash and recovery OK')

    # The old installer printed only "STOP: invalid" for all of these.
    def diagnostic(*messages):
        before=snap()
        msg=cmd('check',False)
        assert 'STOP: invalid' not in msg and 'STOP:' in msg,msg
        assert all(m in msg for m in messages),msg
        assert snap()==before
    saved_state=json.loads(prior)
    ticket=saved_state['last']
    backup=store/ticket['folder']
    state.write_text('{"pending":false,"last":{"folder":"../bad"}}')
    alias=root/'reference'
    os.link(tool,alias)
    diagnostic('state.json','invalid backup folder','Tools/speedy_xtraTool.py','hardlink count=2','Renderer 19/19','Converter 2/2')
    alias.unlink()
    for prefix in ('Components/Converter/','Components/Renderer/'):
        n=next(n for n in external if n.startswith(prefix))
        os.link(root/n,alias)
        diagnostic(n,'hardlink count=2')
        alias.unlink()
    state.write_bytes(prior)
    os.link(state,alias)
    diagnostic('state.json','hardlink count=2')
    alias.unlink()
    member=backup/hashlib.sha256(external[0].encode()).hexdigest()
    os.link(member,alias)
    diagnostic('state.json',ticket['folder'],member.name,'hardlink count=2')
    alias.unlink()
    saved_bytes=member.read_bytes()
    member.write_bytes(b'changed')
    diagnostic('backup SHA-256 mismatch',external[0])
    member.write_bytes(saved_bytes)
    for k,value,msg in [('after',{'fake':'unknown'},'ticket.after'),
                        ('created',{'fake':123},'ticket.created'),
                        ('manifest','0'*64,'managed.sha256 differs'),
                        ('before',{},'ticket.before')]:
        state.write_text(json.dumps(dict(saved_state,last={**ticket,k:value})))
        diagnostic('state.json',msg)
    state.write_bytes(b'{"pending":false,')
    diagnostic('Invalid JSON','state.json')
    state.write_bytes(prior)
    assert 'Renderer 19/19 | Converter 2/2 | speedy_xtraTool.py 1/1' in cmd('check')
    verify_original(shared)
    print('OK read-only diagnostics for renderer, converter, tool, state, backup links, invalid folder, ticket fields, checksum and JSON')

    legacy=store/'backup-ku6mikkz'
    shutil.copytree(backup,legacy)
    hashname=lambda n:hashlib.sha256(n.encode('ascii')).hexdigest()
    manifest=legacy/hashname(g['MANIFEST'])
    entries=json.loads(manifest.read_bytes())
    del entries[external[0]]
    (legacy/hashname(external[0])).unlink()
    manifest.write_text(json.dumps(entries))
    ticket.update(folder=legacy.name,manifest=hashlib.sha256(manifest.read_bytes()).hexdigest())
    ticket['before'].pop(external[0])
    historic=json.dumps(saved_state).encode()
    original={f.name:f.read_bytes() for f in legacy.iterdir()}
    state.write_text(json.dumps(dict(saved_state,pending=True)))
    diagnostic('Interrupted update')
    state.write_bytes(historic)
    link=legacy/('0'*64)
    link.symlink_to(settings)
    diagnostic('Unsafe historical file')
    link.unlink()
    for failure in (None,"raise OSError('injected')","os._exit(79)"):
        state.write_bytes(historic)
        before=snap()
        assert 'Archive only' in cmd('check') and snap()==before
        if failure:
            (d/'installer.sh').write_text(script.replace('                os.link(tmp,path(n))',
                '                if n==P+"version":'+failure+'\n                os.link(tmp,path(n))'))
            cmd('install',False)
            (d/'installer.sh').write_text(script)
            if 'exit' in failure:cmd('recover')
        else:
            cmd('install')
            cmd('check')
            assert all((root/n).read_bytes()==b for n,b in target.items())
            assert g['rollback_version']() is None
            archive=store/json.loads(marker.read_bytes())['folder']/'historical'
            assert (archive/'state.json').read_bytes()==historic
            assert {f.name:f.read_bytes() for f in (archive/legacy.name).iterdir()}==original
            f=archive/legacy.name/hashname(external[1])
            f.write_bytes(b'broken')
            unchanged_failure('rollback','Historical archive checksum failed')
            f.write_bytes(original[f.name])
            cmd('rollback')
        assert not marker.exists() and not any(f.is_file() for f in p.rglob('*'))
        assert {n:(root/n).read_bytes() for n in external}==shared
        assert json.loads(state.read_bytes())=={'last':None}
        assert {f.name:f.read_bytes() for f in legacy.iterdir()}==original
        assert settings.read_bytes()==fixture and archive.exists()
    print('Historical backup-ku6mikkz fixture: archive, integrity, rollback, failure and crash recovery OK')
