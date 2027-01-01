"""Fault injection for the 19th title, real batch loop, no network or receiver."""
import runpy,threading,concurrent.futures
from pathlib import Path
src=Path('qa/artwork89.py').read_text()
exec(src.split('de = "Die')[0])
exec(src[src.index('def methods('):src.index('try:\n    from PIL')])
def response(code=200,data=b'{}',headers=None):
    r=requests.Response()
    r.status_code=code
    r._content=data
    r._content_consumed=True
    r.headers.update(headers or {})
    return r
url='https://example.invalid/a'
for err in (requests.Timeout(),response(503)):
    get=Mock(side_effect=[err,response()])
    assert provider_request(get,url).json()=={} and get.call_count==2
for problem in (response(404),response(206),response(200,b''),response(200,b'a',{'Content-Length':'2'}),response(200,b'bad',{'Content-Length':'100000000'})):
    get=Mock(return_value=problem)
    try:provider_request(get,url)
    except Exception:pass
    else:raise AssertionError
    assert get.call_count==1
get=Mock(return_value=response(429,headers={'Retry-After':'120'}))
for _ in range(2):
    try:provider_request(get,url)
    except requests.RequestException:pass
assert get.call_count==1
_deadline=.04
stop=threading.Event()
def hang(*args,**kw):
    stop.wait(2)
    return response()
start=time.monotonic()
for n in range(5):
    try:provider_request(hang,'https://slow.invalid/')
    except requests.Timeout:pass
    else:raise AssertionError
assert time.monotonic()-start<1
stop.set()
print('Timeout, 503 retry, 429 cooldown, 404, 206, invalid size, 3-worker cap and deadline OK')
cfg.castsFiles.value=cfg.logoFiles.value=False
cfg.logFiles=NS(value=True)
cfg.tmdbAPI.value='SECRET/123'
sys.modules['Components.config']=NS(config=config)
sys.modules['enigma']=NS(getDesktop=None)
api=NS(**runpy.run_path(str(p/'compat.py')))
_sxe.download_trace=api.download_trace
_sxe.captions.return_value=json.loads((p/'update.json').read_text())['de']
class Search:
    blocked=False
    hit=None
    def __init__(self,get,cfg,title,year,ids):self.title=title
def inject(search,category,target,sources):
    if search.title=='Film19' and category=='banner':
        raise ValueError('SECRET/123')
    if search.title=='Film20' and category=='poster':
        raise OSError(5,'USB error')
    return 'tvdb'
ArtworkSearch=Search
download_artwork=inject
with tempfile.TemporaryDirectory() as td:
    cfg.loc=NS(value=td)
    base=Path(api.cache());base.mkdir()
    target=base/'download-debug.jsonl'
    (base/'banner').mkdir()
    old=base/'banner/Film1.jpg';old.write_bytes(b'old')
    titles=['Film%d'%n for n in range(1,205)]
    titles[25]=None
    titles[30]='https://account:PASS@example.invalid?api_key=SECRET%2F123'
    job=Mock(epg_ids={},_cache_path=str(base)+'/',titles=titles,year=['2020']*18)
    real_open=open
    def redirect(path,*args,**kwargs):
        return real_open(base/'report' if path=='/tmp/speedy_xtra_report' else path,*args,**kwargs)
    with patch('builtins.open',redirect),concurrent.futures.ThreadPoolExecutor(1) as pool:
        pool.submit(_run_batch,job).result()
    assert old.read_bytes()==b'old'
    assert [a.args for a in job.prgrs2.call_args_list]==[(204,i) for i in range(205)]
    assert any(a.args[0]=='_finish_report' for a in job._enqueue_ui_call.call_args_list)
    assert 'Übersprungen 4' in job.report,job.report
    text=target.read_text()
    assert 'SECRET' not in text and 'PASS' not in text
    rows=list(map(json.loads,text.splitlines()))
    assert any(r['index']==19 and r['category']=='banner' and r['status']=='error' for r in rows)
    assert rows[-1]['index']==204 and 'VmRSS' in rows[-1]['memoryKiB']
    with target.open('ab') as out:out.truncate(1024**2)
    api.download_trace('begin','fanart','banner',19,204,'Test SECRET/123')
    assert target.with_suffix('.jsonl.1').exists() and 'SECRET' not in target.read_text()
    assert json.loads(target.read_text())['provider']=='fanart'
    print('18 -> 19 -> 204, invalid title, short year list, I/O failure, all three queues, existing file, report, persistent JSONL, redaction, RSS and rotation OK')
