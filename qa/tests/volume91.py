# Reproduce the measured folder sizes and errno without touching the receiver.
exec(open('io83.py').read().rsplit('with tempfile.TemporaryDirectory() as tmp:',1)[0])
import subprocess,resource
sample=subprocess.check_output(['convert','-size','16x8','xc:red','jpeg:-'])
with tempfile.TemporaryDirectory() as tmp:
 art=P(tmp)/m['NAME']
 for folder,n in [('poster',12963),('backdrop',27028),('banner',5597),('logo',4010),('casts/movie',1018),('infos',22059),('tmdb',22060)]:
  target=art/folder;target.mkdir(parents=True)
  ext='.json' if folder.startswith('info') else '.jpg'
  first=target/('0'+ext)
  content=b'{}' if ext=='.json' else sample
  first.write_bytes(content)
  for i in range(1,n):
   name=target/(str(i)+ext)
   if i%500==0:
    first=name
    first.write_bytes(content)
   else:os.link(first,name)
  print(folder,n)
 (art/'banner'/'phoenix runde.jpg').write_bytes(b'x')
 (art/'poster'/'empty.jpg').touch()
 for tag in ('initial','cached'):
  state=threading.Event()
  state.errors=0
  with patch('os.scandir',Entries):
   t=time.monotonic()
   result=m['_inventory_scan'](tmp,state,tag)
   elapsed=time.monotonic()-t
  assert result[0]==72676 and state.errors==1
  assert sum(result[2][k] for k in ('poster','backdrop','banner','logo','casts','infos'))==72675
  print('Simulated folder sizes on local disk',tag,'preview',state.preview[0],'images',result[0],'download',72675,'elapsed',round(elapsed,3),'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
