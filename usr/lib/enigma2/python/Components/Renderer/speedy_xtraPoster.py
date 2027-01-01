# -*- coding: utf-8 -*-
# by digiteng...08.2020 - 11.2021
# mod by mnasr...03.2026
# patched with guarded auto-download + logging
# <widget source="session.Event_Now" render="speedy_xtraPoster" position="0,0" size="185,278" zPosition="1" />

from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.Renderer.Renderer import Renderer
from enigma import ePixmap, eEPGCache, loadJPG
from Components.config import config

import os
import re
import json
import time
import threading


from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import *
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraEventAgents import *

# --------------------------- Logfile -------------------------------
from datetime import datetime
from os import remove
from os.path import isfile

dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/poster.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)


logout(data="speedy_xtraPoster start")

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

epgcache = eEPGCache.getInstance()

pathLoc = _sxe.base_directory()

# --------------------------- global guard -------------------------------
_active_poster_downloads = set()
_active_poster_downloads_lock = threading.Lock()


def build_poster_download_key(title):
    try:
        return safe_str(title).lower()
    except:
        return str(title)


def try_mark_poster_download_active(key):
    try:
        with _active_poster_downloads_lock:
            if key in _active_poster_downloads:
                return False
            _active_poster_downloads.add(key)
            return True
    except Exception as err:
        logout(data="try_mark_poster_download_active error={}".format(err))
        return False


def unmark_poster_download_active(key):
    try:
        with _active_poster_downloads_lock:
            _active_poster_downloads.discard(key)
    except Exception as err:
        logout(data="unmark_poster_download_active error={}".format(err))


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

    def _poster_dir(self):
        return "{}speedy_xtraEvent/poster".format(pathLoc)

    def _dummy_dir(self):
        return "{}speedy_xtraEvent/poster/dummy".format(pathLoc)

    def _poster_path(self, title):
        return "{}/{}.jpg".format(self._poster_dir(), title)

    def _existing_poster_path(self, expected):
        # Preserve exact matches; accept only a unique case-insensitive match.
        found = _sxe.existing_image(expected, True)
        return found if found and os.path.isfile(found) else expected

    def _dummy_path(self, title):
        return "{}/{}.jpg".format(self._dummy_dir(), title)

    def _ensure_dirs(self):
        try:
            if not os.path.exists(self._poster_dir()):
                os.makedirs(self._poster_dir())
        except Exception as err:
            logout(data="mkdir poster dir error: {}".format(err))

    def _is_ondemand_enabled(self):
        try:
            return config.plugins.speedy_xtraEvent.onDemandPosterDownload.value
        except:
            return False

    def _info_candidates(self, title):
        try:
            prefer_tmdb = bool(config.plugins.speedy_xtraEvent.tmdb.value)
        except:
            prefer_tmdb = True
        candidates = get_info_json_candidates(pathLoc, title, prefer_tmdb=prefer_tmdb)
        logout(data="poster info candidates title={} candidates={}".format(title, candidates))
        return candidates

    def _elcinema_json_poster_download(self, title, dest):
        try:
            for json_path in self._info_candidates(title):
                if not os.path.exists(json_path):
                    continue
                with open(json_path, "r") as handle:
                    data = json.load(handle)
                provider = safe_str(data.get("provider", "")).lower()
                poster_url = safe_str(data.get("poster", "")) or safe_str(data.get("poster_path", ""))
                if provider == "elcinema" and poster_url:
                    logout(data="[ELCINEMA] poster json={}".format(json_path))
                    logout(data="[ELCINEMA] poster url={}".format(poster_url))
                    return self._download_file(poster_url, dest)
        except Exception as err:
            logout(data="[ELCINEMA] poster json error: {}".format(err))
        return False

    def _download_file(self, url, dest):
        try:
            logout(data="download file url={}".format(url))
            return save_artwork(requests.get, url, _sxe.checked(dest))
        except Exception as err:
            logout(data="download file error: {}".format(err))
            return False

    def _download_poster(self, title, dest, year="", ids=None):
        if should_skip_event(title) or os.path.lexists(dest):
            return
        self._ensure_dirs()
        if not ondemand_artwork(requests.get, title, year, "poster", dest, ids):
            if contains_arabic_text(title):
                self._elcinema_json_poster_download(title, dest)


class speedy_xtraPoster(_sxe.RenderJobs, Renderer, _Provider):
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
            self.instance.hide()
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
        paths = [provider._poster_path(n) for n in names]
        dest = paths[0]
        dummy = provider._dummy_path(names[0])
        previous = self._shown_key

        def lookup():
            image = _sxe.first_image(paths, True, previous)
            if image:
                return image, True
            return _sxe.read_image(dummy, False, previous), False

        def display(found):
            image, hit = found or (None, False)
            if self._paint(image, loadJPG):
                logout(data="poster shown: {}".format(image[0][0]))
            else:
                self.instance.hide()
            if hit or not provider._is_ondemand_enabled():
                return
            key = build_poster_download_key(title)
            def fetch():
                reserved = _sxe.cache_names(raw,title,year=year,ids=ids,reserve=True)
                if not reserved:return None
                dest = provider._poster_path(reserved[0])
                if try_mark_poster_download_active(key):
                    try:
                        provider._download_poster(title, dest, year, ids)
                    finally:
                        unmark_poster_download_active(key)
                return _sxe.read_image(dest, True)
            self._request(fetch, lambda result: result and self._paint(result, loadJPG), True)

        self._request(lookup, display)
