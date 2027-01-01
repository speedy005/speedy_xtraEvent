"""Simulate the next version in isolation. No network and no release writes."""
from pathlib import Path
import tempfile,shutil,subprocess,sys,hashlib,json
with tempfile.TemporaryDirectory() as d:
    base=Path(d)
    shutil.copytree('usr',base/'usr')
    (base/'qa').mkdir()
    for path in ('qa/installer.in','qa/installer_test.py','qa/build.py','qa/release.py','qa/online_package.py','qa/speedy_xtraEvent-8.4-FULL.zip','qa/speedy_xtraEvent-8.5-FULL.zip','qa/speedy_xtraEvent-8.6-FULL.zip','qa/speedy_xtraEvent-8.7-FULL.zip','qa/speedy_xtraEvent-8.8-FULL.zip','qa/speedy_xtraEvent-8.9-FULL.zip','qa/speedy_xtraEvent-9.0-FULL.zip','qa/speedy_xtraEvent-9.1-FULL.zip','qa/speedy_xtraEvent-9.2-FULL.zip','packages/speedy_xtraEvent-9.3-FULL.zip'):
        shutil.copy(path,base/'qa')
    folder=next((base/'usr').rglob('managed.sha256')).parent
    version='9.3.1'
    (folder/'version').write_text(version)
    h=json.loads((folder/'changelog.json').read_bytes())
    h[version]=h['8.5']
    (folder/'changelog.json').write_text(json.dumps(h))
    manifest=folder/'managed.sha256'
    hashes=json.loads(manifest.read_bytes())
    for name in hashes:
        hashes[name]=hashlib.sha256((base/'usr/lib/enigma2/python'/name).read_bytes()).hexdigest()
    manifest.write_text(json.dumps(hashes))
    for options in ([],['--check']):
        subprocess.run([sys.executable,'-B','qa/build.py']+options,cwd=base,check=True)
    data=(base/'installer.sh').read_bytes()
    assert data==(base/'packages/installer.sh').read_bytes() and b"VERSION='9.3.1'" in data
    (base/'installer.sh').write_bytes(data+b'\n')
    result=subprocess.run([sys.executable,'-B','qa/build.py','--check'],cwd=base,capture_output=True)
    assert result.returncode and b'Stale release file' in result.stderr
    print('Synthetic next version: installer regeneration, all upgrade bases and stale installer rejection OK')
