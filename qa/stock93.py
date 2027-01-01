"""Existing images stay byte-identical across lookups and repeated manual searches."""
import ast,os,re,sys,tempfile,runpy,hashlib
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock
p=Path('usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent')
r=p.parents[2]/'Components/Renderer'
sys.modules['enigma']=NS(getDesktop=None)
cfg=NS(loc=NS())
sys.modules['Components.config']=NS(config=NS(plugins=NS(speedy_xtraEvent=cfg)))
_sxe=NS(**runpy.run_path(str(p/'compat.py')))
def method(f,key):
    nodes=[n for n in ast.walk(ast.parse(f.read_bytes())) if isinstance(n,ast.FunctionDef) and n.name==key]
    assert len(nodes)==1
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(f),'exec'),globals())
logout=lambda **kw:None
safe_str=str
for fn in ['clean_movie_filename','mnlSrch']:method(p/'speedy_xtraEventMain.py',fn)
for name,expected in [('Spider-Man.mkv','Spider-Man'),('Der Hannes [Teil 1].mp4','Der Hannes Teil 1'),('Der Hannes Teil II (2026).avi','Der Hannes Teil II 2026')]:
    assert clean_movie_filename(name)==expected,clean_movie_filename(name)
with tempfile.TemporaryDirectory() as td:
    pathLoc=td+'/'
    cfg.loc.value=td
    root=Path(_sxe.cache())
    _sxe.storage_ready=lambda base:True
    titles=['Spiderman I','Spiderman 1','der hannes teil 1','Der Hannes Teil II','Star Trek: Discovery']
    for folder,suffix in [('poster','.jpg'),('banner','.jpg'),('backdrop','.jpg'),('logo','.png'),('casts','/00_A(B).jpg'),('EMC','-poster.jpg'),('mSearch','-posters-1.jpg'),('infos','.json')]:
        for raw in titles:
            f=root/folder/(raw+suffix)
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(raw.encode())
    def snap():
        return {f:(f.stat().st_ino,f.stat().st_mtime_ns,hashlib.sha256(f.read_bytes()).digest()) for f in root.rglob('*') if f.is_file()}
    before=snap()
    for folder in ('poster','backdrop','banner','logo'):
        for raw in titles:
            dest=_sxe.cache_path(root/folder,raw,'.png' if folder=='logo' else '.jpg',reserve=True)
            assert Path(dest).read_bytes()==raw.encode()
            try:_sxe.copy_new(str(root/'poster/Spiderman I.jpg'),dest)
            except FileExistsError:pass
            else:raise AssertionError(dest)
    clean_search_title=lambda title: title.split(' ')[0]
    REGEX=re.compile(' .*')
    events=[(0,0,0,0,v) for v in titles[:4]]
    _sxe.first_image=lambda paths:next(Path(path).read_bytes() for path in paths if Path(path).exists())
    _sxe.json_data=lambda path:None
    for f in r.glob('*BackdropList*.py'):
        method(f,'_load_list')
        owner=Mock()
        owner._request=lambda get,done:done(get())
        _load_list(owner,events,titles[0])
        assert owner._display.call_args.args[1]=={v:v.encode() for v in titles[:4]}
    pathLoc=str(root)+'/'
    screen=Mock()
    screen.manual_file_title.return_value='Spiderman I'
    screen.get_manual_search_title.return_value='Spiderman I'
    previews=[]
    def start_new_thread(fn,args):
        preview=Path(args[0].name)/'Spiderman I-posters-1.jpg'
        assert preview.parent.parent==root/'mSearch'
        preview.write_bytes(b'candidate')
        previews.append(preview)
    mnlSrch(screen)
    mnlSrch(screen)
    assert len(previews)==2 and previews[0]!=previews[1]
    screen._manual_scratch.cleanup()
    after=snap()
    assert all(after.get(f)==value for f,value in before.items())
    print(len(before),'existing files unchanged, two manual searches, exclusive copies, numeric and Roman parts and both backdrop lists OK')
