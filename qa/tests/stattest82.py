exec(open('signal82.py').read().split('class Screen')[0].replace('assert once;', 'self.once=once;'))
import tempfile,os
cfg=m['config']
class Label:
 def __init__(self,value):self.setText(value)
 def setText(self,v):gui();self.text=v
class Window(dict):
 def __init__(self):
  self.onLayoutFinish=[];self.onClose=[];self.onShow=[];self.onHide=[];self.session=MagicMock()
  self['info']=Label('')
sys.modules['Components.Label']=NS(Label=Label)
sys.modules['Screens.MessageBox']=NS(MessageBox=NS(TYPE_YESNO=1))
def drain(s):
 for i in range(int(os.environ.get("SXE_POLL_LIMIT","500"))):
  if getattr(s,'pending',None) is not None:
   time.sleep(.005);s.tick();continue
  if not getattr(s,'_speedy_task',None):return
  time.sleep(.005);s._speedy_task[0].fire()
 raise RuntimeError('timeout')
def image(path):path.write_bytes(P('ONLINE.png').read_bytes())
