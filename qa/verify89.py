"""Read-only comparison of a staged 9.3 release, sources and every supported FULL."""
from pathlib import Path
import ast, hashlib, json, sys, zipfile

def sha(data):
    return hashlib.sha256(data).hexdigest()

def files(path):
    with zipfile.ZipFile(path) as z:
        assert not z.testzip() and len(z.namelist()) == len(set(z.namelist()))
        return {name:sha(z.read(name)) for name in z.namelist()}

def verify(directory):
    assert __debug__
    source = Path(__file__).resolve().parents[1]
    pkg = source/"packages"
    version = "9.3"
    names = ["installer.sh", "speedy_xtraEvent-9.3-FULL.zip", "speedy_xtraEvent-9.3-Update.zip"]
    expected = names + [name+".sha256" for name in names]
    assert sorted(p.name for p in directory.iterdir()) == sorted(expected+["SHA256SUMS.txt"])
    assets = {}
    for file in sorted(directory.iterdir()):
        assert file.is_file() and not file.is_symlink() and file.read_bytes()==(pkg/file.name).read_bytes()
        assets[file.name] = dict(size=file.stat().st_size, sha256=sha(file.read_bytes()))
    assert sorted((directory/"SHA256SUMS.txt").read_text().splitlines())==sorted(assets[n]["sha256"]+"  "+n for n in expected)
    for n in names:
        assert (directory/(n+".sha256")).read_text().split()==[assets[n]["sha256"],n]
    installer = (directory/"installer.sh").read_bytes()
    assert installer==(source/"installer.sh").read_bytes()
    fields = {}
    for line in installer.decode().splitlines():
        key,_,value=line.partition("=")
        if key in ("VERSION","ACCEPT","HASHES","TARGET"):
            fields[key]=ast.literal_eval(value)
    assert fields["VERSION"]==version and fields["HASHES"]==dict(FULL=assets[names[1]]["sha256"],Update=assets[names[2]]["sha256"])
    full,delta = [files(directory/n) for n in names[1:]]
    current = {f.relative_to(source).as_posix(): sha(f.read_bytes()) for f in (source/"usr").rglob("*") if f.is_file()}
    assert full==current
    plugin="usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/"
    assert full[plugin+"managed.sha256"]==fields["TARGET"]
    assert fields["ACCEPT"].keys()==set("8.4 8.5 8.6 8.7 8.8 8.9 9.0 9.1 9.2".split())
    changes=set()
    bases={}
    for v,h in fields["ACCEPT"].items():
        old = source/"qa"/("speedy_xtraEvent-"+v+"-FULL.zip")
        before=files(old)
        assert before[plugin+"managed.sha256"]==h and {**before,**delta}==full
        changed=[n for n in full if before.get(n)!=full[n]]
        bases[v]=dict(archive=sha(old.read_bytes()),manifest=h,changed=len(changed))
        changes.update(changed)
    assert set(delta)==changes and len(delta)<len(full)
    return dict(version=version,assets=assets,manifest=fields["TARGET"],bases=bases,
                full_files=len(full),delta_files=len(delta),components={n:full[n] for n in full if "/Components/" in n})
if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print(json.dumps(verify(Path(sys.argv[1])),indent=2,sort_keys=True))
