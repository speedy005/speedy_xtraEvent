"""Test actual sizing and save functions with ImageMagick when Pillow is unavailable."""
from pathlib import Path
src=Path('qa/artwork89.py').read_text()
exec(src.split('de = "Die')[0])
import runpy
sys.modules['Components.config']=NS(config=config)
sys.modules['enigma']=NS(getDesktop=None)
_sxe._fit_preview=runpy.run_path(str(p/'compat.py'))['_fit_preview']
try:
    from PIL import Image
except ImportError:
    class Image:
        LANCZOS=1
        DecompressionBombError=ValueError
        def __init__(self,data):
            self.data=data
            self.size=tuple(map(int,subprocess.check_output(['identify','-format','%w %h','-'],input=data).split()))
            self.width,self.height=self.size
        @classmethod
        def open(cls,b):return cls(b.read() if hasattr(b,"read") else Path(b).read_bytes())
        @classmethod
        def new(cls,mode,size,color):
            return cls(subprocess.check_output(['convert','-size','%dx%d'%size,'xc:'+color,'png:-']))
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def convert(self,mode):return self
        def load(self):pass
        def resize(self,size,filter):
            return Image(subprocess.check_output(['convert','-','-resize','%dx%d!'%size,'png:-'],input=self.data))
        def paste(self,other,pos):
            geometry='%dx%d-%d-%d'%(self.width,self.height,*pos)
            self.data=subprocess.check_output(['convert','-','-background','black','-extent',geometry,'png:-'],input=other.data)
        def save(self,out,fmt,**kw):
            out.write(subprocess.check_output(['convert','-',fmt+':-'],input=self.data))
    sys.modules['PIL']=NS(Image=Image)
def get(*a,**kw):
    r=requests.Response()
    r.status_code=200;r._content_consumed=True
    r._content=subprocess.check_output(['convert','-size','480x320','xc:white','jpeg:-'])
    return r
with tempfile.TemporaryDirectory() as td:
    for key,size in [('poster',(275,385)),('banner',(920,220))]:
        folder=Path(td)/key;folder.mkdir()
        target=str(folder/'Film.jpg')
        search=NS(cfg=cfg,value=lambda name,default:2)
        assert artwork_scale(search,'fanart',key)==2
        setattr(cfg,key+'Output',NS(value='%dx%d'%size))
        assert artwork_scale(search,'fanart',key)==size
        assert save_artwork(get,'https://test.invalid/',target),_provider_stats
        wh=subprocess.check_output(['identify','-format','%wx%h',target]).decode()
        assert wh=='%dx%d'%size
        a,b=map(int,subprocess.check_output(['convert',target,'-threshold','50%','-trim','-format','%w %h','info:']).split())
        assert abs(a*2-b*3)<=3
        assert not save_artwork(get,'https://test.invalid/',target)
        print(key,wh,'content',a,b,'aspect and no overwrite OK')
