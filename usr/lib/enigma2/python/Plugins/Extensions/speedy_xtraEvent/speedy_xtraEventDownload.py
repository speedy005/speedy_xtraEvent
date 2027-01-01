# -*- coding: utf-8 -*-
# by digiteng...06.2020, 11.2020, 11.2021
# mod by mnasr...03.2026
from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.AVSwitch import AVSwitch
from Screens.Screen import Screen
from Components.Pixmap import Pixmap
from Components.Label import Label
from Components.ActionMap import ActionMap
from enigma import eEPGCache, eTimer, getDesktop, ePixmap, ePoint, eSize, loadJPG, loadPNG
from Components.config import config
from ServiceReference import ServiceReference
from Screens.MessageBox import MessageBox
import Tools.Notifications

from Components.Converter.Converter import Converter
from Components.Element import cached

import requests
from requests.utils import quote
import os
import re
import sys
import json
from PIL import Image
import socket
from . import speedy_xtraEventMain as speedy_xtra
from datetime import datetime
import time
import threading
from Components.ProgressBar import ProgressBar
import io
from Plugins.Extensions.speedy_xtraEvent.skins import speedy_xtraSkins as _sxe_skins
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import *
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraElcinema import *
from .speedy_xtraEventAgents import get_random_ua

from .speedy_xtraEventMain import version
import shutil
import inspect
from collections import deque
# --------------------------- Logfile -------------------------------


from datetime import datetime, timedelta
from shutil import copyfile
from os import remove
from os.path import isfile

downloadrunning = 0

import os
########################### log file loeschen ##################################
dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/download.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)

logout(data=str(config.plugins.speedy_xtraEvent.logFiles.value))
# ----------------------------- so muss das commando aussehen , um in den file zu schreiben  ------------------------------
logout(data=str(version))

#                                    bei 1570 google abfrage einbauen

if config.plugins.speedy_xtraEvent.tmdbAPI.value != "":
    tmdb_api = config.plugins.speedy_xtraEvent.tmdbAPI.value
else:
    tmdb_api = ""
if config.plugins.speedy_xtraEvent.tvdbAPI.value != "":
    tvdb_api = config.plugins.speedy_xtraEvent.tvdbAPI.value
else:
    tvdb_api = ""
if config.plugins.speedy_xtraEvent.fanartAPI.value != "":
    fanart_api = config.plugins.speedy_xtraEvent.fanartAPI.value
else:
    fanart_api = ""

try:
    import sys
    PY3 = sys.version_info[0]
    if PY3 == 3:
        from builtins import str
        from builtins import range
        from builtins import object
        from configparser import ConfigParser
        from _thread import start_new_thread
        from urllib.parse import quote, urlencode
        from urllib.request import urlopen, Request
        from _thread import start_new_thread


    else:
        from ConfigParser import ConfigParser
        from thread import start_new_thread
        from urllib2 import urlopen, Request
        from urllib import quote, urlencode
        from thread import start_new_thread
except:
    pass

try:
    from Components.Language import language
    logout(data="language try")
    lang = language.getLanguage()
    lang = lang[:2]
    logout(data=str(lang))
except:
    try:
        lang = config.osd.language.value[:-3]
        logout(data="config.osd")
        logout(data=str(lang))
    except:
        logout(data="default")
        lang = "en"
        logout(data=str(lang))

logout(data="--- language is ---")
logout(data=str(lang))

lang_path = _sxe.resource("speedy_xtraEvent.languages")
try:
    lng = ConfigParser()
    if PY3 == 3:
        lng.read(lang_path,  encoding='utf8')
    else:
        lng.read(lang_path)
    lng.get(lang, "0")
except:
    try:
        lang="en"
        lng = ConfigParser()
        if PY3 == 3:
            lng.read(lang_path,  encoding='utf8')
        else:
            lng.read(lang_path)
    except:
        pass

epgcache = eEPGCache.getInstance()
pathLoc =  _sxe.cache()
logout(data="--- pathLoc ---")
logout(data=str(pathLoc))
desktop_size = getDesktop(0).size().width()

# def build_headers():
    # try:
        # return {"User-Agent": get_random_ua()}
    # except Exception as err:
        # logout(data="build_headers fallback error={}".format(err))
        # return {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

# headers = build_headers()
# logout(data="user-agent selected={}".format(headers.get("User-Agent", "")))

