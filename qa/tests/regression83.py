exec(open('live82.py').read().split('with tempfile.TemporaryDirectory() as tmp:')[0])
with tempfile.TemporaryDirectory() as tmp:
 base=P(tmp)/'volume'
 folder=base/m['NAME']/'poster'
 folder.mkdir(parents=True)
 image(folder/'sample.jpg')
 alias=P(tmp)/'hdd'
 alias.symlink_to(base)
 for mode in ('normal','no unicodedata','alias','slow'):
  cfg.plugins.speedy_xtraEvent.loc.value=str(alias if mode=='alias' else base)
  for download in (False,True):
   w=D()
   for key in 'infoposter infobackdrop infobanner infoinfos infologo infocasts downloadcount'.split():w[key]=Label('')
   s=m['ImageStats'](w,'de',download)
   with patch.dict(sys.modules,{'unicodedata':None} if mode=='no unicodedata' else {}):
    s.show()
    if mode=='slow':
     s.started=getattr(s,'started',time.monotonic())-61
     s.tick()
    drain(s)
   print(mode,'download' if download else 'main',s.data)
   assert s.data==1
   s.close()
