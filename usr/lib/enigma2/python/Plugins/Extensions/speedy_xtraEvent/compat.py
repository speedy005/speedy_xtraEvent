# -*- coding: utf-8 -*-
"""Local helpers shared by the Enigma2 plugin, skin, converters and renderers."""
from __future__ import absolute_import
import os
import shutil
import socket
import threading
MAIN_THREAD = threading.current_thread()
from Components.config import config
from enigma import getDesktop

try:
    from importlib import reload as reload_module
except ImportError:
    reload_module = reload

ROOT = os.path.dirname(os.path.abspath(__file__))
NAME = 'speedy_xtraEvent'


def resource(relative):
    return os.path.join(ROOT, relative)


def ensure_dir(path):
    try:
        os.makedirs(path)
    except OSError:
        if not os.path.isdir(path):
            raise


def base_directory():
    try:
        base = config.plugins.speedy_xtraEvent.loc.value
    except AttributeError:
        base = None
    if not base or not os.path.isabs(base) or not os.path.isdir(base):
        base = '/tmp'
    return os.path.join(os.path.normpath(base), '')


def cache():
    directory = os.path.join(base_directory(), NAME)
    if os.path.islink(directory) or os.path.realpath(directory) != os.path.join(
            os.path.realpath(base_directory()), NAME):
        raise ValueError('Unsafe speedy_xtraEvent cache')
    return os.path.join(directory, '')


_USB = os.path.normpath('/media/usb/')


def storage_ready(expected=None):
    """Check the configured volume, never the fallback for an unavailable drive."""
    try:
        base = config.plugins.speedy_xtraEvent.loc.value
        if not base or not os.path.isabs(base) or '..' in base.split(os.sep):
            return False
        base = os.path.normpath(base)
        if any(part.lower() in (NAME.lower(), 'xtraevent') for part in base.split(os.sep)):
            return False
        root = os.path.join(base, NAME)
        if expected is not None and os.path.normpath(expected) != root:
            return False
        if not os.path.isdir(base) or os.path.realpath(base) != base:
            return False
        if base == _USB or base.startswith(_USB + os.sep):
            if not os.path.ismount(_USB) or os.stat(base).st_dev != os.stat(_USB).st_dev:
                return False
        if os.path.islink(root) or os.path.ismount(root):
            return False
        # prepare_cache() can create a new root. Screen actions need an existing one.
        if not os.path.lexists(root):
            return expected is None and os.access(base, os.W_OK | os.X_OK)
        if not os.path.isdir(root) or not os.access(root, os.R_OK | os.W_OK | os.X_OK):
            return False
        for name in ('mSearch', 'EMC', 'poster', 'banner', 'backdrop', 'logo', 'infos'):
            child = os.path.join(root, name)
            if os.path.islink(child) or os.path.ismount(child):
                return False
        return True
    except (AttributeError, OSError, TypeError, ValueError):
        return False


def event_title(value):
    """Remove Enigma2 emphasis markers without dropping episode numbers."""
    if not value:
        return ''
    if isinstance(value, bytes):
        value = value.decode('utf-8')
    for marker in (u'\xc2\x86', u'\xc2\x87', u'\x86', u'\x87'):
        value = value.replace(marker, u'')
    return value.strip()


def cache_title(value):
    """A single printable UTF-8 component. Keep letters, accents, numbers and hyphens."""
    import unicodedata, hashlib
    if not isinstance(value,(str,bytes)):raise ValueError('Missing title')
    raw=unicodedata.normalize('NFC',event_title(value))
    if '://' in raw or any(0xd800<=ord(c)<=0xdfff for c in raw):raise ValueError('Unsafe title')
    chars=[]
    for c in raw:
        if c in '()[]{}:/\\?!\u0022\u0027„“”«»‹›‘’':continue
        chars.append(c if c=='-' or unicodedata.category(c)[0] in 'LNM' else ' ')
    stem=' '.join(''.join(chars).split())
    if not any(c.isalnum() for c in stem):raise ValueError('Missing title')
    if len(stem.encode())>200:
        stem=stem.encode()[:180].decode('utf8','ignore').rstrip()+'-'+hashlib.sha256(raw.encode()).hexdigest()[:16]
    return stem


def usable_title(value):
    try:
        cache_title(value)
        return True
    except (ValueError,TypeError):
        return False


def cache_names(value,*aliases,root=None,year='',ids=None,reserve=False):
    """First choice for new files, then safe legacy components for reading only."""
    import hashlib,unicodedata,re,fcntl,tempfile
    if not usable_title(value):return ()
    raw=unicodedata.normalize('NFC',' '.join(event_title(value).split()))
    stem=cache_title(raw)
    def digest(s):return hashlib.sha256(s.encode()).hexdigest()
    def safe(name):
        return isinstance(name,str) and name not in ('','.','..') and len(name.encode())<=220 and not any(c in name for c in ('/','\\','\0'))
    signature=digest(raw.casefold())
    year=str(year or '')
    year=year if re.fullmatch(r'(18|19|20)[0-9]{2}',year) else ''
    known={k:str(v) for k,v in (ids or {}).items() if k in ('tmdb_id','imdb_id','tvdb_id') and v and re.fullmatch(r'(tt)?[0-9]{1,16}',str(v))}
    if (ids or {}).get('media_type') in ('movie','tv'):known['media_type']=ids['media_type']
    folder=os.path.join(root or cache(),'.sxe-names')
    token=digest(stem.casefold())
    path=os.path.join(folder,token+'.json')
    def resolve():
        rows=[]
        if os.path.lexists(path):
            if os.path.islink(path) or not os.path.isfile(path) or os.path.getsize(path)>65536:raise ValueError('Unsafe title index')
            with open(path,encoding='utf8') as stream:rows=json.load(stream)
            if not isinstance(rows,list) or not all(isinstance(r,dict) and safe(r.get('key')) and isinstance(r.get('ids'),dict) for r in rows):
                raise ValueError('Invalid title index')
        matches=[r for r in rows if r.get('title')==signature and (not year or not r.get('year') or year==r['year'])
                 and all(r['ids'].get(k,v)==v for k,v in known.items())]
        if len(matches)>1:
            exact=[r for r in matches if any(k!='media_type' and r['ids'].get(k)==v for k,v in known.items())]
            if len(exact)!=1:return ()
            matches=exact
        dirty=False
        if matches:
            row=matches[0]
            key=row['key']
            if reserve and (year and not row.get('year') or known.keys()-row['ids'].keys()):
                row['year']=year or row.get('year','')
                row['ids'].update(known)
                dirty=True
        else:
            key=stem
            if rows:
                suffix=digest(signature+year+json.dumps(known,sort_keys=True))[:12]
                key=stem+' - '+suffix
            if reserve:
                rows.append(dict(title=signature,year=year,ids=known,key=key))
                dirty=True
        if dirty:
            with tempfile.NamedTemporaryFile('w',dir=folder,delete=False) as out:
                json.dump(rows,out)
            try:os.replace(out.name,path)
            finally:
                if os.path.exists(out.name):os.unlink(out.name)
        if key!=stem:return (key,)
        names=[key]
        part=re.search(r'(?:^|\s)([0-9]{1,3}|[IVXLCDM]{1,9})$',raw)
        for alias in (value,raw)+aliases:
            if not alias:continue
            try:name=legacy_cache_title(alias)
            except (TypeError,ValueError,AttributeError):continue
            if part and name.split()[-1].upper()!=part[1]:continue
            if safe(name) and name not in names:names.append(name)
        if part and part[1].isalpha():
            prior=raw[:part.start(1)]+part[1].capitalize()
            if safe(prior) and prior not in names:names.append(prior)
        return tuple(names)
    if os.path.islink(folder):raise ValueError('Unsafe title directory')
    if not reserve:return resolve()
    os.makedirs(folder,exist_ok=True)
    fd=os.open(folder,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX)
        return resolve()
    finally:os.close(fd)


def cache_paths(directory,value,suffix,*aliases,**options):
    if any(c in suffix for c in ('/','\\','\0')):raise ValueError('Unsafe suffix')
    options.setdefault('root',os.path.dirname(os.path.normpath(directory)))
    return [os.path.join(directory,n+suffix) for n in cache_names(value,*aliases,**options)]


def cache_path(directory,value,suffix,*aliases,**options):
    paths=cache_paths(directory,value,suffix,*aliases,**options)
    if not paths:raise ValueError('Empty or ambiguous title')
    return next((f for f in paths if not os.path.islink(f) and os.path.exists(f)),paths[0])


def legacy_cache_title(value):
    """Keep existing cache names, mapping unsafe or oversized titles to one component."""
    title = event_title(value)
    if not title or title in ('.', '..'):
        raise ValueError('Missing cache title')
    data = title.encode('utf-8')
    if len(data) > 220 or any(c in title for c in ('/', '\\', '\0')):
        import hashlib
        stem = title.replace('/', '_').replace('\\', '_').replace('\0', '_')
        title = stem.encode('utf-8')[:200].decode('utf-8', 'ignore') + '-' + hashlib.sha256(data).hexdigest()[:16]
    return title.encode('utf-8') if bytes is str else title


def lookup_file(directory, value, suffix):
    """Use the same filename for manual downloads, preview and movie lookup."""
    if any(c in suffix for c in ('/', '\\', '\0')):
        raise ValueError('Unsafe cache suffix')
    path = cache_path(directory,value,suffix)
    if os.path.islink(directory) or os.path.islink(path):
        raise ValueError('Unsafe cache link')
    return checked(path)


def checked(path):
    target = os.path.realpath(path)
    roots = [os.path.realpath(cache()), os.path.realpath('/tmp/speedy_xtraEvent')]
    if (os.path.islink(path.rstrip('/')) or os.path.islink('/tmp/speedy_xtraEvent')
            or not any(target.startswith(root + '/') for root in roots)):
        raise ValueError('Refusing to delete outside speedy_xtraEvent cache')
    return path


def copy_new(source,target):
    # Exclusive creation also guards against a competing transfer or a broken link.
    with open(checked(source),'rb') as src, open(checked(target),'xb') as dst:
        shutil.copyfileobj(src,dst)


def remove_tree(path):
    shutil.rmtree(checked(path))


