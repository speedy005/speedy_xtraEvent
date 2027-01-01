exec(open('qa/design90.py').read().split('count=0')[0])
metrics={}
exec(open('qa/tests/metrics.py').read().replace('DejaVu Sans %dpx','DejaVu Sans Bold %dpx'),metrics)
up=dict(compat=compat)
exec(compile(ast.Module(body=[n for n in ast.parse((p/'update_ui.py').read_text()).body if getattr(n,'name','')=='layout'],type_ignores=[]),'update','exec'),up)
def box(n):return list(map(int,(n.get('position')+','+n.get('size')).split(',')))
def check(xml):
    root=ET.fromstring(xml)
    clock,=root.findall('./widget[@source="global.CurrentTime"]')
    assert clock.find('convert').text=='Format:%H:%M:%S'
    assert clock.get('borderColor')==clock.get('foregroundColor') or 'Bold' in clock.get('font')
    x,y,w,h=box(clock)
    a,b,c,d=metrics['ImageFont'].truetype('',int(clock.get('font').split(';')[1])).getbbox('88:88:88')
    assert c-a+4<=w and d-b+4<=h,(clock.attrib,a,b,c,d)
    W,H=map(int,root.get('size').split(','))
    assert 0<=x<=W-w and 0<=y<=H-h
    for other in root.findall('widget'):
        if other is clock:continue
        X,Y,A,B=box(other)
        assert x+w<=X or X+A<=x or y+h<=Y or Y+B<=y,(clock.attrib,other.attrib)
count=0
for width in (1280,1920,2560):
 for font in ('90','100','110'):
    cfg.smartFont.value=font
    cfg.smartAlpha.value='20'
    for cfg.skinSelect.value in 'skin_1 skin_2 neon cinema jade ruby fjord solar iris graphite'.split():
        for variant in ('','Transparent'):
            for screen in ('','Bouquets','Downloads','ManualSearch'):
                check(compat.layout(NS(screen_xml=lambda k:cache[k+variant]),'speedy_xtraEvent'+screen))
                count+=1
        for xml in (env['layout'](5),env['layout'](2,True),env['restart_layout'](),env['smart_layout'](),up['layout'](width)):
            check(xml); count+=1
print(count,'clock placements including dialogs, bold metrics, HD/FHD/WQHD, sizes 90/100/110 OK')
