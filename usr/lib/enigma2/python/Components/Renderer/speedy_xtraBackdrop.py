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

    def _download_file(self, url, dest):
        try:
            logout(data="download file url={}".format(url))
            r = requests.get(url, stream=True, allow_redirects=True, timeout=(5, 10), headers=headers)
            return _sxe.store_image(r, dest)
        except Exception as err:
            logout(data="download file error: {}".format(err))
            return False

    def _tmdb_download(self, title, dest):
        if not config.plugins.speedy_xtraEvent.tmdb_backdrop.value:
            logout(data="tmdb backdrop disabled")
            return False

        try:
            srch = config.plugins.speedy_xtraEvent.searchType.value
        except:
            srch = "multi"

        if not srch:
            srch = "multi"

        search_lang = self._search_language()
        queries = []

        try:
            if config.plugins.speedy_xtraEvent.searchLang.value:
                queries.append(
                    "https://api.themoviedb.org/3/search/{}?api_key={}&query={}&language={}".format(
                        srch, tmdb_api, quote(title), search_lang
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
            queries.append("https://api.themoviedb.org/3/search/multi?api_key={}&query={}".format(tmdb_api, quote(title)))

        seen = set()
        for url_tmdb in queries:
            if url_tmdb in seen:
                continue
            seen.add(url_tmdb)
            try:
                logout(data="[TMDB] query={}".format(url_tmdb))
                data = requests.get(url_tmdb, timeout=(5, 10), headers=headers).json()
                results = data.get("results", [])
                if not results:
                    logout(data="[TMDB] no results")
                    continue

                backdrop = results[0].get("backdrop_path")
                logout(data="[TMDB] backdrop={}".format(backdrop))
                if backdrop:
                    b_size = config.plugins.speedy_xtraEvent.TMDBbackdropsize.value
                    img_url = "https://image.tmdb.org/t/p/{}{}".format(b_size, backdrop)
                    if self._download_file(img_url, dest):
                        logout(data="[TMDB] success")
                        return True
            except Exception as err:
                logout(data="[TMDB] error: {}".format(err))

        return False

    def _tvdb_download(self, title, dest):
        if not config.plugins.speedy_xtraEvent.tvdb_backdrop.value:
            logout(data="tvdb backdrop disabled")
            return False

        try:
            url_tvdb = "https://thetvdb.com/api/GetSeries.php?seriesname={}".format(quote(title))
            logout(data="[TVDB] search={}".format(url_tvdb))
            url_read = requests.get(url_tvdb, timeout=(5, 10), headers=headers).text
            ids = re.findall('<seriesid>(.*?)</seriesid>', url_read)
            if not ids:
                logout(data="[TVDB] no series id")
                return False

            series_id = ids[0]
            search_lang = self._search_language()
            url_tvdb = "https://thetvdb.com/api/{}/series/{}/{}".format(tvdb_api, series_id, search_lang)
            logout(data="[TVDB] data={}".format(url_tvdb))
            url_read = requests.get(url_tvdb, timeout=(5, 10), headers=headers).text
            backdrops = re.findall('<fanart>(.*?)</fanart>', url_read)
            if not backdrops:
                logout(data="[TVDB] no fanart field")
                return False

            backdrop = backdrops[0]
            if not backdrop:
                logout(data="[TVDB] empty fanart field")
                return False

            img_url = "https://artworks.thetvdb.com/banners/{}".format(backdrop)
            try:
                if config.plugins.speedy_xtraEvent.TVDBbackdropsize.value == "thumbnail":
                    img_url = img_url.replace(".jpg", "_t.jpg")
            except:
                pass

            if self._download_file(img_url, dest):
                logout(data="[TVDB] success")
                return True

        except Exception as err:
            logout(data="[TVDB] error: {}".format(err))

        return False

    def _extra_download(self, title, dest):
        if not config.plugins.speedy_xtraEvent.extra.value:
            logout(data="extra backdrop disabled")
            return False
        # keep placeholder for exact old plugin order
        return False

    def _extra2_download(self, title, dest):
        if not config.plugins.speedy_xtraEvent.extra2.value:
            logout(data="extra2 backdrop disabled")
            return False
        # keep placeholder for exact old plugin order
        return False

    def _download_backdrop(self, title, dest):
        logout(data="auto download start title={}".format(title))
        logout(data="auto download dest={}".format(dest))

        try:
            if should_skip_event(title):
                logout(data="backdrop skip event={}".format(title))
                return
        except Exception as err:
            logout(data="backdrop skip check error={}".format(err))

        self._ensure_dirs()

        if os.path.exists(dest):
            logout(data="backdrop already exists, skip download")
            return

        ok = False

        # same provider order style as backdrop bulk logic:
        # EXTRA -> TMDB -> TVDB -> EXTRA2
        if not ok:
            try:
                ok = self._extra_download(title, dest)
            except Exception as err:
                logout(data="extra outer error: {}".format(err))

        if not ok:
            try:
                ok = self._tmdb_download(title, dest)
            except Exception as err:
                logout(data="tmdb outer error: {}".format(err))

        if not ok:
            try:
                ok = self._tvdb_download(title, dest)
            except Exception as err:
                logout(data="tvdb outer error: {}".format(err))

        if not ok:
            try:
                ok = self._extra2_download(title, dest)
            except Exception as err:
                logout(data="extra2 outer error: {}".format(err))

        if ok:
            logout(data="auto download success for {}".format(title))
        else:
            logout(data="auto download failed for {}".format(title))

    # --------------------------- renderer -------------------------------


class speedy_xtraBackdrop(_sxe.RenderJobs, Renderer, _Provider):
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
            self.showPicon()
            return
        if title != self.last_name:
            self.instance.hide()
        self.last_name = title
        provider = _Provider()
        dest = provider._backdrop_path(title)
        dummy = provider._dummy_path(title)
        previous = self._shown_key

        def lookup():
            image = _sxe.read_image(dest, False, previous)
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
                if try_mark_backdrop_download_active(key):
                    try:
                        provider._download_backdrop(title, dest)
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
