"""UTF-8 component safety, concurrent ownership, lookup and backward compatibility."""
from pathlib import Path
import tempfile,concurrent.futures,runpy,sys
from types import SimpleNamespace as NS
sys.modules['enigma']=NS(getDesktop=None)
sys.modules['Components.config']=NS(config=NS())
a=NS(**runpy.run_path(str(next(Path('usr').rglob('compat.py')))))
examples={'der hannes teil 1':'der hannes teil 1','Der Hannes Teil 2':'Der Hannes Teil 2','Der Hannes Teil II':'Der Hannes Teil II','Spiderman I':'Spiderman I','Spiderman 1':'Spiderman 1','Spiderman II':'Spiderman II','Spiderman 2':'Spiderman 2','Star Trek: Discovery':'Star Trek Discovery','Spider-Man: No Way Home':'Spider-Man No Way Home',
'Tatort (2026)':'Tatort 2026','Mission: Impossible - Fallout':'Mission Impossible - Fallout',
'Wer weiß denn sowas?':'Wer weiß denn sowas','Boulevard der Dämmerung':'Boulevard der Dämmerung',
'„A“ [B]   !!C\\/D':'A B CD','ÄÖÜ äöü ß':'ÄÖÜ äöü ß','مصر [٢٠٢٦]':'مصر ٢٠٢٦','Αθήνα!':'Αθήνα',
'Tu\u0308r':'Tür'}
for v,t in examples.items():assert a.cache_title(v)==t,(v,a.cache_title(v))
for invalid in [None,False,123,'  ','../','⚡()','???',b'\xff','https://foo.invalid','-']:
    assert not a.usable_title(invalid)
assert len(a.cache_title('ä'*500).encode())<=200
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    def keys(title,**opts):return a.cache_names(title,root=root,**opts)
    for folder,suffix in [('poster','.jpg'),('banner','.jpg'),('backdrop','.jpg'),('logo','.png'),('infos','.json'),('EMC','-poster.jpg'),('mSearch','-posters-1.jpg'),('casts','')]:
        parent=root/folder;parent.mkdir()
        for title,stem in examples.items():
            dest=Path(a.cache_path(parent,title,suffix))
            assert dest.name==stem+suffix
            legacy=parent/(a.legacy_cache_title(title)+suffix)
            legacy.write_bytes(b'old')
            assert Path(a.cache_path(parent,title,suffix))==legacy
            assert legacy.read_bytes()==b'old'
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        results=list(pool.map(lambda t:keys(t,reserve=True)[0],['Film!','Film?','Film','Film:','Film/']*5))
    assert len(set(results))==5 and results==results[:5]*5
    k=keys('Titel',year=1999,ids={'tmdb_id':1},reserve=True)[0]
    k2=keys('Titel',year=2020,ids={'tmdb_id':2},reserve=True)[0]
    k3=keys('Titel',year=2020,ids={'tmdb_id':3},reserve=True)[0]
    assert len({k,k2,k3})==3 and keys('Titel')==()
    assert keys('Titel',ids={'tmdb_id':2})==(k2,)
    assert keys('Titel',year=1999)==(k,)
    assert keys('Titel',year=2020)==()
    assert keys('Titel',year=2020,ids={'tmdb_id':3})==(k3,)
print('German examples, Unicode, invalid input, 8 legacy paths, collisions, parallel requests and ambiguous remakes OK')
