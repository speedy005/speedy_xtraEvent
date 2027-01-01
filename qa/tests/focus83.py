exec(open('dialogs83.py').read().split('count=0')[0])
class Surface:
 def setBackgroundColor(self,value):self.pending=value
 def invalidate(self):self.visible=self.pending
sys.modules['skin']=NS(parseColor=lambda c:c)
G['ActionMap']=lambda contexts,actions,priority:actions
total=0
for width in (1280,1920,2560):
 m['px'].__globals__['getDesktop']=lambda i:NS(size=lambda:NS(width=lambda:width))
 for style in ('skin_1','skin_2','neon','cinema','fjord','jade','ruby','solar','iris','graphite'):
  cfg.plugins.speedy_xtraEvent.skinSelect.value=style
  bg,accent,sel=m['palette']()
  for lang,t in json.loads((root/'update.json').read_text()).items():
   sys.modules['test.speedy_xtraEventMain']=NS(lang=lang)
   C=G['SpeedyXtraMessage']
   for d in [C(None,t['restart_once'],C.TYPE_YESNO),C(None,t['install'])]+[G['SpeedyXtraChoice'](None,list=[(str(i),i) for i in range(n)]) for n in (3,4,5)]:
    n=len(d.rows)
    expected=int(n==2)
    for w in ET.fromstring(d.skin).findall('widget'):
     key=w.get('name',w.get('source'))
     if key.startswith(('number','row')):
      assert w.get('backgroundColor')==bg
      d[key].instance=Surface()
    for key in ['show']+['up']*6+['down']*7+['right','left','show']:
     if key=='show':
      for fn in d.onShow:fn()
     else:
      expected=(expected+(1 if key in ('down','right') else -1))%n
      d['actions'][key]()
     for i in range(n):
      assert d['number%d'%i].text.startswith('>')==(i==expected)
      for prefix in ('number','row'):
       assert d[prefix+str(i)].instance.visible==(sel if i==expected else bg)
     total+=1
print(total,'focus states verified')
lists=0
for f in (root/'skins').glob('*.xml'):
 for w in ET.parse(f).iter('widget'):
  if w.get('name') in ('config','list'):
   assert w.get('backgroundColorSelected') and w.get('backgroundColorSelected')!=w.get('backgroundColor')
   lists+=1
assert lists==72,lists
tree=ast.parse((root/'speedy_xtraSelectionList.py').read_text())
tree.body=[x for x in tree.body if isinstance(x,ast.ClassDef)]
class MenuList:
 def getSelectedIndex(self):return self.current
 def setList(self,rows):self.current=0
 def moveToIndex(self,i):self.current=i
def speedy_xtraSelectionEntryComponent(*args):return [args]
exec(compile(tree,'list','exec'))
l=speedy_xtraSelectionList.__new__(speedy_xtraSelectionList)
l.list=[[(str(i),1,i,False)] for i in range(10)]
l.current=7
l.toggleSelection()
assert l.current==7 and l.list[7][0][-1]
l.toggleAllSelection()
assert l.current==7 and not l.list[7][0][-1]
print(lists,'native list styles, bouquet cursor OK')
