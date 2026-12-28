"""Integration test: opt-in 8.6 UI, real 8.6 engine, mock transport and screen."""
import sys, tempfile, json, zipfile, time, threading, requests, hashlib, importlib
from pathlib import Path
from unittest.mock import patch, MagicMock
from types import SimpleNamespace as NS
from online_package import BASE,PLUGIN,load
sys.path.insert(0,str(Path('tools').resolve()))
from bridge86 import generate
main=threading.current_thread()
class Screen(dict):
    def __init__(self,session):
        assert threading.current_thread()==main
        self.session=session
        self.onLayoutFinish=[]; self.onClose=[]; self.onShow=[]
    def setTitle(self,t): self.title=t
    def close(self,x): self.callback(x)
class Timer:
    def __init__(self): self.callback=[]
    def start(self,*args): pass
    def stop(self): pass
class Label:
    instance=None
    def __init__(self,value): self.setText(value)
    def setText(self,value):
        assert threading.current_thread()==main
        self.text=value
class Session:
    def __init__(self): self.restarts=[]
    def openWithCallback(self,cb,cls,*a,**kw):
        self.dialog=cls(self,*a,**kw)
        self.dialog.callback=cb
    def open(self,cls,*args):
        if cls is restart: self.restarts.append(args)
        else: self.ui=cls(self,*args)
def drain(ui):
    for _ in range(500):
        if not ui.busy: return
        time.sleep(.01)
        ui.poll()
    raise AssertionError('timeout')
config=MagicMock()
config.plugins.speedy_xtraEvent.skinSelect.value='neon'
restart=object()
class PD:
    WHERE_PLUGINMENU=1
    def __init__(self,**kw):self.__dict__.update(kw)
sys.modules.update({'Plugins.Plugin':NS(PluginDescriptor=PD),'Screens.Standby':NS(TryQuitMainloop=restart),
    'Screens.Screen':NS(Screen=Screen),'Components.config':NS(config=config),
    'Components.ActionMap':NS(ActionMap=lambda ctx,actions,p:actions),
    'Components.Label':NS(Label=Label),'Components.ScrollLabel':NS(ScrollLabel=Label),
    'enigma':NS(eTimer=Timer,getDesktop=lambda i:NS(size=lambda:NS(width=lambda:1920))),
    'Plugins.Extensions.speedy_xtraEvent.speedy_xtraEventMain':NS(lang='de')})
with tempfile.TemporaryDirectory() as td:
    dest=Path(td)
    original=Path('qa/speedy_xtraEvent-8.6-FULL.zip')
    with zipfile.ZipFile(original) as z:z.extractall(dest)
    with zipfile.ZipFile(generate(dest)) as z:z.extractall(dest)
    sys.path.insert(0,str(dest/BASE))
    from Plugins.Extensions.SpeedyUpdate86 import plugin
    from Plugins.Extensions.speedy_xtraEvent import online_update as engine
    assert engine.installed()=='8.6'
    version=(Path(BASE)/PLUGIN/'version').read_text().strip()
    name='speedy_xtraEvent-'+version+'-Update.zip'
    data=(Path('packages')/name).read_bytes()
    url=engine.WEB+'/releases/download/v'+version+'/'+name
    cdn='https://release-assets.githubusercontent.com/fixture'
    def response(self,path,**kw):
        assert kw['verify'] and not kw['allow_redirects']
        r=requests.Response();r.status_code=200;r._content_consumed=True
        if path==url:
            r.status_code=302;r.headers['Location']=cdn;r._content=b''
        elif path==cdn:r._content=payload
        elif path==engine.API:r._content=json.dumps(dict(full_name=engine.REPO,owner=dict(id=67871007),private=False)).encode()
        else:
            assert path==engine.API+'/releases/latest'
            r._content=json.dumps(dict(tag_name='v'+version,draft=False,prerelease=False,body=Path('RELEASE-NOTES.md').read_text(),
                assets=[dict(name=name,state='uploaded',size=len(data),digest='sha256:'+hashlib.sha256(data).hexdigest(),browser_download_url=url)])).encode()
        r.headers['Content-Length']=str(len(r._content))
        return r
    with patch.object(requests.Session,'get',response):
        session=Session()
        plugin.Plugins()[0].fnc(session)
        ui=session.ui
        ui.check();drain(ui)
        for payload in (b'x'+data[1:],data):
            ui.green();ask=session.dialog
            ask.up();ask.select();drain(ui)
            if payload!=data:
                assert engine.installed()=='8.6' and session.dialog is ask
                assert not session.restarts and ui['status'].text==ui.t['checksum']
        assert engine.installed()==version and not plugin.Plugins()
        d=session.dialog
        assert d['heading'].text.endswith('8.6   →   8.7')
        assert d['success'].text=='Update erfolgreich installiert.'
        assert d['question'].text=='Möchten Sie die GUI jetzt neu starten?'
        d.select()
        assert not session.restarts
        ui.green();session.dialog.up();session.dialog.select()
        assert session.restarts==[(3,)]
        assert engine.rollback('8.6')=='8.6'
        assert all((dest/BASE/n).read_bytes()==b for n,b in load(original).items())
        print('8.6 → 8.7: optional UI, original engine, corrupted download refused, real installation, No, Green, Yes, one simulated GUI restart and exact rollback OK')
