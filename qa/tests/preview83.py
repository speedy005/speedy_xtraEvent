exec(open('dialogs83.py').read().split('count=0')[0])
import configparser
from xml.sax.saxutils import escape
d=P('..').resolve()
lng=configparser.ConfigParser(interpolation=None)
lng.read(root/'speedy_xtraEvent.languages',encoding='utf8')
m['px'].__globals__['getDesktop']=lambda i:NS(size=lambda:NS(width=lambda:1280))
paths=[]
for style in ('skin_1','skin_2','neon','cinema'):
 cfg.plugins.speedy_xtraEvent.skinSelect.value=style
 menu=G['SpeedyXtraChoice'](None,title=lng['de']['45'],list=[(lng['de'][k],None) for k in ('53','54','35')])
 menu.down()
 xml=ET.fromstring(menu.skin)
 w,h=map(int,xml.get('size').split(','))
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="{xml.get("backgroundColor")}"/>']
 for e in xml:
  x,y=map(int,e.get('position').split(','));a,b=map(int,e.get('size').split(','))
  name=e.get('name')
  color=m['palette']()[2] if name=='row1' else e.get('backgroundColor')
  svg.append(f'<rect x="{x}" y="{y}" width="{a}" height="{b}" fill="{color}"/>')
  if name:
   size=int(e.get("font").split(';')[1])
   svg.append(f'<text font-family="DejaVu Sans" x="{x+a/2}" y="{y+b/2+size*.35}" font-size="{size}" fill="{e.get("foregroundColor")}" text-anchor="middle">{escape(menu[name].text)}</text>')
 f=P('/tmp/menu83'+style+'.svg'); f.write_text(''.join(svg)+'</svg>')
 png=f.with_suffix('.png');subprocess.run(['inkscape',str(f),'-o',str(png)],check=True);paths.append(str(png))
subprocess.run(['montage',*paths,'-tile','2x2','-geometry','560x200+2+2','-background','#040812',str(d/'Menue-Vorschau.png')],check=True)
