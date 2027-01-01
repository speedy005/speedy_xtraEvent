exec(open('stattest82.py').read().split('with tempfile.TemporaryDirectory()')[0]); from metrics import ImageFont
labels=json.loads((root/'update.json').read_text())
for p in sorted((root/'skins').glob('speedy_xtraEvent_*.xml')):
 xml=ET.fromstring(p.read_text().format('#3478c1','#001c202b','/usr'))
 W,H=map(int,xml.get('size').split(','))
 widgets={}
 for elem in xml.findall('widget'):
  x,y=map(int,elem.get('position').split(','));w,h=map(int,elem.get('size').split(','))
  name=elem.get('name',elem.get('source'))
  assert x>=0 and y>=0 and x+w<=W and y+h<=H
  for key,(a,b,c,d,_) in widgets.items():
   assert max(a,x)>=min(a+c,x+w) or max(b,y)>=min(b+d,y+h),(p.name,key,name)
  widgets[name]=(x,y,w,h,elem)
 assert len([n for n in widgets if n.startswith('art_')])==17
 def fits(name,text):
  x,y,w,h,el=widgets[name]
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',int(el.get('font').split(';')[1]))
  box=font.getbbox(text)
  assert box[2]-box[0]<=w and box[3]-box[1]<=h,(name,text,p.name,box,w,h)
 for t in labels.values():
  for k in ('art_details','art_total'):fits('art_title',t[k])
  for k in ('art_removed','art_error'):fits('info',t[k]+' 12345')
 for row in ['poster','mSearch','casts','ÄÜß123','very long directory name '*10,'W'*244,'кино'*70,'电影'*110]:
  text=''.join(n for page in m['_art_pages']([(row,123)]) for n,v in page)
  assert row==text
  for page in m['_art_pages']([(row,123)]):
   for name,value in page:fits('art_name0',name)
 fits('art_total','99999999');fits('art_count0','99999999');fits('testver','9.2');fits('art_page','9999/9999')
 print(p.stem,W,H,'11 languages OK')
