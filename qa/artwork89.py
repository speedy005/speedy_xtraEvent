"""Offline provider contracts, real lookup, batch and manual paths, no credentials."""
import ast, json, os, re, sys, tempfile, time, subprocess, configparser
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace as NS
from urllib.parse import quote
import requests

p = next(Path("usr").rglob("speedy_xtraTitleHelper.py")).parent
cfg = NS()
for key in "tmdbAPI tvdbAPI fanartAPI".split():
    setattr(cfg, key, NS(value="fake"))
for key in "tmdb tvdb fanart fanart_banner tmdb_backdrop maze poster banner backdrop logoFiles castsFiles onoff".split():
    setattr(cfg, key, NS(value=True))
for key in "info extra3".split():
    setattr(cfg, key, NS(value=False))
config = NS(plugins=NS(speedy_xtraEvent=cfg))
_sxe = Mock()
_sxe.checked = lambda t: t
clean_search_title=lambda title: title
names_env=dict(os=os,json=json,cache=lambda:pathLoc)
source=(p/"compat.py").read_text()
exec(source[source.index('def event_title('):source.index('def checked(')],names_env)
for field in ('cache_names','cache_title','cache_path','cache_paths','legacy_cache_title','usable_title'):
    setattr(_sxe,field,names_env[field])
_sxe.existing_image = lambda t, case: os.path.exists(t)
_sxe.captions.return_value = dict(columns=["Poster","Backdrop","Banner","Info"], titles="Total")
logout = lambda **kwargs: None
helper_log = lambda *args: None
should_skip_event = lambda title: False
lang = "de"
exec("def artwork_key" + (p/"speedy_xtraTitleHelper.py").read_text().split("def artwork_key", 1)[1])

de = "Die Rückkehr"
original = "Le Retour"
movie = dict(id=14, media_type="movie", title=de, original_title=original, release_date="2010-03-01")
show = dict(id=16, media_type="tv", name=de, original_name="The Return", first_air_date="2020-06-08")
calls = []
def fixture(url, **kw):
    params = kw.get("params", {})
    calls.append((url, params))
    doc, content = {}, b""
    if "/search/multi" in url:
        assert params["query"] == de
        doc = dict(results=[dict(movie, id=12, release_date="1970-01-01"), movie, show])
    elif "/find/" in url:
        doc = dict(tv_results=[show])
    elif url.endswith("/credits"):
        doc = {"cast":[dict(name="A",character="B",profile_path="/cast.jpg")]}
    elif "/movie/14" in url or "/tv/16" in url:
        doc = dict(movie if "/movie/" in url else show)
        doc["external_ids"] = dict(imdb_id="tt111") if "/movie/" in url else dict(tvdb_id=88,imdb_id="tt222")
        doc["translations"] = {"translations":[dict(iso_639_1="en", data=dict(title="The Return"))]}
        doc["images"] = {key:[dict(iso_639_1="en",file_path="/en.jpg"),dict(iso_639_1="fr",file_path="/fr.jpg")] for key in ("posters","logos","backdrops")}
    elif "fanart.tv" in url:
        doc = {key:[dict(lang="en",url="https://images/en.jpg"),dict(lang="de",url="https://images/de.jpg")]
               for key in ("movieposter","moviebanner","moviebackground","tvbanner","tvposter","showbackground")}
    elif "GetSeries.php" in url:
        content = b"<Data><Series><seriesid>88</seriesid><SeriesName>The Return</SeriesName><FirstAired>2020</FirstAired></Series></Data>"
    elif "banners.xml" in url:
        content = b"<Banners><Banner><Language>de</Language><BannerType>poster</BannerType><BannerPath>de.jpg</BannerPath></Banner></Banners>"
    elif "tvmaze.com" in url:
        doc = [dict(show=dict(id=42, name="The Return", premiered="2020", externals=dict(thetvdb=88,imdb="tt222"),image=dict(medium="https://images/maze.jpg")))]
    elif "tvmovie.de" in url:
        doc = dict(results=[dict(title=original, year=2010, images=[dict(filepath={"android-image-320-180":"https://images/tvm.jpg"})])]) if params["q"]==original else {}
    elif "bing.com" in url:
        content = b'&quot;murl&quot;:&quot;https://images/bing.jpg&quot;'
    elif "google.com" in url:
        content = b'],["https://images/google.jpg",100,200]'
    elif "imdb.com" in url:
        content = b'<img src="https://m.media-amazon.com/images/foo._V1_x.jpg">'
    else:
        content = Path("qa/tests/ONLINE.png").read_bytes()
    response = requests.Response()
    response.status_code = 200
    response._content = content or json.dumps(doc).encode()
    response._content_consumed = True
    response.encoding = "utf-8"
    return response

