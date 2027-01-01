exec(open('live82.py').read().split('with tempfile.TemporaryDirectory() as tmp:')[0])
import stat
from datetime import datetime,timedelta
from unittest.mock import Mock
def extract(file,names,env):
 t=ast.parse((root/file).read_bytes())
 t.body=[n for n in t.body if getattr(n,'name',None) in names]
 exec(compile(t,file,'exec'),env)
with tempfile.TemporaryDirectory() as tmp:
 cfg.plugins.speedy_xtraEvent.loc.value=tmp
 art=P(tmp)/m['NAME']
 for folder in ('poster','casts','banner','infos','empty'):(art/folder).mkdir(parents=True)
 for j in range(1200):(art/'poster'/('%d.jpg'%j)).write_bytes(b'x')
 (art/'poster'/'empty.jpg').touch()
 (art/'infos'/'one.json').write_bytes(b'{}')
 (art/'banner'/'broken.png').write_bytes(b'abc')
 (art/'poster'/'link').symlink_to(art)
 (art/'casts'/'one.PNG').write_bytes(b'x')
 def window(download):
  w=D()
  for k in 'infoposter infobackdrop infobanner infoinfos infologo infocasts downloadcount'.split():w[k]=Label('')
  return w,m['ImageStats'](w,'de',download)
 g=m['_count_images'].__globals__
 old=os.scandir
 wait=threading.Event()
 def fake(folder):
  if folder.endswith('/banner'):raise OSError(5,'USB error')
  if folder.endswith('/casts'):wait.wait(2)
  return old(folder)
 with patch('os.scandir',fake):
  w,s=window(False);s.show()
  for i in range(100):
   if s.cancelled.snapshot[0]>=1200:break
   time.sleep(.005)
  s.tick()
  assert w['art_total'].text=='1.201',w['art_total'].text
  a=s.pending
  s.close()
  other,d=window(True);d.show()
  assert d.pending is a
  wait.set();drain(d)
  assert d.data==1201 and other['downloadcount'].text=='1.202'
  assert d.cancelled.errors==1
  d.close()
 m['images_changed']()
 w,s=window(False);s.show();drain(s)
 assert w['art_total'].text=='1.202'
 assert s.counts['infos']==1
 s.close()
 with patch('os.scandir',side_effect=AssertionError('cache miss')):
  assert m['_scan_pages'](tmp,threading.Event())[0]==1202
 (art/'poster'/'new.jpg').write_bytes(b'x')
 assert m['_scan_pages'](tmp,threading.Event())[0]==1203
 print('USB I/O error isolation, tentative counts, shared scan across close, metadata, empty files, symlinks, warm cache, changes OK')
 plugin=dict(os=os,stat=stat,config=cfg,compat=NS(**m),eTimer=Timer,time=time,datetime=datetime,timedelta=timedelta,REQUEST=tmp+'/marker',download=Mock())
 extract('plugin.py',{'DownloadSchedule','request_download','session_start'},plugin)
 schedule=plugin['schedule']=plugin['DownloadSchedule']()
 settings=cfg.plugins.speedy_xtraEvent
 settings.onoff.value=True
 settings.timerHour.value=1
 settings.timerClock.value=(2,0)
 create=plugin['download'].speedy_xtraEventDownloads
 create.return_value.launched=True
 for mode in ('-1','Clock','Period'):
  settings.timerMod.value=mode
  schedule.timer.stop()
  schedule.resume()
  assert schedule.timer.active==(mode!='-1')
  plugin['request_download']()
  schedule.resume()
  assert schedule.timer.ms==30000 and not os.path.exists(plugin['REQUEST'])
  create.reset_mock()
  create.return_value.launched=False
  schedule.timer.fire()
  assert schedule.timer.ms==30000
  create.return_value.launched=True
  schedule.timer.fire()
  assert create.call_count==2 and create.call_args.args==(None,)
  assert schedule.timer.active==(mode!='-1')
  if mode=='Period':assert schedule.timer.ms==3600000
  if mode=='Clock':assert 0<schedule.timer.ms<=86400000
  plugin['session_start'](1)
  assert not schedule.timer.active
 print('GUI restart marker, timer off/Clock/Period, no EPG retry, one-shot consumption, normal reschedule OK')
# Execute the actual background constructor and EPG path. Never hit a provider.
sys.modules['NavigationInstance']=NS(instance=Mock())
sys.modules['NavigationInstance'].instance.getCurrentlyPlayingServiceReference.return_value.toString.return_value='1:0:1:100:0:0:0:0:0:0:'
cfg.plugins.speedy_xtraEvent.searchMOD.value='14'
cfg.plugins.speedy_xtraEvent.searchNUMBER.value=10
lock=threading.Lock()
received=[]
def download_events(job):received.append((job.titles,job.year,threading.current_thread()!=main))
g=dict(Screen=dict,time=time,threading=threading,_download_lock=lock,logout=lambda **kw:None,lang='de',
       config=cfg,epgcache=Mock(),re=__import__('re'),lng=NS(get=lambda lang,k:k),
       _sxe=NS(**m),clean_search_title=lambda title:title,should_skip_event=lambda title:False)
helper=ast.parse((root/"speedy_xtraTitleHelper.py").read_bytes())
exec(compile(ast.Module(body=[n for n in helper.body if getattr(n,"name","")in ("epg_year","epg_ids")],type_ignores=[]),"year","exec"),g)
g['epgcache'].lookupEvent.return_value=[(0,0,0,0,'Title (2020)')]*2
cls=next(n for n in ast.parse((root/'speedy_xtraEventDownload.py').read_bytes()).body if isinstance(n,ast.ClassDef))
cls.body=[n for n in cls.body if getattr(n,'name',None) in ('__init__','save','currentChEpgs','_launch','downloadEvents','_enqueue_ui_call')]
exec(compile(ast.Module(body=[cls],type_ignores=[]),'background','exec'),g)
C=g[cls.name]
C._download_events=download_events
obj=C(None)
obj.save()
for i in range(100):
 if not lock.locked():break
 time.sleep(.005)
assert obj.launched and received==[(['Title (2020)'],['2020'],True)] and not lock.locked()
print('Real headless constructor, EPG, title deduplication, thread and completion OK')
