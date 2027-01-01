exec(open('stattest82.py').read().split('with tempfile.TemporaryDirectory()')[0])
class Screen(Window):
 def __init__(self,session):
  Window.__init__(self)
 def close(self,x):
  self.result=x
  for fn in self.onClose:fn()
class Widget(Label):
 def show(self):self.visible=True
 def hide(self):self.visible=False
tree=ast.parse((root/'dialogs.py').read_text())
tree.body=[node for node in tree.body if isinstance(node,(ast.ClassDef,ast.FunctionDef))]
G=dict(Screen=Screen,Label=Widget,ScrollLabel=Widget,ActionMap=MagicMock(),compat=NS(**m),eTimer=Timer,__package__='test')
exec(compile(tree,'dialogs.py','exec'),G)
count=0
for width in (1280,1920,2560):
 m['px'].__globals__['getDesktop']=lambda i:NS(size=lambda:NS(width=lambda:width))
 for style in ('skin_1','skin_2','neon','cinema','fjord','jade','ruby','solar','iris','graphite'):
  cfg.plugins.speedy_xtraEvent.skinSelect.value=style
  for lang,t in json.loads((root/'update.json').read_text()).items():
   sys.modules['test.speedy_xtraEventMain']=NS(lang=lang)
   C=G['SpeedyXtraMessage']
   for key in ('restart_download','restart_once','art_broken','art_clear','install','rollbackAsk'):
    d=C(None,t[key],C.TYPE_YESNO,timeout=20)
    xml=ET.fromstring(d.skin)
    assert int(xml.get('size').split(',')[0])<width
    d.paint()
    assert d['number1'].text=='> 2' and d['row1'].text==t['confirm'][1]
    d.up();d.select()
    assert d.result is True and not d.timeout_timer.callback
    d=C(None,t[key],C.TYPE_YESNO,timeout=20)
    d.timeout_timer.fire()
    assert d.result is False
    count+=1
   menu=G['SpeedyXtraChoice'](None,list=[('a',1),('b',2)])
   menu.down();menu.select();assert menu.result==('b',2)
print(count,'confirmation dialogs, navigation, cancel on timeout and all menu styles OK')
