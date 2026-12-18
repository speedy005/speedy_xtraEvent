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


def bind_timer(owner, timer, callback):
    callbacks = getattr(timer, 'callback', None)
    if callbacks is not None:
        callbacks.append(callback)
    elif hasattr(timer.timeout, 'connect'):
        if not hasattr(owner, '_speedy_connections'):
            owner._speedy_connections = []
        owner._speedy_connections.append(timer.timeout.connect(callback))
    else:
        timer.timeout.get().append(callback)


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
    return module.screen_xml(key)


def preview(owner, mode, filename, manual=False):
    from enigma import ePoint, eSize, loadPNG, loadJPG
    widget = owner['Picture']
    instance = widget.instance
    if instance is None:
        return
    image = (loadPNG if filename.lower().endswith('.png') else loadJPG)(filename)
    if image is None:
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
    for name in ('poster/dummy', 'banner/dummy', 'backdrop/dummy', 'logo/dummy',
                 'casts', 'infos', 'infossterne', 'infosomdb', 'infosomdbsterne',
                 'infosomdbrated', 'infostmdbrated', 'infostmdbstar', 'EMC', 'mSearch',
                 'infoselcinema', 'infoselcinemarated', 'infoselcinemastars', 'noinfos'):
        child = os.path.join(cache(), name)
        checked(child)
        ensure_dir(child)


def set_pixmap(widget, image):
    # Never hand a failed decode to a native ePixmap.
    if widget is None or image is None:
        if widget is not None and hasattr(widget, 'hide'):
            widget.hide()
        raise ValueError('Missing widget or invalid speedy_xtraEvent pixmap')
    widget.setPixmap(image)