def get_headers():
    try:
        ua = get_random_ua()
        logout(data="user-agent selected={}".format(ua))
        return {"User-Agent": ua}
    except Exception as err:
        logout(data="get_headers fallback error={}".format(err))
        return {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

REGEX = re.compile(
    r'([\(\[]).*?([\)\]])|'
    r'(: odc\.\d+)|'
    r'(\d+: odc\.\d+)|'
    r'(\d+ odc\.\d+)|'
    r'!|'
    r'/.*|'
    r'\|\s[0-9]+\+|'
    r'[0-9]+\+|'
    r'\s\d{4}\Z|'
    r'([\(\[\|].*?[\)\]\|])|'
    r'(\"|\"\.|\"\,|\.)\s.+|'
    r'\"|:|'
    r'\*|'
    r'Премьера\.\s|'
    r'(х|Х|м|М|т|Т|д|Д)/ф\s|'
    r'(х|Х|м|М|т|Т|д|Д)/с\s|'
    r'\s(с|С)(езон|ерия|-н|-я)\s.+|'
    r'\s\d{1,3}\s(ч|ч\.|с\.|с)\s.+|'
    r'\.\s\d{1,3}\s(ч|ч\.|с\.|с)\s.+|'
    r'\s(ч|ч\.|с\.|с)\s\d{1,3}.+|'
    r'\d{1,3}(-я|-й|\sс-н).+|',
    re.DOTALL
)

_download_lock = threading.Lock()


class speedy_xtraEventDownloads(Screen):
    logout(data="------------------------------------------------------------------------------- class download screen")




    # --------------------------------------------------------------------------- wird von module called

    def __init__(self, session):
        logout(data="init")
        self.launched = False
        if session is None:
            self.session = None
            self._cache_path = _sxe.cache()
            self.titles = []
            return
        Screen.__init__(self, session)
        self.session = session
        self._cache_path = _sxe.cache()
        if session:
            _sxe.async_messages(self)
        self.skin = _sxe.layout(_sxe_skins, "speedy_xtraEventDownloads")
        self.titles = ""
        self['status'] = Label()
        self['status2'] = Label()
        self['processed'] = Label()
        self['info'] = Label()
        self['infoposter'] = Label()
        self['infobackdrop'] = Label()
        self['infobanner'] = Label()
        self['infoinfos'] = Label()
        self['infologo'] = Label()
        self['infocasts'] = Label()
        self['downloadcount'] = Label()
        self['info2'] = Label()
        self['Picture'] = Pixmap()
        self['Picture2'] = Pixmap()
        self._placeholder = _sxe.placeholder()
        self['int_statu'] = Pixmap()
        self._art_stats = _sxe.ImageStats(self, lang, download=True) if session else None
        if session:
            labels = self._art_stats.text
            for key, text in zip(('red', 'green', 'yellow', 'blue'), labels['actions']):
                self['key_' + key] = Label(text)
            for i, text in enumerate(labels['columns'][:4] + [labels['missing']], 1):
                self['key_%d' % i] = Label('%d  %s %s' % (i, labels['remove'], text))
        self['actions'] = ActionMap(['speedy_xtraEventAction'],

        {
        'cancel': self.close,
        'red': self.close,
        'ok':self.save,
        'green':self.save,
        # 'yellow':self.ir,
        'yellow': lambda: _sxe.request_cleanup(self, self._cache_path),
        '1': lambda: _sxe.request_cleanup(self, self._cache_path, ('poster',)),
        '2': lambda: _sxe.request_cleanup(self, self._cache_path, ('backdrop',)),
        '3': lambda: _sxe.request_cleanup(self, self._cache_path, ('banner',)),
        '4': self.deletfilesinfos,
        '5': self.deletfilesnoinfos,
        'blue':self.showhide
        }, -2)
        # ---------------------------- hier anzahl der dateien einbauen anzahl bei 1540 ----------------------------------

        self['percent'] = Label('0 %')
        self['progress'] = ProgressBar()
        self['progress'].setRange((0, 100))
        if threading.current_thread() is _sxe.MAIN_THREAD:
            self['progress'].setValue(0)
        else:
            self._enqueue_ui_call('_apply_progress_reset', 0)
        self.setTitle(_(lng.get(lang, '45')))
        self.screen_hide = False
        # -------------------------------------------------------------------------------------------------
        # ImageStats starts when the screen becomes visible.
        # --------------------------------------------------------------------------------------------------
        testver = version
        self.testver = testver
        self["testver"] = Label()
        self["testver"].setText("%s " % (self.testver))
        self.onLayoutFinish.append(self.showFilm)
        self.onLayoutFinish.append(self.intCheck)

    def _enqueue_ui_call(self, method_name, *args):
        _sxe.send_ui(self, method_name, *args)

    def _set_count(self, key, value):
        self[key].setText(value)

    def _finish_report(self, report):
        _sxe.images_changed()
        self['info2'].setText(report)
        Screen.show(self)

    def setDownloadTitle(self, title):
        if threading.current_thread() is _sxe.MAIN_THREAD:
            self._apply_title_text(title)
        else:
            self._enqueue_ui_call('_apply_title_text', title)

    def _apply_title_text(self, title):
        try:
            self.setTitle(title)
            _sxe.fit_caption(self,'Title')
        except Exception as err:
            logout(data="apply title error={}".format(err))

    def setInfoText(self, text):
        if threading.current_thread() is _sxe.MAIN_THREAD:
            self._apply_info_text(text)
        else:
            self._enqueue_ui_call('_apply_info_text', text)

    def _apply_info_text(self, text):
        try:
            for i, key in enumerate(('POSTER','BACKDROP','BANNER','INFO','LOGO','CAST')):
                if text.endswith(', ' + key):
                    text = text[:-len(key)] + self._art_stats.text['columns'][i]
                    break
            self['info'].setText(_sxe.masked(text))
            _sxe.fit_caption(self,'info')
        except Exception as err:
            logout(data="apply info text error={}".format(err))

    def _apply_progress_status(self, text):
        try:
            self['status'].setText(text)
            _sxe.fit_caption(self,'status')
        except Exception as err:
            logout(data="apply progress status error={}".format(err))

    def _apply_progress_bar(self, text, value):
        try:
            self._processed = text
            self.refresh_elapsed(time.monotonic())
            self['progress'].setValue(value)
            self['percent'].setText('%d %%' % value)
        except Exception as err:
            logout(data="apply progress bar error={}".format(err))

    def _apply_progress_reset(self, value):
        try:
            self['progress'].setValue(value)
            self['percent'].setText('%d %%' % value)
        except Exception as err:
            logout(data="apply progress reset error={}".format(err))

    def _apply_preview_image(self, mode, dwnldFile):
        if self.session and config.plugins.speedy_xtraEvent.onoff.value:
            _sxe.preview(self, mode, dwnldFile)

    def getElcinemaDir(self):
        folder = os.path.join(dir_path, "elcinema")
        try:
            if not os.path.exists(folder):
                os.makedirs(folder)
                logout(data="elcinema dir created={}".format(folder))
        except Exception as err:
            logout(data="elcinema dir error={}".format(err))
        return folder

    def cleanElcinemaTitle(self, title):
        cleaned = clean_search_title(title)
        logout(data="elcinema cleaned title={}".format(cleaned))
        return cleaned

    def elcinemaSearchFirstWorkId(self, title):
        logout(data="elcinemaSearchFirstWorkId >>>>>>>>>>>>>>>>>>>>>>>>>>>>> start")
        search_url = "https://elcinema.com/ajaxable/search_simple?q={}".format(quote(title))
        logout(data="elcinema search url")
        logout(data=str(search_url))
        response = self._get(search_url, headers=get_headers(), timeout=(5, 15), verify=True)
        logout(data="elcinema search status={}".format(getattr(response, "status_code", "unknown")))
        response.raise_for_status()
        response_text = response.text or ""
        logout(data="elcinema search sample={}".format(response_text[:300].replace("\n", " ").replace("\r", " ")))
        match = re.search(r'data-id\\?"\\?=\\?"(\d+)"', response_text)
        if not match:
            match = re.search(r'data-id="(\d+)"', response_text)
        if not match:
            match = re.search(r'data-url\\?"\\?=\\?"/work/(\d+)"', response_text)
        if not match:
            match = re.search(r'/work/(\d+)', response_text)
        if not match:
            raise ValueError("No elcinema work id found for {}".format(title))
        work_id = match.group(1).strip()
        logout(data="elcinema work id={}".format(work_id))
        logout(data="elcinemaSearchFirstWorkId >>>>>>>>>>>>>>>>>>>>>>>>>>>>> end")
        return work_id

    def saveElcinemaWorkHtml(self, title, work_id):
        logout(data="saveElcinemaWorkHtml ********************************** start")
        safe_title = safe_filename(title)
        work_url = "https://elcinema.com/work/{}".format(work_id)
        logout(data="elcinema work url")
        logout(data=str(work_url))
        response = self._get(work_url, headers=get_headers(), timeout=(5, 15), verify=True)
        logout(data="elcinema work status={}".format(getattr(response, "status_code", "unknown")))
        response.raise_for_status()
        html_text = response.text or ""
        html_dir = self.getElcinemaDir()
        html_file = os.path.join(html_dir, "elcinema_work_{}_{}.html".format(work_id, safe_title))
        with io.open(html_file, "w", encoding="utf-8") as handle:
            handle.write(html_text)
        logout(data="elcinema html saved={}".format(html_file))
        logout(data="saveElcinemaWorkHtml ********************************** end")
        return html_file

    def saveElcinemaHtmlAndJson(self, raw_title):
        logout(data="saveElcinemaHtmlAndJson +++++++++++++++++++++++++++++ start")
        title = self.cleanElcinemaTitle(raw_title)
        if not title:
            raise ValueError("Empty elcinema title")
        work_id = self.elcinemaSearchFirstWorkId(title)
        html_file = self.saveElcinemaWorkHtml(title, work_id)
        json_file = save_elcinema_info_from_html(html_file, self._cache_path, title_override=title)
        logout(data="elcinema info json saved={}".format(json_file))
        logout(data="saveElcinemaHtmlAndJson ++++++++++++++++++++++++ end")
        return title, work_id, html_file, json_file

    def tryArabicElcinemaPoster(self, clean_title, dest_file):
        try:
            if not contains_arabic_text(clean_title):
                return False
            candidates = get_info_json_candidates(_sxe.base_directory(), clean_title, prefer_tmdb=True)
            logout(data="poster arabic info candidates={}".format(candidates))
            for json_path in candidates:
                if not os.path.exists(json_path):
                    continue
                with open(json_path, "r") as handle:
                    data = json.load(handle)
                provider = safe_str(data.get("provider", "")).lower()
                poster_url = safe_str(data.get("poster", "")) or safe_str(data.get("poster_path", ""))
                logout(data="poster candidate json={} provider={} url={}".format(json_path, provider, poster_url))
                if provider == "elcinema" and poster_url:
                    return save_artwork(self._get,poster_url,_sxe.checked(dest_file))
            return False
        except Exception as err:
            logout(data="tryArabicElcinemaPoster error={}".format(err))
            return False



    def intCheck(self):
        logout(data="intCheck")
        _sxe.check_connection(self, lng.get(lang, '68'))

    def searchLanguage(self):
        logout(data="searchLanguage")
        try:
            from Components.Language import language
            lang = language.getLanguage()
            lang = lang[:2]
        except:
            try:
                lang = config.osd.language.value[:-3]
            except:
                lang = "en"
        return lang

    def showhide(self):
        logout(data="showhide")
        if self.screen_hide:
            Screen.show(self)
        else:
            Screen.hide(self)
        self.screen_hide = not (self.screen_hide)

    def save(self):
        if (getattr(self, 'session', None) is None and
                getattr(getattr(config.plugins.speedy_xtraEvent, 'smartNight', None), 'value', False) is True
                and time.localtime().tm_hour >= 6):
            self.launched = True
            return
        logout(data="--------------------- save ------------------------")





        if _download_lock.locked():
            return
        if config.plugins.speedy_xtraEvent.searchMOD.value == lng.get(lang, '14'):
            logout(data="-------------------------- save - gehe zu currentCHEpgs -------------------------------------")
            self.currentChEpgs()
        if config.plugins.speedy_xtraEvent.searchMOD.value in (lng.get(lang, '13'), lng.get(lang, '14a')):
            logout(data="-------------------------- save ende - gehe zu speedy_xtraEventBouquets ----------------------------------")
            self.speedy_xtraEventBouquets()

    def deletfilesall(self):
        logout(data="delete Files")
        self.deletfilesposter()
        self.deletfilesbackdrop()
        self.deletfilesbanner()
        self.deletfilesinfos()
        self.deletfilesnoinfos()
        self.deletfileslogo()
        self.deletfilescasts()
        self.deletfilesinfossterne()
        self.deletfilesinfosomdbsterne()
        self.deletfilesinfosomdb()

    def deletfilesposter(self):
        logout(data="deletfilesposter")
        directoryposter = "{}poster".format(self._cache_path)
        files = os.listdir(directoryposter)
        for file in files:
            file_path = os.path.join(directoryposter, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()

    def deletfileslogo(self):
        logout(data="deletfileslogo")
        directoryposter = "{}logo".format(self._cache_path)
        files = os.listdir(directoryposter)
        for file in files:
            file_path = os.path.join(directoryposter, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()

    def deletfilescasts(self):
        logout(data="deletfilescasts")
        directoryposter = "{}casts".format(self._cache_path)
        files = os.listdir(directoryposter)
        for file in files:
            file_path = os.path.join(directoryposter, file)
            if os.path.isdir(file_path):
                _sxe.remove_tree(file_path)
        _sxe.images_changed()

    def deletfilesbackdrop(self):
        logout(data="deletfilesbackdrop")
        directorybackdrop = "{}backdrop".format(self._cache_path)
        files = os.listdir(directorybackdrop)
        for file in files:
            file_path = os.path.join(directorybackdrop, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()

    def deletfilesbanner(self):
        logout(data="deletfilesbanner")
        directorybanner = "{}banner".format(self._cache_path)
        files = os.listdir(directorybanner)
        for file in files:
            file_path = os.path.join(directorybanner, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()

    def deletfilesinfos(self):
        logout(data="deletfilesinfos")
        directoryinfos = "{}infos".format(self._cache_path)
        files = os.listdir(directoryinfos)
        for file in files:
            file_path = os.path.join(directoryinfos, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()

    def deletfilesnoinfos(self):
        logout(data="deletfilesinfos")
        directoryinfos = "{}noinfos".format(self._cache_path)
        files = os.listdir(directoryinfos)
        for file in files:
            file_path = os.path.join(directoryinfos, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()

    def deletfilesinfosomdb(self):
        logout(data="deletfilesinfosomdb")
        directoryinfos = "{}infosomdb".format(self._cache_path)
        files = os.listdir(directoryinfos)
        for file in files:
            file_path = os.path.join(directoryinfos, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()

    def deletfilesinfosomdbsterne(self):
        logout(data="deletfilesinfosomdbsterne")
        directoryinfos = "{}infosomdbsterne".format(self._cache_path)
        files = os.listdir(directoryinfos)
        for file in files:
            file_path = os.path.join(directoryinfos, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()

    def deletfilesinfossterne(self):
        logout(data="deletfilesinfossterne")
        directoryinfos = "{}infossterne".format(self._cache_path)
        files = os.listdir(directoryinfos)
        for file in files:
            file_path = os.path.join(directoryinfos, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()

    def deletfiles(self):
        logout(data="deletfiles")
        directoryposter = "{}poster".format(self._cache_path)
        files = os.listdir(directoryposter)
        for file in files:
            file_path = os.path.join(directoryposter, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        directorybackdrop = "{}backdrop".format(self._cache_path)
        files = os.listdir(directorybackdrop)
        for file in files:
            file_path = os.path.join(directorybackdrop, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        directorybanner = "{}banner".format(self._cache_path)
        files = os.listdir(directorybanner)
        for file in files:
            file_path = os.path.join(directorybanner, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        directoryinfos = "{}infos".format(self._cache_path)
        files = os.listdir(directoryinfos)
        for file in files:
            file_path = os.path.join(directoryinfos, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        directorylogo = "{}logo".format(self._cache_path)
        files = os.listdir(directorylogo)
        for file in files:
            file_path = os.path.join(directorylogo, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        directorycasts = "{}casts".format(self._cache_path)
        files = os.listdir(directorycasts)
        for file in files:
            file_path = os.path.join(directorycasts, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        directoryinfosomdb = "{}infosomdb".format(self._cache_path)
        files = os.listdir(directoryinfosomdb)
        for file in files:
            file_path = os.path.join(directoryinfosomdb, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        directoryinfossterne = "{}infossterne".format(self._cache_path)
        files = os.listdir(directoryinfossterne)
        for file in files:
            file_path = os.path.join(directoryinfossterne, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        directoryinfosomdbsterne = "{}infosomdbsterne".format(self._cache_path)
        files = os.listdir(directoryinfosomdbsterne)
        for file in files:
            file_path = os.path.join(directoryinfosomdbsterne, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        directoryinfosomdbrated = "{}infosomdbrated".format(self._cache_path)
        files = os.listdir(directoryinfosomdbrated)
        for file in files:
            file_path = os.path.join(directoryinfosomdbrated, file)
            if os.path.isfile(file_path):
                _sxe.remove_file(file_path)
        _sxe.images_changed()
        logout(data="------------------ def delet")


    def currentChEpgs(self):
        logout(data="currentChEpgs")
        try:
            import NavigationInstance
            ref = NavigationInstance.instance.getCurrentlyPlayingServiceReference().toString()
            n = min(int(config.plugins.speedy_xtraEvent.searchNUMBER.value), {'off':0,'5':5,'20':20}.get(_sxe.profile(ref), 100000))
            events = epgcache.lookupEvent(['IBDCTSERNX', (ref, 1, -1, -1)])
            if not events:
                return

            titles = []
            years = []
            self.epg_ids = {}
            for i in range(min(n, len(events))):
                try:
                    raw_title = events[i][4] or ""
                    title = clean_search_title(raw_title)
                    if should_skip_event(title):
                        logout(data="currentChEpgs skipped event={}".format(title))
                        continue
                    year = epg_year(raw_title, " ".join(str(x or "") for x in events[i][5:7]))
                    if not _sxe.usable_title(raw_title):continue
                    title = _sxe.event_title(raw_title)
                    identity = epg_ids(" ".join(str(x or "") for x in events[i][5:7]))
                    year = (year,tuple(sorted(identity.items())))
                    titles.append(title)
                    years.append(year)
                except Exception as e:
                    logout(data="Error parsing event: %s" % e)
                    continue

            # Doppelte Titel vermeiden
            seen = set()
            unique_titles, unique_years = [], []
            for t, y in zip(titles, years):
                if (t,y) not in seen:
                    seen.add((t,y))
                    unique_titles.append(t)
                    unique_years.append(y)

            self.titles = unique_titles
            self._identities = [dict(y[1]) for y in unique_years]
            self.year = [y[0] for y in unique_years]

            self._launch()

        except Exception as err:
            _sxe.log('/tmp/speedy_xtraEvent.log', 'currentChEpgs, %s\n' % err)
    def speedy_xtraEventBouquets(self):

        logout(data="---------- speedy_xtraEventBouquets --------")





#############################################################################  neue python ###########################################################
        # Check if the bouquets file exists
        #bqts_path = f"{self._cache_path}bqts"


        bqts_path = "{}bqts".format(self._cache_path)  # Ergebnis: "/example/path/bqts"

        if not os.path.exists(bqts_path):
            logout(data="----------------------------- 687 speedy_xtraEventBouquets file not exists --------------------------------")
            return

        logout(data="----------------------------------------------- 641 Bouquets file exists ---------------------")
        with __import__("io").open(bqts_path, "r", encoding="utf-8") as f:
            logout(data="speedy_xtraEventBouquets open file")
            refs = f.readlines()

        try:
            import NavigationInstance
            current_ref = NavigationInstance.instance.getCurrentlyPlayingServiceReference().toString()
            current_ref = (current_ref or "").strip()
            if current_ref:
                refs = [current_ref + "\n"] + [ref for ref in refs if ref.strip() != current_ref]
                logout(data="speedy_xtraEventBouquets current channel prioritized={}".format(current_ref))
        except Exception as err:
            logout(data="speedy_xtraEventBouquets current channel priority error={}".format(err))

        self.epg_ids = {}
        eventlist = []
        yearlist = []
        for ref in refs:
            ref = ref.strip()
            if not ref:
                continue
            try:
                # Lookup events for the reference
                events = epgcache.lookupEvent(['IBDCTSERNX', (ref, 1, -1, -1)])
                logout(data="676 ----------- events")
                n = min(int(config.plugins.speedy_xtraEvent.searchNUMBER.value), {'off':0,'5':5,'20':20}.get(_sxe.profile(ref), 100000))
                logout(data="679 ----------- n anzahl: {}".format(n))

                for i in range(min(n, len(events))):  # Prevent index out of range
                    title = events[i][4] or ""  # Title, default to empty string if None
                    if not _sxe.usable_title(title):continue
                    title=_sxe.event_title(title)
                    if should_skip_event(title):
                        logout(data="speedy_xtraEventBouquets skipped event={}".format(title))
                        continue
                    year = epg_year(title, " ".join(str(x or "") for x in events[i][5:7]))
                    name = title
                    identity = epg_ids(" ".join(str(x or "") for x in events[i][5:7]))
                    year = (year,tuple(sorted(identity.items())))
                    eventlist.append(name)
                    yearlist.append(year)
                    logout(data="712 ende naechste sendung")
            except Exception as e:
                logout(data="Error processing ref {}: {}".format(ref, str(e)))
                continue

        # Remove duplicates while preserving order
        seen = set()
        unique_titles = []
        unique_years = []
        for title, year in zip(eventlist, yearlist):
            if (title,year) not in seen:
                seen.add((title,year))
                unique_titles.append(title)
                unique_years.append(year)

        self.titles = unique_titles
        self._identities = [dict(y[1]) for y in unique_years]
        self.year = [y[0] for y in unique_years]
        logout(data="---------------------------- Title with Year ------------------------------")
        logout(data="Titles: {}".format(self.titles))
        logout(data="Years: {}".format(self.year))
        logout(data="---------------------------------------------------------------------------")

        # Start downloadEvents in a new thread
        logout(data="---------------------------- 680 speedy_xtraEventBouquets zu downloadEvents ------------------------------")
        self._launch()
        logout(data="----------------------------- 684 speedy_xtraEventBouquets von downloadEvents zurueck --------------------")

    ########################################################################################################################
    def _launch(self):
        if not self.titles or not _download_lock.acquire(False):
            return
        try:
            threading.Thread(target=self.downloadEvents).start()
            self.launched = True
        except Exception:
            _download_lock.release()
            raise

    def downloadEvents(self):
        try:
            _sxe.diagnose('download start titles=%d' % len(self.titles))
            _sxe.download_trace('begin',index=0,total=len(self.titles))
            self._download_events()
            _sxe.download_trace('complete')
        except Exception as error:
            _sxe.download_trace('aborted')
            _sxe.diagnose('batch '+type(error).__name__)
            self._enqueue_ui_call('_finish_report', _sxe.captions(lang)['incomplete'])
        finally:
            _download_lock.release()
            _sxe.diagnose('download worker stopped')
            _sxe.images_changed()
            self._enqueue_ui_call('_stop_clock', time.monotonic())

    def _stop_clock(self, end):
        self.refresh_elapsed(end)
        self._started_at = None

    def _download_events(self):
        # The download lock allows one batch. Never reuse cookies across calls.
        with requests.Session() as session:
            self._batch_session = session
            try:
                self._run_batch()
            finally:
                self._batch_session = None

    def _get(self, url, **kwargs):
        session = getattr(self, '_batch_session', None)
        if session is None:
            return provider_request(requests.get,url,**kwargs)
        session.cookies.clear()
        try:
            return provider_request(session.get,url,**kwargs)
        except requests.Timeout as error:
            if str(error)=='deadline':
                # The abandoned network call must own its session exclusively.
                self._batch_session = None
            raise

    def _save_transfer(self, path, response):
        import tempfile
        with response:
            response.raise_for_status()
            if response.status_code != 200:
                raise IOError('Incomplete download')
            with tempfile.NamedTemporaryFile(dir=os.path.dirname(path), prefix='.sxe-', delete=False) as out:
                temp = out.name
                try:
                    for part in response.iter_content(65536):
                        out.write(part)
                    length = response.headers.get('Content-Length')
                    if not out.tell() or (length and not response.headers.get('Content-Encoding')
                                          and out.tell() != int(length)):
                        raise IOError('Empty or incomplete image')
                    out.close()
                    import shutil
                    with open(temp,"rb") as src, open(path,"xb") as dst:
                        shutil.copyfileobj(src,dst)
                    os.unlink(temp)
                except BaseException:
                    os.unlink(temp)
                    raise

    def _run_batch(self):
        logout(data="")
        logout(data="-------------- downloadEvents 691")

        dwnldFile=""
        self._enqueue_ui_call('_apply_progress_reset', 0)
        self._started_at = time.monotonic()
        self._written = set()
        self._enqueue_ui_call('_apply_progress_status', '')
        words = _sxe.captions(lang)
        self._enqueue_ui_call('_apply_progress_bar', '', 0)
        now = datetime.now()
        st = now.strftime("%d/%m/%Y %H:%M:%S ")
        counts = {}
        self.extra3_poster_downloaded = 0
        self.extra3_info_downloaded = 0
        info_downloaded = 0
        self.anzahldownloads = 0
        title_search = 0
        title = ""
        infs = {}
        imdb_id = None
        Year = ""
        Rating=""
        Rated=""
        glist=""
        Duration=""
        description=""
        Type=""

        logout(data="----- 732 to delete old files at  1842 ------------ ")
        for cleanup in (self.delete_oldfilesinfos,
                        self.delete_oldfilesnoinfos,
                        self.delete_oldfilesinfosomdb,
                        self.delete_oldfilesinfosomdbsterne,
                        self.delete_oldfilesinfossterne,
                        self.delete_oldfiles_elcinema,
                        self.delete_oldfilesinfoselcinema):
            try:
                cleanup()
            except OSError as error:
                _sxe.diagnose('cleanup %s errno=%s' % (cleanup.__name__, error.errno))
        logout(data="---- 741 back from delete old files -------------")
        logout(data="")
########################################################################################################################
        logout(data="-------- 744 query speedy_xtraEvent download YES/NO")
        if config.plugins.speedy_xtraEvent.onoff.value:
            logout(data="----------- 746 speedy_xtraEvent all speedy_xtraEventDownloads is active is YES ")
            logout(data="747 The query is: download speedy_xtraEvent3 YES/NO ")
            if config.plugins.speedy_xtraEvent.extra3.value == True:
                logout(data="Extra 3 Download is enabled")
                try:
                    titles = self.titles or []
                    n = len(titles)
                    logout(data="elcinema title count={}".format(n))
                    for position, raw_title in enumerate(titles,1):
                        try:
                            if not _sxe.usable_title(raw_title):continue
                            title = self.cleanElcinemaTitle(raw_title)
                            if not title:
                                logout(data="elcinema skipped empty cleaned title from={}".format(raw_title))
                                continue
                            if not contains_arabic_text(title):
                                logout(data="elcinema skip non arabic title={}".format(title))
                                continue
                            _sxe.download_trace('lookup','elcinema',index=position,total=n,title=title)
                            self.setDownloadTitle(title)
                            elcinema_dir = self.getElcinemaDir()
                            _, html_file, json_file = ensure_elcinema_info_for_title(raw_title, self._cache_path, elcinema_dir, request_headers=get_headers(), get=self._get)
                            if not json_file:
                                raise ValueError("No elcinema json created for {}".format(title))
                            self.extra3_info_downloaded += 1
                            downloaded = self.extra3_info_downloaded
                            self.setInfoText("► {}, EXTRA3, HTML".format(title.upper()))
                            logout(data="elcinema html file={}".format(html_file))
                            logout(data="elcinema json file={}".format(json_file))
                            poster_file = _sxe.cache_path(os.path.join(self._cache_path,"poster"),raw_title,".jpg",title,reserve=True)
                            if not os.path.lexists(poster_file) and self.tryArabicElcinemaPoster(title, poster_file):
                                self.extra3_poster_downloaded += 1

                        except Exception as err:
                            _sxe.log('/tmp/speedy_xtraEvent.log', 'elcinema html, %s, %s\n' % (raw_title, err))
                except Exception as err:
                    _sxe.log('/tmp/speedy_xtraEvent.log', 'elcinema init, %s\n' % err)
            else:
                logout(data="956 speedy_xtraEvent3 download ist NEIN ")

            logout(data="")
########################################################################################################################
            logout(data=" ---------------- Programs, number and list of programs available for download")
            n = len(self.titles)
            self.anzahldownloads = n
            logout(data=str(n))
            logout(data=" ---------------- List of titles available for download")
            logout(data=str(self.titles))  # The entire list of self.titles is displayed here; no titles are duplicated.
########################################################################################################################
            downloadrunning = 1
            logout(data=str(downloadrunning))
########################################################################################################################
            logout(data=" ")
            self.prgrs2(n, 0)
            id_nummer_gefunden = 0
            self.id_nummer_gefunden = id_nummer_gefunden
            missed = 0
            for i in range(n):
                try:
                    _sxe.download_trace('begin',index=i+1,total=n,title=self.titles[i])
                    logout(data=" Title in List und Year")
                    raw_title = self.titles[i]
                    if not _sxe.usable_title(raw_title):
                        missed += 1
                        continue
                    title = clean_search_title(raw_title) or raw_title
                    title = re.sub(r"\s*\((?:18|19|20)\d\d\)$","",title).strip() or raw_title

                    if should_skip_event(title):
                        logout(data="skip event by keyword filter: {}".format(title))
                        continue
                    logout(data=str(title))
                    logout(data=" Title")
                    self.setDownloadTitle(title)

                    logout(data=" Year")
                    year = self.year[i] if i < len(self.year) else ""
                    logout(data=" Year2")
                    #year_new = year.strip()
                    rows = getattr(self,"_identities",None)
                    ids = rows[i] if isinstance(rows,list) and i<len(rows) else self.epg_ids.get(title) or {}
                    year_new = str(year).strip() if year else ""
                    logout(data=" Year3")
                    year = year_new
                    logout(data=" Year4")
                    logout(data=str(year))
                    logout(data=" Year5")


                    cfg = config.plugins.speedy_xtraEvent
                    names = _sxe.cache_names(raw_title,title,root=self._cache_path,year=year,ids=ids,reserve=True)
                    if not names:continue
                    cache_key = names[0]
                    pending = {}
                    for category in ("poster", "backdrop", "banner", "logo"):
                        if category != "logo" and not getattr(cfg, category).value:
                            continue
                        target = os.path.join(self._cache_path, category, cache_key + (".png" if category == "logo" else ".jpg"))
                        sources = artwork_sources(cfg, category)
                        if category == "poster" and cfg.extra3.value and not sources:
                            sources = ["elcinema"]
                        if sources and not any(os.path.lexists(file) or _sxe.existing_image(file, True)
                                for file in (os.path.join(self._cache_path,category,k+os.path.splitext(target)[1]) for k in names)):
                            pending[category] = target, sources
                    search = None
                    need_info = cfg.info.value and not any(os.path.exists(os.path.join(self._cache_path,"infosomdb",k+".json")) for k in names)
                    if pending or cfg.castsFiles.value or need_info:
                        try:
                            ids = ids or next((m for m in (artwork_identity(self._cache_path,k) for k in names) if m),{})
                            search = ArtworkSearch(self._get, cfg, title, year, ids)
                            if search.blocked:
                                missed += len(pending)
                                _sxe.download_trace('ambiguous')
                                continue
                            for category, (target, sources) in pending.items():
                                try:
                                    source = download_artwork(search, category, target, sources)
                                except Exception as error:
                                    _sxe.download_trace('error',category=category)
                                    source = None
                                if not source:
                                    missed += 1
                                    _sxe.download_trace('missing',category=category)
                                    continue
                                self.prgrs(target)
                                getattr(self, "show" + category.title())(target)
                                self.setInfoText("► {}, {}, {}".format(title, source.upper(), category.upper()))
                                if source == "elcinema":
                                    self.extra3_poster_downloaded += 1
                                counts[source, category] = counts.get((source, category), 0) + 1
                            if search.hit:
                                self.id_nummer_gefunden += 1
                                if cfg.tmdb.value:
                                    for folder, data in (("infos", search.hit), ("infossterne", {"vote_average": search.hit.get("vote_average", 0)})):
                                        path = os.path.join(self._cache_path, folder, cache_key + ".json")
                                        if not os.path.lexists(path):
                                            os.makedirs(os.path.dirname(_sxe.checked(path)), exist_ok=True)
                                            with open(path, "x") as handle:
                                                json.dump(data, handle)
                                            self.prgrs(path)
                                if cfg.castsFiles.value:
                                    self.download_casts(search, next((k for k in names if os.path.isdir(os.path.join(self._cache_path,"casts",k))),cache_key))
                        except Exception as error:
                            _sxe.diagnose("artwork " + type(error).__name__)
                            _sxe.download_trace('error')
                            if not search:
                                missed += len(pending)
                                continue
                    title = cache_key
                    if need_info and search:
                        logout(data="download info ist JA")
                        Title=None
                        Type = None
                        Genre = None
                        Language = None
                        Country = None
                        imdbRating = None
                        imdbID = None
                        Rated = None
                        Duration = None
                        Year = None
                        Released=None
                        Director = None
                        Writer = None
                        Actors = None
                        Awards=None
                        Plot = ""
                        Description = None
                        Rating = ""
                        glist=[]
                        data = {}



                        info_files = "{}infosomdb/{}.json".format(self._cache_path, title)
                        if config.plugins.speedy_xtraEvent.omdbAPI.value:
                            omdb_api_input = config.plugins.speedy_xtraEvent.omdbAPI.value
                            logout(data="omdb_apis Eingabe")
                            omdb_apis = [str(omdb_api_input)]
                        else:
                            logout(data="omdb_apis default")
                            omdb_apis = [""]                 # kann schnell sein das limit erreicht zum download weil alle nutzen

                        if not os.path.exists(info_files):
                            logout(data=" -----------------  info no json 1184 -----------------------------------")
                            try:
                                for omdb_api in omdb_apis:  # kann schnell sein das limit erreicht zum download weil alle nutzen
                                    try:
                                        logout(data="1995 urlstartomdb")

                                        title_variants = search.names

                                        info_omdb = None

                                        for variant in title_variants:
                                            url = "https://www.omdbapi.com/?apikey={}".format(quote(omdb_api))
                                            if search.ids.get("imdb_id"):
                                                url += "&i=" + quote(search.ids["imdb_id"])
                                            else:
                                                url += "&t=" + quote(variant) + ("&y=" + search.year if search.year else "")
                                            logout(data="Versuche Titel: {}".format(variant))

                                            try:
                                                response = self._get(url, timeout=(5, 15))
                                                if response.status_code == 200:
                                                    read_json = response.json()
                                                    if read_json.get("Response") == "True":
                                                        info_omdb = read_json
                                                        break
                                            except Exception as e:
                                                logout(data="Fehler bei Anfrage mit '{}': {}".format(variant, str(e)))

                                        if info_omdb:
                                            logout(data=" -----------------  omdb json gefunden --------------------------")
                                            Title = info_omdb.get("Title", "")
                                            Year = info_omdb.get("Year", "")
                                            Rated = info_omdb.get("Rated", "")
                                            Duration = info_omdb.get("Runtime", "")
                                            Released = info_omdb.get("Released", "")
                                            logout(data="url variablen ")
                                            Genre = info_omdb.get("Genre", "")
                                            Director = info_omdb.get("Director", "")
                                            Writer = info_omdb.get("Writer", "")
                                            Actors = info_omdb.get("Actors", "")

                                            if not config.plugins.speedy_xtraEvent.searchLang.value:
                                                Plot = info_omdb.get("Plot", "")
                                            logout(data="url variablen 2")
                                            Country = info_omdb.get("Country", "")
                                            Awards = info_omdb.get("Awards", "")
                                            imdbRating = info_omdb.get("imdbRating", "0.0")
                                            imdbID = info_omdb.get("imdbID", "")
                                            Type = info_omdb.get("Type", "")
                                            logout(data="url variablen 3")

                                            # Speichere die JSON-Datei in infosomdb
                                            info_files = "{}infosomdb/{}.json".format(self._cache_path, title)
                                            logout(data=str(info_files))
                                            _sxe.ensure_dir(os.path.dirname(info_files))
                                            with open(info_files, "w") as f:
                                                json.dump(info_omdb, f, indent=4)
                                                logout(data="url ombd json schreiben")
                                            self.prgrs(info_files)

                                            if Rated != "N/A":
                                                rated_files = "{}infosomdbrated/{}.json".format(self._cache_path, title)
                                                rated_data = {
                                                    "Rated": Rated
                                                }
                                                _sxe.ensure_dir(os.path.dirname(rated_files))
                                                with open(rated_files, "w") as f:
                                                    json.dump(rated_data, f, indent=4)

                                            try:
                                                if float(imdbRating) > 1.0:
                                                    sterne_files = "{}infosomdbsterne/{}.json".format(self._cache_path, title)
                                                    sterne_data = {
                                                        "vote_average": imdbRating
                                                    }
                                                    _sxe.ensure_dir(os.path.dirname(sterne_files))
                                                    with open(sterne_files, "w") as f:
                                                        json.dump(sterne_data, f, indent=4)
                                            except:
                                                pass

                                    except Exception as e:
                                        logout(data="Fehler im gesamten omdb-Block: {}".format(str(e)))

                                logout(data="--------------------------------------------------------------- url imbd 1937")
                                if os.path.isfile(info_files):
                                    info_downloaded += 1
                                    continue
                                imdbID = search.ids.get("imdb_id") or imdbID
                                if not imdbID:
                                    continue
                                logout(data="url 1159")
                                url= "https://m.imdb.com/title/{}/?ref_=fn_al_tt_0".format(imdbID)
                                logout(data=str(url))
                                ff = self._get(url, timeout=(5, 15)).text
                                try:
                                    rtng = re.findall('"aggregateRating":{(.*?)}',ff)[0] #ratingValue":8.4
                                    imdbRating = rtng.partition('ratingValue":')[2].partition('}')[0].strip()
                                    if Rated == None:
                                        Rated = ff.partition('contentRating":"')[2].partition('","')[0].replace("+", "").strip() # "contentRating":"18+","genre":["Crime","Drama","Thriller"],"datePublished":"2019-10-04"
                                    glist=[]
                                    genre = ff.partition('genre":[')[2].partition('],')[0].strip().split(",")
                                    for i in genre:
                                        genre=(i.replace('"',''))
                                        glist.append(genre)
                                    if Genre == None:
                                        Genre = ", ".join(glist)
                                    if Year == None:
                                        Year = ff.partition('datePublished":"')[2].partition('"')[0].strip()
                                    if Type == None:
                                        Type = ff.partition('class="ipc-inline-list__item">')[2].partition('</li>')[0].strip().split(" ")
                                        if Type[0].lower() == "tv":
                                            Type = "Tv Series"
                                        else:
                                            Type = "Movie"
                                except:
                                    pass
                                try:
                                    if Duration == None:
                                        Duration = re.findall(r'\d+h \d+min', ff)[0]
                                except:
                                    try:
                                        if Duration == None:
                                            Duration = re.findall(r'\d+min', ff)[0]
                                    except:
                                        pass
                                Plot = search.hit.get("overview") or Plot
                                data = {
                                "Title": Title,
                                "Year": Year,
                                "imdbRating": imdbRating,
                                "Rated": Rated,
                                "Released":Released,
                                "Genre": Genre,
                                "Duration": Duration,
                                "Country": Country,
                                "Director": Director,
                                "Writer": Writer,
                                "Actors": Actors,
                                "Awards": Awards,
                                "Type": Type,
                                "Plot": Plot,
                                "imdbID": imdbID,
                                }
                                js = json.dumps(data, ensure_ascii=False)
                                with open(info_files, "w") as f:
                                    f.write(js)
                                self.prgrs(info_files)

                                if os.path.exists(info_files):
                                    info_downloaded += 1
                                    downloaded = info_downloaded
                                    self.setInfoText("►  {}, IMDB, INFO".format(title.upper()))
                                    #logout(data="info ende")
                                continue
                            except Exception as err:
                                _sxe.log('/tmp/speedy_xtraEvent.log', 'infos, %s, %s\n' % (title, err))
                    else:
                        logout(data=" --------------------------------------------------------------------------------------- 2032 abfrage Info Download ist nein")
                        logout(data="")

                except Exception as error:
                    missed += 1
                    _sxe.download_trace('error',code=getattr(error,'errno',0) or 0)
                    _sxe.diagnose('item %d %s' % (i+1,type(error).__name__))
                finally:
                    self.prgrs2(n,i+1)
                    _sxe.download_trace('processed')
# --------------------------------  report nach dem download ---------------------------------------------------------
            logout(data="")
            logout(data="")
            logout(data="---------------------------------------------------------------------------------------- 2038  report ausgabe ")
            logout(data="idnummergefunden fuer logo und casts , downloadrunning , tmdb poster download")
            logout(data=str(self.id_nummer_gefunden))
            downloadrunning=0
            logout(data=str(downloadrunning))
            tmdb_poster_downloaded, tvdb_poster_downloaded, maze_poster_downloaded, fanart_poster_downloaded = [
                counts.get((s, "poster"), 0) for s in ("tmdb", "tvdb", "maze", "fanart")]
            tmdb_backdrop_downloaded, tvdb_backdrop_downloaded, fanart_backdrop_downloaded, extra_downloaded, extra2_downloaded = [
                counts.get((s, "backdrop"), 0) for s in ("tmdb", "tvdb", "fanart", "extra", "extra2")]
            banner_downloaded = sum(n for (_, category), n in counts.items() if category == "banner")
            posterdownloads = tmdb_poster_downloaded + tvdb_poster_downloaded + maze_poster_downloaded + fanart_poster_downloaded + self.extra3_poster_downloaded
            backdropdownloads = tmdb_backdrop_downloaded + tvdb_backdrop_downloaded + fanart_backdrop_downloaded + extra_downloaded + extra2_downloaded
            _sxe.images_changed()
            logout(data="zu datetime")
            now = datetime.now()
            logout(data="zurueck datetime")
            extra3_poster_downloaded=self.extra3_poster_downloaded
            extra3_info_downloaded = self.extra3_info_downloaded
            dt = now.strftime("%d/%m/%Y %H:%M:%S")
            report = (
                "{}   →   {}\n"
                "Total {}    Poster {}    Backdrop {}\n"
                "Poster    TMDB {}    TVDB {}    Maze {}    Fanart {}\n"
                "Backdrop    TMDB {}    TVDB {}    Fanart {}\n"
                "Extra {}    Extra 2 {}    Banner {}    Info {}\n"
                "Extra 3    Poster {}    Info {}"
            ).format(st, dt, self.anzahldownloads, posterdownloads, backdropdownloads,
                     tmdb_poster_downloaded, tvdb_poster_downloaded, maze_poster_downloaded,
                     fanart_poster_downloaded, tmdb_backdrop_downloaded, tvdb_backdrop_downloaded,
                     fanart_backdrop_downloaded, extra_downloaded, extra2_downloaded,
                     banner_downloaded, info_downloaded, extra3_poster_downloaded, extra3_info_downloaded)

            for key, label in zip(('Poster', 'Backdrop', 'Banner', 'Info', 'Total'),
                                  words['columns'][:4] + [words['titles']]):
                report = report.replace(key + ' ', label + ' ')
            report += "    %s %d" % (words.get('skipped','Skipped'),missed)
            if words.get('messages'):
                report = words['messages'][1] + '  ' + report
            self._enqueue_ui_call('_finish_report', report)
            self.report = report
            logout(data=" report ")
            try:
                if os.path.exists("/tmp/speedy_xtraEvent/urlo.html"):
                    _sxe.remove_file("/tmp/speedy_xtraEvent/urlo.html")
            except:
                pass
            with open("/tmp/speedy_xtra_report", "a+") as f:
                f.write("%s"%report)
            logout(data="report ausgabe ende 1")
            logout(data="report ausgabe ende 2")
            _sxe.images_changed()
            logout(data="report ausgabe ende 3")
            self.brokenInfoRemove()
            logout(data="report ausgabe ende 4")
            self.cleanRam()
            return
# ---------------------------------------------------------------------------------------------------------------------------
    def delete_oldfiles_elcinema(self):
        logout(data="------------------------------------------ delete old files - elcinema")
        if config.plugins.speedy_xtraEvent.deletFiles.value == True:
            directory = os.path.join(dir_path, "elcinema")
            if not os.path.exists(directory):
                return

            heute = datetime.today().date()
            zwei_tage_ago = heute - timedelta(days=2)

            for filename in os.listdir(directory):
                filepath = os.path.join(directory, filename)
                try:
                    mtime = os.path.getmtime(filepath)
                    modified_date = datetime.fromtimestamp(mtime).date()
                    if modified_date < zwei_tage_ago:
                        if os.path.isfile(filepath) and filepath.lower().endswith((".html",".json",".txt")):
                            _sxe.remove_file(filepath)
                except Exception as err:
                    logout(data="delete_oldfiles_elcinema error={}".format(str(err)))
        else:
            logout(data="delete old files off")

    def _expire_files(self, folder):
        if not config.plugins.speedy_xtraEvent.deletFiles.value:
            return
        if folder not in ("infos","noinfos","infosomdb","infosomdbsterne","infossterne","infoselcinema"):return
        directory = os.path.join(self._cache_path, folder)
        cutoff = datetime.today().date() - timedelta(days=2)
        if os.path.islink(directory):
            return
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    try:
                        if not entry.is_file(follow_symlinks=False):
                            continue
                        if entry.name.lower().endswith((".jpg",".jpeg",".png",".webp")):continue
                        stamp = entry.stat(follow_symlinks=False).st_mtime
                        if datetime.fromtimestamp(stamp).date() < cutoff:
                            _sxe.remove_file(entry.path)
                    except OSError as error:
                        logout(data="cleanup file error: {}".format(error.errno))
        except OSError as error:
            logout(data="cleanup directory error: {}".format(error.errno))

    def delete_oldfilesinfoselcinema(self):
        self._expire_files('infoselcinema')

    def delete_oldfilesposter(self):
        self._expire_files('poster')

    def delete_oldfilesbackdrop(self):
        self._expire_files('backdrop')

    def delete_oldfilesbanner(self):
        self._expire_files('banner')

    def delete_oldfilesinfos(self):
        self._expire_files('infos')

    def delete_oldfilesnoinfos(self):
        self._expire_files('noinfos')

    def delete_oldfilesinfosomdb(self):
        self._expire_files('infosomdb')

    def delete_oldfilesinfossterne(self):
        self._expire_files('infossterne')

    def delete_oldfilesinfosomdbsterne(self):
        self._expire_files('infosomdbsterne')

    def delete_old_dirs_casts(self):
        # Compatibility entry point. Age alone never authorises image removal.
        return

    def prgrs(self, path):
        try:
            import stat
            info = os.stat(path, follow_symlinks=False)
            if not info.st_size or not hasattr(self, '_written') or not stat.S_ISREG(info.st_mode):
                return
            self._written.add(path)
        except OSError:
            return
        _sxe.images_changed()
        self._enqueue_ui_call('_apply_progress_status', '↓ %d' % len(self._written))

    def prgrs2(self, n, downloadcount):
        self._enqueue_ui_call('_apply_progress_bar', '%d / %d' % (downloadcount, n),
                              100 * downloadcount // n if n else 0)

    def refresh_elapsed(self, now):
        start = getattr(self, '_started_at', None)
        if start is not None:
            seconds = int(max(0, now - start))
            self['status2'].setText('%02d:%02d:%02d' % (
                seconds // 3600, seconds // 60 % 60, seconds % 60))
            self['processed'].setText(getattr(self,'_processed',''))

    def showPoster(self, dwnldFile):
        if getattr(self, "session", None):
            self._enqueue_ui_call('_apply_preview_image', 'poster', dwnldFile)

    def showBackdrop(self, dwnldFile):
        if getattr(self, "session", None):
            self._enqueue_ui_call('_apply_preview_image', 'backdrop', dwnldFile)

    def showBanner(self, dwnldFile):
        if getattr(self, "session", None):
            self._enqueue_ui_call('_apply_preview_image', 'banner', dwnldFile)

    def showFilm(self):
        logout(data="-------------------------- def showFilm start")
        if self["Picture2"].instance is None:
            return
        self["Picture2"].instance.setPixmapFromFile(self._placeholder)
        self["Picture2"].instance.setScale(1)
        self["Picture"].hide()
        self["Picture2"].show()

    def brokenImageRemove(self):
        # A USB read error is not proof of a corrupt image. Reuse the same
        # validation and path guards as the confirmed cleanup in the main menu.
        try:
            _sxe._clean_artwork(self._cache_path, _sxe._ART_DIRS, True, automatic=True)
        except (OSError, ImportError) as error:
            _sxe.diagnose('image verification stopped: ' + type(error).__name__)

    def brokenInfoRemove(self):
        logout(data="------------------- def brokenInfoRemove start")
        try:
            infs = os.listdir("{}infos".format(self._cache_path))
            for i in infs:
                with open("{}infos/{}".format(self._cache_path, i)) as f:
                    rj = json.load(f)
                if rj.get("Response") == "False":
                    _sxe.remove_file("{}infos/{}".format(self._cache_path, i))
        except:
            pass

    def cleanRam(self):
        # Never purge shared receiver caches.
        return

    def showLogo(self, dwnldFile):
        if getattr(self, "session", None):
            self._enqueue_ui_call('_apply_preview_image', 'logo', dwnldFile)

    def download_casts(self, search, title):
        data = search.tmdb(search.kind + "/" + search.ids["tmdb_id"] + "/credits")
        folder = os.path.join(self._cache_path, "casts", title)
        os.makedirs(_sxe.checked(folder), exist_ok=True)
        path = os.path.join(folder, title + ".json")
        if data.get("cast") and not os.path.lexists(path):
            with open(path, "x") as out:
                json.dump(data, out)
        for index, person in enumerate(data.get("cast", [])[:11]):
            if not person.get("profile_path"):
                continue
            stem = "%02d_%s(%s)" % (index, person.get("name", ""), person.get("character", ""))
            legacy = _sxe.legacy_cache_title(stem)
            if os.path.exists(os.path.join(folder,legacy+".jpg")):continue
            target = os.path.join(folder, _sxe.cache_title("%02d %s - %s" % (index,person.get("name",""),person.get("character",""))) + ".jpg")
            url = "https://image.tmdb.org/t/p/w342" + person["profile_path"]
            if save_artwork(self._get, url, _sxe.checked(target)):
                self.prgrs(target)
