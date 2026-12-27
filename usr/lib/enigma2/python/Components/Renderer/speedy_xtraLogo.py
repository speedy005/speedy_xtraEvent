# -*- coding: utf-8 -*-
# by digiteng...08.2020 - 11.2021
# mod by mnasr...03.2026
# patched with guarded auto-download + logging
# <widget source="session.Event_Now" render="speedy_xtraLogo" position="59,148" size="278,185" zPosition="1" />

from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.Renderer.Renderer import Renderer
from enigma import ePixmap, eEPGCache, loadPNG
from Components.config import config

import os
import json
import threading

import requests

# --------------------------- Logfile -------------------------------
from datetime import datetime
from os import remove
from os.path import isfile


from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import *
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraEventAgents import *

dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/logo.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)


logout(data="speedy_xtraLogo start")

# --------------------------- APIs -------------------------------
if config.plugins.speedy_xtraEvent.tmdbAPI.value != "":
    tmdb_api = config.plugins.speedy_xtraEvent.tmdbAPI.value
else:
    tmdb_api = ""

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
_active_logo_downloads = set()
_active_logo_downloads_lock = threading.Lock()


def build_logo_download_key(title):
    try:
        return safe_str(title).lower()
    except:
        return str(title)


def try_mark_logo_download_active(key):
    try:
        with _active_logo_downloads_lock:
            if key in _active_logo_downloads:
                return False
            _active_logo_downloads.add(key)
            return True
    except Exception as err:
        logout(data="try_mark_logo_download_active error={}".format(err))
        return False


def unmark_logo_download_active(key):
    try:
        with _active_logo_downloads_lock:
            _active_logo_downloads.discard(key)
    except Exception as err:
        logout(data="unmark_logo_download_active error={}".format(err))


