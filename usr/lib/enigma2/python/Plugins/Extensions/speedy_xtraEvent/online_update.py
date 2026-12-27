# -*- coding: utf-8 -*-
"""Private GitHub release client and rollback journal for speedy_xtraEvent."""
from __future__ import absolute_import
import contextlib
import fcntl
import hashlib
import io
import json
import os
import re
import stat
import tempfile
import time
import zipfile

try:
    from urllib.parse import urlsplit
except ImportError:
    from urlparse import urlsplit

REPO = 'speedy005/speedy_xtraEvent'
API = 'https://api.github.com/repos/' + REPO
WEB = 'https://github.com/' + REPO
BASE = 'usr/lib/enigma2/python/'
PLUGIN = 'Plugins/Extensions/speedy_xtraEvent/'
VERSION = PLUGIN + 'version'
MANIFEST = PLUGIN + 'managed.sha256'
FIXED = (PLUGIN + 'plugin.py', PLUGIN + 'online_update.py')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
STORE = os.path.join(ROOT, '.speedy_xtraEvent-updates')
STATE = os.path.join(STORE, 'state.json')
MAX_ZIP = 12 * 1024 * 1024
MAX_FILES = 32 * 1024 * 1024
# A release cannot extend its own write permissions.
PATH_HASH = '42050a1b8a19dd083c0e7f7537d678055e2379ed47e0debfb5cefb1f5f0b5b3a'


class UpdateError(Exception):
    def __init__(self, code, paths=()):
        Exception.__init__(self, code)
        self.paths = tuple(paths)


def require(ok, code='invalid'):
    if not ok:
        raise UpdateError(code)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def number(value):
    require(isinstance(value, (type(''), type(u''))) and
            re.match(r'^(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){1,3}\Z', value))
    fields = [int(x) for x in value.split('.')]
    return tuple(fields + [0] * (4 - len(fields)))


def _get(url, limit, asset=False):
    import requests
    session = requests.Session()
    session.trust_env = False
    started = time.time()
    try:
        for attempt in range(2):
            r = session.get(url, headers={'User-Agent': 'speedy_xtraEvent',
                                        'Accept': 'application/octet-stream' if asset else 'application/vnd.github+json',
                                        'Accept-Encoding': 'identity'},
                            stream=True, allow_redirects=False, verify=True, timeout=(6, 12))
            try:
                if asset and not attempt and r.status_code in (301, 302, 303, 307, 308):
                    url = r.headers.get('Location', '')
                    target = urlsplit(url)
                    require(target.scheme == 'https' and target.netloc == 'release-assets.githubusercontent.com')
                    continue
                require(r.status_code == 200, 'offline')
                require(r.headers.get('Content-Encoding', 'identity') == 'identity')
                size = int(r.headers.get('Content-Length', '0'))
                require(0 <= size <= limit)
                out = io.BytesIO()
                for block in r.iter_content(65536):
                    require(time.time() - started < 90, 'offline')
                    require(out.tell() + len(block) <= limit)
                    out.write(block)
                require(not size or size == out.tell(), 'offline')
                return out.getvalue()
            finally:
                r.close()
        raise UpdateError('offline')
    except requests.RequestException:
        raise UpdateError('offline')
    finally:
        session.close()


def latest():
    repo = json.loads(_get(API, 512000).decode('utf-8'))
    require(repo['full_name'] == REPO and repo['owner']['id'] == 67871007 and not repo['private'])
    release = json.loads(_get(API + '/releases/latest', 1024000).decode('utf-8'))
    require(release['draft'] is False and release['prerelease'] is False)
    tag = release['tag_name']
    version = tag[1:] if tag.startswith('v') else tag
    number(version)
    if number(version) <= number(installed()):
        return dict(version=version, notes=(release.get('body') or '')[:24000])
    name = 'speedy_xtraEvent-' + version + '-Update.zip'
    assets = [item for item in release['assets'] if item['name'] == name]
    require(len(assets) == 1)
    item = assets[0]
    url = WEB + '/releases/download/' + tag + '/' + name
    require(item['browser_download_url'] == url and item['state'] == 'uploaded')
    require(0 < item['size'] <= MAX_ZIP)
    digest = item.get('digest') or ''
    require(re.match(r'^sha256:[0-9a-f]{64}\Z', digest), 'checksum')
    notes = (release.get('body') or '').strip()
    require(notes and len(notes) <= 24000)
    return dict(version=version, notes=notes, size=item['size'], digest=digest[7:], url=url)


def _read(path, limit=MAX_FILES):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as f:
        st = os.fstat(fd)
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_size <= limit)
        data = f.read(limit + 1)
        require(len(data) == st.st_size)
        return data


