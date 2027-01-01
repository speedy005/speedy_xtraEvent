# -*- coding: utf-8 -*-
# by digiteng...04.2020 - 11.2020 - 11.2021
# mod by mnasr...03.2026
# patched with guarded auto-download + logging
# <widget source="ServiceEvent" render="speedy_xtraBackdrop" position="785,75" size="300,170" zPosition="2" />

from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.Renderer.Renderer import Renderer
from enigma import ePixmap, loadJPG, loadPNG, eServiceCenter
from Components.config import config

import os
import re
import json
import threading


from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import *
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraEventAgents import *

# --------------------------- Logfile -------------------------------
from datetime import datetime
from os import remove
from os.path import isfile

dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/backdrop.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)


logout(data="start backdrop renderer")

# --------------------------- Picon paths -------------------------------
piconPath = ""
paths = (
    '/media/hdd/picon/', '/media/usb/picon/', '/media/mmc/picon/',
    '/usr/share/enigma2/picon/', '/picon/', '/media/sda1/picon/',
    '/media/sda2/picon/', '/media/sda3/picon/'
)
# --------------------------- APIs -------------------------------
if config.plugins.speedy_xtraEvent.tmdbAPI.value != "":
    tmdb_api = config.plugins.speedy_xtraEvent.tmdbAPI.value
else:
    tmdb_api = ""

if config.plugins.speedy_xtraEvent.tvdbAPI.value != "":
    tvdb_api = config.plugins.speedy_xtraEvent.tvdbAPI.value
else:
    tvdb_api = ""

try:
    if config.plugins.speedy_xtraEvent.fanartAPI.value != "":
        fanart_api = config.plugins.speedy_xtraEvent.fanartAPI.value
    else:
        fanart_api = ""
except:
    fanart_api = ""

# --------------------------- Py2 / Py3 -------------------------------
try:
    import sys
    PY3 = sys.version_info[0]
    if PY3 == 3:
        from builtins import str
        from builtins import range
        from builtins import object
        from configparser import ConfigParser
        from _thread import start_new_thread
        from urllib.parse import quote
    else:
        from ConfigParser import ConfigParser
        from thread import start_new_thread
        from urllib import quote
except:
    pass

try:
    import requests
except Exception as err:
    logout(data="requests import error: {}".format(err))

