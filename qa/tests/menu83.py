exec(open('dialogs83.py').read().split('count=0')[0])
import configparser,stat
from datetime import datetime,timedelta
lng=configparser.ConfigParser(interpolation=None)
lng.read(root/'speedy_xtraEvent.languages',encoding='utf8')
u=json.loads((root/'update.json').read_bytes())
Choice=G['SpeedyXtraChoice']
Notice=G['SpeedyXtraMessage']
assert Choice.__name__!='ChoiceBox' and Notice.__name__!='MessageBox'
def methods(kind,allow,env):
 t=ast.parse((root/'speedy_xtraEventMain.py').read_bytes())
 c=next(n for n in t.body if getattr(n,'name',None)==kind)
 c.body=[n for n in c.body if getattr(n,'name',None) in allow]
 c.bases=[ast.Name(id='dict',ctx=ast.Load())]
 exec(compile(ast.fix_missing_locations(ast.Module(body=[c],type_ignores=[])),kind,'exec'),env)
 return env[kind]
with tempfile.TemporaryDirectory() as tmp:
 cfg.plugins.speedy_xtraEvent.loc.value=tmp
 cfg.plugins.speedy_xtraEvent.onoff.value=True
 cfg.plugins.speedy_xtraEvent.timerMod.value='-1'
 path=P(tmp)/m['NAME'];path.mkdir()
 (path/'bqts').write_text('1:0:1:test\n')
 code=ast.parse((root/'plugin.py').read_bytes())
 code.body=[n for n in code.body if getattr(n,'name',None) in ('cancel_request','request_download','DownloadSchedule','session_start')]
 pg=dict(stat=stat,time=time,os=os,config=cfg,compat=NS(**m),eTimer=Timer,REQUEST=tmp+'/marker',datetime=datetime,timedelta=timedelta,download=MagicMock())
 exec(compile(code,'plugin','exec'),pg)
 schedule=pg['schedule']=pg['DownloadSchedule']()
 package=types.ModuleType('test');package.plugin=NS(**pg)
 package.speedy_xtraEventDownload=NS(speedy_xtraEventDownloads=object())
 sys.modules['test']=package;sys.modules['test.plugin']=package.plugin
 env=dict(__package__='test',os=os,config=cfg,_sxe=NS(**m),lng=lng,logout=MagicMock(),save_settings=MagicMock(),TryQuitMainloop=object(),ChoiceBox=Choice,MessageBox=Notice)
 B=methods('speedy_xtraEventBouquets',('bqtinchannelsold','menuCallback','withPluginDownload','withTimerDownload','restart'),env)
 Main=methods('speedy_xtraEvent',('exit',),env)
 env['_sxe_skins']=MagicMock();env['_sxe'].reload_module=MagicMock()
 b=B();b.session=MagicMock()
 for style in ('skin_1','skin_2','neon','cinema','fjord','jade','ruby','solar','iris','graphite'):
  cfg.plugins.speedy_xtraEvent.skinSelect.value=style
  for width in (1280,1920,2560):
   m['px'].__globals__['getDesktop']=lambda i:NS(size=lambda:NS(width=lambda:width))
   for lang in u:
    env['lang']=lang
    sys.modules['test.speedy_xtraEventMain']=NS(lang=lang)
    b.bqtinchannelsold()
    args,opts=b.session.openWithCallback.call_args
    callback,cls=args
    expected=[lng[lang][k] for k in ('53','54','35')]
    if lang=='de':assert expected==['Plugin-Download','Timer-Download','Zurück']
    for i in (0,2,1):
     d=cls(None,**opts);d.onLayoutFinish[0]()
     assert d.skinName=='SpeedyXtraDialog83'
     xml=ET.fromstring(d.skin)
     assert [d['row%d'%j].text for j in range(3)]==expected and all(expected)
     assert len({w.get('position') for w in xml.findall('widget')})==8
     d.choose(i);b.session.reset_mock();callback(d.result)
     if i==0:b.session.open.assert_called_once_with(package.speedy_xtraEventDownload.speedy_xtraEventDownloads)
     if i==2:assert not b.session.mock_calls
    answer,C,text,kind=b.session.openWithCallback.call_args.args
    assert C==Notice and text==u[lang]['restart_once']
    answer(False);assert not os.path.exists(pg['REQUEST'])
    answer(True)
    cancel,quit_class,reason=b.session.openWithCallback.call_args.args
    assert reason==3 and quit_class==env['TryQuitMainloop'] and os.path.exists(pg['REQUEST'])
    cancel(False);assert not os.path.exists(pg['REQUEST'])
 answer(True)
 pg['session_start'](0)
 pg['session_start'](0)
 assert schedule.once and schedule.timer.ms==30000
 screen=Main();screen.close=MagicMock();screen.exit()
 assert schedule.once and schedule.timer.active
 schedule.timer.fire()
 assert not schedule.once and not schedule.timer.active
 pg['download'].speedy_xtraEventDownloads.assert_called_once_with(None)
print('330 download menus with real handlers, GUI restart request/cancellation, plugin exit during delayed start, one background start OK')