def _path(name):
    path = os.path.join(ROOT, name)
    require(os.path.realpath(path) == path and os.path.dirname(path).startswith(ROOT + '/'))
    return path


def installed():
    value = _read(_path(VERSION), 30).decode('ascii').strip()
    number(value)
    return value


def _manifest(blob):
    entries = json.loads(blob.decode('ascii'))
    require(isinstance(entries, dict))
    require(sha(('\n'.join(sorted(entries)) + '\n').encode('ascii')) == PATH_HASH)
    require(all(re.match(r'^[0-9a-f]{64}\Z', val) for val in entries.values()))
    return entries


def _snapshot():
    """Capture actual bytes, including any local edits, for backup and race checks."""
    raw = _read(_path(MANIFEST), 65536)
    expected = _manifest(raw)
    result = {MANIFEST: raw}
    for name in sorted(expected):
        try:
            content = _read(_path(name))
        except (OSError, IOError, UpdateError):
            raise UpdateError('unreadable', [name])
        result[name] = content
    return result


def _check_source(files, replacing=()):
    # Only the verified package may supersede locally edited program files.
    expected = _manifest(files[MANIFEST])
    differences = sorted(n for n, digest in expected.items()
                         if n not in replacing and sha(files[n]) != digest)
    if differences:
        only_renderers = all(n.startswith('Components/Renderer/') for n in differences)
        raise UpdateError('renderer' if only_renderers else 'local_hash', differences)


def _local():
    files = _snapshot()
    _check_source(files)
    return files


def _unpack(data, old, release):
    require(len(data) == release['size'] and sha(data) == release['digest'], 'checksum')
    names = set(BASE + n for n in old if n not in FIXED)
    result = old.copy()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        found = set(archive.namelist())
        require(len(archive.infolist()) == len(found) and found <= names)
        require(BASE + MANIFEST in found and BASE + VERSION in found)
        require(sum(i.file_size for i in archive.infolist()) <= MAX_FILES)
        replacing = set(n[len(BASE):] for n in found)
        for info in archive.infolist():
            require(info.filename == info.orig_filename and not info.flag_bits & 1)
            require(info.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED))
            require(stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG))
            name = info.filename[len(BASE):]
            content = archive.read(info)
            require(len(content) == info.file_size)
            if name.endswith('.py'):
                compile(content, name, 'exec', 0, True)
            result[name] = content
    require(result[VERSION].decode('ascii').strip() == release['version'])
    history = json.loads(result[PLUGIN + 'changelog.json'].decode('utf-8'))
    require(set(history[release['version']]) == set('en de tr ru ar fr es it pt pl el'.split()))
    require(all(v.strip() for v in history[release['version']].values()))
    _check_source(old, replacing)
    expected = _manifest(result[MANIFEST])
    differences = sorted(n for n, h in expected.items() if sha(result[n]) != h)
    if differences:
        raise UpdateError('target_hash', differences)
    return result


def _sync(directory):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _write(path, content, before=None):
    folder = os.path.dirname(path)
    require(os.path.realpath(folder) == folder)
    fd, tmp = tempfile.mkstemp(prefix='.sxe-', dir=folder)
    try:
        with os.fdopen(fd, 'wb') as f:
            if before is not None:
                st = os.lstat(path)
                os.fchmod(f.fileno(), stat.S_IMODE(st.st_mode) & 0o777)
                # A same-size edit within one second must invalidate old bytecode.
                if path.endswith('.py') and int(st.st_mtime) == int(time.time()):
                    f.write(content)
                    f.flush()
                    os.utime(tmp, (time.time(), int(st.st_mtime) + 1))
                else:
                    f.write(content)
            else:
                f.write(content)
            f.flush()
            os.fsync(f.fileno())
        require(_read(tmp) == content, 'checksum')
        if before is not None:
            require(_read(path) == before, 'modified')
        os.rename(tmp, path)
        tmp = None
        _sync(folder)
    finally:
        if tmp is not None:
            os.unlink(tmp)


