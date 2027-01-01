"""Exercise the actual restart screen and Enigma2 callbacks with simulated widgets."""
exec(open('dialogs83.py').read().split('count=0')[0])
from metrics import ImageFont
from queue import Queue,Empty
import re
class Surface:
 def setBackgroundColor(self,value): self.pending=value
 def invalidate(self): self.visible=self.pending
sys.modules['skin']=NS(parseColor=lambda c:c)
sys.modules['Screens.Standby']=NS(TryQuitMainloop=object())
G['ActionMap']=lambda contexts,actions,priority:actions
screen=G['SpeedyRestart']
G=dict(G)
tree=ast.parse((root/'update_ui.py').read_text())
tree.body=[node for node in tree.body if isinstance(node,(ast.ClassDef,ast.FunctionDef))]
G.update(SpeedyRestart=screen,sys=sys,Queue=Queue,Empty=Empty,re=re,engine=NS(
 number=lambda v:tuple(map(int,v.split('.'))),installed=lambda:'9.1'))
exec(compile(tree,'update_ui.py','exec'),G)
def outcome(labels,action='install',result='9.1',error=None):
 obj=G['SpeedyUpdate'].__new__(G['SpeedyUpdate'])
 Window.__init__(obj)
 for name in ('status','go','back','notes','versions'):obj[name]=Label('')
 obj.queue=Queue()
 obj.queue.put((action,result,error))
 obj.busy=True
 obj.closed=obj.done=obj.pending=False
 obj.t=labels
 obj.completed_version=None
 obj.current='9.0'
 obj.release={'version':'9.1'}
 obj.poll()
 return obj
total=0
for width in (1280,1920,2560):
 m['px'].__globals__['getDesktop']=lambda i:NS(size=lambda:NS(width=lambda:width))
 for style in ('skin_1','skin_2','neon','cinema','fjord','jade','ruby','solar','iris','graphite'):
  cfg.plugins.speedy_xtraEvent.skinSelect.value=style
  bg,accent,sel=m['palette']()
  for lang,t in json.loads((root/'update.json').read_text()).items():
   obj=outcome(t)
   cb,cls,labels,old,new=obj.session.openWithCallback.call_args.args
   assert cls is screen and old=='9.0' and new=='9.1'
   assert obj['status'].text==t['update_success'] and obj.pending
   d=cls(None,labels,old,new)
   tree=ET.fromstring(d.skin)
   w,h=map(int,tree.get('size').split(','))
   assert w<width and h<width*9//16 and tree.get('backgroundColor')==bg
   assert old in d['heading'].text and new in d['heading'].text
   assert d['question'].text==t['restart_question'] and d['success'].text==t['update_success']
   assert [d['row%d'%i].text for i in range(2)]==t['confirm']
   rects=[]
   for node in tree.findall('widget'):
    key=node.get('name')
    x,y=map(int,node.get('position').split(','))
    a,b=map(int,node.get('size').split(','))
    assert x+a<=w and y+b<=h
    assert all(x+a<=u or u+c<=x or y+b<=v or v+z<=y for u,v,c,z in rects)
    rects.append((x,y,a,b))
    font=ImageFont.truetype('',int(node.get('font').split(';')[1]))
    _,_,tw,th=font.getbbox(d[key].text if key else '88:88:88')
    assert tw<=a and th<=b,(key,lang,tw,a)
    if key:d[key].instance=Surface()
   for key,i in [('show',1),('down',0),('left',1),('up',0),('right',1)]:
    if key=='show':d.paint()
    else:d['actions'][key]()
    assert d.index==i
    for j in (0,1):
     assert d['number%d'%j].text.startswith('>')==(i==j)
     for prefix in ('number','row'):
      assert d[prefix+str(j)].instance.visible==(sel if i==j else bg)
   d['actions']['ok']()
   assert d.result is False
   cb(d.result)
   assert not obj.pending and not obj.session.open.called
   obj.green()
   assert obj.session.openWithCallback.call_count==2
   cb=obj.session.openWithCallback.call_args.args[0]
   d=cls(None,labels,old,new)
   d['actions']['up']();d['actions']['ok']()
   assert d.result is True
   cb(True);cb(True)
   obj.session.open.assert_called_once_with(sys.modules['Screens.Standby'].TryQuitMainloop,3)
   for err in ('checksum','restored','recovery','offline','invalid','local_hash'):
    failed=outcome(t,result=None,error=err)
    assert failed['status'].text==t[err] and not failed.completed_version
    assert not failed.session.open.called and not failed.session.openWithCallback.called
   for action,value in [('rollbackAsk','8.5'),('install','9.0')]:
    failed=outcome(t,action,value)
    assert not failed.session.openWithCallback.called and not failed.session.open.called
   total+=1
assert total==330
print(total,'restart dialogs: versions, text fit, focus, No, reopen, Yes once, error and rollback suppression OK')
