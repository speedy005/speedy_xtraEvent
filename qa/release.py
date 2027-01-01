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
        external=sorted(n for n in target if not n.startswith(PLUGIN))
        require(len(external)==22 and sum(n.startswith('Components/Renderer/') for n in external)==19
                and sum(n.startswith('Components/Converter/') for n in external)==2
                and 'Tools/speedy_xtraTool.py' in external,'Unexpected external paths')
        pins={'e1fd27287484ac0c149ded70cceeff3597963091ab95b255354807774ddad353','9fafe7e6788a7b10298046a9b216deabc08cf91c5947529306151453251085b3','85eacd0d17a636cf9896013bcb85be2b0a4338be021ef62a83d9a61d403e00e3','7a4098ee2f90d0c64c54c731a86f29d76a1ef823154a07740b9581f3401ef64e','2479a698f558b7ed5fea948a056b4a3f08231442e9da087c8b6a165ad2a9eda6','498a15491eb07a4c26f37b5234b6c68cdc93b3e1cf75096e1f2e293c216db899','6eeefb1e2facb2a9ceca13b2068dff6778f18dd43af5f8fec0cf0102896a02f9',
              '9b2d3ccd0bc0f23b3765572404c1ca0afcb8d559367a061e57854e7de7826eb2',
              'ed1a0291238bd9509f46a31b55c3e6d04a4af6c5fb06df0714f57168620d0363'}
        trusted=[base for path,base in zip(bases,old) if sha(path.read_bytes()) in pins]
        require(len(trusted)==9,'Missing trusted reinstall baseline')
        known={n:sorted({sha(base[n]) for base in [target]+trusted}) for n in external}
        text=text.replace('@KNOWN@',repr(known))
        for key,val in {'VERSION':version,'TARGET':sha(target[PLUGIN+'managed.sha256']),'ENGINE':sha(target[PLUGIN+'online_update.py']),'ACCEPT':repr(accepted),'HASHES':repr({'FULL':sha(local.read_bytes()),'Update':sha(delta.read_bytes())})}.items():
            text=text.replace('@'+key+'@',val)
        script.write_bytes(text.encode())
        script.chmod(0o755)
        require(len(delta.read_bytes())<=engine['MAX_ZIP'],'ZIP too large')
        # The fresh installation has no dependency on a previous version.
        # Test it once. Every baseline gets an isolated update/rollback tree.
        from concurrent.futures import ProcessPoolExecutor
        import multiprocessing
        with ProcessPoolExecutor(max_workers=min(len(bases),9),mp_context=multiprocessing.get_context("spawn")) as pool:
            jobs=[pool.submit(verify,folder,p,local,delta,i==0) for i,p in enumerate(bases)]
            for p,job in zip(bases,jobs):
                job.result()
                print('Installer gate OK',p.name,flush=True)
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