def remove_file(path):
    if protected(path):
        return
    os.remove(checked(path))
    if path.lower().endswith(_ART_EXT):
        images_changed()


def clear_images():
    # Keep bouquet choices, API backup, user files and the cache root itself.
    for name in ('poster', 'banner', 'backdrop', 'logo', 'casts', 'mSearch', 'EMC',
                 'infos', 'infossterne', 'infosomdb', 'infosomdbrated', 'infosomdbsterne',
                 'infostmdbrated', 'infostmdbstar', 'infoselcinema', 'infoselcinemarated',
                 'infoselcinemastars', 'noinfos'):
        child = os.path.join(cache(), name)
        if os.path.isdir(child):
            if any(k.startswith(name + '/') for k in smart_options().get('stars', [])):
                for entry in os.scandir(child):
                    if entry.is_file(follow_symlinks=False):
                        remove_file(entry.path)
            else:
                remove_tree(child)


def online():
    # Never change the default socket timeout for the whole Enigma2 process.
    sock = socket.create_connection(('8.8.8.8', 53), 2)
    sock.close()


def tier():
    width = getDesktop(0).size().width()
    return 1440 if width >= 2560 else 1080 if width >= 1920 else 720


def px(value):
    return int(round(value * tier() / 720.0))


def theme():
    # Keep the 8.7 updater's fixed path list. Each design shares the
    # geometry and artwork of one tested layout family.
    return {
        'fjord': ('neon', '#102c40', '#8edfff', '#21547b', '#193c52'),
        'jade': ('cinema', '#092f29', '#82f6c1', '#166049', '#154338'),
        'ruby': ('skin_2', '#381527', '#ffabc5', '#822e52', '#54223a'),
        'solar': ('neon', '#342817', '#ffcf54', '#775115', '#493a21'),
        'iris': ('cinema', '#291942', '#dfaaff', '#643e87', '#412a60'),
        'graphite': ('skin_2', '#202326', '#f4f6fa', '#48505b', '#32373b'),
    }.get(config.plugins.speedy_xtraEvent.skinSelect.value)


def placeholder():
    style = config.plugins.speedy_xtraEvent.skinSelect.value
    if theme():
        style = theme()[0]
    name = {'skin_2': 'studio', 'neon': 'neon', 'cinema': 'cinema'}.get(style, 'atlas')
    return resource('pic/%s-art.png' % name)


def palette():
    if theme():
        return theme()[1:4]
    return {
        'skin_2': ('#222342', '#b9b0ff', '#514c92'),
        'neon': ('#0c1b35', '#47fff1', '#155777'),
        'cinema': ('#261e23', '#ffd187', '#824329'),
    }.get(config.plugins.speedy_xtraEvent.skinSelect.value, ('#10263c', '#47e4c5', '#235985'))


def layout(module, kind):
    style = config.plugins.speedy_xtraEvent.skinSelect.value
    design = theme()
    family = design[0] if design else style
    suffix = {'skin_2': '_2', 'neon': '_neon', 'cinema': '_cinema'}.get(family, '')
    xml = module.screen_xml('%s_%d%s' % (kind, tier(), suffix))
    if not design:
        return designer(xml)
    colors = {
        'skin_2': ('#222342', '#b9b0ff', '#514c92', '#323258'),
        'neon': ('#0c1b35', '#47fff1', '#155777', '#123453'),
        'cinema': ('#261e23', '#ffd187', '#824329', '#402e31'),
    }
    for old, new in zip(colors[family], design[1:]):
        xml = xml.replace(old, new)
    # Decorative bands stay inside the outer margin, clear of controls.
    motifs = {
        'fjord': [(24, 10, 1232, 3), (24, 16, 380, 2)],
        'jade': [(12, 24, 4, 672), (1264, 24, 4, 672)],
        'ruby': [(24, 10, 360, 6), (896, 10, 360, 6)],
        'solar': [(420 + 40*i, 9, 28, 6) for i in range(11)],
        'iris': [(x, y, 150, 4) for x in (18, 1112) for y in (10, 706)],
        'graphite': [(32, 12, 1216, 2), (32, 706, 1216, 2)],
    }
    bars = [(18, 19, 1244, 64, design[1], -1)]
    bars.extend(box + (design[2], 1) for box in motifs[style])
    decoration = ''.join(
        '<eLabel position="%d,%d" size="%d,%d" backgroundColor="%s" zPosition="%d" />'
        % (px(x), px(y), px(w), px(h), color, z)
        for x, y, w, h, color, z in bars)
    return designer(xml.replace('</screen>', decoration + '</screen>'))


class _PreviewJob(object):
    pass