assert epg_ids("IMDb: tt222, TMDB-ID=16 TVDB:88") == dict(imdb_id="tt222",tmdb_id="16",tvdb_id="88")
assert epg_year("Film (1999)")=="1999" and epg_year("Film","USA 2004")=="2004"
film = ArtworkSearch(fixture,cfg,de,2010)
assert film.names==[de,original,"The Return"] and film.ids["tmdb_id"]=="14"
assert film.candidates("poster",["tmdb","fanart"])[0]==("fanart","https://images/de.jpg")
assert film.candidates("backdrop",["tmdb"])==[("tmdb","https://image.tmdb.org/t/p/original/en.jpg")]
assert film.candidates("backdrop",["extra"])==[("extra","https://images/tvm.jpg")]
assert any("/movies/14" in url for url,_ in calls)
assert {item[1] for item in film.web("backdrop",["google","bing"])}=={"https://images/google.jpg","https://images/bing.jpg"}
assert any(original in q.get("q","") for _,q in calls)
for year in ("",1999):
    bad=ArtworkSearch(fixture,cfg,de,year)
    assert bad.blocked and bad.names==[de] and not bad.candidates("poster",["tmdb","fanart"])
series=ArtworkSearch(fixture,cfg,de,2020)
assert series.ids["tvdb_id"]=="88" and series.kind=="tv"
assert series.candidates("poster",["tvdb"])[0][1].endswith("banners/de.jpg")
assert series.candidates("banner",["fanart"])[0][1].endswith("/de.jpg")
assert any("/tv/88" in url for url,_ in calls)
assert series.candidates("poster",["maze"])[0][1].endswith("/maze.jpg")
assert any(q.get("q")=="The Return" and "tvmaze" in url for url,q in calls)
assert ArtworkSearch(fixture,cfg,de,0,{"imdb_id":"tt222"}).kind=="tv"
assert ArtworkSearch(fixture,cfg,de,2020,{"tvdb_id":"99"}).blocked
assert ArtworkSearch(fixture,cfg,de,1970,{"media_type":"movie","tmdb_id":14}).blocked
assert ArtworkSearch(fixture,cfg,de,2010,{"tmdb_id":14}).hit["id"]==14
print("Movie, remake, series, original and English alias, four ID paths, ambiguous and conflicting results, DE/EN ordering OK")

def methods(file, names):
    funcs=[node for node in ast.walk(ast.parse(file.read_bytes())) if isinstance(node,ast.FunctionDef) and node.name in names]
    assert len(funcs)==len(names)
    exec(compile(ast.Module(body=funcs,type_ignores=[]),str(file),"exec"),globals())
methods(p/"speedy_xtraEventDownload.py",["_run_batch","download_casts"])
methods(p/"speedy_xtraEventMain.py",["manual_artwork","imdb_options"])
try:
    from PIL import Image
    print("Pillow available")
except ImportError:
    # Exercise the image interface with a real codec on minimal Linux test hosts.
    class Image:
        width = height = 100
        DecompressionBombError = ValueError
        @classmethod
        def open(cls, data):
            im=cls()
            im.data=data.read()
            return im
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def load(self):
            if subprocess.run(["identify","-"],input=self.data,capture_output=True).returncode:
                raise OSError("invalid")
        def convert(self,mode):return self
        def save(self,out,fmt,**kw):
            out.write(subprocess.check_output(["convert","-",fmt+":-"],input=self.data))
    sys.modules["PIL"]=NS(Image=Image)
    print("Pillow absent, testing codec interface with ImageMagick")
