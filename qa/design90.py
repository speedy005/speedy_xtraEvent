"""Non-default theme variants, fonts and remote key text in 11 locales."""
from pathlib import Path
import runpy,sys,json,ast
from types import SimpleNamespace as NS
from xml.etree import ElementTree as ET
sys.path.insert(0,'qa/tests')
from metrics import ImageFont
p=next(Path('usr').rglob('speedy_xtraTitleHelper.py')).parent
cfg=NS(skinSelect=NS(),skinSelectColor=NS(value='#3478c1'),smartAccent=NS(value='#53d9ff'),smartFont=NS(),smartAlpha=NS())
sys.modules['Components.config']=NS(config=NS(plugins=NS(speedy_xtraEvent=cfg)))
sys.modules['enigma']=NS(getDesktop=lambda _:NS(size=lambda:NS(width=lambda:width)))
compat=NS(**runpy.run_path(str(p/'compat.py')))
tree=ast.parse((p/'dialogs.py').read_text())
tree.body=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef))]
env=dict(Screen=dict,compat=compat)
exec(compile(tree,'dialogs.py','exec'),env)
ui=json.loads((p/'update.json').read_text())
cache={f.stem:f.read_text().format('#3478c1','#001c202b','/usr') for f in (p/'skins').glob('*.xml')}
count=0
for width in (1280,1920,2560):
    for font,alpha in [('90','20'),('110','60')]:
        cfg.smartFont.value=font
        cfg.smartAlpha.value=alpha
        for cfg.skinSelect.value in 'skin_1 skin_2 neon cinema jade ruby fjord solar iris graphite'.split():
            for variant in ('','Transparent'):
                for screen in ('','Bouquets','Downloads','ManualSearch'):
                    xml=compat.layout(NS(screen_xml=lambda k:cache[k+variant]),'speedy_xtraEvent'+screen)
                    node=ET.fromstring(xml)
                    assert node.get('size')=='%d,%d'%(width,width*9//16)
                    assert not any(n.get('zPosition')=='-2' for n in node)
                    assert '#'+alpha in xml
                    assert '#53d9ff' in xml,(cfg.skinSelect.value,variant,screen)
                    count+=1
        widgets={w.get('name'):w for w in ET.fromstring(env['smart_layout']())}
        for lang,t in ui.items():
            for key,caption in [('key0',t['exit']),('key1',t['smart']['save']),('key2',t['smart']['star']),('key3',t['smart']['map']),('status',t['smart']['hint'])]:
                w=widgets[key]
                font_size=int(w.get('font').split(';')[1])
                pixels=ImageFont.truetype('',font_size).getbbox(caption)[2]
                assert pixels<=int(w.get('size').split(',')[0]),(lang,key,pixels,width,font_size)
print(count,'custom skin layouts with accent/font/alpha extremes and 11-language SmartCenter key widths OK')
