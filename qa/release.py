"""Prepare and test a release locally. No upload or publication."""
import hashlib,sys,shutil,zipfile,tempfile,runpy,os
from pathlib import Path
from online_package import BASE,PLUGIN,build,load
from installer_test import verify
def sha(data):return hashlib.sha256(data).hexdigest()
def require(ok,description):
    if not ok:raise RuntimeError(description)
def release(full,bases,check=False):
    require(__debug__,'Tests require Python without -O')
    full=full.resolve()
    target=load(full)
    version=target[PLUGIN+'version'].decode().strip()
    require(full.name=='speedy_xtraEvent-'+version+'-FULL.zip','Wrong FULL filename')
    old=[load(p) for p in bases]
    accepted={b[PLUGIN+'version'].decode().strip():sha(b[PLUGIN+'managed.sha256']) for b in old}
    require(len(accepted)==len(old)>0,'Provide distinct verified FULL baselines')
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td).resolve()
        with zipfile.ZipFile(bases[0]) as z:z.extractall(folder/'base')
        engine=runpy.run_path(str(folder/'base'/BASE/PLUGIN/'online_update.py'))
        v,blob=build(target,old,engine)
        require(v==version,'Version mismatch')
        delta=folder/('speedy_xtraEvent-'+v+'-Update.zip')
        existing=Path('packages')/delta.name
        delta.write_bytes(blob)
        # Keep a byte-identical verified package if only ZIP timestamps differ.
        if existing.exists() and load(existing)==load(delta):
            shutil.copyfile(existing,delta)
        local=folder/full.name
        shutil.copyfile(full,local)
        script=folder/'installer.sh'
        text=Path('qa/installer.in').read_text()
        for key,val in {'VERSION':version,'TARGET':sha(target[PLUGIN+'managed.sha256']),'ENGINE':sha(target[PLUGIN+'online_update.py']),'ACCEPT':repr(accepted),'HASHES':repr({'FULL':sha(local.read_bytes()),'Update':sha(delta.read_bytes())})}.items():
            text=text.replace('@'+key+'@',val)
        script.write_bytes(text.encode())
        script.chmod(0o755)
        require(len(delta.read_bytes())<=engine['MAX_ZIP'],'ZIP too large')
        for p in bases:verify(folder,p,local,delta)
        assets=[local,delta,script]
        for p in list(assets):
            checksum=folder/(p.name+'.sha256')
            checksum.write_text(sha(p.read_bytes())+'  '+p.name+'\n')
            assets.append(checksum)
        sums=folder/'SHA256SUMS.txt'
        sums.write_text(''.join(sha(p.read_bytes())+'  '+p.name+'\n' for p in sorted(assets)))
        assets.append(sums)
        out=Path('packages')
        if not check:out.mkdir(exist_ok=True)
        for p,dst in [(p,out/p.name) for p in assets]+[(script,Path('installer.sh'))]:
            if not check:shutil.copy(p,dst)
            require(dst.read_bytes()==p.read_bytes(),'Stale release file: '+str(dst))
        print('Release gate OK:',version,'from',', '.join(accepted),'root and release installer identical')
if __name__=='__main__':
    args=sys.argv[1:]
    check='--check' in args
    args=[Path(x) for x in args if x!='--check']
    require(len(args)>1,'release.py [--check] target-FULL.zip baseline-FULL.zip [...]')
    release(args[0],args[1:],check)
