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
    path = os.path.join(directory, cache_title(value) + suffix)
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


def remove_tree(path):
    shutil.rmtree(checked(path))


def remove_file(path):
    os.remove(checked(path))


def clear_images():
    # Keep bouquet choices, API backup, user files and the cache root itself.
    for name in ('poster', 'banner', 'backdrop', 'logo', 'casts', 'mSearch', 'EMC',
                 'infos', 'infossterne', 'infosomdb', 'infosomdbrated', 'infosomdbsterne',
                 'infostmdbrated', 'infostmdbstar', 'infoselcinema', 'infoselcinemarated',
                 'infoselcinemastars', 'noinfos'):
        child = os.path.join(cache(), name)
        if os.path.isdir(child):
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


def layout(module, kind):
    style = '_2' if config.plugins.speedy_xtraEvent.skinSelect.value == 'skin_2' else ''
    key = '%s_%d%s' % (kind, tier(), style)
    from .online_update import installed
    # Keep the bundled fallback title in sync without changing user skins.
    return module.screen_xml(key).replace(
        'title="speedy_xtraEvent 7.8"', 'title="speedy_xtraEvent %s"' % installed(), 1)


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
        info = ''
        if manual and source:
            from PIL import Image
            stem = os.path.basename(filename).rsplit("-", 1)[0] + "-"
            total = sum(1 for name in os.listdir(os.path.dirname(filename)) if name.startswith(stem))
            with Image.open(image_name(source)) as im:
                info = "{}/{} - {} KB - {}".format(index, total, source[0][2] // 1024, im.size)
        return source, info
    def display(result):
        if not getattr(owner, '_speedy_mail', None):
            return
        source, info = result or (None, '')
        if manual:
            owner['info'].setText(info)
        _show_preview(owner, mode, filename, manual, source)
    defer(owner._preview_job, read, display)


def _show_preview(owner, mode, filename, manual, source):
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
    w, h = {'poster': (180, 270), 'banner': (390, 78),
            'logo': (320, 160)}.get(mode.rstrip('s'), (360, 204))
    x, y = 1040 - w // 2, (456 if manual else 452) - h // 2
    instance.setScale(1)
    instance.resize(eSize(px(w), px(h)))
    instance.move(ePoint(px(x), px(y)))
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
        text = str(message)[:2048]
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


def check_connection(owner, offline_text):
    def check():
        online()
        return True
    def display(ok):
        if ok:
            owner['int_statu'].setText("☻")
        else:
            owner['int_statu'].hide()
            owner['status'].setText(offline_text)
    defer(owner, check, display, True)


def save_json(path, data):
    fd, scratch = tempfile.mkstemp(dir=os.path.dirname(path), prefix='.sxe-')
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(data, stream)
        os.rename(scratch, path)
    finally:
        if os.path.exists(scratch):
            os.unlink(scratch)


def json_data(path):
    try:
        with open(path, 'rb') as stream:
            data = json.load(stream)
        if isinstance(data, dict):
            return data
    except (IOError, OSError, ValueError, TypeError):
        pass
    return {}


def existing_image(path, ignore_case=False):
    if not path or os.path.isfile(path):
        return path
    if ignore_case:
        folder, name = os.path.split(path)
        try:
            matches = [f for f in os.listdir(folder) if f.lower() == name.lower()]
            if len(matches) == 1:
                return os.path.join(folder, matches[0])
        except (OSError, UnicodeError):
            pass
    return None


def read_image(path, ignore_case=False, previous=None):
    """Snapshot a complete file off the GUI thread, including on slow mounts."""
    path = existing_image(path, ignore_case)
    if not path:
        return None
    try:
        with open(path, 'rb') as stream:
            st = os.fstat(stream.fileno())
            if not stat.S_ISREG(st.st_mode) or not st.st_size:
                return None
            key = (path, st.st_ino, st.st_size, getattr(st, "st_mtime_ns", st.st_mtime))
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
                shutil.copyfileobj(stream, tmp, 65536)
                if tmp.tell() != st.st_size:
                    tmp.close()
                    return None
                tmp.seek(0)
            else:
                while stream.read(65536):
                    pass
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
        with Image.open(io.BytesIO(data)) as check:
            check.verify()
        with Image.open(io.BytesIO(data)) as check:
            check.load()
        fd, scratch = tempfile.mkstemp(dir=os.path.dirname(path), prefix='.sxe-')
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(data)
            os.rename(scratch, path)
        finally:
            if os.path.exists(scratch):
                os.unlink(scratch)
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
                set_pixmap(self.instance, decoder(image_name(image)))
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
