import ast,os,time,tempfile,requests,threading
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace as NS
from datetime import datetime,timedelta
file=next(Path('../../usr').rglob('speedy_xtraEventDownload.py'))
_sxe=NS(download_trace=lambda *a,**kw:None)
exec("import threading as _threads"+(file.parent/"speedy_xtraTitleHelper.py").read_text().split("import threading as _threads",1)[1].split("class ArtworkSearch:",1)[0])
C=next(n for n in ast.parse(file.read_text()).body if isinstance(n,ast.ClassDef))
C.bases=[ast.Name(id='object',ctx=ast.Load())]
C.body=[n for n in C.body if getattr(n,'name','') in ('_get','_download_events','_save_transfer','_expire_files')]
exec(compile(ast.fix_missing_locations(ast.Module(body=[C],type_ignores=[])),str(file),'exec'))
job=globals()[C.name]()
clients=[]
def get(client,url,**kwargs):
 assert not client.cookies
 client.cookies.set('key','test');clients.append(client)
 r=requests.Response();r.status_code=200;r._content=b"OK";r._content_consumed=True;return r
def work():
 for i in range(3):job._get('https://example.invalid/',timeout=2)
job._run_batch=work
with patch.object(requests.Session,'get',get):job._download_events()
assert len(set(clients))==1 and job._batch_session is None
with tempfile.TemporaryDirectory() as tmp:
 path=Path(tmp)/'photo.jpg'
 path.write_bytes(b'old')
 for code,data,size in [(404,b'error',5),(200,b'',0),(200,b'bad',999),(200,b'good'*50000,200000)]:
  r=requests.Response();r.status_code=code;r._content=data;r._content_consumed=True;r.headers['Content-Length']=str(size)
  try:job._save_transfer(path,r)
  except IOError:assert path.read_bytes()==b'old'
  else:assert path.read_bytes()==b"old"
  assert list(Path(tmp).iterdir())==[path]
 job._cache_path=tmp
 cfg=NS(value=False)
 config=NS(plugins=NS(speedy_xtraEvent=NS(deletFiles=cfg)))
 log=[]
 _sxe=NS(remove_file=log.append)
 folder=Path(tmp)/'poster';folder.mkdir()
 old=folder/'old';old.touch();os.utime(old,(1,1))
 (folder/'new').touch();(folder/'link').symlink_to(old)
 job._expire_files('poster');assert not log
 cfg.value=True;job._expire_files('poster');assert not log
 folder.rename(Path(tmp)/'infos')
 job._expire_files('infos');assert log==[str(Path(tmp)/'infos/old')]
print('Session reuse, cookie reset, HTTP errors, empty/truncated responses, streaming, cleanup age and symlinks OK')
