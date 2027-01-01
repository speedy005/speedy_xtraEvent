"""9.0 controls, state transitions and artwork safeguards without a receiver."""
import ast, io, json, os, re, runpy, sys, tempfile, time, threading
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace as NS
from xml.etree import ElementTree as ET
p = next(Path('usr').rglob('speedy_xtraTitleHelper.py')).parent
cfg=NS()
for key,value in dict(smart90='',skinSelect='skin_1',smartAccent='#53d9ff',smartFont='105',smartAlpha='40',smartNight=True,timerClock=[1,15],tmdbAPI='secret').items():
    setattr(cfg,key,NS(value=value,save=Mock()))
config=NS(plugins=NS(speedy_xtraEvent=cfg))
sys.modules['enigma']=NS(getDesktop=lambda _:NS(size=lambda:NS(width=lambda:width)))
sys.modules['Components.config']=NS(config=config,configfile=Mock())
compat=_sxe=NS(**runpy.run_path(str(p/'compat.py')))
helper_log=Mock()
exec('def artwork_key'+(p/'speedy_xtraTitleHelper.py').read_text().split('def artwork_key',1)[1])
for s in ('Beispiel S02E03 - Ein Test','Beispiel - Staffel 2 Folge 1','Beispiel (Wdh.)','Wiederholung: Beispiel','Beispiel 2x04','Beispiel (HD)','Beispiel: Episode 7'):
    assert smart_title(s)=='Beispiel',(s,smart_title(s))
assert smart_title('Die Staffel')=='Die Staffel'
for bad in ('|2020','x|abcd','x||movie:0','x|2018|tt9|x'):
    try:correction(bad)
    except ValueError:pass
    else:raise AssertionError(bad)
data=dict(channels={compat.service_key('one'):'5'},groups={'group':dict(mode='off',members=[compat.service_key(r) for r in ['one','two']])},titles={'Der Test':'Test | 2024 | movie:42'})
compat.smart_save(data)
assert [compat.profile(r) for r in ('one','two','three')]==['5','off','all']
def fixture(url,**kw):
    assert url.endswith('movie/42')
    return NS(raise_for_status=lambda:None,json=lambda:dict(id=42,release_date='2024-01-02',images={'posters':[dict(iso_639_1=l,width=w,file_path='/'+str(w)) for w,l in [(200,'de'),(800,'en'),(400,'de')]]}))
search=ArtworkSearch(fixture,cfg,'Der Test','2009',{'tmdb_id':1})
assert not search.blocked and search.year=='2024' and search.title=='Test'
assert [url.split('/')[-1] for _,url in search.candidates('poster',['tmdb'])]==['400','200','800']
err=OSError('secret');err.response=NS(status_code=401)
record_art('tmdb','errors',err)
assert '401' in str(art_report()) and 'secret' not in str(art_report())
print('Episode suffixes, title override, language and resolution priority, channel precedence and safe errors OK')
Screen=dict
tree=ast.parse((p/'dialogs.py').read_text())
tree.body=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef))]
env=dict(Screen=Screen,compat=compat,__package__='test')
exec(compile(tree,'dialogs.py','exec'),env)
ui=json.loads((p/'update.json').read_text())
assert len(ui)==11 and all(set(t['smart'])==set(ui['en']['smart']) and all(t['smart'].values()) for t in ui.values())
for width in (1280,1920,2560):
    for cfg.skinSelect.value in 'skin_1 skin_2 neon cinema jade ruby fjord solar iris graphite'.split():
        xml=env['smart_layout']()
        assert '#53d9ff' in xml and 'backgroundColor="#40' in xml
        node=ET.fromstring(xml)
        W,H=map(int,node.get('size').split(','))
        assert W<=width and H<=width*9//16 and len(node)==13
        for widget in node:
            x,y=map(int,widget.get('position').split(','))
            w,h=map(int,widget.get('size').split(','))
            assert 0<=x<x+w<=W and 0<=y<y+h<=H
        for font,alpha in [('90','20'),('110','60')]:
            cfg.smartFont.value,cfg.smartAlpha.value=font,alpha
            assert 'Regular;%d'%round(compat.px(21)*int(font)/100) in env['smart_layout']()
        cfg.smartAlpha.value='40'
