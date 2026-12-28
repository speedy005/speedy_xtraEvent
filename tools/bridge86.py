"""Generate the optional transition screen without changing the installed 8.6 code."""
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
BASE = 'usr/lib/enigma2/python/Plugins/Extensions/'
SOURCE = ROOT/BASE/'speedy_xtraEvent'
DEST = BASE+'SpeedyUpdate86/'
ENTRY = """from Plugins.Plugin import PluginDescriptor


def main(session, **kwargs):
    from Plugins.Extensions.speedy_xtraEvent.speedy_xtraEventMain import lang
    from .update_ui import SpeedyUpdate
    session.open(SpeedyUpdate, lang)


def Plugins(**kwargs):
    from Plugins.Extensions.speedy_xtraEvent import online_update
    if online_update.installed() != '8.6':
        return []
    return [PluginDescriptor(name='speedy_xtraEvent 8.6 → 8.7',
                             where=PluginDescriptor.WHERE_PLUGINMENU, fnc=main)]
"""

def generate(folder):
    folder.mkdir(exist_ok=True,parents=True)
    package = folder/'speedy_xtraEvent-8.6-to-8.7-Dialog.zip'
    ui = (SOURCE/'update_ui.py').read_text('utf8')
    ui = ui.replace('from . import compat, online_update as engine',
                    'from Plugins.Extensions.speedy_xtraEvent import compat, online_update as engine\nimport os')
    ui = ui.replace("compat.resource('update.json')", "os.path.join(os.path.dirname(__file__), 'update.json')")
    ui = ui.replace("if engine.number(result['version']) > engine.number(self.current):",
                    "if self.current == '8.6' and result['version'] == '8.7':")
    dialogs = (SOURCE/'dialogs.py').read_text('utf8').replace('from . import compat',
                'from Plugins.Extensions.speedy_xtraEvent import compat').replace(
                'from .speedy_xtraEventMain import lang',
                'from Plugins.Extensions.speedy_xtraEvent.speedy_xtraEventMain import lang')
    files = {'plugin.py':ENTRY.encode(), '__init__.py':b'', 'update_ui.py':ui.encode(),
             'dialogs.py':dialogs.encode(), 'update.json':(SOURCE/'update.json').read_bytes()}
    with ZipFile(package,'w') as z:
        for name, data in sorted(files.items()):
            item=ZipInfo(DEST+name)
            item.create_system=3
            item.external_attr=0o100644<<16
            z.writestr(item,data,ZIP_DEFLATED)
    package.with_suffix('.zip.sha256').write_bytes((hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n').encode())
    return package

if __name__=='__main__':
    import sys
    generate(Path(sys.argv[1]))
