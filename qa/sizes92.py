"""Use production menus and size routing with simulated Enigma2 controls and offline images."""
from pathlib import Path
import zipfile,runpy,xml.etree.ElementTree as ET
from unittest.mock import MagicMock
exec(Path('qa/size91.py').read_text().split('with tempfile.TemporaryDirectory() as td:')[0])
src=Path('qa/artwork89.py').read_text()
exec(src[src.index('de = "Die'):src.index('assert epg_ids')])
sys.path.insert(0,'qa/tests')
from metrics import ImageFont
sys.modules['enigma']=NS(getDesktop=lambda _:NS(size=lambda:NS(width=lambda:width)))
compat=NS(**runpy.run_path(str(p/'compat.py')))
tree=ast.parse((p/'speedy_xtraEventMain.py').read_text())
controls={'TMDBpostersize':('poster','tmdb'),'TVDBpostersize':('poster','tvdb'),
          'imdb_Poster_size':('poster','imdb'),'FANART_Poster_Resize':('poster','fanart'),
          'TVDB_Banner_Size':('banner','tvdb'),'FANART_Banner_Size':('banner','fanart'),
          'posterOutput':('poster',''),'bannerOutput':('banner','')}
dimensions={'poster':(275,385),'banner':(920,220)}
class ConfigSelection:
    def __init__(self,default=False,choices=()):
        self.options=dict(choices)
        self.value=self.default=default
        if choices:assert default in self.options
    def save(self):self.stored=self.value
    def step(self,n):
        values=list(self.options)
        self.value=values[(values.index(self.value)+n)%len(values)]
class ConfigListScreen:
    def keyLeft(self):self['config'].getCurrent()[1].step(-1)
    def keyRight(self):self['config'].getCurrent()[1].step(1)
class Window(dict):
    _speedy_mail=True
    _placeholder=''
    def __init__(self):
        super().__init__(config=NS(list=[],l=NS(setList=lambda items:None),getCurrent=lambda:self.current),
                         Picture=MagicMock(),Picture2=MagicMock(),status=MagicMock())
    def delay(self):pass
    def help(self):pass
    def choose(self,field,size):
        self.current=next(row for row in self['config'].list if len(row)>1 and row[1] is field)
        value='%dx%d'%size
        for n in range(len(field.options)):
            self.keyRight()
            if field.value==value:break
        assert field.value==value and field.options[value]=='%d × %d px'%size
        self.keyLeft()
        assert field.value!=value
        self.keyRight()
        assert field.value==value
def code(nodes):exec(compile(ast.Module(body=nodes,type_ignores=[]),'plugin','exec'),globals())
def assignments(t):
    return {ast.unparse(n.targets[0]).split('.')[-1]:n for n in t.body if isinstance(n,ast.Assign)}
assign=assignments(tree)
with zipfile.ZipFile('qa/speedy_xtraEvent-9.1-FULL.zip') as archive:
    old=assignments(ast.parse(archive.read(str(p/'speedy_xtraEventMain.py'))))
for name in controls:
    if name.endswith('Output'):continue
    def choices(node):return ast.literal_eval(next(k.value for k in node.value.keywords if k.arg=='choices'))
    assert choices(assign[name])[:-1]==choices(old[name])
code([assign['_SETTINGS']]+[n for n in tree.body if getattr(n,'name','')=='save_settings'])
for cls in ('speedy_xtraEvent','speedy_xtraEventManualSearch'):
    c=next(n for n in tree.body if getattr(n,'name',None)==cls)
    c.bases=[ast.Name(id='Window',ctx=ast.Load())]
    c.body=[n for n in c.body if getattr(n,'name',None) in ('speedy_xtraList','msList','keyLeft','keyRight','manual_artwork','append','imdb_options')]
    code([ast.fix_missing_locations(c)])
assert set(controls).issubset(_SETTINGS)
_smart=cfg
for key in _SETTINGS:setattr(cfg,key,ConfigSelection())
for key in ('onoff','poster','banner','tmdb','tvdb','fanart','fanart_banner','tvdb_banner'):getattr(cfg,key).value=True
for key in ('tvdbAPI','tmdbAPI','fanartAPI'):getattr(cfg,key).value='fixture'
labels=json.loads((p/'update.json').read_text())
lng=configparser.ConfigParser(interpolation=None)
lng.read(p/'speedy_xtraEvent.languages',encoding='utf8')
_=str
getConfigListEntry=lambda *args:args
_register_main_menu=lambda:None
menus=[assign[k] for k in [*controls,'PB','srcs']]
def init():
    code(menus)
