from pathlib import Path
import tempfile,zipfile,runpy,hashlib,json
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp)
 with zipfile.ZipFile('../Stand-vor-R3.zip') as archive:archive.extractall(root)
 with zipfile.ZipFile('../speedy_xtraEvent-8.3-R3-UPDATE.zip') as archive:archive.extractall(root)
 p=root/'usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent'
 engine=runpy.run_path(str(p/'online_update.py'))
 files=engine['_local']()
 assert len(files)==179 and engine['installed']()=='8.3'
 # Local rollback exercise with a single changed translation. No network.
 new=dict(files)
 key=engine['PLUGIN']+'update.json'
 new[key]+=b'\n'
 hashes=json.loads(files[engine['MANIFEST']])
 hashes[key]=hashlib.sha256(new[key]).hexdigest()
 new[engine['MANIFEST']]=json.dumps(hashes).encode('ascii')
 with engine['_lock']():
  engine['_commit'](files,new,None)
  assert engine['_local']()==new
  engine['_commit'](new,files,None,rollback=True)
  assert engine['_local']()==files
 print('Local 8.3 overlay, version, 179 managed files, offline commit and rollback OK')
