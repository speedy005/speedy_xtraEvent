"""Offline Enigma2 resource and runtime layout checks. Run from repository root."""
import ast, re, subprocess, xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace as NS
root=Path('usr/lib/enigma2/python')
p=root/'Plugins/Extensions/speedy_xtraEvent'
for f in root.rglob('*.py'):
    tree=ast.parse(f.read_bytes())
    if f.parent.name in ('Converter','Renderer'):
        if f.stem=='speedy_xtraEventGenre':
            assert any(getattr(n,'name',None)=='getGenreStringSub' for n in tree.body)
        else:
            assert any(isinstance(n,ast.ClassDef) and n.name==f.stem for n in tree.body),f
    for n in ast.walk(tree):
        if isinstance(n,ast.Constant) and isinstance(n.value,str) and re.fullmatch(r'pic/[\w./-]+',n.value):
            assert (p/n.value).exists(),(f,n.value)
        if isinstance(n,ast.ImportFrom) and n.module and 'speedy' in n.module:
            path=(p if n.level else root)/n.module.replace('.','/')
            assert path.is_dir() or path.with_suffix('.py').exists(),(f,path)
images=[f for f in root.rglob('*') if f.suffix.lower() in ('.png','.jpg','.jpeg')]
for f in images:
    subprocess.run(['convert','-regard-warnings',str(f),'null:'],check=True)
def check(xml):
    for e in xml.iter():
        for key,val in e.items():
            if 'pixmap' in key.lower():
                assert Path(val.lstrip('/')).is_file(),val
            if key=='font':
                name,size=val.split(';')
                assert name in ('Regular','SpeedyClockBold') and int(size)>0,val
        for kind,name,standard in [('Renderer',e.get('render'),('Progress','Label')),('Converter',e.get('type') if e.tag=='convert' else None,('ServiceName','EventName','ClockToText'))]:
            if name and name not in standard:
                assert (root/'Components'/kind/(name+'.py')).is_file(),name
for f in p.glob('*.xml'):check(ET.parse(f))
styles=ast.literal_eval(next(k.value for n in ast.walk(ast.parse((p/'speedy_xtraEventMain.py').read_bytes())) if isinstance(n,ast.Assign) and getattr(n.targets[0],'attr','')=='skinSelect' for k in n.value.keywords if k.arg=='choices'))
assert len(set(s for s,_ in styles))==10
cfg=NS(skinSelect=NS(),skinSelectColor=NS(value='#3478c1'))
env=dict(config=NS(plugins=NS(speedy_xtraEvent=cfg)),getDesktop=lambda i:NS(size=lambda:NS(width=lambda:width)),resource=lambda n:p/n)
tree=ast.parse((p/'compat.py').read_bytes())
tree.body=[n for n in tree.body if getattr(n,'name',None) in ('clock_widget','clock_style','designer','style_widgets','current_styles','style_data','theme','tier','px','palette','layout','placeholder')]
exec(compile(tree,'compat.py','exec'),env)
count=0
for width,height in [(1280,720),(1920,1080),(2560,1440)]:
    for variant in ('','Transparent'):
        for screen in ('','Bouquets','Downloads','ManualSearch'):
            unique=set()
            for cfg.skinSelect.value,label in styles:
                def read(key):
                    return (p/'skins'/(key+variant+'.xml')).read_text().format('#3478c1','#001c202b','/'+str(p))
                xml=env['layout'](NS(screen_xml=read),'speedy_xtraEvent'+screen)
                unique.add(xml)
                node=ET.fromstring(xml)
                assert node.get('size')=='%d,%d'%(width,height)
                assert env['placeholder']().is_file()
                check(node)
                for e in node:
                    x,y=map(int,e.get('position').split(','))
                    w,h=map(int,e.get('size').split(','))
                    assert 0<=x<x+w<=width and 0<=y<y+h<=height,(label,e.attrib)
                count+=1
            assert len(unique)==10
print(count,'layouts,',len(images),'decoded images, Regular font references, component classes and imports OK')
