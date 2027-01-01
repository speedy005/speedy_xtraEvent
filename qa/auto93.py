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
    from unittest.mock import patch
    import io
    class Reply(io.BytesIO):
        status=200
    def fetch(url,timeout):
        assert url.startswith('https://github.com/speedy005/speedy_xtraEvent/releases/download/v9.3/')
        return Reply((HERE/url.split('/')[-1]).read_bytes())
    patch('urllib.request.OpenerDirector.open',side_effect=fetch).start()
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
    assert 'Enigma2 is required' in cmd('auto',False)
    (d/'enigma2').touch()
    for n in ('Components/config','Screens/Screen','Plugins/Plugin','Components/Renderer/Renderer','Components/Converter/Converter'):
        f=root/(n+'.py')
        f.parent.mkdir(parents=True,exist_ok=True)
        f.touch()
    settings=d/'etc/enigma2/settings'
    settings.parent.mkdir(parents=True)
    fixture=b'config.plugins.speedy_xtraEvent.tmdbAPI=test-only\n'
    settings.write_bytes(fixture)
    (d/full.name).write_bytes(full.read_bytes()[:-1])
    assert 'Invalid download' in cmd('auto',False)
    (d/full.name).write_bytes(full.read_bytes())
    (d/'answer').write_text('NO\n')
    assert 'Cancelled' in cmd('auto',False)
    assert not (root/PLUGIN).exists()
    (d/'answer').write_text('JA\n')
    assert 'No feed' in cmd('auto',False)
    assert not (root/PLUGIN).exists()
    (root/'feed').touch()
    cmd('check')
    assert not any('speedy' in f.name for f in root.rglob('*'))
    cmd('auto')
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


    old=Path('qa/speedy_xtraEvent-9.2-FULL.zip')
    delta=next(dist.glob('*Update.zip'))
    (d/delta.name).write_bytes(delta.read_bytes())
    with zipfile.ZipFile(old) as z:z.extractall(d)
    (d/delta.name).write_bytes(delta.read_bytes()+b'x')
    assert 'Invalid download' in cmd('auto',False)
    with zipfile.ZipFile(old) as z:
        for n in z.namelist():assert (d/n).read_bytes()==z.read(n)
    (d/delta.name).write_bytes(delta.read_bytes())
    assert 'OK: update' in cmd('auto')
    assert 'Check OK' in cmd('auto')
    with zipfile.ZipFile(full) as z:
        for n in z.namelist():assert (d/n).read_bytes()==z.read(n)
    cmd('rollback')
    with zipfile.ZipFile(old) as z:
        for n in z.namelist():assert (d/n).read_bytes()==z.read(n)
    print('auto FULL, Delta from 9.2, idempotency, rollback OK')
