# Reproduce the measured folder sizes and errno without touching the receiver.
exec(open('io83.py').read().rsplit('with tempfile.TemporaryDirectory() as tmp:',1)[0])
with tempfile.TemporaryDirectory() as tmp:
 art=P(tmp)/m['NAME']
 for folder,n in [('poster',12831),('backdrop',26836),('banner',5528),('logo',3948),('casts/movie',135),('infos',14644),('infosomdb',7107),('tmdb',11123),('imdb',1012),('logos',493)]:
  target=art/folder;target.mkdir(parents=True)
  ext='.json' if folder.startswith('info') else '.jpg'
  first=target/('0'+ext)
  first.write_bytes(b'x')
  for i in range(1,n):os.link(first,target/(str(i)+ext))
 (art/'banner'/'phoenix runde.jpg').write_bytes(b'x')
 (art/'poster'/'empty.jpg').touch()
 for tag in ('initial','cached'):
  state=threading.Event()
  state.errors=0
  with patch('os.scandir',Entries):
   t=time.monotonic()
   result=m['_inventory_scan'](tmp,state,tag)
   elapsed=time.monotonic()-t
  assert result[0]==61906 and state.errors==1
  assert sum(result[2][k] for k in ('poster','backdrop','banner','logo','casts','infos'))==71029
  print('Simulated folder sizes on local disk',tag,'preview',state.preview[0],'images',result[0],'download',71029,'elapsed',round(elapsed,3))