with tempfile.TemporaryDirectory() as td:
    pathLoc=td+"/"
    base=Path(td)
    for name in ("poster","backdrop","banner","logo","mSearch","casts","infos","infosomdb"):
        (base/name).mkdir()
    job=Mock(epg_ids={},_cache_path=pathLoc,titles=[de],year=["2010"])
    job._get=fixture
    job.download_casts=lambda search,name:download_casts(job,search,name)
    real_open=open
    def redirect(path,*args,**kwargs):
        return real_open(base/"report" if path=="/tmp/speedy_xtra_report" else path,*args,**kwargs)
    with patch("builtins.open",redirect):
        _run_batch(job)
        assert not _sxe.diagnose.called, _sxe.diagnose.call_args
        assert not job.delete_oldfilesposter.called and not job.delete_old_dirs_casts.called
        for folder in ("poster","banner","backdrop","logo"):
            image=base/folder/(de+(".png" if folder=="logo" else ".jpg"))
            assert image.is_file() and image.stat().st_size>0, image
            subprocess.run(["identify",str(image)],stdout=subprocess.DEVNULL,check=True)
        assert (base/"casts"/de/"00 A - B.jpg").is_file()
        assert artwork_identity(td,de)["tmdb_id"]=="14"
        assert not any(original in str(f) for f in base.rglob("*"))
        before={f:(f.read_bytes(),f.stat().st_mtime_ns) for f in base.rglob("*") if f.suffix in (".jpg",".png")}
        _run_batch(job)
        assert all((f.read_bytes(),f.stat().st_mtime_ns)==v for f,v in before.items())
    cfg.PB=NS(value="posters")
    cfg.srcs=NS(value="TMDB")
    cfg.searchType=NS(value="multi")
    cfg.searchMANUELyear=NS(value=2010)
    cfg.imgNmbr=NS(value=1)
    cfg.imdb_Poster_size=NS(value=200)
    job._words=dict(messages=["","",""], no_result="none")
    job.get_manual_search_title.return_value=job.manual_file_title.return_value=de
    job.imdb_options=lambda s:imdb_options(job,s)
    with patch.object(requests,"get",fixture):
        manual_artwork(job)
        assert (base/"mSearch"/(de+"-posters-1.jpg")).is_file()
        cfg.srcs.value="IMDB(poster)"
        manual_artwork(job)
        assert (base/"mSearch"/(de+"-poster-1.jpg")).is_file()
        assert any("/title/tt111/" in u for u,_ in calls)
    for category in ("poster","backdrop","logo"):
        target=base/category/("Test.png" if category=="logo" else "Test.jpg")
        assert ondemand_artwork(fixture,de,2010,category,str(target))
        assert not ondemand_artwork(fixture,de,2010,category,str(target))
    bad_response = fixture("https://images/bad")
    bad_response._content = b"broken"
    assert not save_artwork(lambda *a,**k:bad_response,"https://images/bad",str(base/"bad.jpg"))
    truncated = fixture("https://images/short")
    truncated.headers["Content-Length"] = str(len(truncated.content)+1)
    assert not save_artwork(lambda *a,**k:truncated,"https://images/short",str(base/"bad.jpg"))
    assert not (base/"bad.jpg").exists()
print("Batch downloads, cast, manual search, IMDb ID, on-demand, cache reuse, JPEG/PNG and broken payload OK")

# Use the shipped elCinema parser, with local HTML for the detail page.
from html import unescape
import types
module = types.ModuleType("qa.speedy_xtraElcinema")
module.__dict__.update(re=re, safe_str=lambda value:str(value or "").strip(), unescape=unescape, _log=lambda line:None)
parser = ast.parse((p/"speedy_xtraElcinema.py").read_bytes())
parser.body=[node for node in parser.body if isinstance(node,ast.FunctionDef) and 45<=node.lineno<=219]
exec(compile(parser,"elcinema","exec"),module.__dict__)
def cinema(url, **kw):
    if "ajaxable" in url:
        return NS(text="/work/100" if kw["params"]["q"]==original else "")
    if "elcinema.com/work" in url:
        return NS(text='<input id="title-en" value="Le Retour"> (2010) <meta property="og:image" content="https://images/elcinema.jpg">')
    return fixture(url,**kw)
with patch.dict(sys.modules,{"qa.speedy_xtraElcinema":module}), patch.dict(globals(),{"__package__":"qa"}):
    assert ArtworkSearch(cinema,cfg,de,2010).candidates("poster",["elcinema"])==[("elcinema","https://images/elcinema.jpg")]
print("elCinema original-title and release-year match OK")

# All installed languages must describe the same release.
translations = configparser.ConfigParser(interpolation=None)
translations.read(p/"speedy_xtraEvent.languages",encoding="utf-8")
notes = json.loads((p/"changelog.json").read_bytes())["9.3"]
assert len(notes)==11 and set(translations.sections())==set(notes)==set(json.loads((p/"update.json").read_bytes()))
assert all(translations[code]["29"]==message for code,message in notes.items())
print("11 release summaries, help and update dictionaries aligned")
