from pathlib import Path as P
import ast,sys,types,threading,functools,collections,xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import MagicMock
from types import SimpleNamespace as NS
rel='usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent'
for p in Path('../..').rglob('*.py'):compile(p.read_bytes(),str(p),'exec')
xml=list(Path('../..').rglob('*.xml'))
assert len(xml)==99 and all(not list(ET.parse(p).iter('applet')) for p in xml)
def functions(p,names,env):
 t=ast.parse(p.read_bytes())
 a=[n for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name in names]
 assert len(a)==len(names),(p,names)
 exec(compile(ast.Module(body=a,type_ignores=[]),str(p),'exec'),env)
def method(name):
 def fn(self,*a,**kw):self.events.append(name)
 return fn
def run(branch,tree):
 root=Path(tree)/rel
 se={'GUIComponent':type('GUIComponent',(),{})}
 functions(Path(branch+'-Screen.py'),['createGUIScreen'],se)
 class E(dict):
  def __init__(self,session):
   self.onShow=[];self.onHide=[];self.onLayoutFinish=[];self.onClose=[];self._speedy_timers=[];self._speedy_task=None;self._preview_job=None;self.events=[];self.stacks=[];self.renderer=[];self.additionalWidgets=[];self.screenImage=None
  def close(self):pass
  def setTitle(self,*a):pass
  def __getattr__(self,key):return MagicMock()
  createGUIScreen=se['createGUIScreen']
 class Config:
  def __init__(self,*a,**k):
   self['config']=MagicMock()
   self.onLayoutFinish.append(self.disableNativeActionMaps)
  disableNativeActionMaps=method('config')
 sys.modules['Screens.Screen']=NS(Screen=E)
 screen=E
 class Timer:
  def __init__(self):self.callback=[];self.starts=[];self.stopped=False
  def start(self,*args):self.starts.append(args)
  def stop(self):self.stopped=True
 sys.modules['enigma']=NS(eTimer=Timer)
 cfg=MagicMock()
 cfg.plugins.speedy_xtraEvent.skinSelectColor.value='#3478c1'
 import runpy; sys.modules['testrelease.online_update']=types.ModuleType('online_update')
 sys.modules['testrelease.online_update'].installed=runpy.run_path(str(root/'online_update.py'))['installed']
 compat={'__package__':'testrelease','threading':threading,'OrderedDict':collections.OrderedDict,'config':cfg,'getDesktop':lambda i:NS(size=lambda:NS(width=lambda:width))}
 functions(root/'compat.py',['clock_widget','clock_style','designer','theme','palette','placeholder','layout','tier','px','async_messages','send_ui','bind_timer','_connect','_disconnect','stop_timers','cancel_task'],compat)
 compat['placeholder'].__globals__['resource']=lambda f:str(root/f)
 sys.modules["Components.config"]=NS(config=cfg)
 sys.modules["Components.Label"]=NS(Label=MagicMock())
 sys.modules["enigma"].getDesktop=compat['getDesktop']
 real=runpy.run_path(str(root/'compat.py'))
 compat['style_widgets']=real['style_widgets']
 real['ImageStats'].tick.__globals__['_inventory']=MagicMock()
 helper=NS(**compat,cache=MagicMock(),captions=real["captions"],NetworkStatus=real['NetworkStatus'],ImageStats=real['ImageStats'],MAIN_THREAD=threading.current_thread(),ROOT=str(root))
 classes={}
 for fn in ('speedy_xtraEventMain.py','speedy_xtraEventDownload.py'):
  for cls in ast.parse((root/fn).read_bytes()).body:
   if not isinstance(cls,ast.ClassDef) or cls.name=="_MaskedKey":continue
   env={'lang':'de','Screen':screen,'ConfigListScreen':Config,'config':cfg,'eTimer':Timer,'threading':threading,'deque':collections.deque,'_sxe':helper,'version':'test','_':str}
   init=next(n for n in cls.body if getattr(n,'name',None)=='__init__')
   for node in ast.walk(init):
    if isinstance(node,ast.Name) and node.id not in ('str','Exception'):env.setdefault(node.id,MagicMock())
   exec(compile(ast.Module(body=[init],type_ignores=[]),fn,'exec'),env)
   attrs={'__init__':env['__init__']}
   for m in cls.body:
    if isinstance(m,ast.FunctionDef) and m.name!='__init__':attrs[m.name]=method(m.name)
   classes[cls.name]=(type(cls.name,tuple(env[b.id] for b in cls.bases),attrs),env)
 assert len(classes)==4
 plug={'main_screen':NS(speedy_xtraEvent=classes['speedy_xtraEvent'][0])}
 functions(root/'plugin.py',['main'],plug)
 opened=[];plug['main'](NS(open=opened.append));assert opened==[plug['main_screen'].speedy_xtraEvent]
 tested=0;bad=0
 for trans in ['', 'Transparent']:
  skins={'_config':cfg,'_compat':helper}
  functions(root/'skins'/('speedy_xtraSkins'+trans+'.py'),['_read','screen_xml'],skins)
  for width in (1280,1920,2560):
   for style in ('skin_1','skin_2','neon','cinema','fjord','jade','ruby','solar','iris','graphite'):
    cfg.plugins.speedy_xtraEvent.skinSelect.value=style
    for name,(C,env) in classes.items():
     env['_sxe_skins']=NS(**skins)
     obj=C(MagicMock());assert ET.fromstring(obj.skin).tag=='screen'
     if tree!='orig79':assert ET.fromstring(obj.skin).get('title')=='speedy_xtraEvent 9.3'
     receive = name in ('speedy_xtraEventManualSearch','speedy_xtraEventDownloads')
     obj.events.clear()
     try:obj.createGUIScreen(None,None)
     except TypeError as exc:
      assert tree=='orig79' and 'exec() arg 1' in str(exc)
      hook=exc.__traceback__.tb_next.tb_frame.f_locals['method']
      assert type(hook) is types.FunctionType and hook.__qualname__.endswith('async_messages.<locals>.start')
      assert exc.__traceback__.tb_next.tb_lineno==384
      if bad==0:print(branch,tree,384,type(hook),hook.__qualname__,str(exc))
      bad+=1;tested+=1;continue
     expected={'speedy_xtraEvent':['config','speedy_xtraList','intCheck'],'speedy_xtraEventManualSearch':['config','msList','intCheck'],'speedy_xtraEventDownloads':['refresh_elapsed','showFilm','intCheck'],'speedy_xtraEventBouquets':[]}[name]
     assert obj.events==expected,(obj.events,expected)
     if name=='speedy_xtraEvent':
      assert obj._art_stats.visible and obj._art_stats.revision
      assert set(n.get('name') for n in ET.fromstring(obj.skin).findall('widget') if n.get('name','').startswith('art_'))==set(n for n in obj if n.startswith('art_'))
      assert real['ImageStats'].tick.__globals__['_inventory'].submit.called
     assert all(type(h)==types.MethodType for h in obj.onLayoutFinish)
     if name!='speedy_xtraEventBouquets':
      timer=obj._speedy_timers[0][0]
      assert timer.starts==([(100,False)] if receive else [])
      if receive:
       obj.receive=obj.events.append
       helper.send_ui(obj,'receive','ok')
       timer.callback[0]()
       assert obj.events[-1]=='ok'
      obj.events.clear()
      obj.onLayoutFinish.append(compile('self.events.append("applet")','skin applet','exec'))
      obj.createGUIScreen(None,None,updateonly=True)
      assert obj.events==[k for k in expected if k!="refresh_elapsed"]+['applet']
      [f() for f in obj.onClose]
      assert timer.stopped and not timer.callback and obj._speedy_mail is None
     tested+=1
 assert tested==240 and bad==(36 if tree=='orig79' else 0)
 import runpy,json,queue
 engine=NS(**runpy.run_path(str(root/'online_update.py')))
 assert engine.installed()==('7.9' if tree=='orig79' else '9.3')
 assert len(engine._local())==179
 ui={'compat':helper,'getDesktop':compat['getDesktop'],'engine':engine,'eTimer':Timer,'sys':sys,'json':json,'Queue':queue.Queue,'Screen':E,'Label':MagicMock(),'ScrollLabel':MagicMock(),'ActionMap':MagicMock()}
 functions(root/'update_ui.py',['layout','text','__init__'],ui)
 UI=type('SpeedyUpdate',(E,),{'__init__':ui['__init__'],'check':method('check')})
 up=0
 for width in (1280,1920,2560):
  for style in ('skin_1','skin_2','neon','cinema','fjord','jade','ruby','solar','iris','graphite'):
   cfg.plugins.speedy_xtraEvent.skinSelect.value=style
   for language in json.loads((root/'update.json').read_text()):
    item=UI(MagicMock(),language);ET.fromstring(item.skin);item.createGUIScreen(None,None);assert item.events==['check'];up+=1
 print(branch,tree,'skins',tested,'failed',bad,'update screen',up,'updater integrity OK')
for branch in ('8.0','8.0-next','master'):
 for tree in ('../..',):run(branch,tree)
