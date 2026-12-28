exec(open('signal82.py').read().split('class Screen')[0])
import tempfile,zipfile,statistics,tracemalloc,os
with tempfile.TemporaryDirectory() as d:
 a=P(d);folder=a/'poster';folder.mkdir()
 with zipfile.ZipFile('../speedy_xtraEvent-8.4-FULL.zip') as archive:
  before=runpy.run_path(archive.extract(next(n for n in archive.namelist() if n.endswith('/compat.py')),d))
 meta=folder/'info.json';meta.write_text('{"Plot":"'+('text'*2000)+'","Year":2026}')
 cover=folder/'Film.JPG';cover.write_bytes(b'picture')
 for i in range(6000):os.link(cover,folder/('%d.jpg'%i))
 for tag,mod in [('8.4',before),('8.7',m)]:
  key=mod['read_image'](str(cover))[0]
  for label,n,fn in [('metadata',3000,lambda:mod['json_data'](str(meta))),('case mismatch',24,lambda:mod['existing_image'](str(folder/'film.jpg'),True)),('unchanged image',4000,lambda:mod['read_image'](str(cover),False,key))]:
   wall=[];cpu=[]
   for trial in range(5):
    t=time.perf_counter();c=time.process_time()
    for _ in range(n):assert fn()
    wall.append(time.perf_counter()-t);cpu.append(time.process_time()-c)
   tracemalloc.start();fn();peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
   print(tag,label,n,'wall_ms %.2f cpu_ms %.2f peak_python_bytes %d'%(statistics.median(wall)*1000,statistics.median(cpu)*1000,peak))
 assert m['json_data'](str(meta))['Year']==2026
 meta.write_text('{"Year":2027}')
 hit=m['json_data'](str(meta));hit['Year']=0
 assert m['json_data'](str(meta))['Year']==2027
 for i in range(60):
  name=a/str(i);name.write_text('{"id":1}');m['load_metadata'](str(name))
 assert len(m['_metadata'])==32
 (folder/'Film.jpg').write_bytes(b'x')
 assert m['existing_image'](str(folder/'film.jpg'),True) is None
 cover.unlink()
 assert m['existing_image'](str(folder/'film.jpg'),True)==str(folder/'Film.jpg')
 assert m['read_image'](str(cover),False,key) is None
 print('Cache isolation, eviction, replacement, ambiguity, removal OK')