@contextlib.contextmanager
def _lock():
    if not os.path.lexists(STORE):
        os.mkdir(STORE, 0o700)
        _sync(ROOT)
    require(os.path.realpath(STORE) == STORE)
    fd = os.open(STORE, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        st = os.fstat(fd)
        require(st.st_uid == os.geteuid() and not st.st_mode & 0o022)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def _save(state):
    _write(STATE, json.dumps(state, sort_keys=True).encode('ascii'))


def _state():
    if not os.path.lexists(STATE):
        return {}
    return json.loads(_read(STATE, 256000).decode('ascii'))


def _space(current, changed):
    info = os.statvfs(ROOT)
    block = max(info.f_frsize, 4096)
    require(all(os.stat(_path(k)).st_dev == os.stat(ROOT).st_dev for k in current))
    need = sum(len(v) + block for v in current.values()) + max(len(v) for v in changed.values())
    require(info.f_bavail * info.f_frsize > need + 4 * 1024 * 1024 and
            (not info.f_files or info.f_favail > len(current) + 12), 'space')


def _backup(old, new):
    # Store only managed program files. The snapshot is never imported as code.
    folder = tempfile.mkdtemp(prefix='backup-', dir=STORE)
    for n in sorted(old):
        _write(os.path.join(folder, sha(n.encode('ascii'))), old[n])
    _sync(STORE)
    # The release manifest may describe the unedited version. Rollback must
    # verify the exact bytes that were present, not the release defaults.
    ticket = dict(folder=os.path.basename(folder), manifest=sha(old[MANIFEST]),
                  before=dict((k, sha(v)) for k, v in old.items() if k != MANIFEST),
                  after=dict((k, sha(v)) for k, v in new.items()))
    require(_restore_data(ticket) == old, 'checksum')
    return ticket


def _restore_data(ticket):
    name = ticket['folder']
    require(re.match(r'^backup-[a-zA-Z0-9_-]+\Z', name))
    folder = os.path.join(STORE, name)
    require(os.path.realpath(folder) == folder)
    def get(n):
        return _read(os.path.join(folder, sha(n.encode('ascii'))))
    raw = get(MANIFEST)
    require(sha(raw) == ticket['manifest'], 'checksum')
    expected = _manifest(raw)
    require(set(ticket['after']) == set(expected) | {MANIFEST})
    # Legacy tickets were created only after full local manifest validation.
    before = ticket.get('before', expected)
    require(isinstance(before, dict) and set(before) == set(expected), 'checksum')
    files = {MANIFEST: raw}
    for n in expected:
        data = get(n)
        require(sha(data) == before[n], 'checksum')
        files[n] = data
    return files


def _recover(state):
    ticket = state.get('pending')
    if not ticket:
        return
    old = _restore_data(ticket)
    # Refuse to overwrite any file not attributable to this transaction.
    actual = dict((k, _read(_path(k))) for k in old)
    for k in actual:
        require(actual[k] == old[k] or sha(actual[k]) == ticket['after'][k], 'modified')
    for k in sorted(old):
        if actual[k] != old[k]:
            require(k not in FIXED)
            _write(_path(k), old[k], actual[k])
    require(_snapshot() == old, 'checksum')
    _save({'last': state.get('last')})


def recover():
    if os.path.lexists(STORE):
        with _lock():
            _recover(_state())


def _commit(old, new, last, rollback=False):
    changed = dict((k, v) for k, v in new.items() if old[k] != v)
    require(changed and not set(changed).intersection(FIXED))
    if not rollback:
        _check_source(new)
    _space(old, changed)
    ticket = _backup(old, new)
    require(_snapshot() == old, 'modified')
    state = dict(last=last, pending=ticket)
    _save(state)
    try:
        require(_state() == state, 'checksum')
        for name in sorted(changed, key=lambda n: (n == MANIFEST, n == VERSION, n)):
            _write(_path(name), changed[name], old[name])
        # A rollback may restore locally edited files and the original manifest.
        require((_snapshot() if rollback else _local()) == new, 'checksum')
        _save({'last': None if rollback else ticket})
    except Exception:
        try:
            _recover(state)
        except Exception:
            raise UpdateError('recovery')
        raise UpdateError('restored')


def install(confirmed):
    release = latest()
    require(number(release['version']) > number(installed()))
    require(release == confirmed, 'release_changed')
    data = _get(release['url'], release['size'], True)
    require(len(data) == release['size'] and sha(data) == release['digest'], 'checksum')
    with _lock():
        state = _state()
        require(not state.get('pending'), 'recovery')
        old = _snapshot()
        require(number(release['version']) > number(old[VERSION].decode('ascii').strip()))
        new = _unpack(data, old, release)
        _commit(old, new, state.get('last'))
    return release['version']


def rollback_version():
    if not os.path.lexists(STORE):
        return None
    with _lock():
        state = _state()
        require(not state.get('pending'), 'recovery')
        if state.get('last'):
            return _restore_data(state['last'])[VERSION].decode('ascii').strip()


def rollback(confirmed):
    with _lock():
        state = _state()
        ticket = state.get('last')
        require(ticket and not state.get('pending'), 'recovery')
        old = _local()
        require(all(sha(v) == ticket['after'][k] for k, v in old.items()), 'modified')
        target = _restore_data(ticket)
        require(confirmed == target[VERSION].decode('ascii').strip(), 'modified')
        _commit(old, target, ticket, True)
        return confirmed