def get_headers():
    try:
        ua = get_random_ua()
        #logout(data="user-agent selected={}".format(ua))
        return {"User-Agent": ua}
    except Exception as err:
        logout(data="get_headers fallback error={}".format(err))
        return {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

headers = get_headers()
logout(data="user-agent selected={}".format(headers))

try:
    from Components.Language import language
    lang = language.getLanguage()
    lang = lang[:2]
except:
    try:
        lang = config.osd.language.value[:-3]
    except:
        lang = "en"

lang_path = _sxe.resource("speedy_xtraEvent.languages")
try:
    lng = ConfigParser()
    if PY3 == 3:
        lng.read(lang_path, encoding='utf8')
    else:
        lng.read(lang_path)
    lng.get(lang, "0")
except:
    try:
        lang = "en"
        lng = ConfigParser()
        if PY3 == 3:
            lng.read(lang_path, encoding='utf8')
        else:
            lng.read(lang_path)
    except:
        pass

pathLoc = _sxe.base_directory()

# --------------------------- global guard -------------------------------
_active_backdrop_downloads = set()
_active_backdrop_downloads_lock = threading.Lock()


def build_backdrop_download_key(title):
    try:
        return safe_str(title).lower()
    except:
        return str(title)


def try_mark_backdrop_download_active(key):
    try:
        with _active_backdrop_downloads_lock:
            if key in _active_backdrop_downloads:
                return False
            _active_backdrop_downloads.add(key)
            return True
    except Exception as err:
        logout(data="try_mark_backdrop_download_active error={}".format(err))
        return False


def unmark_backdrop_download_active(key):
    try:
        with _active_backdrop_downloads_lock:
            _active_backdrop_downloads.discard(key)
    except Exception as err:
        logout(data="unmark_backdrop_download_active error={}".format(err))


class _Provider(object):
    def _search_language(self):
        try:
            from Components.Language import language
            lng_code = language.getLanguage()
            return lng_code[:2]
        except:
            try:
                return config.osd.language.value[:-3]
            except:
                return "en"

    def _clean_title(self, evnt):
        try:
            name = evnt.replace('\xc2\x86', '').replace('\xc2\x87', '')
        except:
            name = evnt
        return clean_search_title(name)

    def _backdrop_dir(self):
        return "{}speedy_xtraEvent/backdrop".format(pathLoc)

    def _dummy_dir(self):
        return "{}speedy_xtraEvent/backdrop/dummy".format(pathLoc)

    def _backdrop_path(self, title):
        return "{}/{}.jpg".format(self._backdrop_dir(), title)

    def _dummy_path(self, title):
        return "{}/{}.jpg".format(self._dummy_dir(), title)

    def _ensure_dirs(self):
        try:
            if not os.path.exists(self._backdrop_dir()):
                os.makedirs(self._backdrop_dir())
        except Exception as err:
            logout(data="mkdir backdrop dir error: {}".format(err))

    def _is_ondemand_enabled(self):
        try:
            return config.plugins.speedy_xtraEvent.onDemandBackdropDownload.value
        except:
            return False

    def _download_backdrop(self, title, dest, year="", ids=None):
        if should_skip_event(title) or os.path.lexists(dest):
            return
        self._ensure_dirs()
        if not ondemand_artwork(requests.get, title, year, "backdrop", dest, ids):
            logout(data="No matching artwork")


class speedy_xtraBackdrop(_sxe.RenderJobs, Renderer, _Provider):
    GUI_WIDGET = ePixmap

    def __init__(self):
        Renderer.__init__(self)
        self.last_name = ""

    # --------------------------- helpers -------------------------------


    def changed(self, what):
        if (what[0] != self.CHANGED_CLEAR and getattr(self, '_speedy_task', None)
                and self.instance and self.source.event
                and self.last_name == self.source.event.getEventName()):
            return
        _sxe.RenderJobs.changed(self, what)

    def _changed(self, what):
        event = self.source.event
        title = self._clean_title(event.getEventName()) if event else ''
        if not title or should_skip_event(title):
            self._shown_key = None
            self.last_name = ''
            self.showPicon()
            return
        if event.getEventName() != self.last_name:
            self.instance.hide()
        self.last_name = event.getEventName()
        description = " ".join((event.getShortDescription() or "", event.getExtendedDescription() or ""))
        year = epg_year(event.getEventName(), description)
        ids = epg_ids(description)
        raw = event.getEventName()
        provider = _Provider()
        names = _sxe.cache_names(raw,title,year=year,ids=ids)
        if not names:
            self.instance.hide()
            return
        paths = [provider._backdrop_path(n) for n in names]
        dest = paths[0]
        dummy = provider._dummy_path(names[0])
        previous = self._shown_key

        def lookup():
            image = _sxe.first_image(paths, False, previous)
            if image:
                return image, True
            return _sxe.read_image(dummy, False, previous), False

        def display(found):
            image, hit = found or (None, False)
            if self._paint(image, loadJPG):
                logout(data="backdrop shown: {}".format(image[0][0]))
            else:
                self.showPicon(None if hit else download)
                return
            if not hit:
                download()

        def download():
            if not provider._is_ondemand_enabled():
                return
            key = build_backdrop_download_key(title)
            def fetch():
                reserved = _sxe.cache_names(raw,title,year=year,ids=ids,reserve=True)
                if not reserved:return None
                dest = provider._backdrop_path(reserved[0])
                if try_mark_backdrop_download_active(key):
                    try:
                        provider._download_backdrop(title, dest, year, ids)
                    finally:
                        unmark_backdrop_download_active(key)
                return _sxe.read_image(dest, False)
            self._request(fetch, lambda result: result and self._paint(result, loadJPG), True)

        self._request(lookup, display)

    def showPicon(self, after=None):
        names = []
        try:
            import NavigationInstance
            ref = NavigationInstance.instance.getCurrentlyPlayingServiceReference()
            channel = eServiceCenter.getInstance().info(ref).getName(ref)
            channel = _sxe.event_title(channel).lower().replace('&', 'and').replace('+', 'plus')
            names = [channel.replace('*', 'star').replace(' ', '').replace('.', '') + '.png',
                     (str(ref).replace(':', '_') + '.png').replace('_.png', '.png')]
        except Exception as err:
            logout(data=str(err))
        def find():
            folder = next((p for p in paths if os.path.isdir(p)), None)
            files = [os.path.join(folder, n) for n in names if '/' not in n] if folder else []
            return _sxe.first_image(files + [_sxe.resource('pic/picon_default.png')])
        def display(image):
            if self._paint(image, loadPNG, 2):
                self.instance.setAlphatest(2)
            if after:
                after()
        self._request(find, display)
