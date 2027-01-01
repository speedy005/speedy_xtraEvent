from pathlib import Path as P
import xml.etree.ElementTree as ET,json,ast,re
from metrics import ImageFont
root=P('../../usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent')
for p in P('../../usr').rglob('*.py'):compile(p.read_bytes(),str(p),'exec')
u=json.loads((root/'update.json').read_text())
colors=re.findall(r'\("(#[\da-fA-F]{6})",',(root/'speedy_xtraEventMain.py').read_text())[:10]
assert len(colors)==10 and len(u)==11
import configparser
lng=configparser.ConfigParser(interpolation=None)
lng.read(root/'speedy_xtraEvent.languages',encoding='utf8')
bad=set()
for p in sorted((root/'skins').glob('*.xml')):
 for col in colors:xml=ET.fromstring(p.read_text().format(col,'#001c202b','/usr'))
 W,H=map(int,xml.get('size').split(','))
 widgets={}
 for e in xml.findall('widget'):
  x,y=map(int,e.get('position').split(','));w,h=map(int,e.get('size').split(','))
  name=e.get('name',e.get('source'))
  assert x>=0 and y>=0 and x+w<=W and y+h<=H,(p,name)
  for key,(a,b,c,d,_) in widgets.items():
   if max(a,x)<min(a+c,x+w) and max(b,y)<min(b+d,y+h):bad.add((xml.get('name'),key,name))
  widgets[name]=(x,y,w,h,e)
 def fit(k,v):
  x,y,w,h,e=widgets[k]
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',int(e.get('font').split(';')[1]))
  a,b,c,d=font.getbbox(v)
  if c-a>w or d-b>h:bad.add((xml.get('name'),k,v))
 for lang,t in u.items():
  if 'inventory_note' in widgets:
   for token in ('images_note','files_note','counting','incomplete','art_error'):fit('inventory_note',t[token])
  if 'art_title' in widgets:
   for j,key in enumerate(('red','green','yellow','blue')):
    fit('key_'+key,[t['actions'][0],lng[lang]['40'],t['backup'],lng[lang]['18']][j])
   for v in t['columns'][:6]:fit('art_name0',v)
   fit('art_total','99.999.999')
  if 'Bouquets' in p.name:
   fit('key_yellow',lng[lang]['43']);fit('key_blue',lng[lang]['44'])
  if 'ManualSearch' in p.name:
   for key,v in zip(('red','green','yellow','blue'),[t['movies'],lng[lang]['40'],lng[lang]['65'],t['keyboard']]):fit('key_'+key,v)

  if 'Downloads' in p.name:
   for i,v in enumerate(t['columns']):fit('column%d'%i,v)
   for i,v in enumerate(t['columns'][:4]+[t['missing']],1):fit('key_%d'%i,'%d  %s %s'%(i,t['remove'],v))
   for key,v in zip(('red','green','yellow','blue'),t['actions']):fit('key_'+key,v)
   fit('processed','123456 / 123456');fit('status2','123:59:59')
  if 'art_title' in widgets:fit('key_yellow',t['backup'])
  if 'Bouquets' in p.name:fit('key_red',t['search']);fit('key_green',t['save'])
assert bad=={("speedy_xtraEvent"+n,"Picture","Picture2") for n in ("Downloads","ManualSearch")},bad
print("96 layouts, 10 colors, 11 languages. Only mutually exclusive Picture and Picture2 share space.")
