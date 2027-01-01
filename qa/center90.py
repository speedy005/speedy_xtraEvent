"""Simulate the three-image workflow with real callbacks and a local codec."""
import sys, tempfile, ast, json, os, runpy, subprocess
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,MagicMock
from xml.etree import ElementTree as ET
p=next(Path('usr').rglob('speedy_xtraTitleHelper.py')).parent
class Screen(dict):
    def __init__(self,session):
        self.session=session
        self.onClose=[]
        self.onLayoutFinish=[]
    def close(self):
        for callback in self.onClose:callback()
class Widget:
    def __init__(self,text=''):
        self.text=text
        self.instance=Mock()
    def setText(self,text):self.text=text
    def show(self):self.visible=True
    def hide(self):self.visible=False
events=[(1,0,0,0,'Die Rückkehr','D 2010',''),(2,0,0,0,'Nächste Sendung','','')]
def decode(path):
    w,h=subprocess.check_output(['identify','-format','%w %h',path]).split()
    return NS(size=lambda:NS(width=lambda:int(w),height=lambda:int(h)))
sys.modules['enigma']=NS(eEPGCache=NS(getInstance=lambda:NS(lookupEvent=lambda spec:events)),
    getDesktop=lambda i:NS(size=lambda:NS(width=lambda:1280)),loadJPG=decode,eSize=Mock(),ePoint=Mock())
cfg=NS(skinSelect=NS(value='skin_1'),smart90=NS(value='',save=Mock()))
sys.modules['Components.config']=NS(config=NS(plugins=NS(speedy_xtraEvent=cfg)),configfile=Mock())
sys.modules['Components.Pixmap']=NS(Pixmap=Widget)
sys.modules['Screens.VirtualKeyBoard']=NS(VirtualKeyBoard=Mock())
class Picture:
    width,height,size=16,8,(16,8)
    DecompressionBombError=ValueError
    def __init__(self,path):
        self.path=path
        self.format='JPEG'
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def verify(self):
        if subprocess.run(['identify',self.path],capture_output=True).returncode:raise OSError('broken')
    load=verify
    @classmethod
    def open(cls,path):return cls(path)
sys.modules['PIL']=NS(Image=Picture)
compat=NS(**runpy.run_path(str(p/'compat.py')))
compat.defer=lambda owner,work,done,network=False:done(work())
class Search:
    def __init__(self,*args):pass
    def candidates(self,*args):return [('provider','red'),('provider','green')]
def download(get,url,path,scale):
    subprocess.run(['convert','-size','48x72','xc:'+url,path],check=True)
    return True
helper=NS(clean_search_title=lambda title:title,epg_year=lambda *a:'2010',epg_ids=lambda *a:{},
    artwork_identity=lambda *a:{},artwork_sources=lambda *a:['provider'],artwork_scale=lambda *a:1,
    save_artwork=download,record_art=Mock(),ArtworkSearch=Search,correction=lambda v:v,
    download_artwork=lambda search,kind,tmp,sources:download(None,'white',tmp,1))
sys.modules['test.speedy_xtraTitleHelper']=helper
tree=ast.parse((p/'dialogs.py').read_text())
tree.body=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef))]
env=dict(Screen=Screen,compat=compat,__package__='test',Label=Widget,ActionMap=lambda names,actions,priority:actions)
exec(compile(tree,'dialogs.py','exec'),env)
env.update(ChoiceBox=env['SpeedyXtraChoice'],MessageBox=env['SpeedyXtraMessage'])
with tempfile.TemporaryDirectory() as work:
    if Path.cwd().as_posix().startswith('/mnt/d/'):
        assert work.startswith('/mnt/d/')
    cfg.loc=NS(value=work)
    root=Path(compat.cache())
    for name in ('poster','backdrop','banner'):(root/name).mkdir(parents=True)
    poster=root/'poster/Die Rückkehr.jpg'
    broken=root/'banner/Die Rückkehr.jpg'
    broken.write_bytes(b'broken')
    session=MagicMock()
    session.nav.getCurrentlyPlayingServiceReference.return_value.toString.return_value='demo'
    ui=env['SmartCenter'](session,compat.captions('de'))
    ui.onLayoutFinish[0]()
    assert ui.states['banner'][0]=='broken' and ui.states['poster'][0]=='missing'
    assert set(ui.keys())-{'actions'}=={node.get('name') for node in ET.fromstring(ui.skin) if node.get('name')}
    keys=ui['actions']
    keys['blue']()
    session.openWithCallback.call_args.args[0]('The Return | 2010')
    assert compat.smart_options()['titles']=={'Die Rückkehr':'The Return | 2010'}
    keys['ok']()
    a=Path(ui.pending[1]).read_bytes()
    keys['ok']()
    b=Path(ui.pending[1]).read_bytes()
    assert a!=b and not poster.exists()
    keys['green']()
    assert poster.read_bytes()==b and not (root/'poster/The Return.jpg').exists()
    keys['yellow']()
    assert compat.protected(str(poster))
    keys['ok']();keys['green']()
    assert poster.read_bytes()==b
    keys['menu']()
    session.openWithCallback.call_args.kwargs['list'][0][1]()
    assert all(state=='ok' for state,_ in ui.states.values()) and poster.read_bytes()==b
    keys['right']()
    assert ui.kind=='banner'
    keys['down']()
    assert ui.title=='Nächste Sendung'
    keys['red']()
    assert not list(root.glob('tmp*'))
print('SmartCenter: EPG navigation, title override, JPEG preview, choice, German filename, favourite, repair and exit OK')
