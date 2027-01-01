"""Verify the documented command against the release. All network and service calls are simulated."""
import hashlib,io,re,ssl,shlex,subprocess,sys,urllib.request as web,zipfile
from unittest.mock import patch
from pathlib import Path
from xml.etree import ElementTree as ET
installer=Path('installer.sh').read_bytes()
sha=hashlib.sha256(installer).hexdigest()
url='https://github.com/speedy005/speedy_xtraEvent/releases/download/v9.3/installer.sh'
for f in Path('docs/media').glob('*.svg'):ET.parse(f)
for f in Path('packages').glob('*.zip'):
    with zipfile.ZipFile(f) as z:assert all(n.startswith('usr/') for n in z.namelist())
commands=[]
for file in ['README.md','README.de.md']:
    doc=Path(file).read_text()
    links=re.findall(r'\]\(([^)]+)\)',doc)
    for link in links:
        if link.startswith('https:'):assert link==url.split('/releases/')[0]
        elif link.startswith('#'):assert link[1:] in [h.lower().replace(' ','-') for h in re.findall('^## (.+)$',doc,re.M)]
        else:assert Path(link).exists(),link
    cmd,check=re.findall(r'```sh\n([^\n]+)\n```',doc)
    commands.append(cmd)
    assert sha in check and sha in cmd and url in cmd
    assert check.endswith(' && sh installer.sh check')
    subprocess.run(['sh','-c',check.rsplit(' && ',1)[0]],cwd='packages',check=True,stdout=subprocess.DEVNULL)
    for line in [cmd,check]+re.findall(r'`(sh installer.sh [a-z]+)`',doc):
        subprocess.run(['sh','-nc',line],check=True)
    print(file,len(links),'links, anchors and command syntax OK')
assert commands[0]==commands[1]
args=shlex.split(cmd)
assert args[:3]==['python3','-IB','-c']
def test(data,ok):
    def download(target,context,timeout):
        assert target==url and timeout==30 and context.check_hostname and context.verify_mode==ssl.CERT_REQUIRED
        redirect=web.HTTPRedirectHandler()
        assert redirect.redirect_request(web.Request(url),None,302,'',{},'http://example.invalid/') is None
        return io.BytesIO(data)
    launched=[]
    def run(argv):
        assert argv[0]=='/bin/sh' and argv[2]=='auto' and Path(argv[1]).read_bytes()==installer
        launched.append(True)
        return 0
    scope={}
    with patch.object(web.HTTPRedirectHandler,'redirect_request',web.HTTPRedirectHandler.redirect_request),patch.object(web,'urlopen',download),patch.object(subprocess,'call',run):
        try:exec(args[3],scope)
        except SystemExit as exc:assert exc.code==(0 if ok else 'STOP: SHA-256')
        else:raise AssertionError
    assert bool(launched)==ok
    if ok:scope['d'].cleanup()
test(installer,True)
for data in [b'',installer[:-1],installer+b'x',b'x'*131074]:test(data,False)
print('Verified installer executed only after SHA-256 match. HTTP redirect, corruption, missing, truncated and oversized data rejected.')
g={'__name__':'fixture'}
exec(installer.decode().split("<<'PYTHON'\n",1)[1].rsplit('\nPYTHON',1)[0],g)
class Reply(io.BytesIO):status=200
def respond(client,url,timeout):
    assert timeout==30 and url.endswith('9.3-FULL.zip')
    return Reply(b'corrupt')
with patch.object(web.OpenerDirector,'open',respond):
    try:g['fetch_package']('FULL')
    except RuntimeError as err:assert 'Invalid download' in str(err)
    else:raise AssertionError
print('Corrupt package rejected before installation')
