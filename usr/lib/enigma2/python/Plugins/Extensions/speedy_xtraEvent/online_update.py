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
PATH_HASH = '0e41b4693bce9929a7280308ef2d2d56f6093666926cd92bfb5100386befa721'


# Exact, finite resource slots defined by this immutable updater. Releases
# cannot add directories, executable modules or new names to this list.
def _slots():
    for slot in range(5, 9):
        for screen in ('', 'Downloads', 'ManualSearch', 'Bouquets'):
            for height in (720, 1080, 1440):
                for suffix in ('', 'Transparent'):
                    yield PLUGIN + 'skins/speedy_xtraEvent%s_%d_%d%s.xml' % (screen, height, slot, suffix)
        for suffix in ('', '-art', '-logo', '-icons'):
            yield PLUGIN + 'pic/skin%d%s.png' % (slot, suffix)
    for lang in 'en de tr ru ar fr es it pt pl el'.split():
        yield PLUGIN + 'labels-' + lang + '.json'


SLOTS = frozenset(_slots())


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


def _resource(name, data):
    if name.endswith('.xml'):
        import xml.etree.ElementTree as ET
        require(len(data) <= 512 * 1024)
        text = data.decode('utf-8')
        require('<!' not in text and '<?' not in text and '\x00' not in text)
        screen = ET.fromstring(text)
        require(screen.tag == 'screen')
        for node in screen.iter():
            require(node.tag in ('screen', 'widget', 'eLabel', 'ePixmap', 'convert'))
            require(node.get('render') in (None, 'Label'))
            if node.tag == 'convert':
                require(node.get('type') in ('ClockToText', 'ServiceName'))
            for attr, value in node.attrib.items():
                if 'pixmap' in attr.lower():
                    require(re.match(r'^\{2\}/pic/[a-zA-Z0-9_-]+[.]png\Z', value))
    elif name.endswith('.png'):
        import struct
        import zlib
        require(data.startswith(b'\x89PNG\r\n\x1a\n'))
        offset, pixels, end = 8, False, False
        while offset < len(data):
            require(offset + 12 <= len(data) and not end)
            size, kind = struct.unpack_from('>I4s', data, offset)
            stop = offset + 8 + size
            require(stop + 4 <= len(data))
            crc = struct.unpack_from('>I', data, stop)[0]
            require(crc == (zlib.crc32(data[offset + 4:stop]) & 0xffffffff), 'checksum')
            if offset == 8:
                require(kind == b'IHDR' and size == 13)
                w, h = struct.unpack_from('>II', data, offset + 8)
                require(0 < w <= 4096 and 0 < h <= 4096)
            else:
                require(kind != b'IHDR')
            pixels = pixels or (kind == b'IDAT' and size > 0)
            end = kind == b'IEND' and size == 0
            offset = stop + 4
        require(pixels and end)
    else:
        require(name.endswith('.json') and len(data) <= 256 * 1024)
        labels = json.loads(data.decode('utf-8'))
        require(isinstance(labels, dict) and labels and
                all(isinstance(value, type(u'')) for value in labels.values()))


def _manifest(blob):
    require(len(blob) <= 65536)
    entries = json.loads(blob.decode('ascii'))
    require(isinstance(entries, dict))
    require(sha(('\n'.join(sorted(set(entries) - SLOTS)) + '\n').encode('ascii')) == PATH_HASH)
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
    names = set(BASE + n for n in (set(old) | SLOTS) if n not in FIXED)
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
            if name in SLOTS:
                if name not in old:
                    require(not os.path.lexists(_path(name)), 'modified')
                try:
                    _resource(name, content)
                except UpdateError:
                    raise
                except Exception:
                    raise UpdateError('invalid')
            result[name] = content
    require(result[VERSION].decode('ascii').strip() == release['version'])
    history = json.loads(result[PLUGIN + 'changelog.json'].decode('utf-8'))
    require(set(history[release['version']]) == set('en de tr ru ar fr es it pt pl el'.split()))
    require(all(v.strip() for v in history[release['version']].values()))
    _check_source(old, replacing)
    expected = _manifest(result[MANIFEST])
    require(set(expected) == set(result) - {MANIFEST})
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
    need = sum(len(v) + block for v in current.values())
    need += sum(len(v) + block for v in changed.values())
    require(info.f_bavail * info.f_frsize > need + 4 * 1024 * 1024 and
            (not info.f_files or info.f_favail > len(current) + len(changed) + 12), 'space')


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
    # Stage additions on the same filesystem before journalling. A hard
    # link publishes a complete file exclusively, never replacing a collision.
    ticket['created'] = {}
    for key in sorted(set(new) - set(old)):
        stage = os.path.join(folder, 'new-' + sha(key.encode('ascii')))
        _write(stage, new[key])
        os.chmod(stage, 0o644)
        ticket['created'][key] = os.lstat(stage).st_ino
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
    prior = set(expected) | {MANIFEST}
    after = set(ticket['after'])
    require((prior ^ after) <= SLOTS and (prior <= after or after <= prior))
    require(set(ticket.get('created', {})) == after - prior)
    # Legacy tickets were created only after full local manifest validation.
    before = ticket.get('before', expected)
    require(isinstance(before, dict) and set(before) == set(expected), 'checksum')
    files = {MANIFEST: raw}
    for n in expected:
        data = get(n)
        require(sha(data) == before[n], 'checksum')
        files[n] = data
    return files


