"""Generate packages, root installer and checksums from the plugin version."""
from pathlib import Path
import hashlib,sys,tempfile,zipfile
from online_package import BASE,PLUGIN,load,require
from release import release

def main():
    require(__debug__, 'Do not disable release checks')
    check=sys.argv[1:]==['--check']
    require(check or not sys.argv[1:], 'Use build.py [--check]')
    bases=sorted(Path('qa').glob('speedy_xtraEvent-*-FULL.zip'),key=lambda p:tuple(map(int,p.name.split('-')[1].split('.'))))
    require(bases and hashlib.sha256(bases[0].read_bytes()).hexdigest()=='6eeefb1e2facb2a9ceca13b2068dff6778f18dd43af5f8fec0cf0102896a02f9','Original 8.4 baseline required')
    require(any(p.name=='speedy_xtraEvent-8.5-FULL.zip' and hashlib.sha256(p.read_bytes()).hexdigest()=='9b2d3ccd0bc0f23b3765572404c1ca0afcb8d559367a061e57854e7de7826eb2' for p in bases),'Original 8.5 baseline required')
    require(any(p.name=='speedy_xtraEvent-8.6-FULL.zip' and hashlib.sha256(p.read_bytes()).hexdigest()=='ed1a0291238bd9509f46a31b55c3e6d04a4af6c5fb06df0714f57168620d0363' for p in bases),'Original 8.6 baseline required')
    require(any(p.name=='speedy_xtraEvent-8.7-FULL.zip' and hashlib.sha256(p.read_bytes()).hexdigest()=='498a15491eb07a4c26f37b5234b6c68cdc93b3e1cf75096e1f2e293c216db899' for p in bases),'Original 8.7 baseline required')
    require(any(p.name=='speedy_xtraEvent-8.8-FULL.zip' and hashlib.sha256(p.read_bytes()).hexdigest()=='2479a698f558b7ed5fea948a056b4a3f08231442e9da087c8b6a165ad2a9eda6' for p in bases),'Original 8.8 baseline required')
    require(any(p.name=='speedy_xtraEvent-8.9-FULL.zip' and hashlib.sha256(p.read_bytes()).hexdigest()=='7a4098ee2f90d0c64c54c731a86f29d76a1ef823154a07740b9581f3401ef64e' for p in bases),'Original 8.9 baseline required')
    require(any(p.name=='speedy_xtraEvent-9.0-FULL.zip' and hashlib.sha256(p.read_bytes()).hexdigest()=='85eacd0d17a636cf9896013bcb85be2b0a4338be021ef62a83d9a61d403e00e3' for p in bases),'Original 9.0 baseline required')
    require(any(p.name=='speedy_xtraEvent-9.1-FULL.zip' and hashlib.sha256(p.read_bytes()).hexdigest()=='9fafe7e6788a7b10298046a9b216deabc08cf91c5947529306151453251085b3' for p in bases),'Original 9.1 baseline required')
    require(any(p.name=='speedy_xtraEvent-9.2-FULL.zip' and hashlib.sha256(p.read_bytes()).hexdigest()=='e1fd27287484ac0c149ded70cceeff3597963091ab95b255354807774ddad353' for p in bases),'Original 9.2 baseline required')
    source={p.as_posix()[len(BASE):]:p.read_bytes() for p in Path('usr').rglob('*') if p.is_file()}
    v=source[PLUGIN+'version'].decode('ascii').strip()
    require(v and all(i.isdigit() for i in v.split('.')), 'Invalid version')
    name='speedy_xtraEvent-'+v+'-FULL.zip'
    with tempfile.TemporaryDirectory() as td:
        full=Path('packages')/name
        if not full.exists() or load(full)!=source:
            require(not check, 'FULL is missing or out of date')
            full=Path(td)/name
            with zipfile.ZipFile(full,'w',8) as z:
                for n,b in sorted(source.items()):
                    i=zipfile.ZipInfo(BASE+n)
                    i.external_attr=0o100644<<16
                    z.writestr(i,b,8)
        release(full,bases,check)
    print('Verified',len(source),'files for',v)
if __name__=='__main__':main()
