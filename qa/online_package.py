"""Build a cumulative ZIP. Run from 8.4 with trusted local FULL archives only.
python3 online_package.py target-FULL.zip [intermediate-FULL.zip ...]
"""
from pathlib import Path
from io import BytesIO
import hashlib, json, runpy, sys, tempfile, zipfile

HERE = Path(__file__).resolve().parent
BASE = 'usr/lib/enigma2/python/'
PLUGIN = 'Plugins/Extensions/speedy_xtraEvent/'

def require(ok, message):
    if not ok:
        raise ValueError(message)

def load(path):
    with zipfile.ZipFile(path) as archive:
        require(len(archive.namelist()) == len(set(archive.namelist())), 'Duplicate path')
        require(all(n.startswith(BASE) for n in archive.namelist()), 'Unexpected file')
        return {n[len(BASE):]: archive.read(n) for n in archive.namelist()}

def build(target, bases, engine):
    version = target[engine['VERSION']].decode('ascii').strip()
    require(engine['number'](version) > engine['number']('8.4'), version)
    manifest = engine['MANIFEST']
    def managed(files):
        table = engine['_manifest'](files[manifest])
        require(all(engine['sha'](files[n]) == h for n,h in table.items()), 'Manifest mismatch')
        return {n: files[n] for n in set(table) | {manifest}}
    final = managed(target)
    changed = set()
    for base in bases:
        current = managed(base)
        require(current.keys() <= final.keys(), 'Cannot remove managed files')
        require(engine['number'](current[engine['VERSION']].decode('ascii').strip()) < engine['number'](version), 'Base version')
        require({n:v for n,v in base.items() if n not in current} ==
                {n:v for n,v in target.items() if n not in final}, 'Unmanaged changes')
        changed.update(n for n,v in final.items() if current.get(n) != v)
    require(not changed.intersection(engine['FIXED']), 'Protected modules differ')
    buf = BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(changed):
            archive.writestr(BASE + name, final[name])
    data = buf.getvalue()
    require(len(data) <= engine['MAX_ZIP'], 'ZIP size limit')
    meta = dict(size=len(data), digest=engine['sha'](data), version=version)
    for base in bases:
        result = engine['_unpack'](data, managed(base), meta)
        require(result == final, 'Incomplete result')
    return version, data

if __name__ == '__main__':
    require(len(sys.argv) >= 2, __doc__)
    original = HERE / 'release/speedy_xtraEvent-8.4-FULL.zip'
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(original) as archive:
            archive.extractall(tmp)
        engine = runpy.run_path(str(Path(tmp)/BASE/PLUGIN/'online_update.py'))
        bases = [load(original)] + [load(f) for f in sys.argv[2:]]
        version, data = build(load(sys.argv[1]), bases, engine)
    output = Path('speedy_xtraEvent-' + version + '-Update.zip')
    with output.open('xb') as f:
        f.write(data)
    print(hashlib.sha256(data).hexdigest(), output)