cache={f.stem:f.read_text().format('#3478c1','#001c202b','/usr') for f in (p/'skins').glob('*.xml')}
count=0
assert len(labels)==11
for lang,_labels in labels.items():
    init()
    main=speedy_xtraEvent()
    main._art_stats=NS(text=_labels)
    manual=speedy_xtraEventManualSearch()
    manual._words=_labels
    cfg.searchModManuel.value=lng.get(lang,'16')
    for width in (1280,1920,2560):
        for cfg.skinSelect.value in 'skin_1 skin_2 neon cinema jade ruby fjord solar iris graphite'.split():
            main.speedy_xtraList()
            for win,kind in ((main,''),(manual,'ManualSearch')):
                xml=compat.layout(NS(screen_xml=lambda k:cache[k]),'speedy_xtraEvent'+kind)
                node=ET.fromstring(xml)
                assert node.get('size')=='%d,%d'%(width,width*9//16)
                widget=node.find('./widget[@name="config"]')
                pixels=int(widget.get('size').split(',')[0])
                font=ImageFont.truetype('',int(widget.get('valueFont').split(';')[1]))
                for key,(cat,source) in controls.items():
                    if win is main and source=='imdb':continue
                    field=getattr(cfg,key)
                    if win is manual:
                        cfg.PB.value=cat+'s'
                        cfg.srcs.value={'tmdb':'TMDB','imdb':'IMDB(poster)','tvdb':'TVDB','fanart':'FANART','':'Bing'}[source]
                        manual.msList()
                    win.choose(field,dimensions[cat])
                    assert font.getbbox(field.options[field.value])[2]<pixels//2
                    field.value=field.default
            count+=1
print(count,'skin x resolution x language combinations, menu navigation, legacy values and value widths OK')
with tempfile.TemporaryDirectory() as td:
    pathLoc=td+'/'
    settings=Path(td)/'settings'
    def persist():settings.write_text(json.dumps({k:getattr(cfg,k).stored for k in controls}))
    configfile=NS(save=persist)
    for k,(category,source) in controls.items():getattr(cfg,k).value='%dx%d'%dimensions[category]
    save_settings()
    init()
    for k,v in json.loads(settings.read_text()).items():
        control=getattr(cfg,k)
        assert v in control.options
        control.value=v
        assert output_size(cfg,*controls[k])==dimensions[controls[k][0]]
    print('All eight saved choices restored after reinitialization')
    for k in controls:getattr(cfg,k).value=getattr(cfg,k).default
    for cat in ('poster','banner','mSearch'):(Path(td)/cat).mkdir()
    cfg.searchType.value='multi'
    cfg.FanartSearchType.value='movies'
    cfg.imgNmbr.value=1
    _sxe.storage_ready=lambda base:True
    _sxe.protected=lambda path:False
    def inspect(path,expected):
        actual=subprocess.check_output(['identify','-format','%wx%h',str(path)]).decode()
        assert actual=='%dx%d'%expected,(path,actual)
        w,h=map(int,subprocess.check_output(['convert',str(path),'-threshold','50%','-trim','-format','%w %h','info:']).split())
        assert abs(w*2-h*3)<=3
    for key,(category,source) in controls.items():
        field=getattr(cfg,key)
        field.value='%dx%d'%dimensions[category]
        search=NS(cfg=cfg,value=lambda name,default:getattr(getattr(cfg,name,None),'value',default))
        size=artwork_scale(search,source or 'fanart',category)
        assert size==dimensions[category]
        if source:
            other='fanart' if source!='fanart' else 'tvdb'
            assert not output_size(cfg,category,other)
        target=Path(td)/category/(key+'.jpg')
        assert save_artwork(get,'https://images/test',str(target),size)
        inspect(target,size)
        if source:
            cfg.PB.value=category+'s'
            cfg.srcs.value='IMDB(poster)' if source=='imdb' else source.upper()
            manual.path=str(target)
            manual.get_manual_search_title=manual.manual_file_title=lambda:'Serie '+key
            manual.append()
            result=Path(td)/category/(_sxe.cache_title('Serie '+key)+'.jpg')
            assert result.read_bytes()==target.read_bytes()
        if source=='tmdb':
            s=ArtworkSearch(fixture,cfg,de,2010)
            assert '/w342/' in s.candidates('poster',['tmdb'])[0][1]
        if source=='imdb':
            with patch.object(requests,'get',fixture):
                assert '_UX342_' in next(manual.imdb_options(NS(ids={'imdb_id':'tt111'})))[1]
        print(key,field.value,'JPEG size and proportions OK')
        field.value=field.default
