"""Simulate the editor and Enigma2 faces, validate geometry and localised control labels."""
from pathlib import Path
exec(Path('qa/design90.py').read_text().split('count=0')[0])
from unittest.mock import MagicMock
from tempfile import TemporaryDirectory
cfg.styles93=NS(value='',save=MagicMock())
cfg.skinSelect.getText=lambda:cfg.skinSelect.value
sys.modules['enigma'].gFont=lambda face,size:(face,size)
sys.modules['skin']=NS(parseColor=lambda v:v)
sys.modules['Components.config'].configfile=MagicMock()
class Screen(dict):
    def __init__(self,session):
        self.onLayoutFinish=[]
        self.session=session
    def close(self):self.closed=True
env.update(Screen=Screen,Label=lambda *a:MagicMock(),ActionMap=lambda *a:MagicMock())
exec(compile(tree,'dialogs.py','exec'),env)
cfg.smartFont.value='100'
cfg.smartAlpha.value='auto'
cfg.skinSelect.value='iris'
width=1280
D=env['TextDesigner']
d=D(None,'de')
d.paint()
for row in range(2,6):
    d.row=row
    d.change(1)
d.row=0
d.change(1)
d.row=2
d.change(1)
d.change(1)
d.save()
assert cfg.styles93.save.called and d.closed
assert compat.text_style('film')['color']=='#101820'
assert compat.text_style('film')['size']=='75'
assert compat.text_style('film',skin='jade')['color']=='#ffffff'
d=D(None,'en');d.scope=1;d.reset();d.save()
assert compat.text_style('film')['color']=='#ffffff'
d=D(None,'en');d.reset();d.save()
assert not compat.current_styles()
for raw in ['{"*":{"clock":{"color":"red"}}}','{"*":{"film":{"size":"500"}}}','[]']:
    cfg.styles93.value=raw
    assert not compat.current_styles()
assert len(ui)==11
def check(xml):
    root=ET.fromstring(xml)
    W,H=map(int,root.get('size').split(','))
    boxes=[]
    for item in root.findall('widget'):
        if item.get("name")=="Picture2":continue
        x,y=map(int,item.get('position').split(','))
        w,h=map(int,item.get('size').split(','))
        assert 0<=x<x+w<=W and 0<=y<y+h<=H
        for a,b,c,e in boxes:
            assert x+w<=a or a+c<=x or y+h<=b or b+e<=y
        boxes.append((x,y,w,h))
        key=item.get('name',item.get('source'))
        if 'font' not in item.attrib:continue
        size=int(item.get('font').split(';')[1])
        font=ImageFont.truetype('',size)
        tests={'processed':'123456 / 123456','status2':'123:59:59','global.CurrentTime':'88:88:88','percent':'100 %','testver':'9.3'}
        if key in tests:
            assert font.getbbox(tests[key])[2]<=w,(key,size,w)
    return root
count=0
for width in (1280,1920,2560):
    for cfg.skinSelect.value in compat.STYLE_SKINS[1:]:
        for language,t in ui.items():
            w=t['designer']
            assert len(w)==32
            d=D(None,language)
            d.paint()
            items={i.get('name'):i for i in check(d.skin).findall('widget')}
            for key,strings in [('row0',['▶  '+x for x in w[1:7]]),('key2',w[12:15]),('value0',w[15:]),('sample',[x+'   •   speedy_xtraEvent' for x in w[15:]])]:
                el=items[key]
                size=int(el.get('font').split(';')[1]) if key!='sample' else compat.px(32)
                for text in strings:
                    assert ImageFont.truetype('',size).getbbox(text)[2]<=int(el.get('size').split(',')[0]),(key,language,text)
            count+=1
        for scale,weight in [('75','normal'),('120','bold')]:
            values={g:dict(size=scale,weight=weight,color=compat.STYLE_OPTIONS[0][i%16+1],family='Regular') for i,g in enumerate(compat.TEXT_GROUPS)}
            cfg.styles93.value=json.dumps({'*':values})
            for variant in ('','Transparent'):
                for screen in ('','Bouquets','Downloads','ManualSearch'):
                    root=check(compat.layout(NS(screen_xml=lambda k:cache[k+variant]),'speedy_xtraEvent'+screen))
                    for el in root.findall('widget'):
                        if not el.get('font'):continue
                        name=el.get('name',el.get('source'))
                        assert el.get('foregroundColor')==values[compat.text_group(name,screen=='Downloads')]['color'],name
            check(env['smart_layout']())
            check(env['restart_layout']())
            body=check(env['layout'](2,True,True)).find('./widget[@name="body"]')
            assert body.get('foregroundColor')==values['error']['color']
        cfg.styles93.value=''
print(count,'editor combinations, 480 layouts, dialogs, colours, inheritance, reset and save OK')
