import os,runpy,zipfile,tempfile,hashlib,requests,json
from pathlib import Path as P
from unittest.mock import patch
from online_package import load,BASE,PLUGIN
def sha(data):return hashlib.sha256(data).hexdigest()

full=next(P('packages').glob('*FULL.zip'))
payload=next(P('packages').glob('*Update.zip')).read_bytes()
version=(P(BASE)/PLUGIN/'version').read_text().strip()
def files():
 return {p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file() and '.speedy_xtraEvent-updates' not in p.parts}
for baseline in sorted(x.name.split('-')[1] for x in P('qa').glob('*-FULL.zip')):
 old=P('qa')/('speedy_xtraEvent-'+baseline+'-FULL.zip')
 with tempfile.TemporaryDirectory() as work:
  root=P(work)/BASE
  zipfile.ZipFile(old).extractall(work)
  def engine():return runpy.run_path(str(root/PLUGIN/'online_update.py'))['install'].__globals__
  g=engine()
  assert g['installed']()==baseline and len(g['_local']())==179
  def response(self,url,**kw):
   assert kw['verify'] and not kw['allow_redirects']
   r=requests.Response();r.status_code=200;r._content_consumed=True
   name='speedy_xtraEvent-'+version+'-Update.zip'
   asset=g['WEB']+'/releases/download/v'+version+'/'+name
   cdn='https://release-assets.githubusercontent.com/fixture'
   if url==asset:r.status_code=302;r.headers['Location']=cdn;r._content=b''
   elif url==cdn:r._content=payload
   elif url==g['API']:r._content=json.dumps(dict(full_name=g['REPO'],owner=dict(id=67871007),private=False)).encode()
   else:
    assert url==g['API']+'/releases/latest'
    r._content=json.dumps(dict(draft=False,prerelease=False,tag_name='v'+version,body=P('RELEASE-NOTES.md').read_text(),assets=[dict(name=name,state='uploaded',browser_download_url=asset,size=len(payload),digest='sha256:'+digest)])).encode()
   r.headers['Content-Length']=str(len(r._content))
   return r
  def reject(reason):
   try:g['install'](g['latest']())
   except g['UpdateError'] as e:assert str(e)==reason,str(e)
   else:raise AssertionError
  with patch.object(requests.Session,'get',response):
   digest=sha(payload)
   source=payload
   offer=g['latest']()
   payload=b'x'+payload[1:]
   reject('checksum')
   assert files()==load(old)
   payload=source
   write=g['_write']
   def fail(path,data,before=None):
    if before is not None and path.endswith('/version') and data!=load(old)[PLUGIN+'version']:
     raise OSError('injected')
    return write(path,data,before)
   with patch.dict(g,_write=fail):reject('restored')
   assert files()==load(old)
   assert g['install'](offer)==version
   g=engine()
   assert files()==load(full) and len(g['_local']())==179 and g['installed']()==version
   assert g['rollback_version']()==baseline and 'url' not in g['latest']()
   assert g['rollback'](baseline)==baseline and files()==load(old)
   print(baseline, '->', version, 'mock GitHub + CDN, checksum, failure recovery, full comparison and exact rollback OK')
with tempfile.TemporaryDirectory() as work:
 root=P(work)/BASE
 zipfile.ZipFile(full).extractall(work)
 g=engine()
 assert len(g['_local']())==179 and g['installed']()==version
 print(version,'fresh FULL installation validated')
