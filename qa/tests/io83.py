exec(open('live82.py').read().split('with tempfile.TemporaryDirectory() as tmp:')[0])
class Entry:
 def __init__(self,entry):self.entry=entry
 def __getattr__(self,key):return getattr(self.entry,key)
 def stat(self,**kwargs):
  if self.name=='phoenix runde.jpg':raise OSError(5,'Input/output error')
  return self.entry.stat(**kwargs)
scan=os.scandir
class Entries:
 def __init__(self,p):self.items=scan(p)
 def __enter__(self):return (Entry(e) for e in self.items)
 def __exit__(self,*args):self.items.close()
with tempfile.TemporaryDirectory() as tmp:
 cfg.plugins.speedy_xtraEvent.loc.value=tmp
 art=P(tmp)/m['NAME']
 for folder in ('poster','backdrop','banner','casts','tmdb/movies','infos'):(art/folder).mkdir(parents=True)
 for f in ('poster/p.jpg','backdrop/b.jpg','banner/phoenix runde.jpg','banner/a.jpg','casts/c.png','tmdb/movies/other.jpg','infos/item.json'):
  (art/f).write_bytes(b'x')
 with patch('os.scandir',Entries):
  state=threading.Event()
  state.quick=True
  state.errors=0
  preview=m['_scan_pages'](tmp,state)
  assert 'tmdb' not in preview[2]
  w=D();s=m['ImageStats'](w,'de');s.show();drain(s)
  assert w['art_total'].text=='5' and w['art_count2'].text=='1' and w['art_count0'].text=='1'
  s.close()
  w=D()
  for k in 'infoposter infobackdrop infobanner infoinfos infologo infocasts downloadcount'.split():w[k]=Label('')
  s=m['ImageStats'](w,'de',True);s.show();drain(s)
  assert w['downloadcount'].text=='5' and w['infobanner'].text=='1'
  assert w['inventory_note'].text==s.text['incomplete']
  assert w['infoposter'].text=='1' and w['infoinfos'].text=='1'
  s.close()
  state=threading.Event()
  assert m['_scan_pages'](tmp,state)[0]==5 and state.errors==1
  assert (art/'banner/phoenix runde.jpg').exists()
print('Receiver errno 5 at banner stat, both GUIs, custom folders, warm counts, no deletion OK')
