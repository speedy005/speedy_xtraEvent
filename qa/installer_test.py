"""Offline gate. Never stops the host GUI or writes into its plugin directory."""
from pathlib import Path
import tempfile,subprocess,zipfile,os
from unittest.mock import patch

def verify(folder,old,full,delta,fresh=True):
    script=folder/'installer.sh'
    subprocess.run(['sh','-n',str(script)],check=True)
    env={'__name__':'installer_tests'}
    code=script.read_text().split("<<'PYTHON'\n",1)[1].rsplit('\nPYTHON',1)[0]
    exec(compile(code,'installer.sh','exec'),env)
    def contents(p):
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None
            return {n[len(env['BASE']):]:z.read(n) for n in z.namelist()}
    target=contents(full)
    def compare(files):
        for n,b in files.items():assert (root/n).read_bytes()==b,n
    def reject(action):
        try:run(action,True)
        except Exception as e:
            assert 'SHA-256 mismatch' in str(e),e
        else:raise AssertionError(action)
    def corrupt(p,action):
        temp=tmp/p.name
        temp.write_bytes(p.read_bytes()+b'x')
        env['HERE']=tmp
        try:reject(action)
        finally:env['HERE']=folder
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work).resolve()
        root=tmp/'usr/lib/enigma2/python'
        root.mkdir(parents=True)
        env.update(ROOT=root,HERE=folder)
        run=env['execute']
        if fresh:
            corrupt(full,'install')
            run('check')
            assert not list(root.iterdir())
            real=os.link
            def fail(src,dst):
                if len(list((root/'Components').rglob('*.py')))>3:raise IOError('injected')
                real(src,dst)
            with patch.object(os,'link',fail):
                try:run('install',True)
                except IOError as e:assert str(e)=='injected',e
                else:raise AssertionError('No failure')
            assert not any(p.is_file() for p in root.rglob('*'))
            run('install',True);compare(target)
            run('check');run('rollback',True)
            assert not any(p.is_file() for p in root.rglob('*'))
            print('FULL: SHA-256 rejection, write failure recovery, install and undo OK')
        with zipfile.ZipFile(old) as z:z.extractall(tmp)
        before=contents(old)
        for n in (env['P']+'default.json',env['P']+'bqts'):
            before[n]=b'private user settings'
            (root/n).write_bytes(before[n])
            target[n]=before[n]
        corrupt(delta,'update')
        compare(before)
        run('check');run('update',True);compare(target);run('check')
        run('rollback',True);compare(before)
        print('UPDATE: SHA-256 rejection, install, settings preservation and exact rollback OK')
    # Exercise cancellation and GUI sequencing without invoking system init.
    import io,sys
    from unittest.mock import Mock
    from contextlib import redirect_stdout
    actions=[]
    def record(*args):actions.append(args)
    with patch.dict(env,execute=record,system_manager=lambda:False,platform_check=lambda:None,space=lambda:None,missing=lambda:[],running=Mock(side_effect=[True,False,False])),patch.object(sys,'argv',['-',str(script),'update']),patch.object(os,'geteuid',return_value=0),patch.object(os,'open',return_value=101),patch('fcntl.flock'),patch('time.sleep'),patch('subprocess.check_call',side_effect=record):
        with patch('builtins.open',return_value=io.StringIO('NO\n')):
            try:env['main']()
            except RuntimeError as err:assert str(err)=='Cancelled'
            else:raise AssertionError
        assert actions==[('update',)]
        actions.clear()
        with patch('builtins.open',return_value=io.StringIO('JA\n')):env['main']()
        assert actions==[('update',),(['init','4'],),('update',True),(['init','3'],)]
        with patch.dict(env,system_manager=lambda:True,running=Mock(side_effect=[True,False,False])),patch('subprocess.run',return_value=Mock(returncode=0)),patch('builtins.open',return_value=io.StringIO('YES\n')):
            actions.clear()
            env['main']()
            assert actions==[('update',),(['systemctl','stop','enigma2.service'],),('update',True),(['systemctl','start','enigma2.service'],)]
    print('GUI confirmation rejected/accepted and restart sequence OK (mocked)')
    # Exercise the configured-feed dependency path and refusals without
    # invoking a package manager on the build host.
    with patch.object(Path,'is_file',return_value=True),patch.object(os,'access',return_value=True),patch.dict(env,space=lambda:None):
        calls=[]
        missing=['python3-requests','python3-pillow']
        def opkg(args):
            calls.append(args)
            if args[1]=='install':missing.remove(args[2])
        with patch.dict(env,missing=lambda:list(missing)),patch('subprocess.check_call',side_effect=opkg):
            env['dependencies'](list(missing))
        assert not missing and [x[1:] for x in calls]==[['update'],['install','python3-requests'],['install','python3-pillow']]
        with patch.dict(env,missing=lambda:['python3-pillow']),patch('subprocess.check_call'):
            try:env['dependencies'](['python3-pillow'])
            except RuntimeError as err:assert 'incomplete' in str(err)
            else:raise AssertionError
    print('Dependency discovery, opkg installation and failed recheck tested with simulated feeds')
