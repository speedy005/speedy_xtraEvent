"""Simulate Enigma2 menu providers and persistence using the actual 9.1 functions."""
import ast, json, os, sys, tempfile, zipfile
from pathlib import Path
from unittest.mock import Mock, MagicMock
from types import SimpleNamespace as NS

p=next(Path('usr').rglob('speedy_xtraEventMain.py')).parent
messages=json.loads((p/'update.json').read_text())
assert len(messages)==11 and all(t['main_menu'] and t['main_menu_help'] for t in messages.values())
assert messages['de']['main_menu']=='Im Enigma2-Hauptmenü anzeigen'
main=ast.parse((p/'speedy_xtraEventMain.py').read_bytes())
plugin=ast.parse((p/'plugin.py').read_bytes())
dialog=ast.parse((p/'dialogs.py').read_bytes())
def code(nodes,env):
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'9.1','exec'),env)

class Element:
    def __init__(self,default=False):
        self.value=default
        self.saved=None
    def save(self):
        self.saved=self.value
class Descriptor:
    WHERE_SESSIONSTART=0
    WHERE_PLUGINMENU=3
    def __init__(self,**kw):
        if legacy and 'internal' in kw:
            raise TypeError('legacy')
        self.__dict__.update(kw)
    def __call__(self,*args,**kw):
        return self.fnc(*args,**kw)
class Registry:
    def __init__(self):
        self.rows=[]
    def addPlugin(self,d):
        self.rows.append(d)
    def getPlugins(self,key):
        return [r for r in self.rows if r.where==key]
    def entries(self,menu):
        return [entry for d in self.getPlugins(Descriptor.WHERE_MENU) for entry in d(menu)]
class Options(dict):
    _speedy_mail=True
    def help(self):pass

api=NS(diagnose=Mock())
cfg=NS()
env=dict(_smart=cfg,config=NS(plugins=NS(speedy_xtraEvent=cfg)),configfile=Mock(),
    PluginDescriptor=Descriptor,ConfigYesNo=Element,__package__='test91',_sxe=api,compat=api,
    main_screen=NS(version='9.1',speedy_xtraEvent=object()),session_start=Mock(),
    logout=Mock(),lng=NS(get=lambda lang,k:k),getConfigListEntry=lambda *a:a,_=str,lang='de')
code([n for n in main.body if (isinstance(n,ast.FunctionDef) and n.name in
    ('_register_main_menu','_main_menu_entries','_open_main_menu','save_settings')) or
    (isinstance(n,ast.Assign) and ast.unparse(n.targets[0]) in ('_smart.showMainMenu','_SETTINGS'))],env)
code([n for n in plugin.body if getattr(n,'name','') in ('Plugins','main')],env)
code([n for n in dialog.body if getattr(n,'name','')=='settings_snapshot'],env)
code([n for n in ast.walk(main) if getattr(n,'name','')=='speedy_xtraList'],env)
assert cfg.showMainMenu.value is False and 'showMainMenu' in env['_SETTINGS']
for key in env['_SETTINGS']:
    if key!='showMainMenu':setattr(cfg,key,Element(''))
sys.modules['test91.plugin']=NS(main=env['main'])
sys.modules['test91.speedy_xtraEventMain']=NS(_SETTINGS=env['_SETTINGS'],_smart=cfg,save_settings=env['save_settings'])
sys.modules['test91.speedy_xtraTitleHelper']=NS(correction=Mock())
for family,where,legacy in [('openATV',5,False),('OpenPLi',4,False),('legacy',4,True)]:
    Descriptor.WHERE_MENU=where
    registry=Registry()
    sys.modules['Components.PluginComponent']=NS(plugins=registry)
    env['_register_main_menu']()
    for item in env['Plugins']():registry.addPlugin(item)
    for value in (False,True,True,False):
        cfg.showMainMenu.value=value
        env['save_settings']()
        assert cfg.showMainMenu.saved is value and cfg.showMainMenu.save_forced
        cfg.showMainMenu=Element(cfg.showMainMenu.saved)
        assert not registry.entries('setup') and not registry.entries('settings')
        assert len(registry.getPlugins(where))==1 and registry.getPlugins(where)[0].internal
        assert len(registry.getPlugins(Descriptor.WHERE_PLUGINMENU))==1
        assert len(registry.getPlugins(Descriptor.WHERE_SESSIONSTART))==1
        rows=registry.entries('mainmenu')
        assert len(rows)==int(value)
        session=Mock()
        if value:
            title,launch,key,weight=rows[0]
            assert title=='speedy_xtraEvent' and key=='speedy_xtraevent' and weight==50
            launch(session)
            session.open.assert_called_once_with(env['main_screen'].speedy_xtraEvent)
            session.reset_mock()
        registry.getPlugins(Descriptor.WHERE_PLUGINMENU)[0](session=session)
        session.open.assert_called_once_with(env['main_screen'].speedy_xtraEvent)
    print(family,'No/Yes, duplicate prevention, main menu, plugin browser and persistence OK')
assert not api.diagnose.called
del Descriptor.WHERE_MENU
env['_register_main_menu']()
assert api.diagnose.called and len(env['Plugins']())==2
Descriptor.WHERE_MENU=4
for lang,t in messages.items():
    screen=Options(config=MagicMock())
    screen['config'].list=[]
    screen._art_stats=NS(text=t)
    cfg.onoff.value=False
    env['speedy_xtraList'](screen)
    assert screen['config'].list[1]==(t['main_menu'],cfg.showMainMenu,t['main_menu_help'])
with tempfile.TemporaryDirectory() as folder:
    api.storage_ready=lambda:True
    api.cache=lambda:folder
    api.checked=lambda path:path
    api.save_json=lambda path,value:Path(path).write_text(json.dumps(value))
    path=Path(folder)/'settings-9.0.json'
    cfg.posterOutput.value='275x385'
    cfg.bannerOutput.value='920x220'
    sizes={}
    for key in ('posterOutput','bannerOutput','TMDBpostersize','TVDBpostersize','imdb_Poster_size','FANART_Poster_Resize','TVDB_Banner_Size','FANART_Banner_Size'):
        sizes[key]='920x220' if 'banner' in key.lower() else '275x385'
        getattr(cfg,key).value=sizes[key]
    cfg.timerClock.value=[3,15]
    cfg.showMainMenu.value=True
    env['settings_snapshot'](False)
    data=json.loads(path.read_text())
    assert data['showMainMenu'] and 'tmdbAPI' not in data
    cfg.showMainMenu.value=False
    for key in sizes:getattr(cfg,key).value=''
    env['settings_snapshot'](True)
    assert all(getattr(cfg,key).value==val for key,val in sizes.items())
    assert cfg.showMainMenu.value is True
    del data['showMainMenu'],data['posterOutput'],data['bannerOutput']
    path.write_text(json.dumps(data))
    for value in (True,False):
        cfg.showMainMenu.value=value
        env['settings_snapshot'](True)
        assert cfg.showMainMenu.value is value
    data['showMainMenu']='yes'
    path.write_text(json.dumps(data))
    try:env['settings_snapshot'](True)
    except ValueError:pass
    else:raise AssertionError('unsafe type')
with zipfile.ZipFile('qa/speedy_xtraEvent-9.1-FULL.zip') as archive:
    for key in ('plugin.py','online_update.py'):
        assert archive.read((p/key).as_posix())==(p/key).read_bytes()
print('Missing menu API fallback, 11 settings labels, old and 9.2 snapshots, invalid data and protected files OK')
