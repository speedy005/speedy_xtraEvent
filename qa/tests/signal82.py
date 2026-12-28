import sys,time,threading,runpy,types,ast,xml.etree.ElementTree as ET,subprocess,json
from unittest.mock import patch,MagicMock
from pathlib import Path as P
from types import SimpleNamespace as NS
root=P('../../usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent')
main=threading.current_thread()
def gui():assert threading.current_thread() is main
class Timer:
 def __init__(self):gui();self.callback=[];self.active=False
 def start(self,ms,once):gui();assert once;self.ms=ms;self.active=True
 def stop(self):gui();self.active=False
 def fire(self):
  assert self.active;self.active=False
  for f in self.callback[:]:f()
def loadpng(path):
 gui()
 data=P(path).read_bytes()
 for n in ('ONLINE','OFFLINE'):
  if data==P(n+'.png').read_bytes():return n
 raise AssertionError
sys.modules['enigma']=NS(eTimer=Timer,getDesktop=None,loadPNG=loadpng)
sys.modules['Components.config']=NS(config=MagicMock())
m=runpy.run_path(str(root/'compat.py'))
class Screen(dict):pass
w=Screen(int_statu=MagicMock());w.onShow=[];w.onHide=[];w.onClose=[]
icon=w['int_statu'];s=m['NetworkStatus'](w)
event=threading.Event();calls=[]
def connect(addr,timeout):
 assert threading.current_thread()!=main and timeout==2
 calls.append(addr);event.wait(2)
 if addr[0] not in allowed:raise OSError
 return MagicMock()
def drain():
 for i in range(120):
  if not s._speedy_task:return
  time.sleep(.005);s._speedy_task[0].fire()
 raise AssertionError('timeout')
with patch('socket.create_connection',side_effect=connect):
 allowed=['8.8.8.8']
 t=time.monotonic();s.start();s.start();assert time.monotonic()-t<.2
 assert not icon.instance.setPixmap.called
 event.set();drain()
 assert len(calls)==1 and s.timer.ms==30000
 assert icon.instance.setPixmap.call_args.args==('ONLINE',)
 allowed=[];s.timer.fire();drain()
 assert s.timer.ms==10000 and icon.instance.setPixmap.call_args.args==('OFFLINE',)
 allowed=['1.1.1.1'];s.timer.fire();drain()
 assert s.timer.ms==30000 and icon.instance.setPixmap.call_args.args==('ONLINE',)
 event.clear();s.timer.fire();w.onHide[0]();assert not s.timer.active and s._speedy_task is None
 event.set();w.onShow[0]();drain()
 assert icon.instance.setPixmap.call_count==4
 with patch.object(m['_network'],'submit',return_value=False):
  s.timer.fire();assert s.timer.ms==10000 and icon.instance.setPixmap.call_count==4
 event.clear();s.timer.fire();w.onClose[0]();event.set();time.sleep(.03)
 assert not s.timer.callback and not s._speedy_task and icon.instance.setPixmap.call_count==4
print('nonblocking, no duplicates, online/offline, fallback, hide/reopen, busy, close OK')
count=0
for p in sorted((root/'skins').glob('speedy_xtraEvent_*.xml')):
 xml=ET.fromstring(p.read_text().format('#3478c1','#001c202b','/usr'))
 def box(e):return [int(i) for attr in ['position','size'] for i in e.get(attr).split(',')]
 W,H=map(int,xml.get('size').split(','))
 widgets=[xml.find('widget[@'+key+']') for key in ['source="global.CurrentTime"','name="int_statu"','name="testver"']]
 c,i,v=map(box,widgets)
 assert v[0]+v[2]<c[0] and c[0]+c[2]<i[0] and i[0]+i[2]<W
 assert abs(i[1]+i[3]/2-v[1]-v[3]/2)<=1 and i[2]==i[3]
 font=int(widgets[2].get('font').split(';')[1])
 assert v[2]>2.5*font and v[3]>=1.6*font
 for lang in json.loads((root/'update.json').read_text()):
  for state in ['ONLINE','OFFLINE']:
   count+=1
print('header checks',count)
