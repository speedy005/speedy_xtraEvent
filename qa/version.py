from pathlib import Path
import json,hashlib
p=Path('usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent')
for f in [p/'version',p/'dialogs.py',*(p/'skins').glob('*.xml')]:
 f.write_bytes(f.read_bytes().replace(b'8.5',b'8.6'))
f=p/'managed.sha256'
d=json.loads(f.read_bytes())
for n in d:
 path=Path('usr/lib/enigma2/python')/n
 d[n]=hashlib.sha256(path.read_bytes()).hexdigest()
f.write_text(json.dumps(d,indent=2)+'\n')
