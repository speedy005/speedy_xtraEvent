exec(open('stattest82.py').read().split('with tempfile.TemporaryDirectory()')[0])
import ast
def methods(file,cls,names):
 node=next(c for c in ast.parse((root/file).read_bytes()).body if getattr(c,'name','')==cls)
 g=dict(time=time,os=os,_sxe=NS(**m))
 exec(compile(ast.Module(body=[a for a in node.body if getattr(a,'name',None) in names],type_ignores=[]),file,'exec'),g)
 return {k:g[k] for k in names}
D=type('D',(Window,),methods('speedy_xtraEventDownload.py','speedy_xtraEventDownloads',['refresh_elapsed','prgrs','prgrs2','_apply_progress_bar']))
K=type('K',(),methods('speedy_xtraEventMain.py','_MaskedKey',['getText','getMulti']))
k=K();k.value='unit-test-key';assert k.getMulti(True)==('text','**********')
cfg.plugins.speedy_xtraEvent.tmdbAPI.value=k.value
assert k.value not in m['masked']('error '+k.value)
with tempfile.TemporaryDirectory() as tmp:
 usb=P(tmp)/'media/usb';base=usb/'poster';cache=base/m['NAME']
 cfg.plugins.speedy_xtraEvent.loc.value=str(base)+'/'
 for name in ['poster','backdrop','banner','infos','infosomdb','logo','casts/movie']:(cache/name).mkdir(parents=True)
 for name in ['poster/a.jpg','backdrop/b.png','banner/c.webp','logo/d.png','casts/movie/e.jpg']:image(cache/name)
 for name in ['infos/a.json','infosomdb/b.json']:(cache/name).write_text('{}')
 with patch.dict(m['_art_root'].__globals__,{'_USB':str(usb)}),patch('os.path.ismount',lambda x:x==str(usb)):
  for lang in json.loads((root/'update.json').read_text()):
   w=D()
   keys='infoposter infobackdrop infobanner infoinfos infologo infocasts downloadcount'.split()
   for key in keys+['status2','processed','percent']:w[key]=Label('')
   w['progress']=MagicMock()
   s=m['ImageStats'](w,lang,True)
   w.onLayoutFinish[0]();drain(s)
   assert [w[k].text for k in keys]==list('1112117')
   w._started_at=time.monotonic()-65;w._written=set();w._enqueue_ui_call=MagicMock()
   image(cache/'poster/new.png');w.prgrs(cache/'poster/new.png');w.prgrs(cache/'poster/new.png')
   assert len(w._written)==1
   s.tick();drain(s);assert w['downloadcount'].text=='8'
   w.prgrs2(4,3);w._enqueue_ui_call.assert_called_with('_apply_progress_bar','3 / 4',75)
   w._apply_progress_bar('3 / 4',75);assert w['status2'].text.endswith('00:01:05') and w['processed'].text=='3 / 4'
   w['progress'].setValue.assert_called_with(75);assert w['percent'].text=='75 %'
   m['remove_file'](str(cache/'poster/new.png'));s.tick();drain(s);assert w['downloadcount'].text=='7'
   w.onClose[0]()
 print('11 languages, simulated USB mount, open, writes, nested cast, metadata, deduplication, deletion, clock, progress, masking OK')