def preview(owner, mode, filename, manual=False):
    if not getattr(owner, '_speedy_mail', None):
        return
    if not hasattr(owner, '_preview_job'):
        owner._preview_job = _PreviewJob()
    index = config.plugins.speedy_xtraEvent.imgNmbr.value if manual else None
    def read():
        source = read_image(filename)
        info, dimensions = '', None
        if source:
            try:
                from PIL import Image
                with Image.open(image_name(source)) as im:
                    if im.width*im.height>4200000 or max(im.size)>8192:
                        return None
                    if im.format != ('PNG' if filename.lower().endswith('.png') else 'JPEG'):
                        return None
                    im.load()
                    dimensions = im.size
            except Exception:
                return None
        if manual and dimensions:
            stem = os.path.basename(filename).rsplit("-", 1)[0] + "-"
            with os.scandir(os.path.dirname(filename)) as entries:
                total = sum(1 for entry in entries if entry.name.startswith(stem))
            info = "{}/{} - {} KB - {}".format(index, total, source[0][2] // 1024, dimensions)
        return source, info, dimensions
    def display(result):
        if not getattr(owner, '_speedy_mail', None):
            return
        source, info, dimensions = result or (None, '', None)
        if manual:
            owner['info'].setText(info)
        _show_preview(owner, mode, filename, manual, source, dimensions)
    defer(owner._preview_job, read, display)


def _fit_preview(box, dimensions):
    x, y, width, height = box
    iw, ih = dimensions
    if min(width, height, iw, ih) <= 0:
        raise ValueError('Invalid image dimensions')
    w = max(1, min(width, height * iw // ih))
    h = max(1, min(height, width * ih // iw))
    return x + (width - w) // 2, y + (height - h) // 2, w, h


def _show_preview(owner, mode, filename, manual, source, dimensions):
    from enigma import ePoint, eSize, loadPNG, loadJPG
    widget = owner['Picture']
    instance = widget.instance
    if instance is None:
        return
    try:
        decoder = loadPNG if filename.lower().endswith('.png') else loadJPG
        image = decoder(image_name(source)) if source else None
    except Exception:
        image = None
    if not image:
        widget.hide()
        owner['Picture2'].show()
        return
    # Remember the original skin bounds before the first resize.
    placeholder = owner['Picture2'].instance
    if placeholder is None:
        return
    if getattr(owner, '_preview_instance', None) is not instance:
        bounds = []
        for item in (instance, placeholder):
            pos, size = item.position(), item.size()
            bounds.append((pos.x(), pos.y(), size.width(), size.height()))
        left, top = min(b[0] for b in bounds), min(b[1] for b in bounds)
        owner._preview_box = (left, top, max(b[0]+b[2] for b in bounds)-left,
                              max(b[1]+b[3] for b in bounds)-top)
        owner._preview_instance = instance
    if not dimensions:
        try:
            size = image.size()
            dimensions = size.width(), size.height()
        except (AttributeError, TypeError):
            dimensions = {'poster': (2, 3), 'banner': (5, 1),
                          'logo': (2, 1)}.get(mode.rstrip('s'), (16, 9))
    x, y, w, h = _fit_preview(owner._preview_box, dimensions)
    instance.setScale(1)
    instance.resize(eSize(w, h))
    instance.move(ePoint(x, y))
    instance.setPixmap(image)
    owner['Picture2'].hide()
    widget.show()


def prepare_cache():
    # Keep temporary cache support, but never populate an unmounted USB path.
    if base_directory() != os.path.join('/tmp', '') and not storage_ready():
        return False
    for name in ('poster/dummy', 'banner/dummy', 'backdrop/dummy', 'logo/dummy',
                 'casts', 'infos', 'infossterne', 'infosomdb', 'infosomdbsterne',
                 'infosomdbrated', 'infostmdbrated', 'infostmdbstar', 'EMC', 'mSearch',
                 'infoselcinema', 'infoselcinemarated', 'infoselcinemastars', 'noinfos'):
        child = os.path.join(cache(), name)
        checked(child)
        ensure_dir(child)


def set_pixmap(widget, image):
    # Never hand a failed decode to a native ePixmap.
    if widget is None or not image:
        if widget is not None and hasattr(widget, 'hide'):
            widget.hide()
        raise ValueError('Missing widget or invalid speedy_xtraEvent pixmap')
    widget.setPixmap(image)

# Worker queues carry data only. GUI objects, timers and native image handles
# are created, updated and disconnected on the Enigma2 main thread.
try:
    from queue import Queue, Empty, Full
except ImportError:
    from Queue import Queue, Empty, Full
import io
import json
import stat
import tempfile
import time
from collections import OrderedDict
from functools import partial


class _Jobs(object):
    def __init__(self, count, limit, consume):
        self.queue = Queue(limit)
        self.count = count
        self.consume = consume
        self.lock = threading.Lock()

    def submit(self, item):
        try:
            if self.count:
                with self.lock:
                    while self.count:
                        thread = threading.Thread(target=self._run)
                        thread.daemon = True
                        thread.start()
                        self.count -= 1
            self.queue.put_nowait(item)
            return True
        except (Full, RuntimeError):
            return False

    def _run(self):
        while True:
            job = self.queue.get()
            try:
                self.consume(job)
            except Exception:
                pass
            finally:
                del job
                self.queue.task_done()


def _write_messages(item):
    # Batch bursts, but never let a stalled volume back up the GUI.
    pending = [item]
    while len(pending) < 64:
        try:
            pending.append(_logs.queue.get_nowait())
        except Empty:
            break
    try:
        by_file = {}
        for path, line in pending:
            by_file.setdefault(path, []).append(line)
        for path, lines in by_file.items():
            try:
                ensure_dir(os.path.dirname(path))
                if os.path.islink(os.path.dirname(path)) or os.path.islink(path):
                    continue
                if os.path.isfile(path) and os.path.getsize(path) > 1024 * 1024:
                    os.rename(path, path + '.1')
                with open(path, 'ab') as stream:
                    stream.writelines(lines)
            except (OSError, IOError):
                continue
    finally:
        for i in pending[1:]:
            _logs.queue.task_done()


_logs = _Jobs(1, 512, _write_messages)


def log(path, message):
    try:
        if not config.plugins.speedy_xtraEvent.logFiles.value:
            return
        text = safe_log_text(message)[:2048]
        line = time.strftime('%Y/%d/%m, %H:%M:%S') + ': ' + text + '\n'
        _logs.submit((path, line.encode('utf-8', 'replace')))
    except Exception:
        pass


def _connect(timer, callback):
    callbacks = getattr(timer, 'callback', None)
    if callbacks is not None:
        callbacks.append(callback)
    elif hasattr(timer.timeout, 'connect'):
        return timer.timeout.connect(callback)
    else:
        timer.timeout.get().append(callback)


def _disconnect(timer, callback, conn):
    try:
        if hasattr(conn, 'disconnect'):
            conn.disconnect()
        elif hasattr(timer, 'callback'):
            timer.callback.remove(callback)
        elif hasattr(timer.timeout, 'get'):
            timer.timeout.get().remove(callback)
        elif hasattr(timer.timeout, 'disconnect'):
            timer.timeout.disconnect(conn if conn is not None else callback)
    except (AttributeError, RuntimeError, TypeError, ValueError):
        pass


def bind_timer(owner, timer, callback):
    if not hasattr(owner, '_speedy_timers'):
        owner._speedy_timers = []
    owner._speedy_timers.append((timer, callback, _connect(timer, callback)))


def stop_timers(owner):
    cancel_task(owner)
    for timer, callback, conn in getattr(owner, '_speedy_timers', ()):
        timer.stop()
        _disconnect(timer, callback, conn)
    owner._speedy_timers = []


def _execute(job):
    work, result = job
    if result.get('cancelled'):
        return
    try:
        value = work()
    except Exception as error:
        log('/tmp/speedy_xtraEvent/renderer.log', error)
        value = None
    if not result.get('cancelled'):
        result['value'] = value


_inventory = _Jobs(1, 4, _execute)
_reads = _Jobs(2, 128, _execute)
_network = _Jobs(2, 48, _execute)


def cancel_task(owner):
    item = getattr(owner, '_speedy_task', None)
    if item is not None:
        owner._speedy_task = None
        timer, callback, conn, result = item
        result['cancelled'] = True
        result.pop('value', None)
        timer.stop()
        _disconnect(timer, callback, conn)


def defer(owner, work, done, network=False):
    """Only the current request may paint. Worker never schedules an eTimer."""
    from enigma import eTimer
    cancel_task(owner)
    result = {}
    if not (_network if network else _reads).submit((work, result)):
        done(None)
        return
    timer = eTimer()
    def poll():
        if result.get('cancelled'):
            return
        if 'value' not in result:
            timer.start(80 if network else 30, True)
            return
        value = result.pop('value')
        cancel_task(owner)
        try:
            done(value)
        except Exception as error:
            log('/tmp/speedy_xtraEvent/renderer.log', error)
    owner._speedy_task = (timer, poll, _connect(timer, poll), result)
    timer.start(25, True)



# PNGs live here because the 8.0 updater accepts only already managed paths.
_SIGNAL_PNG = {
    True: 'iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAABCUlEQVR42u2WMQrCQBQFnyJ4CzsvZzoDHkLQLrmcnbews7Cx2E1CdmH2kzdtsjgZWXiSMcaY7bKjBUo4vW5HSU9Jl4nXBkn9+3z/pB4e6I8o5DHz8ZLU6fdHd6mHe/oLCukWvpeNFD1AMQ5AC9A4AC1A4wC0AI0D0AI0TUzhGps+dABV2PRraeUKFG/66AEwHIAWoHEAWoDGAWgBGgegBWiqTmFy0zcRQOCmX0vtK4Bt+lYChMMBaAEaB6AFaByAFqBxAFqAJjmFI276qgEUcNOvJXcFwm362gE2gwPQAjQOQAvQOAAtQOMAtACNA9ACNLkA48LzQ9BzswGuU4f+frwPes4YY4yR9AVIqi/uuPAG6wAAAABJRU5ErkJggg==',
    False: 'iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAHgklEQVR42u2ba1QU5xnHfy7LbUHFCwRFYdaRW7ymEyXa9KTHUM8RrakJWENKbDXRJFrT6ql6+qG1/dDT2NP2RFGrRhNDQ2ykpqERT6ma1liJmo14IaC4sNyU4F25COyy/bCz62J2d2B3Zdgcnm/PzPt/931+OzvvO+9/BwZiIAZCKQRRShZEqUgQpRC1x+LvGNSD4vVAlZx+Csw2GQ331B64v0Lj6eTW9Izp1U9NqJKG6OyHvgMcF0QpQu2B+yvcXgFb0jMmvxY/8ow9zz5jouRWiz29BEgmo+GOmoPftDM/FPgT8JqHZluANatezm53ddLlFZCbPifJuXiA/CkC3x0eaU/HA5WCKA1XEwDwR4XiAVbIkFzG1wBsTp+TsDhuRIWrxm9PSmD2yCH2NAaoF0QpWkUAK3rYzi2kbgAEURq8MHaYMTJI4/ansX3CWObHDLWn4UCTIEqjVYTgUzgACKKkA068dL42SEn0ZuoYsmKjnA81CKIUr3YxPgEAdgGp5+62Medzo6JwY3IcOaO73QJqBFES1S7IFwA5wD6AipZ7pJ+6pCj+beIoXh47wvnQJUGUUtUuyisAJqPBDCwC3gEwtrbz1MlKxQ5+OS6WVQnd7oNfCqI0Re3Ceg1AhtAFLME2d1Lb1sG3P7uo2MnPhRjW6h9xPlQqiNI0tYvrNQAZghVYCWwEuNzeSVrJBcWOXo0fyYbxo5xXVicFUXpS7QJ7DUCGALAO2ADQ1GFGOl5Bq6XLY2eL44bz++TROE2inwqi9LTaRfYagB2CyWj4DbAW4EanhZmfXaSpw+yxw4Wxw3gzdQxBgxwUDgmilKF2oe5Cq9TAZDT8QRClNmDzbbOFp09WUiiJ6MPdPxnPix6KTqPhlbI6Oq1WgAOCKD1nMhr2u2rvjzW9t6HpSSOT0ZALvATQbOlirsHI+bttHjWzRgwmb3ICofd/D38XRCnbTXOf1/QPFYAMYRfwAkCbpYvM0mpO3H86dBlpUREUTNUTHuT4mPcEUVrqpriehBKkhwdAhpAPPAfQ3mUl52wNR67f9aiZODicA5JI5H0IbwmitNLfhfQJABnCfmAuQKfVyrKyOj6+etujRh8ewuHpiQzVOh4zNgui9Au1i/cKgAyhCEgHsFitvF5ezweNNz1qYkK0HH8iieHBDggbBVH6tSBKgQdAhnAY2xYZXVZYf+EyexpueNTogjQYZqYQE+KYfDYAbwQkABnCMWA6gBXYcOkK22qvKepOzEhmdGiwPV17pPgwVtt0GVgAZAingKn2fGP1V/zZ1KSo+98TScTLa4nSL0opLvqXKhB8BiBDOAM8as831Vzld1WNirr/Tk9E1IUCUHaujAMffUxXV5eirt8BkCGUY9ssBWBn3XV+VXlFUXdo2nhSIsIAuFhxkY8K/oHFYgk8ADIEI5Bgz/Mu32DthQZF3cHHRSYNDgeguqqagr0FmM1mRV2/A7BpZ37o6vVr1i1fudxxbF/jLV4vr1fUFn5rHHYDpqGunr1579PZ2RlYAJDX9BGRkbyy6lW0Wtt0V9h0m+VldYrigsf0zIiymU5NXzWRt/tdOto7AgqAY02v0+lYtnI5ugjbt1p87Q4/OVej2IGzAXPr5i1279jFvXsPz4r0N4BuERYWxpJlS4kaFgXAf240k33GpKhzNmBaW1rZkbud1tbWwAMAEBIaQs6SF4l5JAaAklstZJ6uVtQ5GzBms5m/bNpGS3Nz4AEACA4OZlHO88SNHQOA4U4r87+oUtQ9aMBsz92Ovw2YPgEAoNVqyVyUiX6cHoD+YsD0GQCAoKAgnsn8AUkpSUD/MGD6FACARqNh7jPzwA8GzNWmq4EHAGCQbcfYZwMmb/e7NF5RfubodwDAfwZM/p73aKhXXm73OwAyBIB1M56cCXhvwPztr3upran1agwufYG+3Kc3GQ2sXr+G4GAtRz856jBgiqeNd945+losjB2GLkjDz8obsFitFLy/jwVZz6IX9b36fHdXQJ/v0z+eNo1Z35sFgN2AqW7z/BwwL3ooOyaMJVh2oT7ct5/KC8o31J4AUGWffqr0GLMzZgPeGzD//LCQii/LfQagWkycPImM+TYr0VsDpqiwiPNnzwUmAICUR1P5/oL5gPcGTHFRMaWG04EJACAxOZEFWc8C3hswR/59hM9PnApMAAB6UU/m81mA9wbM0U+OUnKsBHcGTL8GABCfEM8Pf7QI8N6AKTl2HOANVxD6PQCAuDFxZC9+AfDNgAFyBVHq9ifQgAAAEDsqlpwlLzpybwwYbNP7bkGUHHUHDACA6Jho8NGAAX4M7BVESRtwAMA/BgyQBeQFJAAZgq8GTDmwNGAByBBqvTFg3poYbwHSTEZDqycAW3s4ji1q6iIiI7f2xoBptnRZP2i8KZqMBsey0h2A1S4G6QrSGrV1Op1uS08NmD0N11N+euhgt5OKb40FSgiiNAQwIN8gZ0RFkD9FuE+v9tqUFYeKzj6oC9h7wIMhv8A1FTgN3Q2YbbXX0lwVD9+gK8AegiiFAcXI/18CxpmMBrdW1DfmCrCH/FJnOnAQSPFU/EAMBPwf/n4DFJOBggMAAAAASUVORK5CYII=',
}


def _signal_image(connected):
    from base64 import b64decode
    from enigma import loadPNG
    with tempfile.NamedTemporaryFile(suffix='.png') as image:
        image.write(b64decode(_SIGNAL_PNG[connected]))
        image.flush()
        return loadPNG(image.name)


def _probe_connection():
    try:
        online()
        return True
    except OSError:
        # Some ISPs block external DNS. Try HTTPS transport independently.
        try:
            socket.create_connection(('1.1.1.1', 443), 2).close()
            return True
        except OSError:
            return False


class NetworkStatus(object):
    """One outstanding check per visible main screen, with GUI-only painting."""
    def __init__(self, screen):
        from enigma import eTimer
        self.icon = screen['int_statu']
        self.images = {}
        self.active = False
        self.closed = False
        self.timer = eTimer()
        bind_timer(self, self.timer, self.refresh)
        screen.onShow.append(self.start)
        screen.onHide.append(self.pause)
        screen.onClose.append(self.close)

    def start(self):
        if self.closed or self.active or self.icon.instance is None:
            return
        self.active = True
        self.icon.hide()
        self.refresh()

    def refresh(self):
        if self.active and getattr(self, '_speedy_task', None) is None:
            defer(self, _probe_connection, self.display, True)

    def display(self, connected):
        if not self.active:
            return
        self.timer.start(30000 if connected else 10000, True)
        if connected is None or self.icon.instance is None:
            # Queue saturation is not evidence that the network is down.
            return
        if connected not in self.images:
            image = _signal_image(connected)
            if image is None:
                self.icon.hide()
                return
            self.images[connected] = image
        self.icon.instance.setScale(1)
        self.icon.instance.setPixmap(self.images[connected])
        self.icon.show()

    def pause(self):
        self.active = False
        self.timer.stop()
        cancel_task(self)

    def close(self):
        self.closed = True
        self.active = False
        stop_timers(self)
        self.images.clear()
        self.icon = None


def check_connection(owner, offline_text):
    def display(ok):
        icon = owner['int_statu']
        if ok is None or icon.instance is None:
            return
        image = _signal_image(ok)
        if image is not None:
            icon.instance.setScale(1)
            icon.instance.setPixmap(image)
            icon.show()
        if not ok:
            owner['status'].setText(offline_text)
    owner['int_statu'].hide()
    defer(owner, _probe_connection, display, True)


def save_json(path, data):
    fd, scratch = tempfile.mkstemp(dir=os.path.dirname(path), prefix='.sxe-')
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(data, stream)
        os.rename(scratch, path)
    finally:
        if os.path.exists(scratch):
            os.unlink(scratch)


# Bound retention to small, flat metadata records. Never share mutable values.
_metadata = OrderedDict()
_lookup = OrderedDict()
_cache_lock = threading.Lock()


def _signature(st):
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def _remember(cache, key, value, limit):
    with _cache_lock:
        cache[key] = value
        cache.move_to_end(key)
        if len(cache) > limit:
            cache.popitem(last=False)


def load_metadata(path):
    stamp = _signature(os.stat(path))
    with _cache_lock:
        hit = _metadata.get(path)
        if hit and hit[0] == stamp:
            _metadata.move_to_end(path)
            return hit[1].copy()
    with open(path, 'rb') as stream:
        data = json.load(stream)
        if (stamp[2] <= 16384 and isinstance(data, dict) and len(data) <= 96 and
                all(not isinstance(v, (list, dict)) for v in data.values()) and
                _signature(os.fstat(stream.fileno())) == stamp):
            _remember(_metadata, path, (stamp, data.copy()), 32)
    return data


def json_data(path):
    try:
        data = load_metadata(path)
        if isinstance(data, dict):
            return data
    except (IOError, OSError, ValueError, TypeError):
        pass
    return {}


def cast_files(folder):
    key = folder, None
    stamp = _signature(os.stat(folder))
    with _cache_lock:
        hit = _lookup.get(key)
    if hit and hit[0] == stamp and time.monotonic() < hit[1]:
        return hit[2]
    with os.scandir(folder) as entries:
        files = tuple(sorted(entry.name for entry in entries
                             if entry.name.lower().endswith(('.jpg', '.jpeg', '.png'))))
    if len(files) <= 32:
        _remember(_lookup, key, (stamp, time.monotonic()+1, files), 128)
    return files


def existing_image(path, ignore_case=False):
    if not path or os.path.isfile(path):
        return path
    if ignore_case:
        folder, name = os.path.split(path)
        try:
            key = folder, name.lower()
            stamp = _signature(os.stat(folder))
            with _cache_lock:
                hit = _lookup.get(key)
            if hit and hit[0] == stamp and time.monotonic() < hit[1]:
                return hit[2]
            match = None
            with os.scandir(folder) as entries:
                for entry in entries:
                    if entry.name.lower() == key[1]:
                        if match is not None:
                            match = None
                            break
                        match = entry.path
            _remember(_lookup, key, (stamp, time.monotonic()+1, match), 128)
            return match
        except (OSError, UnicodeError):
            pass
    return None


def read_image(path, ignore_case=False, previous=None):
    """Snapshot a complete file off the GUI thread, including on slow mounts."""
    if previous and path and path == previous[0]:
        try:
            st = os.stat(path)
            key = (path, st.st_ino, st.st_size, st.st_mtime_ns, st.st_dev, st.st_ctime_ns)
            if stat.S_ISREG(st.st_mode) and previous == key:
                return key, None
        except OSError:
            pass
    path = existing_image(path, ignore_case)
    if not path:
        return None
    try:
        with open(path, 'rb') as stream:
            st = os.fstat(stream.fileno())
            if not stat.S_ISREG(st.st_mode) or not 0 < st.st_size <= 8*1024**2:
                return None
            key = (path, st.st_ino, st.st_size, st.st_mtime_ns, st.st_dev, st.st_ctime_ns)
            if previous == key:
                return key, None
            # Keep the native decoder and original image dimensions. On
            # Linux pass a RAM-backed descriptor so the GUI never reopens
            # the removable drive. Older images can use the warmed file.
            tmp = None
            if st.st_size <= 8 * 1024 * 1024 and hasattr(os, 'memfd_create') and os.path.isdir('/proc/self/fd'):
                try:
                    tmp = os.fdopen(os.memfd_create('speedy_xtraEvent'), 'w+b')
                except OSError:
                    pass
            if tmp is not None:
                warm_picture(stream, tmp, key)
                if tmp.tell() != st.st_size:
                    tmp.close()
                    return None
                tmp.seek(0)
            else:
                while stream.read(65536):
                    pass
            if os.path.basename(os.path.dirname(path)) in ('banner','poster'):
                try:
                    from PIL import Image
                    with Image.open(image_name((key,tmp))) as im:
                        if im.format not in ('JPEG','PNG') or im.width*im.height>8400000 or max(im.size)>8192:
                            return None
                        im.load()
                except Exception:
                    return None
            return key, tmp
    except (OSError, IOError):
        return None


def image_name(image):
    key, tmp = image
    return '/proc/self/fd/%s' % tmp.fileno() if tmp is not None else key[0]


def first_image(paths, ignore_case=False, previous=None):
    for path in paths:
        image = read_image(path, ignore_case, previous)
        if image:
            return image
    return None


def store_image(response, path):
    """A failed or partial transfer must not replace a working image."""
    from PIL import Image
    try:
        if response.status_code != 200:
            return False
        data = response.content
        if not data or len(data)>8*1024**2:
            return False
        with Image.open(io.BytesIO(data)) as check:
            if check.width*check.height>8400000 or max(check.size)>8192:
                return False
            check.verify()
        with Image.open(io.BytesIO(data)) as check:
            check.load()
        try:
            with open(path,'xb') as target:
                target.write(data)
        except FileExistsError:
            return False
        return True
    finally:
        response.close()


class RenderJobs(object):
    """Keep delayed EPG lookups, file reads and GUI lifetimes together."""
    _shown_key = None
    _render_active = False

    def _delay(self, delay, callback):
        from enigma import eTimer
        if getattr(self, 'timer', None) is None:
            self.timer = eTimer()
            bind_timer(self, self.timer, callback)
        self.timer.start(delay, True)

    def changed(self, what):
        cancel_task(self)
        self._render_active = False
        if getattr(self, 'timer', None) is not None:
            self.timer.stop()
        if not getattr(self, "instance", None):
            return
        if what[0] == self.CHANGED_CLEAR:
            self._shown_key = None
            self._clear_view()
            return
        self._render_active = True
        try:
            self._changed(what)
        except Exception as error:
            self._clear_view()
            log('/tmp/speedy_xtraEvent/renderer.log', error)

    def _clear_view(self):
        self.instance.hide()

    def _stop_render(self):
        self._render_active = False
        self._shown_key = None
        stop_timers(self)
        self.timer = None

    def disconnectAll(self):
        self._stop_render()
        super(RenderJobs, self).disconnectAll()

    def GUIdelete(self):
        self._stop_render()
        for name in getattr(self, '_child_widgets', ()):
            setattr(self, name, None)
        super(RenderJobs, self).GUIdelete()

    def _request(self, work, done, network=False):
        widget = self.instance
        def display(value):
            if self._render_active and widget is self.instance and widget is not None:
                done(value)
        defer(self, work, display, network)

    def _images(self, paths, decoder, scale=1, ignore_case=False):
        self._request(partial(first_image, paths, ignore_case, self._shown_key),
                      lambda image: self._paint(image, decoder, scale))

    def _paint(self, image, decoder, scale=1):
        try:
            if not image:
                self._shown_key = None
                self.instance.hide()
                return False
            if self._shown_key != image[0]:
                pixmap = decoder(image_name(image))
                if pixmap and scale and os.path.basename(os.path.dirname(image[0][0])) in ('poster','banner') and hasattr(pixmap,'size'):
                    from enigma import ePoint,eSize
                    if getattr(self,'_fit_instance',None) is not self.instance:
                        self._fit_instance = self.instance
                        pos,box = self.instance.position(),self.instance.size()
                        self._fit_box = (pos.x(),pos.y(),box.width(),box.height())
                    size = pixmap.size()
                    x,y,w,h = _fit_preview(self._fit_box,(size.width(),size.height()))
                    self.instance.move(ePoint(x,y))
                    self.instance.resize(eSize(w,h))
                set_pixmap(self.instance, pixmap)
                if scale is not None:
                    self.instance.setScale(scale)
                self._shown_key = image[0]
            self.instance.show()
            return True
        except Exception as error:
            self._shown_key = None
            self.instance.hide()
            log('/tmp/speedy_xtraEvent/renderer.log', error)
            return False


def async_messages(owner, receive=True):
    # A worker may outlive Screen.doClose(). Keep its mailbox separate.
    from enigma import eTimer
    messages = OrderedDict()
    lock = threading.Lock()
    owner._speedy_mail = (lock, messages)
    timer = eTimer()
    def drain():
        if not getattr(owner, '_speedy_mail', None):
            return
        with lock:
            pending = list(messages.values())
            messages.clear()
        for name, args in pending:
            if not getattr(owner, '_speedy_mail', None):
                return
            try:
                getattr(owner, name)(*args)
            except Exception as error:
                log('/tmp/speedy_xtraEvent/ui.log', error)
    def start(screen):
        if getattr(screen, '_speedy_mail', None):
            timer.start(100, False)
    def stop():
        owner._speedy_mail = None
        cancel_task(getattr(owner, "_preview_job", None))
        stop_timers(owner)
        with lock:
            messages.clear()
    bind_timer(owner, timer, drain)
    if receive:
        # openATV executes non-method layout hooks as compiled skin applets.
        owner.onLayoutFinish.append(start.__get__(owner, type(owner)))
    owner.onClose.append(stop)


def send_ui(owner, method, *args):
    mailbox = getattr(owner, '_speedy_mail', None)
    if mailbox:
        lock, messages = mailbox
        key = (method, args[0] if method == '_set_count' else None)
        with lock:
            if getattr(owner, '_speedy_mail', None) is mailbox:
                messages.pop(key, None)
                messages[key] = (method, args)

# The cache contains metadata directories as well as artwork. Never follow links.
_ART_DIRS = ('poster', 'backdrop', 'banner', 'logo', 'casts', 'EMC', 'mSearch')
_ART_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.avif', '.tiff', '.tif')
_art_revision = object()


def images_changed():
    global _art_revision
    _art_revision = object()


def _art_root(base):
    if not base or not os.path.isabs(base) or '..' in base.split(os.sep):
        return None
    # Resolve receiver aliases such as /hdd only for the selected volume.
    # Never follow a link at the cache root or inside it.
    base = os.path.normpath(base)
    resolved = os.path.realpath(base)
    for path in (base, resolved):
        if os.path.commonpath([path, _USB]) == _USB and not os.path.ismount(_USB):
            return None
    root = os.path.join(resolved, NAME)
    if os.path.islink(root) or not os.path.isdir(root) or os.path.ismount(root):
        return None
    if os.stat(root).st_dev != os.stat(resolved).st_dev:
        return None
    return root


def masked(text):
    import re
    value = str(text)
    for name in ('tmdbAPI','tvdbAPI','omdbAPI','fanartAPI'):
        key = getattr(getattr(config.plugins.speedy_xtraEvent, name, None), 'value', '')
        if isinstance(key, str) and key:
            value = value.replace(key, '********')
    return re.sub(r'(?i)((?:api_?key|token|access_token)=)[^&\s]+', r'\1********', value)


def _artwork(root, cancelled, folders=None, metadata=None):
    device = os.stat(root).st_dev
    stack = [root]
    while stack and not cancelled.is_set():
        folder = stack.pop()
        if os.path.realpath(folder) != folder or os.lstat(folder).st_dev != device:
            continue
        rel = os.path.relpath(folder, root)
        with os.scandir(folder) as entries:
            if rel in _ART_DIRS:
                yield rel, None
            for entry in entries:
                if cancelled.is_set():
                    return
                try:
                    if entry.is_symlink():
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        if folder != root or folders is None or entry.name in folders:
                            stack.append(entry.path)
                    elif (metadata is not None and rel in ('infos', 'infosomdb', 'infoselcinema')
                          and entry.name.lower().endswith(('.json', '.txt', '.info'))
                          and entry.is_file(follow_symlinks=False) and entry.stat(follow_symlinks=False).st_size):
                        metadata['infos'] += 1
                    elif (folders is None or folder != root) and entry.name.lower().endswith(_ART_EXT):
                        if entry.is_file(follow_symlinks=False) and entry.stat(follow_symlinks=False).st_size:
                            yield rel, entry.path
                except OSError as error:
                    if not isinstance(error, FileNotFoundError):
                        diagnose('cleanup skipped entry errno=%s' % error.errno)
                    continue


# Only the single inventory worker accesses this cache. Store directory
# summaries, never a list of the individual image filenames.
_verified = OrderedDict()
_extra_verified = OrderedDict()
_INFO_DIRS = ('infos', 'infosomdb', 'infoselcinema')


def _scan_error(state, error, top):
    if not hasattr(state, 'bad_folders'):
        state.bad_folders = set()
    state.bad_folders.add(top)
    state.errors = getattr(state, 'errors', 0) + 1
    if state.errors <= 3:
        diagnose('inventory skipped entry errno=%s' % error.errno)


def _count_images(base, cancelled, metadata=None):
    from collections import deque
    root = _art_root(base)
    if root is None:
        return None
    device = os.stat(root).st_dev
    totals, details = {}, {}
    order = {name: index for index, name in enumerate(_ART_DIRS)}
    todo = deque([root])
    extras = deque()
    external = {}
    quick = getattr(cancelled, 'quick', False)
    total = 0
    while todo or extras:
        if not todo:
            todo, extras = extras, todo
        if cancelled.is_set():
            return None
        folder = todo.popleft()
        rel = os.path.relpath(folder, root)
        top = rel.split(os.sep, 1)[0]
        if rel in order:
            totals.setdefault(top, 0)
        images = infos = 0
        children = []
        before = getattr(cancelled, 'errors', 0)
        try:
            st = os.lstat(folder)
            if not stat.S_ISDIR(st.st_mode) or st.st_dev != device or os.path.realpath(folder) != folder:
                continue
            signature = (device, st.st_ino, st.st_mtime_ns, st.st_ctime_ns)
            # Extra providers may hold tens of thousands of nested folders.
            # Give our own counters priority, then reuse verified subtrees.
            foreign = folder != root and top not in order and top not in _INFO_DIRS
            if foreign and rel == top:
                item = _extra_verified.get(folder)
                if item and item[0] == signature and time.monotonic() < item[1]:
                    if item[2]:
                        totals[top] = item[2]
                        total += item[2]
                    details.update(item[3])
                    continue
                if quick:
                    continue
                external[top] = (folder, signature, {})
            cached = _verified.get(folder)
            if cached and cached[0] == signature and time.monotonic() < cached[1]:
                images, infos, children = cached[2:]
            else:
                is_info = rel in _INFO_DIRS
                with os.scandir(folder) as entries:
                    for entry in entries:
                        if cancelled.is_set():
                            return None
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                children.append(entry.path)
                                continue
                            name = entry.name.lower()
                            art = name.endswith(_ART_EXT)
                            if not art and not (is_info and name.endswith(('.json', '.txt', '.info'))):
                                continue
                            if not entry.is_file(follow_symlinks=False):
                                continue
                            if not quick and not entry.stat(follow_symlinks=False).st_size:
                                continue
                            if art:
                                images += 1
                            else:
                                infos += 1
                            if quick and (images + infos) % 256 == 0:
                                snapshot = dict(totals)
                                snapshot[top] = totals.get(top, 0) + images
                                snapshot['infos'] = metadata['infos'] + infos
                                cancelled.snapshot = total + images, snapshot
                        except FileNotFoundError:
                            continue
                        except OSError as error:
                            _scan_error(cancelled, error, top)
                if (not foreign and not quick and before == getattr(cancelled, 'errors', 0)
                        and len(children) < 2048):
                    _verified[folder] = (signature, time.monotonic()+120, images, infos, children)
                    if len(_verified) > 4096:
                        _verified.popitem(last=False)
        except OSError as error:
            if folder == root:
                raise
            _scan_error(cancelled, error, top)
        if folder == root:
            priority = []
            for child in children:
                name = os.path.basename(child)
                if name in order or name in _INFO_DIRS:
                    priority.append(child)
                else:
                    extras.append(child)
            children = sorted(priority, key=lambda path: order.get(os.path.basename(path), 99))
        todo.extend(children)
        if metadata is not None:
            metadata['infos'] += infos
        if images:
            totals[top] = totals.get(top, 0) + images
            if rel != top:
                details[rel] = images
                if top in external:
                    external[top][2][rel] = images
            total += images
        if quick:
            cancelled.snapshot = total, dict(totals, infos=metadata['infos'])
    if cancelled.is_set():
        return None
    for name, (directory, signature, nested) in external.items():
        if name not in getattr(cancelled, 'bad_folders', ()) and len(nested) <= 25000:
            _extra_verified[directory] = (signature, time.monotonic()+300, totals.get(name, 0), nested)
            while len(_extra_verified) > 64 or sum(len(item[3]) for item in _extra_verified.values()) > 30000:
                _extra_verified.popitem(last=False)
    rows = sorted(totals.items(), key=lambda item: (order.get(item[0], 99), item[0].casefold()))
    return rows, sorted(details.items()), total


def _art_pages(rows):
    # Bound text by conservative glyph widths. Continue long paths on later lines.
    pages, page = [], []
    for path, number in rows:
        lines, text, units = [], '', 0
        for char in path:
            if not char.isprintable() or char == '\\':
                char = ' '
            width = 1 if 'a' <= char <= 'z' and char not in 'mw' else 2
            if units + width > 25:
                lines.append(text)
                units, text = 0, ''
            text += char
            units += width
        lines.append(text)
        if len(page) + len(lines) > 7 and page:
            pages.append(page)
            page = []
        for i, line in enumerate(lines):
            if len(page) == 7:
                pages.append(page)
                page = []
            page.append((line, str(number) if i == len(lines) - 1 else ''))
    if page:
        pages.append(page)
    return pages or [[]]


def captions(language):
    with open(resource('update.json'), encoding='utf-8') as stream:
        strings = json.load(stream)
    return strings.get(language, strings['en'])


def diagnose(message):
    """Bounded test log, no programme names, keys or configuration values."""
    try:
        fd = os.open('/tmp/sxe83-diagnostic.log', os.O_APPEND | os.O_CREAT |
                     os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        try:
            st = os.fstat(fd)
            if stat.S_ISREG(st.st_mode) and st.st_uid == os.geteuid() and st.st_nlink == 1:
                if st.st_size > 65536:
                    os.ftruncate(fd, 0)
                os.write(fd, ('%s %s\n' % (time.strftime('%H:%M:%S'), message)).encode('utf-8'))
        finally:
            os.close(fd)
    except OSError:
        pass


# GUI owns the current request. The worker only receives plain data. A switch
# between screens must not discard a large USB traversal halfway through.
_current_inventory = None


def _inventory_scan(base, state, tag):
    diagnose(tag + ' worker start')
    start = time.monotonic()
    try:
        # Directory entries are usually available long before all the inodes
        # on removable media. Publish tentative counts, then verify sizes.
        state.quick = True
        preview = _scan_pages(base, state)
        if not preview or state.is_set():
            diagnose(tag + ' storage unavailable or cancelled')
            return None
        state.preview = preview
        diagnose('%s preview=%d elapsed=%.2f' % (tag, preview[0], time.monotonic()-start))
        state.quick = False
        state.errors = 0
        state.bad_folders = set()
        result = _scan_pages(base, state)
        state.finished = time.monotonic()
        diagnose(tag + (' verified=%d elapsed=%.2f' % (result[0], state.finished-start)
                        if result else ' cancelled or unavailable'))
        return result
    except Exception as error:
        diagnose(tag + ' worker error=' + type(error).__name__)
        raise


def _inventory_request(base, tag):
    global _current_inventory
    if _current_inventory:
        state, box = _current_inventory
        if state.base == base:
            if 'value' not in box:
                return state, box
            if (box['value'] and state.revision is _art_revision and
                    time.monotonic() - state.finished < 3):
                return state, box
        else:
            state.set()
    state = threading.Event()
    state.base = base
    state.revision = _art_revision
    state.errors = 0
    state.preview = None
    state.snapshot = (0, {})
    box = {}
    _current_inventory = state, box
    if not _inventory.submit((partial(_inventory_scan, base, state, tag), box)):
        box['value'] = None
    return state, box


def format_count(value, language):
    if value == '' or value == '-':
        return value
    separator = {'en': ',', 'ar': '٬', 'fr': ' ', 'pl': ' ', 'ru': ' '}.get(language, '.')
    return format(int(value), ',d').replace(',', separator)


class ImageStats(object):
    def __init__(self, screen, language, download=False):
        from Components.Label import Label
        from enigma import eTimer
        self.language = language
        self.text = captions(language)
        screen["inventory_note"] = Label("")
        self.screen = screen
        self.visible = self.closed = self.detail = False
        self.download = download
        self.pending = None
        self.partial = False
        self.bad_folders = set()
        self.tag = "download" if download else "main"
        self.until = 0
        self.page = 0
        self.data = None
        self.pages = ([[]], [[]])
        self.timer = eTimer()
        self.turn = eTimer()
        self.cancelled = threading.Event()
        bind_timer(self, self.timer, self.tick)
        bind_timer(self, self.turn, self.advance)
        if download:
            for i, caption in enumerate(self.text['columns']):
                screen['column%d' % i] = Label(caption)
        for key in [] if download else ['art_title', 'art_total', 'art_page'] + [
                'art_%s%d' % (key, i) for i in range(7) for key in ('name', 'count')]:
            screen[key] = Label('')
        screen.onLayoutFinish.append(self.show)
        screen.onShow.append(self.show)
        screen.onHide.append(self.hide)
        screen.onClose.append(self.close)

    def show(self):
        if self.closed or self.visible:
            return
        self.visible = True
        self.revision = None
        diagnose(self.tag + " show")
        self.timer.start(500, False)
        self.tick()

    def tick(self):
        if not self.visible:
            return
        now = time.monotonic()
        if self.download:
            self.screen.refresh_elapsed(now)
        base = config.plugins.speedy_xtraEvent.loc.value
        if self.pending is not None:
            if self.base != base:
                self.cancel_scan()
            elif 'value' in self.pending:
                result = self.pending['value']
                self.pending = None
                try:
                    self.done(result)
                    diagnose(self.tag + ' GUI painted total=%s' % self.data)
                except Exception as error:
                    self.revision = None
                    diagnose(self.tag + ' GUI error=' + type(error).__name__)
                return
            else:
                if self.cancelled.preview and not self.preview_seen and not isinstance(self.data, int):
                    self.preview_seen = True
                    self.partial = True
                    self.data, self.pages, self.counts = self.cancelled.preview
                    self.paint()
                elif self.data is None and self.cancelled.snapshot is not self.last_snapshot:
                    self.show_counts(self.cancelled.snapshot)
                return
        # Reuse the last inventory during a batch. A write invalidates the
        # revision, but should not restart a 70k-file scan every half second.
        if (self.download and getattr(self,'base',None) == base and isinstance(self.data, int)
                and self.data >= 1000 and getattr(self.screen, '_started_at', None) is not None):
            return
        if self.revision is _art_revision and self.base == base and now < self.until:
            return
        if getattr(self, 'base', None) != base:
            self.data = None
            self.detail = False
            self.pages = ([[]], [[]])
            self.paint()
        self.base = base
        self.preview_seen = False
        self.last_snapshot = None
        self.cancelled, self.pending = _inventory_request(base, self.tag)
        self.revision = self.cancelled.revision
        if self.data is None:
            self.show_counts(self.cancelled.snapshot)

    def cancel_scan(self):
        # Detach the GUI. A background scan has no references to this screen.
        self.pending = None

    def show_counts(self, snapshot):
        self.last_snapshot = snapshot
        total, counts = snapshot
        self.partial = True
        self.data, self.counts = total, counts
        self.pages = (_art_pages([(k, counts.get(k, 0)) for k in _ART_DIRS]), [[]])
        self.paint()
        self.data = None

    def done(self, result):
        if not self.visible:
            return
        if self.base != config.plugins.speedy_xtraEvent.loc.value:
            self.revision = None
            return
        self.until = time.monotonic() + (30 if result else 5)
        was_partial = self.partial or bool(self.bad_folders)
        self.partial = False
        self.bad_folders = getattr(self.cancelled, 'bad_folders', set()) if result else set()
        if result is None:
            self.data, self.pages = '-', ([[]], [[]])
        else:
            self.data, pages, self.counts = result
            if not self.bad_folders and not was_partial and pages == self.pages and self.data == getattr(self, 'painted', None) and not self.download:
                return
            self.pages = pages
        if not self.pages[1][0]:
            self.detail = False
        self.paint()

    def paint(self):
        self.painted = self.data
        categories = ('poster', 'backdrop', 'banner', 'infos', 'logo', 'casts')
        valid = isinstance(self.data, int)
        failures = self.bad_folders
        if self.download:
            failures = failures.intersection(categories + ('infosomdb', 'infoselcinema'))
        if self.data == '-':
            note = 'art_error'
        elif self.partial or not valid:
            note = 'counting'
        elif failures:
            note = 'incomplete'
        else:
            note = 'files_note' if self.download else 'images_note'
        self.screen['inventory_note'].setText(self.text[note])
        if self.download:
            counts = self.counts if valid else {}
            total = 0
            for key in categories:
                value = counts.get(key, 0)
                total += value
                self.screen['info' + key].setText(format_count(value, self.language) if valid else '-')
            self.screen['downloadcount'].setText(format_count(total, self.language) if valid else '-')
            return
        pages = self.pages[int(self.detail)]
        self.page %= len(pages)
        rows = pages[self.page]
        self.screen['art_title'].setText(self.text['art_details' if self.detail else 'art_total'])
        self.screen['art_total'].setText('' if self.detail else (format_count(self.data, self.language) if valid else '-'))
        self.screen['art_page'].setText('%d/%d' % (self.page + 1, len(pages)) if len(pages) > 1 else '')
        for i in range(7):
            label, value = rows[i] if i < len(rows) else ('', '')
            if not self.detail and label in ('poster', 'backdrop', 'banner', 'logo', 'casts'):
                label = self.text['columns'][('poster','backdrop','banner','infos','logo','casts').index(label)]
            self.screen['art_name%d' % i].setText(label)
            self.screen['art_count%d' % i].setText(format_count(value, self.language))
        self.turn.stop()
        if len(pages) > 1 and self.visible:
            self.turn.start(6000, True)

    def advance(self):
        if self.visible:
            self.page += 1
            self.paint()

    def toggle(self):
        self.detail = not self.detail
        self.page = 0
        self.paint()

    def hide(self):
        self.visible = False
        self.cancel_scan()
        self.timer.stop()
        self.turn.stop()

    def close(self):
        self.closed = True
        self.hide()
        stop_timers(self)
        if getattr(self, "cleaning", False):
            cancel_task(self.cleanup_task)
        self.screen = None


def _scan_pages(base, cancelled):
    metadata = {"infos": 0}
    try:
        result = _count_images(base, cancelled, metadata)
    except OSError as error:
        diagnose('inventory errno=%s' % error.errno)
        return None
    if result is None or cancelled.is_set():
        if not cancelled.is_set():
            log('/tmp/speedy_xtraEvent/renderer.log', 'Inventory unavailable: check cache directory and mount')
        return None
    rows, details, total = result
    counts = dict(rows)
    counts.update(metadata)
    return total, (_art_pages(rows), _art_pages(details)), counts


def _clean_artwork(root, folders, broken, automatic=False):
    if not storage_ready(root) or os.path.normpath(cache()) != os.path.normpath(root):
        return None
    if broken:
        from PIL import Image, UnidentifiedImageError
    removed = 0
    try:
        for folder, path in _artwork(os.path.normpath(root), threading.Event(), folders):
            if not path or folder.split(os.sep, 1)[0] not in folders:
                continue
            if protected(path):
                continue
            if automatic and (folder not in folders or not path.endswith('.jpg')):
                continue
            before = os.lstat(path)
            if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
                continue
            if broken:
                if not path.lower().endswith(('.png', '.jpeg', '.jpg')):
                    continue
                try:
                    with Image.open(path) as image:
                        image.verify()
                    continue
                except (UnidentifiedImageError, SyntaxError):
                    pass
                except OSError:
                    continue
            if os.path.realpath(path) != path or (os.lstat(path).st_ino, os.lstat(path).st_mtime_ns) != (before.st_ino, before.st_mtime_ns):
                continue
            remove_file(path)
            removed += 1
        return removed
    finally:
        images_changed()


def request_cleanup(owner, root, folders=_ART_DIRS, broken=False):
    from .dialogs import MessageBox
    stats = owner._art_stats
    if getattr(stats, 'cleaning', False):
        return
    def finished(count):
        stats.cleaning = False
        if not stats.closed:
            owner['info'].setText(stats.text['art_error'] if count is None else
                                  stats.text['art_removed'] + ' ' + str(count))
            stats.revision = None
            stats.tick()
    def confirm(answer):
        if answer and not stats.closed and not getattr(stats, 'cleaning', False):
            stats.cleaning = True
            stats.cleanup_task = _CleanupTask()
            defer(stats.cleanup_task, partial(_clean_artwork, root, folders, broken), finished)
    owner.session.openWithCallback(confirm, MessageBox,
        stats.text['art_broken' if broken else 'art_clear'], MessageBox.TYPE_YESNO, default=False)


class _CleanupTask(object):
    pass


# Smart Artwork 9.0. Configuration is kept outside the managed update files.
def smart_options():
    raw = getattr(getattr(config.plugins.speedy_xtraEvent, 'smart90', None), 'value', '')
    if not isinstance(raw, str) or not raw:
        return {}
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError('smart90')
    return data


def smart_save(data):
    from Components.config import configfile
    item = config.plugins.speedy_xtraEvent.smart90
    old = item.value
    try:
        item.value = json.dumps(data, ensure_ascii=True, separators=(',', ':'))
        item.save()
        configfile.save()
    except Exception:
        item.value = old
        item.save()
        raise


def service_key(ref):
    import hashlib
    return hashlib.sha256(ref.strip().encode('utf-8')).hexdigest()


def profile(ref):
    options = smart_options()
    key = service_key(ref)
    if key in options.get('channels', {}):
        return options['channels'][key]
    for group in options.get('groups', {}).values():
        if key in group['members']:
            return group['mode']
    return 'all'


def protected(path):
    if not path:
        return False
    return os.path.basename(os.path.dirname(path)) + '/' + os.path.basename(path) in smart_options().get('stars', [])


def signature(path):
    try:
        info = os.lstat(checked(path))
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError('unsafe image')
    return _signature(info)


def replace_picture(path, candidate, before):
    # A slow download must never replace a newer image or a new favourite.
    from PIL import Image
    if not storage_ready() or protected(path) or signature(path) != before:
        return False
    with Image.open(checked(candidate)) as im:
        im.load()
        if im.format != 'JPEG':
            return False
    if before is None:
        with open(candidate, 'rb') as src, open(checked(path), 'xb') as dst:
            try:
                shutil.copyfileobj(src, dst)
                dst.flush()
            except OSError:
                os.unlink(path)
                raise
    else:
        if signature(path) != before or protected(path):
            return False
        os.replace(candidate, path)
    images_changed()
    return True


def picture_state(path):
    from PIL import Image
    try:
        if signature(path) is None:
            return 'missing'
        with Image.open(path) as im:
            if im.width*im.height>8400000 or max(im.size)>8192:
                return 'oversize'
            im.verify()
        with Image.open(path) as im:
            im.load()
        return 'ok'
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        if isinstance(error, OSError) and error.errno:
            raise
        return 'broken'


# Keep at most eight MiB of compressed image data. Each reader owns its fd.
_picture_bytes = OrderedDict()
_picture_size = 0
_seen_images = OrderedDict()


def warm_picture(stream, tmp, key):
    global _picture_size
    with _cache_lock:
        data = _picture_bytes.get(key)
        if data is not None:
            _picture_bytes.move_to_end(key)
    _remember(_seen_images, key[0], time.time(), 8192)
    if data is None and key[2] <= 1024 * 1024:
        data = stream.read(key[2])
        if len(data) == key[2]:
            with _cache_lock:
                if key not in _picture_bytes:
                    _picture_bytes[key] = data
                    _picture_size += len(data)
                    while _picture_size > 8 * 1024**2 or len(_picture_bytes) > 128:
                        _picture_size -= len(_picture_bytes.popitem(last=False)[1])
    if data is not None:
        tmp.write(data)
    else:
        shutil.copyfileobj(stream, tmp, 65536)


def storage_plan(root, days=30):
    if not storage_ready(root):
        raise OSError('storage')
    total, size, eligible = 0, 0, []
    cutoff = time.time() - days * 86400
    stars = set(smart_options().get('stars', []))
    for folder, path in _artwork(os.path.normpath(root), threading.Event(), _ART_DIRS):
        if not path:
            continue
        st = os.lstat(path)
        total += st.st_size
        # Only direct artwork files, never recordings, casts or user folders.
        if folder not in ('poster', 'banner', 'backdrop', 'logo') or st.st_nlink != 1:
            continue
        if folder + '/' + os.path.basename(path) in stars:
            continue
        with _cache_lock:
            last = _seen_images.get(path, 0)
        if max(st.st_atime, st.st_mtime, st.st_ctime, last) < cutoff:
            eligible.append((path, _signature(st)))
            size += st.st_size
    return total, shutil.disk_usage(root).free, size, eligible


def remove_unused(root, plan):
    if not storage_ready(root):
        raise OSError('storage')
    removed = 0
    for path, old in plan:
        if os.path.dirname(os.path.dirname(path)) != os.path.normpath(root):
            continue
        try:
            if protected(path) or signature(path) != old:
                continue
            with _cache_lock:
                last = _seen_images.get(path, 0)
            if max(os.stat(path).st_atime, last) >= time.time() - 30 * 86400:
                continue
            remove_file(path)
            removed += 1
        except (OSError, ValueError):
            continue
    images_changed()
    return removed


def clock_widget(x, y, height, color):
    # The receiver's shared one-second time source stops with the screen.
    return ('<widget source="global.CurrentTime" render="Label" position="%d,%d" '
            'size="%d,%d" font="Bold;%d" halign="right" valign="center" '
            'foregroundColor="%s" transparent="1" noWrap="1" zPosition="2">'
            '<convert type="ClockToText">Format:%%H:%%M:%%S</convert></widget>'
            % (px(x), px(y), px(192), px(height), px(23), color))


def clock_style(xml):
    # Do not replace fonts registered by the active receiver skin.
    import os, re
    if 'font="Bold;' not in xml:
        return xml
    if not hasattr(clock_style, 'face'):
        face = None
        try:
            from enigma import addFont
            from Tools.Directories import resolveFilename, SCOPE_FONTS
            for name in ('DejaVuSans-Bold.ttf','Roboto-Bold.ttf','OpenSans-Bold.ttf','LiberationSans-Bold.ttf'):
                path = resolveFilename(SCOPE_FONTS, name)
                if os.path.isfile(path):
                    addFont(path, 'SpeedyClockBold', 100, False, 0)
                    face = 'SpeedyClockBold'
                    break
        except Exception:
            pass
        clock_style.face = face
    if clock_style.face:
        return xml.replace('font="Bold;', 'font="SpeedyClockBold;')
    # Portable emboldening for images with only the Regular face.
    def stroke(m):
        tag = m[0].replace('font="Bold;', 'font="Regular;')
        color = re.search(r'foregroundColor="([^"]+)"', tag)[1]
        return tag[:-1] + ' borderWidth="%d" borderColor="%s">' % (px(1),color)
    return re.sub(r'<widget source="global.CurrentTime"[^>]*>', stroke, xml)


def designer(xml,overrides=None):
    import re
    selected = config.plugins.speedy_xtraEvent
    def option(key, choices):
        value = getattr(getattr(selected, key, None), 'value', '')
        return value if isinstance(value, str) and value in choices else ''
    accent = option('smartAccent', ('#53d9ff', '#ffd166', '#ff96aa', '#81efbc', '#ffffff'))
    scale = option('smartFont', ('90', '95', '105', '110'))
    alpha = option('smartAlpha', ('20', '40', '60'))
    if accent:
        xml = xml.replace(palette()[1], accent)
    if scale:
        def resize(match):
            size = int(match[2])
            return 'font="%s;%d"' % (match[1], max(10, round(size * int(scale) / 100)))
        xml = re.sub(r'font="(Regular|Bold);(\d+)"', resize, xml)
    if alpha:
        # A full-screen opaque bitmap would mask the alpha channel.
        xml = re.sub(r'<ePixmap [^>]*zPosition="-2"[^>]*/>', '', xml)
        xml = re.sub(r'backgroundColor="#(?:[0-9a-fA-F]{2})?([0-9a-fA-F]{6})"',
                     lambda m: 'backgroundColor="#' + alpha + m[1] + '"', xml)
    return clock_style(style_widgets(xml,overrides))

_download_state = threading.local()
_trace_lock = threading.Lock()


def safe_log_text(value):
    import re
    from urllib.parse import quote, quote_plus
    text = str(value)
    for name in ('tmdbAPI', 'tvdbAPI', 'omdbAPI', 'fanartAPI'):
        secret = getattr(getattr(config.plugins.speedy_xtraEvent, name, None), 'value', '')
        if isinstance(secret, str) and secret:
            for token in (quote(secret, safe=''), quote_plus(secret), secret):
                text = text.replace(token, '***')
    if re.search(r'(?i)://|(?:authorization|bearer|password|passwd|cookie|secret|token|api[ _-]?key|user(?:name)?)["\x27\s:=]+|\S+:\S+@', text):
        return '[redacted]'
    return ' '.join(text.split())


def memory_kib():
    result = {}
    for path in ('/proc/self/status', '/proc/meminfo'):
        try:
            with open(path) as src:
                for line in src:
                    name, _, data = line.partition(':')
                    if name in ('VmRSS', 'VmHWM', 'VmSwap', 'MemAvailable', 'SwapFree', 'Threads'):
                        result[name] = int(data.split()[0])
        except (OSError, ValueError, IndexError):
            pass
    return result


def download_trace(status, provider='', category='', index=None, total=0, title='', code=0):
    """Only call from workers. No response bodies, URLs, headers or exception text."""
    import json
    try:
        if not config.plugins.speedy_xtraEvent.logFiles.value:
            return
        if index is not None:
            _download_state.entry = (index, total, safe_log_text(title)[:180])
        if not hasattr(_download_state, 'entry'):
            return
        index, total, title = _download_state.entry
        row = dict(time=time.strftime('%Y-%m-%dT%H:%M:%S%z'), pid=os.getpid(),
                   index=index, total=total, title=title, status=safe_log_text(status)[:48],
                   provider=safe_log_text(provider)[:32], category=safe_log_text(category)[:24],
                   code=int(code), memoryKiB=memory_kib())
        data = (json.dumps(row, ensure_ascii=False) + '\n').encode('utf-8', 'replace')
        if os.path.realpath(cache()).startswith('/tmp/'):
            return
        path = checked(os.path.join(cache(), 'download-debug.jsonl'))
        with _trace_lock:
            if os.path.lexists(path):
                st = os.lstat(path)
                if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
                    return
                if st.st_size + len(data) > 1024 * 1024:
                    os.replace(path, checked(path + '.1'))
            flags = os.O_APPEND | os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            with os.fdopen(os.open(path, flags, 0o600), 'ab', buffering=0) as out:
                st = os.fstat(out.fileno())
                if stat.S_ISREG(st.st_mode) and st.st_nlink == 1:
                    out.write(data)
                    if status in ('begin','complete','aborted','error'):
                        os.fsync(out.fileno())
    except Exception:
        diagnose('download trace unavailable')

# Keep the plugin's managed file list stable for cumulative updates.
TEXT_GROUPS = ('film','heading','clock','version','download','progress','elapsed','counter',
               'caption','number','menu','red','green','yellow','blue','status','error')
STYLE_KEYS = ('color','size','family','weight')
STYLE_OPTIONS = (('', '#ffffff','#101820','#e6ebf2','#a3acbb','#53d9ff','#448aff','#81efbc','#ffd166',
                  '#ff9248','#ff5969','#ff96aa','#dfaaff','#00ffff','#00ff00','#ffff00','#ff0000'),
                 ('','75','80','85','90','95','100','105','110','115','120'),
                 ('','Regular','DejaVuSans','Roboto','OpenSans','LiberationSans','DejaVuSansMono'),
                 ('','normal','bold'))
STYLE_SKINS = ('*','skin_1','skin_2','neon','cinema','fjord','jade','ruby','solar','iris','graphite')


def style_data(raw):
    if not raw or not isinstance(raw,str):
        return {}
    if len(raw)>48000:
        raise ValueError('styles')
    data=json.loads(raw)
    if not isinstance(data,dict):
        raise ValueError('styles')
    for skin,groups in data.items():
        if skin not in STYLE_SKINS or not isinstance(groups,dict):
            raise ValueError('skin')
        for group,values in groups.items():
            if group not in TEXT_GROUPS or not isinstance(values,dict):
                raise ValueError('group')
            for k,v in values.items():
                if k not in STYLE_KEYS or v not in STYLE_OPTIONS[STYLE_KEYS.index(k)]:
                    raise ValueError('property')
    return data


def current_styles():
    try:
        return style_data(getattr(getattr(config.plugins.speedy_xtraEvent,'styles93',None),'value',''))
    except (ValueError,TypeError,RecursionError):
        return {}


def text_style(group,data=None,skin=None):
    if data is None:data=current_styles()
    if skin is None:skin=config.plugins.speedy_xtraEvent.skinSelect.value
    values=dict(data.get('*',{}).get(group,{}))
    values.update(data.get(skin,{}).get(group,{}))
    return values


_faces={}
def typeface(family,bold):
    key=(family,bold)
    if key in _faces:return _faces[key]
    if family=='Regular' and not bold:return 'Regular'
    try:
        from enigma import addFont
        from Tools.Directories import resolveFilename,SCOPE_FONTS
        families=('DejaVuSans','Roboto','OpenSans','LiberationSans') if family=='Regular' else (family,)
        for f in families:
            for ending in (('-Bold.ttf',) if bold else ('.ttf','-Regular.ttf')):
                path=resolveFilename(SCOPE_FONTS,f+ending)
                if os.path.isfile(path):
                    name='Sxe'+f+('Bold' if bold else 'Normal')
                    addFont(path,name,100,False,0)
                    _faces[key]=name
                    return name
    except Exception:
        pass
    _faces[key]=None
    return None


def text_group(name,downloads=False):
    if name=='Title':return 'film' if downloads else 'heading'
    if name in ('session.CurrentService','event'):return 'film'
    if name in ('heading','art_title'):return 'heading'
    if name=='global.CurrentTime':return 'clock'
    if name in ('testver','versions'):return 'version'
    if name in ('progress','percent'):return 'progress'
    if name=='status2':return 'elapsed'
    if name in ('processed','downloadcount','art_page'):return 'counter'
    if name.startswith(('column','art_name')) or name.endswith('Text'):return 'caption'
    if name.startswith('art_count') or name=='art_total' or name in ('infoposter','infobanner','infobackdrop','infoinfos','infologo','infocasts'):return 'number'
    if name in ('info','info2') and downloads:return 'download'
    if name in ('info','body','status','statussearchold','inventory_note','help','success','question'):return 'status'
    if name in ('exit','go','back'):return ('red','green','yellow')[('exit','go','back').index(name)]
    for i,k in enumerate(('red','green','yellow','blue')):
        if name in ('key_'+k,'key%d'%i):return k
    return 'menu'


def styled_font(values,base,height,limit=None):
    family=values.get('family','Regular')
    bold=values.get('weight','normal')=='bold'
    face=typeface(family,bold)
    size=round(base*int(values.get('size',100))/100)
    size=min(size,int(height*.74),limit or size)
    return face or 'Regular',max(8,size),bold and not face


def style_widgets(xml,overrides=None):
    import re
    data=current_styles()
    if not data:return xml
    downloads='speedy_xtraEventDownloads' in xml
    def apply(m):
        tag=m[0]
        attrs=dict(re.findall(r'(\w+)="([^"]*)"',tag))
        name=attrs.get('name',attrs.get('source',''))
        group=(overrides or {}).get(name,text_group(name,downloads))
        v=text_style(group,data)
        if not v or ('font' not in attrs and name not in ('progress','list')):return tag
        def put(key,value):
            nonlocal tag
            pair=key+'="'+value+'"'
            if key in attrs:
                tag=tag.replace(key+'="'+attrs[key]+'"',pair)
            else:
                tag=tag.replace('<widget ','<widget '+pair+' ',1)
        if 'color' in v:
            put('foregroundColor',v['color'])
            if 'foregroundColorSelected' in attrs:put('foregroundColorSelected',v['color'])
        if 'font' in attrs and any(k in v for k in ('weight','family','size')):
            face,base=attrs['font'].split(';')
            width,height=map(int,attrs['size'].split(','))
            height=int(attrs.get('itemHeight',height))
            if group=='clock':v.setdefault('weight','bold')
            # Reserve enough room for wide digits and translated labels.
            cap={'clock':5.7,'counter':12,'elapsed':6.2,'progress':4.5,'number':6.7}.get(group)
            limit=int((width-4)/cap) if cap else None
            if group in ('menu','red','green','yellow','blue','caption','status','heading','version') and (attrs.get('noWrap')=='1' or name=='config' or name.startswith(('key','row','column'))):
                limit=round(int(base)*(.80 if v.get('family')=='DejaVuSansMono' else .91 if v.get('weight')=='bold' else 1))
            face,size,stroke=styled_font(v,int(base),height,limit)
            for attr in ('font','valueFont'):
                if attr in attrs:put(attr,'%s;%d'%(face,size))
            if stroke and name!='config':
                put('borderWidth',str(px(1)))
                put('borderColor',v.get('color',attrs.get('foregroundColor','#ffffff')))
        return tag
    return re.sub(r'<widget [^>]+>',apply,xml)


def message_style(screen,error):
    """Change a shared status label on the GUI thread only."""
    if not current_styles():return
    import re
    try:
        from enigma import gFont
        from skin import parseColor
        widget=screen['status'].instance
        if not widget:return
        tag=re.search(r'<widget [^>]*name="status"[^>]*>',screen.skin)[0]
        attrs=dict(re.findall(r'(\w+)="([^"]*)"',tag))
        face,size=attrs['font'].split(';')
        v=text_style('error') if error else {}
        if v:
            face,size,_=styled_font(v,px(23 if 'SpeedyXtraUpdate' in screen.skin else 21),int(attrs['size'].split(',')[1]))
        widget.setFont(gFont(face,int(size)))
        widget.setForegroundColor(parseColor(v.get('color',attrs['foregroundColor'])))
    except (AttributeError,ImportError,KeyError,TypeError,ValueError):
        pass


def fit_caption(screen,key):
    """Measure live labels with the receiver font, retaining the original maximum."""
    import re
    try:
        from enigma import gFont
        if key=='Title':
            label=next(r.instance for r in screen.renderer if getattr(r,'source',None) is screen['Title'] and getattr(r,'instance',None))
        else:
            label=screen[key].instance
        if not label or not hasattr(label,'calculateSize'):return
        tag=re.search(r'<widget [^>]*(?:source|name)="'+key+r'"[^>]*>',screen.skin)[0]
        attrs=dict(re.findall(r'(\w+)="([^"]*)"',tag))
        face,size=attrs['font'].split(';')
        width,height=map(int,attrs['size'].split(','))
        for point in range(int(size),max(7,px(10)-1),-1):
            label.setFont(gFont(face,point))
            extent=label.calculateSize()
            if extent.width()+px(2)<=width and extent.height()<=height:break
    except (AttributeError,ImportError,TypeError,IndexError,KeyError,ValueError,StopIteration):
        return