class _Provider(object):
    def _clean_title(self, evnt):
        try:
            name = evnt.replace('\xc2\x86', '').replace('\xc2\x87', '')
        except:
            name = evnt
        return clean_search_title(name)

    def _logo_dir(self):
        return "{}speedy_xtraEvent/logo".format(pathLoc)

    def _logo_path(self, title):
        return "{}/{}.png".format(self._logo_dir(), title)

    def _ensure_dirs(self):
        try:
            if not os.path.exists(self._logo_dir()):
                os.makedirs(self._logo_dir())
        except Exception as err:
            logout(data="mkdir logo dir error: {}".format(err))

    def _is_ondemand_enabled(self):
        try:
            return config.plugins.speedy_xtraEvent.onDemandLogoDownload.value
        except:
            return False

    def _download_file(self, url, dest):
        try:
            logout(data="download file url={}".format(url))
            r = requests.get(url, stream=True, allow_redirects=True, timeout=(5, 10), headers=headers)
            return _sxe.store_image(r, dest)
        except Exception as err:
            logout(data="download file error: {}".format(err))
            return False

    def _tmdb_logo_download(self, title, dest):
        if not config.plugins.speedy_xtraEvent.logoFiles.value:
            logout(data="logoFiles is OFF")
            return False

        try:
            srch = config.plugins.speedy_xtraEvent.searchType.value
        except:
            srch = "multi"

        if not srch:
            srch = "multi"

        queries = []

        try:
            if config.plugins.speedy_xtraEvent.searchLang.value:
                queries.append(
                    "https://api.themoviedb.org/3/search/{}?api_key={}&query={}&language={}".format(
                        srch, tmdb_api, quote(title), lang
                    )
                )
        except:
            pass

        queries.append(
            "https://api.themoviedb.org/3/search/{}?api_key={}&query={}".format(
                srch, tmdb_api, quote(title)
            )
        )

        if srch != "multi":
            queries.append(
                "https://api.themoviedb.org/3/search/multi?api_key={}&query={}".format(
                    tmdb_api, quote(title)
                )
            )

        seen = set()
        for url_tmdb in queries:
            if url_tmdb in seen:
                continue
            seen.add(url_tmdb)

            try:
                logout(data="speedy_xtraLogo search url={}".format(url_tmdb))
                data = requests.get(url_tmdb, timeout=(5, 10), headers=headers).json()
                results = data.get("results", [])
                if not results:
                    logout(data="speedy_xtraLogo no TMDB search results")
                    continue

                item = results[0]
                tmdb_id = item.get("id")
                media_type = item.get("media_type", srch)

                if srch in ("movie", "tv"):
                    media_type = srch
                elif media_type not in ("movie", "tv"):
                    if item.get("title", "") or item.get("release_date", ""):
                        media_type = "movie"
                    else:
                        media_type = "tv"

                if not tmdb_id:
                    logout(data="speedy_xtraLogo no tmdb id")
                    continue

                url_images = "https://api.themoviedb.org/3/{}/{}/images?api_key={}".format(
                    media_type, tmdb_id, tmdb_api
                )
                logout(data="speedy_xtraLogo images url={}".format(url_images))
                img_json = requests.get(url_images, timeout=(5, 10), headers=headers).json()
                logos = img_json.get("logos", [])
                if not logos:
                    logout(data="speedy_xtraLogo no logos found")
                    continue

                selected_logo = None
                for item_logo in logos:
                    if item_logo.get("iso_639_1") == lang:
                        selected_logo = item_logo
                        break
                if selected_logo is None:
                    for item_logo in logos:
                        if item_logo.get("iso_639_1") == "en":
                            selected_logo = item_logo
                            break
                if selected_logo is None:
                    selected_logo = logos[0]

                file_path = selected_logo.get("file_path")
                if not file_path:
                    logout(data="speedy_xtraLogo selected logo missing file_path")
                    continue

                logo_size = "w300"
                try:
                    logo_size = config.plugins.speedy_xtraEvent.TMDBlogosize.value
                except:
                    pass

                url_logo = "https://image.tmdb.org/t/p/{}{}".format(logo_size, file_path)
                if self._download_file(url_logo, dest):
                    logout(data="speedy_xtraLogo success")
                    return True

            except Exception as e:
                logout(data="speedy_xtraLogo tmdb loop error={}".format(str(e)))

        return False

    def _download_logo(self, title, dest):
        logout(data="auto download start title={}".format(title))
        logout(data="auto download dest={}".format(dest))

        try:
            if should_skip_event(title):
                logout(data="logo skip event={}".format(title))
                return
        except Exception as err:
            logout(data="logo skip check error={}".format(err))

        self._ensure_dirs()

        if os.path.exists(dest):
            logout(data="logo already exists, skip download")
            return

        ok = False

        try:
            ok = self._tmdb_logo_download(title, dest)
        except Exception as err:
            logout(data="logo outer error={}".format(err))

        if ok:
            logout(data="auto download success for {}".format(title))
        else:
            logout(data="auto download failed for {}".format(title))

    # --------------------------- renderer -------------------------------


class speedy_xtraLogo(_sxe.RenderJobs, Renderer, _Provider):
    GUI_WIDGET = ePixmap

    def __init__(self):
        Renderer.__init__(self)
        self.last_name = ""

    # --------------------------- helpers -------------------------------


    def changed(self, what):
        if (what[0] != self.CHANGED_CLEAR and getattr(self, '_speedy_task', None)
                and self.instance and self.source.event
                and self.last_name == self._clean_title(self.source.event.getEventName())):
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
        if title != self.last_name:
            self.instance.hide()
        self.last_name = title
        provider = _Provider()
        dest = provider._logo_path(title)
        dummy = None
        previous = self._shown_key

        def lookup():
            image = _sxe.read_image(dest, False, previous)
            if image:
                return image, True
            return _sxe.read_image(dummy, False, previous), False

        def display(found):
            image, hit = found or (None, False)
            if self._paint(image, loadPNG):
                logout(data="logo shown: {}".format(image[0][0]))
            else:
                self.instance.hide()
            if hit or not provider._is_ondemand_enabled():
                return
            key = build_logo_download_key(title)
            def fetch():
                if try_mark_logo_download_active(key):
                    try:
                        provider._download_logo(title, dest)
                    finally:
                        unmark_logo_download_active(key)
                return _sxe.read_image(dest, False)
            self._request(fetch, lambda result: result and self._paint(result, loadPNG), True)

        self._request(lookup, display)
