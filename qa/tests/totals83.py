exec(open('live82.py').read().split('with tempfile.TemporaryDirectory() as tmp:')[0])
translations=json.loads((root/'update.json').read_bytes())
counts=dict(poster=12831,backdrop=26836,banner=5528,logo=3948,casts=135,infos=21751,imdb=1012,logos=493,tmdb=11123)
rows=[(n,v) for n,v in counts.items() if n!='infos']
result=(sum(v for k,v in rows),(m['_art_pages'](rows),[[]]),counts)
assert result[0]==61906
for lang,t in translations.items():
 assert set(t)==set(translations['en']) and all(t.values())
 sep={'fr':' ','ru':' ','pl':' ','ar':'٬','en':','}.get(lang,'.')
 for download in (False,True):
  w=D()
  for k in 'infoposter infobackdrop infobanner infoinfos infologo infocasts downloadcount'.split():w[k]=Label('')
  s=m['ImageStats'](w,lang,download)
  s.visible=True
  s.base=cfg.plugins.speedy_xtraEvent.loc.value
  s.show_counts((0,{}))
  assert w['inventory_note'].text==t['counting']
  for errors in (set(),{'banner'},{'tmdb'},{'infosomdb'}):
   s.cancelled.errors=len(errors)
   s.cancelled.bad_folders=errors
   s.done(result)
   assert w['downloadcount' if download else 'art_total'].text==('71'+sep+'029' if download else '61'+sep+'906')
   assert w['infobanner' if download else 'art_count2'].text=='5'+sep+'528'
   incomplete=bool(errors-({'tmdb'} if download else set()))
   assert w['inventory_note'].text==t['incomplete' if incomplete else 'files_note' if download else 'images_note']
  s.close()
for p in (root/'skins').glob('*.xml'):
 r=ET.fromstring(p.read_text().format('#3478c1','#101e30','/usr'))
 if r.find("widget[@name='inventory_note']") is None:continue
 for e in r.findall('widget'):
  key=e.get('name','')
  if key.startswith(('column','art_')) or key in ('infoposter','infobackdrop','infobanner','infoinfos','infologo','infocasts','downloadcount','inventory_note'):
   assert e.get('transparent')=='0' and len(e.get('backgroundColor'))==7,(p,key)
 for e in r.findall('eLabel'):
  assert len(e.get('backgroundColor'))==7,(p,e.attrib)
print('11 languages: 61,906 images, 71,029 files, separate error states, opaque statistic rows OK')
