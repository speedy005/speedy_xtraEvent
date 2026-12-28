import os,sys,time,json,io,contextlib,tempfile,subprocess
from pathlib import Path
from unittest.mock import patch
import receiver85 as m

def fake(root,pid,start,ticks,source='exe',io_text=None):
    node=root/str(pid)
    node.mkdir(exist_ok=True)
    for k in ('exe','io'):
        (node/k).unlink(missing_ok=True)
    (node/'comm').write_text('enigma2\n' if source=='comm' else 'UI Main\n')
    (node/'cmdline').write_bytes(b'/usr/bin/enigma2\0--test\0' if source=='cmdline' else b'/bin/sh\0/usr/bin/enigma2\0')
    if source=='exe': (node/'exe').symlink_to('/usr/bin/enigma2 (deleted)')
    if io_text is not None:(node/'io').write_text(io_text)
    fields=['S']+['0']*44
    fields[11:13]=[str(ticks), '30']
    fields[19]=str(start)
    fields[21]=str(32*1048576//m.PAGE)
    (node/'stat').write_text('%s (Main ) thread) '%pid+' '.join(fields))
    return node

def stream(data,seconds,error=False):
    now=[0.0]
    def wait(n):now[0]+=n
    out=io.StringIO()
    with contextlib.redirect_stdout(out),patch.object(m,'snapshot',side_effect=[(v,'missing') for v in data]),patch.object(m.time,'monotonic',side_effect=lambda:now[0]),patch.object(m.time,'sleep',side_effect=wait):
        try:m.measure(seconds)
        except RuntimeError as err:
            assert error,err
            return str(err)
    assert not error
    return [json.loads(l) for l in out.getvalue().splitlines()]

with tempfile.TemporaryDirectory() as d,patch.object(m,'PROC',Path(d)):
    root=Path(d)
    fake(root,1,1,1,'sh')
    assert m.snapshot()[0] is None
    for via in ('exe','comm','cmdline'):
        node=fake(root,42,99,10,via)
        first=m.snapshot()[0]
        assert first['via']==via and first['io']=={}
        assert m.metrics(first,None,0)['io_status']=='unavailable'
    print('Executable with renamed main thread, comm, argv[0], wrapper rejection, missing io OK')
    node=fake(root,42,99,10,io_text='read_bytes: 4096\nwrite_bytes: 0\nrchar: 3\nwchar: 10\n')
    a=m.snapshot()[0]
    fake(root,42,99,10+3*m.HZ,io_text='read_bytes: 8192\nwrite_bytes: 512\nrchar: 9\nwchar: 15\n')
    b=m.snapshot(a)[0]
    r=m.metrics(b,a,2)
    assert r['cpu_one_core_pct']==150 and r['rss_mib']==32 and (r['read_bytes'],r['write_bytes'],r['rchar'],r['wchar'])==(4096,512,6,5)
    fake(root,42,105,1,io_text='rchar: 42\nwchar: 15\n')
    c=m.snapshot(b)[0]
    r=m.metrics(c,b,1)
    assert r['io_status']=='logical_only' and 'cpu_one_core_pct' not in r and 'read_bytes' not in r
    print('CPU 150% over two seconds, RSS 32 MiB, storage and logical deltas, reused PID OK')
    e=dict(c,pid=81,start=220)
    f=dict(e,ticks=e['ticks']+m.HZ)
    rows=stream([a,b,None,None,e,f],5)
    assert rows[-1]['cpu_one_core_pct']==100 and rows[-2]['previous_pid']==42 and rows[-2]['pid']==81
    assert rows[-3]['event']=='waiting_for_gui' and 'cpu_one_core_pct' not in rows[-2]
    assert stream([a,e,f],2)[1]['event']=='new_process_baseline'
    assert 'abgebrochen' in stream([None],180,True)
    assert '60 Sekunden' in stream([a]+[None]*61,180,True)
    assert 'unvollstaendig' in stream([a,b,None],2,True)
    print('Immediate missing PID failure, restart with/without gap, restart timeout and unfinished run OK')

# Cross-check live kernel fields on this test process.
node=Path('/proc')/str(os.getpid())
a=m.read_sample(node,'test')
start=time.monotonic();cpu=time.process_time()
while time.monotonic()-start<0.25:pass
b=m.read_sample(node,'test')
r=m.metrics(b,a,time.monotonic()-start)
expected=100*(time.process_time()-cpu)/(time.monotonic()-start)
rss=int((node/'statm').read_text().split()[1])*m.PAGE/1048576
assert abs(r['cpu_one_core_pct']-expected)<10 and abs(r['rss_mib']-rss)<2
print('Live local Linux /proc vs process_time and statm:',r['cpu_one_core_pct'],round(expected,1),r['rss_mib'],rss)
