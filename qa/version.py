"""Refresh the existing managed manifest after preparing version, skins and translations."""
from pathlib import Path
import hashlib, json, re
root=Path('usr/lib/enigma2/python')
plugin=root/'Plugins/Extensions/speedy_xtraEvent'
version=(plugin/'version').read_text('ascii').strip()
if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)+',version):
    raise ValueError('Invalid version')
if version not in json.loads((plugin/'changelog.json').read_bytes()):
    raise ValueError('Missing changelog')
for skin in (plugin/'skins').glob('*.xml'):
    if 'title="speedy_xtraEvent '+version+'"' not in skin.read_text('utf8'):
        raise ValueError('Stale title: '+str(skin))
manifest=plugin/'managed.sha256'
items=json.loads(manifest.read_bytes())
for n in items:
    items[n]=hashlib.sha256((root/n).read_bytes()).hexdigest()
manifest.write_bytes((json.dumps(items,indent=2)+'\n').encode())