print('30 SmartCenter layouts and font limits, 11 dictionaries OK')
with tempfile.TemporaryDirectory() as work:
    if Path.cwd().as_posix().startswith('/mnt/d/'):
        assert os.path.abspath(work).startswith('/mnt/d/')
    cfg.loc=NS(value=work)
    root=Path(compat.cache())
    folder=root/'poster'
    folder.mkdir(parents=True)
    file=folder/'Der Test.jpg'
    file.write_bytes(b'old')
    key=(str(file),1,3,7,1,1)
    for payload in (b'old',b'new'):
        buf=io.BytesIO()
        compat.warm_picture(io.BytesIO(payload),buf,key)
        assert buf.getvalue()==b'old'
    data['stars']=['poster/Der Test.jpg']
    compat.smart_save(data)
    compat.remove_file(str(file))
    assert file.read_bytes()==b'old'
    sys.modules['test.speedy_xtraTitleHelper']=NS(correction=correction)
    sys.modules['test.speedy_xtraEventMain']=NS(_SETTINGS=list(vars(cfg)),_smart=cfg,save_settings=Mock())
    snapshot=env['settings_snapshot']
    snapshot(False)
    backup=root/'settings-9.0.json'
    assert 'secret' not in backup.read_text()
    cfg.smart90.value=''
    cfg.tmdbAPI.value='revised'
    snapshot(True)
    assert cfg.tmdbAPI.value=='revised' and compat.smart_options()==data
    image=Mock()
    image.open.return_value.__enter__=lambda self:NS(width=16,height=8,size=(16,8),load=lambda:None,verify=lambda:None,format='JPEG')
    image.open.return_value.__exit__=lambda *a:False
    image.DecompressionBombError=ValueError
    sys.modules['PIL']=NS(Image=image)
    before=compat.signature(str(file))
    temp=root/'preview.jpg'
    temp.write_bytes(b'new')
    assert not compat.replace_picture(str(file),str(temp),before)
    assert compat.picture_state(str(file))=='ok'
    assert compat.picture_state(str(root/'missing.jpg'))=='missing'
    data['stars']=[]
    compat.smart_save(data)
    file.write_bytes(b'changed')
    assert not compat.replace_picture(str(file),str(temp),before)
    assert compat.replace_picture(str(file),str(temp),compat.signature(str(file)))
    assert file.read_bytes()==b'new'
    with patch('time.time',return_value=time.time()+32*86400):
        total,free,size,plan=compat.storage_plan(str(root))
        assert total==size==3 and len(plan)==1 and free>0
        data['stars']=['poster/Der Test.jpg']
        compat.smart_save(data)
        assert compat.remove_unused(str(root),plan)==0
        data['stars']=[]
        compat.smart_save(data)
        assert compat.remove_unused(str(root),plan)==1 and backup.is_file()
    entered=threading.Event()
    release=threading.Event()
    def wait(*args):
        entered.set()
        release.wait(5)
        return True
    with patch.dict(save_artwork.__globals__,_save_picture=wait):
        t=threading.Thread(target=save_artwork,args=(None,'url',str(file)))
        t.start()
        assert entered.wait(1)
        try:assert not save_artwork(None,'url',str(file))
        finally:release.set();t.join()
    print('Cache hit, favourite and race guards, duplicate download, backup, credentials and selective cleanup OK')
node=next(n for n in ast.walk(ast.parse((p/'speedy_xtraEventDownload.py').read_text())) if isinstance(n,ast.FunctionDef) and n.name=='save')
exec(compile(ast.Module(body=[node],type_ignores=[]),'night','exec'))
job=NS(session=None,launched=False)
with patch('time.localtime',return_value=NS(tm_hour=6)):save(job)
assert job.launched
print('Night schedule stops at 06:00 OK')