def _stage(ticket, key):
    return os.path.join(STORE, ticket['folder'], 'new-' + sha(key.encode('ascii')))


def _create(ticket, key, data):
    stage, path = _stage(ticket, key), _path(key)
    require(_read(stage) == data and os.lstat(stage).st_ino == ticket['created'][key], 'modified')
    os.link(stage, path)
    os.unlink(stage)
    _sync(os.path.dirname(path))
    _sync(os.path.dirname(stage))


def _remove(key, data):
    require(key in SLOTS)
    path = _path(key)
    require(_read(path) == data, 'modified')
    os.unlink(path)
    _sync(os.path.dirname(path))


def _recover(state):
    ticket = state.get('pending')
    if not ticket:
        return
    old = _restore_data(ticket)
    after = ticket['after']
    actual = {}
    for key in sorted(set(old) | set(after)):
        path = _path(key)
        if not os.path.lexists(path):
            require(key in SLOTS and (key not in old or key not in after), 'modified')
            continue
        if key not in old:
            # Leave unrelated files alone, even if a concurrent creator
            # used identical bytes. Resolve an interrupted link/unlink pair.
            if os.lstat(path).st_ino != ticket['created'][key]:
                continue
            stage = _stage(ticket, key)
            if os.path.lexists(stage):
                require(os.path.samefile(stage, path), 'modified')
                os.unlink(stage)
                _sync(os.path.dirname(stage))
        elif key not in after:
            # Recovery itself may have stopped between linking and unlinking.
            stage = _stage(ticket, key)
            if os.path.lexists(stage) and os.path.samefile(stage, path):
                os.unlink(stage)
                _sync(os.path.dirname(stage))
        actual[key] = _read(path)
        require(actual[key] == old.get(key) or sha(actual[key]) == after.get(key), 'modified')
    for key in sorted(set(actual) - set(old)):
        _remove(key, actual[key])
    for key in sorted(old):
        if key not in actual:
            # Only an interrupted rollback can have removed a prior slot.
            stage = _stage(ticket, key)
            if not os.path.lexists(stage):
                _write(stage, old[key])
            require(_read(stage) == old[key], 'modified')
            os.chmod(stage, 0o644)
            os.link(stage, _path(key))
            os.unlink(stage)
            _sync(os.path.dirname(_path(key)))
        elif actual[key] != old[key]:
            require(key not in FIXED)
            _write(_path(key), old[key], actual[key])
    require(_snapshot() == old, 'checksum')
    _save({'last': state.get('last')})


def recover():
    if os.path.lexists(STORE):
        with _lock():
            _recover(_state())


def _commit(old, new, last, rollback=False):
    added, removed = set(new) - set(old), set(old) - set(new)
    require((added | removed) <= SLOTS and (not added if rollback else not removed))
    for k in added:
        path = _path(k)
        require(not os.path.lexists(path) and os.stat(os.path.dirname(path)).st_dev == os.stat(ROOT).st_dev, 'modified')
    changed = dict((k, v) for k, v in new.items() if old.get(k) != v)
    require(changed and not set(changed).intersection(FIXED))
    if not rollback:
        _check_source(new)
    _space(old, changed)
    ticket = _backup(old, new)
    require(_snapshot() == old, 'modified')
    state = dict(last=last, pending=ticket)
    require(len(json.dumps(state, sort_keys=True).encode('ascii')) <= 256000)
    _save(state)
    try:
        require(_state() == state, 'checksum')
        for name in sorted(changed, key=lambda n: (n == MANIFEST, n == VERSION, n)):
            if name in added:
                _create(ticket, name, changed[name])
            else:
                _write(_path(name), changed[name], old[name])
        for name in sorted(removed):
            _remove(name, old[name])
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
        require(dict((k, sha(v)) for k, v in old.items()) == ticket['after'], 'modified')
        target = _restore_data(ticket)
        require(confirmed == target[VERSION].decode('ascii').strip(), 'modified')
        _commit(old, target, ticket, True)
        return confirmed

