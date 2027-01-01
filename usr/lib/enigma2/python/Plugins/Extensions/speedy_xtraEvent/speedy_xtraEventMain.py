#!/usr/bin/env python
# -*- coding: utf-8 -*-
# by digiteng...06.2020, 11.2020, 11.2021, 12.2021, 01.2022
# mod by mnasr...03.2026
from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Plugins.Plugin import PluginDescriptor
from Screens.Screen import Screen
from Components.Pixmap import Pixmap
from Components.Label import Label
from Components.ActionMap import ActionMap
from .dialogs import MessageBox
from Screens.Standby import TryQuitMainloop
import Tools.Notifications
import os
import re
from Components.config import config, configfile, ConfigYesNo, ConfigSubsection, \
getConfigListEntry, ConfigSelection, ConfigText, ConfigInteger, ConfigSelectionNumber, \
ConfigDirectory, ConfigClock, NoSave
from Components.ConfigList import ConfigListScreen
from enigma import eTimer, eLabel, ePixmap, eSize, ePoint, loadJPG, loadPNG, eEPGCache, \
getDesktop, eServiceReference, eServiceCenter
from Components.Sources.StaticText import StaticText
from Screens.VirtualKeyBoard import VirtualKeyBoard
from PIL import Image
from Screens.LocationBox import LocationBox
import socket
import requests
import json

from Components.ProgressBar import ProgressBar
from .dialogs import ChoiceBox
import shutil
from .speedy_xtraSelectionList import speedy_xtraSelectionList, speedy_xtraSelectionEntryComponent
from Plugins.Extensions.speedy_xtraEvent.skins import speedy_xtraSkins as _sxe_skins
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import *
from .speedy_xtraEventAgents import get_random_ua
from datetime import datetime
import time
from Components.config import config
# --------------------------- Logfile -------------------------------

from datetime import datetime, timedelta
from shutil import copyfile
from os import remove
from os.path import isfile

########################### log file loeschen ##################################
dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/speedy_xtra.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)
# =================================================================================================================
from . import online_update
version = online_update.installed()
API_BACKUP_DIR = "/etc/enigma2/speedy_xtraEvent"
API_BACKUP_FILE = os.path.join(API_BACKUP_DIR, "api.json")
# ==================================================================================================================
# ----------------------------- This is what the command must look like to write to the file.  ------------------------------

logout(data=str(version))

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

def safe_str(value):
    try:
        if value is None:
            return ""
        return str(value).strip()
    except:
        return ""


def clean_movie_filename(name, legacy=False):
    """
    Clean movie filename and keep only the real movie title + optional year.

    Examples:
        Eden.2024.720p.WEBRip.x264.AAC-[YTS.MX].mp4 -> Eden 2024
        The Accountant 2 (2025).mp4 -> The Accountant 2 2025
        M3GAN.2.0.2025.720p...mkv -> M3GAN 2.0 2025
        F1.The.Movie.2025...mp4 -> F1 The Movie 2025
        Crime 101 2026 1080p WEB Line HEVC x265 BONE.mkv -> Crime 101 2026
    """
    try:
        name = safe_str(name)

        # Keep only standalone movie containers
        if not re.search(r'\.(mp4|mkv|avi)$', name, flags=re.IGNORECASE):
            return ""

        # Remove extension
        name = re.sub(r'\.(mp4|mkv|avi)$', '', name, flags=re.IGNORECASE)

        # Skip episodic content
        if re.search(r'\bS\d{1,2}E\d{1,3}\b', name, flags=re.IGNORECASE):
            return ""

        # Normalize separators
        name = name.replace('_', ' ')
        name = name.replace('.', ' ')
        name = re.sub(r'\s{2,}', ' ', name).strip()

        # Remove bracket groups that are mostly release tags
        if legacy:
            name = re.sub(r'\[[^\]]+\]', ' ', name)
        else:
            name = name.replace('[',' ').replace(']',' ')
        name = re.sub(r'\{[^\}]+\}', ' ', name)
        name = re.sub(r'\([^\)]*(YTS|PSA|RARBG|Rapta|NeoNoir|GalaxyRG|BONE)[^\)]*\)', ' ', name, flags=re.IGNORECASE)

        # Remove common release / source / codec / audio tags
        garbage_patterns = [
            r'\b(480p|576p|720p|1080p|2160p)\b',
            r'\b(WEBRip|WEB[\- ]DL|WEB|BluRay|BRRip|BDRip|DVDRip|HDRip|HDTV)\b',
            r'\b(Line|LiNE)\b',
            r'\b(x264|x265|h264|h265|HEVC|AVC)\b',
            r'\b(8bit|10bit|10bits|12bit)\b',
            r'\b(HDR|DV|Dolby Vision)\b',
            r'\b(AAC|AC3|DD|DDP|DTS|Atmos)\b',
            r'\b(2CH|6CH|7CH|Dual Audio)\b',
            r'\b(REPACK|PROPER|INTERNAL|EXTENDED|UNRATED|REMUX)\b',
            r'\b(YTS|YTS MX|YTS BZ|PSA|Rapta|GalaxyRG|NeoNoir|RARBG|BONE)\b',
            r'\b(mp4|mkv|avi)\b',
        ]

        for p in garbage_patterns:
            name = re.sub(p, ' ', name, flags=re.IGNORECASE)

        # Remove audio/channel variants that become split after dot replacement
        split_audio_patterns = [
            r'\bAAC\s*5\s*1\b',
            r'\bDDP\s*5\s*1\b',
            r'\bDD\s*5\s*1\b',
            r'\bAC3\s*5\s*1\b',
            r'\bDTS\s*5\s*1\b',
            r'\bAAC\s*2\s*0\b',
            r'\bDDP\s*2\s*0\b',
            r'\bDD\s*2\s*0\b',
        ]
        for p in split_audio_patterns:
            name = re.sub(p, ' ', name, flags=re.IGNORECASE)

        # Remove leftover release-group style tails
        if legacy:name = re.sub(r'\b\w+-\w+\b$', ' ', name)
        name = re.sub(r'\b[A-Za-z0-9]+\.(MX|BZ)\b', ' ', name, flags=re.IGNORECASE)

        # Normalize brackets and dashes
        name = name.replace('(', ' ').replace(')', ' ')
        if legacy:name = re.sub(r'\s*-\s*', ' - ', name)
        name = re.sub(r'\s{2,}', ' ', name).strip()

        # Preserve decimal titles like 2.0
        name = re.sub(
            r'\b(\d+)\s+(\d+)\b',
            lambda m: "{}.{}".format(m.group(1), m.group(2)) if len(m.group(2)) == 1 else m.group(0),
            name
        )

        # Keep one year if present
        years = re.findall(r'\b(19\d{2}|20\d{2})\b', name)
        keep_year = years[0] if years else ""

        # Remove duplicate year occurrences from body, then append once
        if keep_year:
            body = re.sub(r'\b(19\d{2}|20\d{2})\b', ' ', name)
            if legacy:body = re.sub(r'\s*-\s*', ' ', body)
            body=body.rstrip(' -')
            body = re.sub(r'\s{2,}', ' ', body).strip()
            name = "{} {}".format(body, keep_year).strip()
        else:
            if legacy:name = re.sub(r'\s*-\s*', ' ', name)
            name = re.sub(r'\s{2,}', ' ', name).strip()

        # Final cleanup
        name = re.sub(r'\s{2,}', ' ', name).strip()
        name = re.sub(r'\s*-\s*$', '', name).strip()

        return name

    except Exception as err:
        logout(data="clean_movie_filename error={}".format(str(err)))
        return ""

try:
    logout(data="speedy_xtra 2")
    import sys
    infoPY = sys.version_info[0]
    if infoPY == 3:
        from builtins import str
        from builtins import range
        from builtins import object
        from configparser import ConfigParser
        from _thread import start_new_thread
    else:
        from ConfigParser import ConfigParser
        from thread import start_new_thread
except:
    pass
try:
    logout(data="speedy_xtra 3")
    if config.plugins.speedy_xtraEvent.tmdbAPI.value != "":
        tmdb_api = config.plugins.speedy_xtraEvent.tmdbAPI.value
    else:
        logout(data="speedy_xtra 4")
        tmdb_api = ""
    if config.plugins.speedy_xtraEvent.tvdbAPI.value != "":
        logout(data="speedy_xtra 5")
        tvdb_api = config.plugins.speedy_xtraEvent.tvdbAPI.value
    else:
        logout(data="speedy_xtra 6")
        tvdb_api = ""
    if config.plugins.speedy_xtraEvent.fanartAPI.value != "":
        logout(data="speedy_xtra 7")
        fanart_api = config.plugins.speedy_xtraEvent.fanartAPI.value
    else:
        logout(data="speedy_xtra 8")
        fanart_api = ""
except:
    pass

try:
    logout(data="speedy_xtra 9")
    from Components.Language import language
    lang = language.getLanguage()
    lang = lang[:2]
except:
    logout(data="speedy_xtra 10")
    try:
        logout(data="speedy_xtra 11")
        lang = config.osd.language.value[:-3]
    except:
        logout(data="speedy_xtra 12")
        lang = "en"

lang_path = _sxe.resource("speedy_xtraEvent.languages")
try:
    logout(data="speedy_xtra 13")
    lng = ConfigParser()
    if infoPY == 3:
        lng.read(lang_path,	 encoding='utf8')
    else:
        lng.read(lang_path)
    lng.get(lang, "0")
except:
    try:
        lang="en"
        lng = ConfigParser()
        if infoPY == 3:
            lng.read(lang_path,	 encoding='utf8')
        else:
            lng.read(lang_path)
    except:
        pass

desktop_size = getDesktop(0).size().width()
_labels = _sxe.captions(lang)
epgcache = eEPGCache.getInstance()
logout(data="speedy_xtra 14")
#config.plugins.speedy_xtraEvent.searchType.value(default ='multi')
config.plugins.speedy_xtraEvent = ConfigSubsection()
_smart = config.plugins.speedy_xtraEvent
_smart.showMainMenu = ConfigYesNo(default=False)
_smart.posterOutput = ConfigSelection(default='provider', choices=[('provider',_labels['provider_size']),('275x385','275 × 385 px')])
_smart.bannerOutput = ConfigSelection(default='provider', choices=[('provider',_labels['provider_size']),('920x220','920 × 220 px')])
_smart.styles93 = ConfigText(default="", fixed_size=False)
_smart.smart90 = ConfigText(default="", fixed_size=False)
_smart.smartNight = ConfigYesNo(default=False)
_smart.smartAccent = ConfigSelection(default="auto", choices=["auto","#53d9ff","#ffd166","#ff96aa","#81efbc","#ffffff"])
_smart.smartFont = ConfigSelection(default="100", choices=["90","95","100","105","110"])
_smart.smartAlpha = ConfigSelection(default="auto", choices=["auto","20","40","60"])
config.plugins.speedy_xtraEvent.onoff = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.skinSelect = ConfigSelection(default = "skin_1", choices = [
    ("skin_1", "Original 1"), ("skin_2", "Original 2"),
    ("neon", "Neon Future"), ("cinema", "Cinema Premium"),
    ("fjord", "Fjord"),
    ("jade", "Jade"),
    ("ruby", "Ruby"),
    ("solar", "Solar"),
    ("iris", "Iris"),
    ("graphite", "Graphite")])
config.plugins.speedy_xtraEvent.skinSelectColor = ConfigSelection(default = "#3478c1", choices = [
    ("#3478c1", _labels["colors"][0]),
    ("#4682B4", _labels["colors"][1]),
    ("#ea5b5b", _labels["colors"][2]),
    ("#8B0000", _labels["colors"][3]),
    ("#8B4513", _labels["colors"][4]),
    ("#008080", _labels["colors"][5]),
    ("#4F4F4F", _labels["colors"][6]),
    ("#4f5b66", _labels["colors"][7]),
    ("#008B8B", _labels["colors"][8]),
    ("#2E8B57", _labels["colors"][9]),
    ])
config.plugins.speedy_xtraEvent.loc = ConfigDirectory(default='/media/usb/poster/')
config.plugins.speedy_xtraEvent.searchMOD = ConfigSelection(default = lng.get(lang, '13'), choices = [(lng.get(lang, '13')), (lng.get(lang, '14')), (lng.get(lang, '14a'))])
config.plugins.speedy_xtraEvent.searchNUMBER = ConfigSelectionNumber(0, 999, 1, default=50)
# ------------------------------------------------- hier 50 next events downloaden , ca fuer 1 Tag
# config.plugins.speedy_xtraEvent.timerMod = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.timerMod = ConfigSelection(default="-1", choices=[
    ("-1", _labels['off']),
    ("Period", _labels['period']),
    ("Clock", _labels['clock']),
    ])

logout(data="speedy_xtra 16")
config.plugins.speedy_xtraEvent.timerHour = ConfigSelectionNumber(1, 168, 1, default=1)
config.plugins.speedy_xtraEvent.timerClock = ConfigClock(default=0)
config.plugins.speedy_xtraEvent.deletFiles = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.logFiles = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.logoFiles = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.castsFiles = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.searchMANUELnmbr = ConfigSelectionNumber(0, 999, 1, default=1)
config.plugins.speedy_xtraEvent.searchMANUELyear = ConfigInteger(default = 0, limits=(0, 9999))
config.plugins.speedy_xtraEvent.imgNmbr = ConfigSelectionNumber(0, 999, 1, default=1)
config.plugins.speedy_xtraEvent.searchModManuel = ConfigSelection(default = lng.get(lang, '16'), choices = [(lng.get(lang, '16')), (lng.get(lang, '17'))])
config.plugins.speedy_xtraEvent.EMCloc = ConfigDirectory(default='/media/hdd/movie/')
config.plugins.speedy_xtraEvent.apis = ConfigYesNo(default = False)
class _MaskedKey(ConfigText):
    def getText(self):
        return '*' * min(10, len(self.value or ''))

    def getMulti(self, selected):
        return ('text', self.getText())

config.plugins.speedy_xtraEvent.tmdbAPI = _MaskedKey(default="", visible_width=100, fixed_size=False)
config.plugins.speedy_xtraEvent.tvdbAPI = _MaskedKey(default="", visible_width=100, fixed_size=False)
config.plugins.speedy_xtraEvent.omdbAPI = _MaskedKey(default="", visible_width=100, fixed_size=False)
config.plugins.speedy_xtraEvent.fanartAPI = _MaskedKey(default="", visible_width=100, fixed_size=False)
config.plugins.speedy_xtraEvent.searchMANUEL_EMC = ConfigText(default="movies name", visible_width=100, fixed_size=False)
config.plugins.speedy_xtraEvent.searchMANUEL = ConfigText(default="event name", visible_width=100, fixed_size=False)
# config.plugins.speedy_xtraEvent.searchLang = ConfigText(default="", visible_width=100, fixed_size=False)
config.plugins.speedy_xtraEvent.skipSportEvents = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.searchLang = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.translatePlot = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.translatePlotLang = ConfigSelection(
    default="ar",
    choices=[
        ("ar", "Arabic"),
        ("en", "English"),
        ("de", "German"),
        ("fr", "French"),
        ("es", "Spanish"),
        ("it", "Italian"),
        ("tr", "Turkish"),
        ("ru", "Russian")
    ]
)
config.plugins.speedy_xtraEvent.translateEventName = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.translateEventNameLang = ConfigSelection(
    default="ar",
    choices=[
        ("ar", "Arabic"),
        ("en", "English"),
        ("de", "German"),
        ("fr", "French"),
        ("es", "Spanish"),
        ("it", "Italian"),
        ("tr", "Turkish"),
        ("ru", "Russian")
    ]
)
config.plugins.speedy_xtraEvent.tmdb = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.tmdb_backdrop = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.tvdb = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.tvdb_backdrop = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.tvdb_banner = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.maze = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.fanart = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.fanart_backdrop = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.fanart_banner = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.bing = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.extra = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.extra2 = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.extra3 = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.poster = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.onDemandPosterDownload = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.banner = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.backdrop = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.onDemandBackdropDownload = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.logo = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.onDemandLogoDownload = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.info = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.onDemandDownload = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.infoProvider = ConfigSelection(
    default="omdb",
    choices=[
        ("omdb", "OMDB"),
        ("tmdb", "TMDB")
    ]
)
config.plugins.speedy_xtraEvent.opt_Images = ConfigYesNo(default = False)
config.plugins.speedy_xtraEvent.cnfg = ConfigYesNo(default = True)
config.plugins.speedy_xtraEvent.cnfgSel = ConfigSelection(default = "poster", choices = [("poster"), ("banner"), ("backdrop"), ("EMC")])
config.plugins.speedy_xtraEvent.TMDBpostersize = ConfigSelection(default="w185", choices = [
    ("w92", "92x138"),
    ("w154", "154x231"),
    ("w185", "185x278"),
    ("w342", "342x513"),
    ("w500", "500x750"),
    ("w780", "780x1170"),
    ("original", "ORIGINAL"),
    ("275x385", "275 × 385 px")])
config.plugins.speedy_xtraEvent.TVDBpostersize = ConfigSelection(default="thumbnail", choices = [
    ("thumbnail", "340x500"),
    ("fileName", "original(680x1000)"),
    ("275x385", "275 × 385 px")])
config.plugins.speedy_xtraEvent.TMDBbackdropsize = ConfigSelection(default="w300", choices = [
    ("w300", "300x170"),
    ("w780", "780x440"),
    ("w1280", "1280x720"),
    ("original", "ORIGINAL")])
config.plugins.speedy_xtraEvent.TMDBlogosize = ConfigSelection(default="w300", choices = [
    ("w92", "92px"),
    ("w154", "154px"),
    ("w185", "185px"),
    ("w300", "300px"),
    ("w500", "500px"),
    ("original", "ORIGINAL")])
config.plugins.speedy_xtraEvent.TVDBbackdropsize = ConfigSelection(default="thumbnail", choices = [
    ("thumbnail", "640x360"),
    ("fileName", "original(1920x1080)")])
config.plugins.speedy_xtraEvent.FANART_Poster_Resize = ConfigSelection(default="10", choices = [
    ("10", "100x142"),
    ("5", "200x285"),
    ("3", "333x475"),
    ("2", "500x713"),
    ("1", "1000x1426"),
    ("275x385", "275 × 385 px")])
config.plugins.speedy_xtraEvent.FANART_Backdrop_Resize = ConfigSelection(default="2", choices = [
    ("2", "original/2"),
    ("1", "original")])
config.plugins.speedy_xtraEvent.imdb_Poster_size = ConfigSelection(default="185", choices = [
    ("185", "185x278"),
    ("344", "344x510"),
    ("500", "500x750"),
    ("275x385", "275 × 385 px")])
config.plugins.speedy_xtraEvent.PB = ConfigSelection(default="posters", choices = [
    ("posters", _labels['columns'][0]),
    ("banners", _labels['columns'][2]),
    ("backdrops", _labels['columns'][1]),
    ("logos", _labels['columns'][4])])
config.plugins.speedy_xtraEvent.srcs = ConfigSelection(default="TMDB", choices = [
    ('TMDB', 'TMDB'),
    ('TVDB', 'TVDB'),
    ('FANART', 'FANART'),
    ('IMDB(poster)', 'IMDB(poster)'),
    ('Bing', 'Bing'),
    ('Google', 'Google')])
config.plugins.speedy_xtraEvent.searchType = ConfigSelection(default="tv", choices = [
    ('tv', 'TV'),
    ('movie', _labels['movie']),
    ('multi', _labels['multi'])])
config.plugins.speedy_xtraEvent.FanartSearchType = ConfigSelection(default="tv", choices = [
    ('tv', 'TV'),
    ('movies', _labels['movie'])])
config.plugins.speedy_xtraEvent.TVDB_Banner_Size = ConfigSelection(default="1", choices = [
    ("1", "758x140"),
    ("2", "379x70"),
    ("4", "190x35"),
    ("920x220", "920 × 220 px")])
config.plugins.speedy_xtraEvent.FANART_Banner_Size = ConfigSelection(default="1", choices = [
    ("1", "1000x185"),
    ("2", "500x92"),
    ("4", "250x46"),
    ("8", "125x23"),
    ("920x220", "920 × 220 px")])
logout(data="speedy_xtra configs end and logfile off or on, false off, true on")
logout(data=str(config.plugins.speedy_xtraEvent.logFiles.value))
if config.plugins.speedy_xtraEvent.logFiles.value == True:
    logstatus = "on"
else:
    logstatus = "off"

# Include controls hidden by a provider, layout or timer selection.
_SETTINGS = """
    showMainMenu posterOutput bannerOutput smart90 styles93 smartNight smartAccent smartFont smartAlpha
    onoff skinSelect skinSelectColor loc searchMOD searchNUMBER timerMod timerHour
    timerClock deletFiles logFiles logoFiles castsFiles searchMANUELnmbr searchMANUELyear
    imgNmbr searchModManuel EMCloc apis tmdbAPI tvdbAPI omdbAPI fanartAPI searchMANUEL_EMC
    searchMANUEL skipSportEvents searchLang translatePlot translatePlotLang
    translateEventName translateEventNameLang tmdb tmdb_backdrop tvdb tvdb_backdrop
    tvdb_banner maze fanart fanart_backdrop fanart_banner bing extra extra2 extra3 poster
    onDemandPosterDownload banner backdrop onDemandBackdropDownload logo
    onDemandLogoDownload info onDemandDownload infoProvider opt_Images cnfg cnfgSel
    TMDBpostersize TVDBpostersize TMDBbackdropsize TMDBlogosize TVDBbackdropsize
    FANART_Poster_Resize FANART_Backdrop_Resize imdb_Poster_size PB srcs searchType
    FanartSearchType TVDB_Banner_Size FANART_Banner_Size
""".split()


def save_settings():
    """Let Enigma2 merge only our registered values into its settings file."""
    section = config.plugins.speedy_xtraEvent
    for name in _SETTINGS:
        element = getattr(section, name)
        element.save_forced = True
        element.save()
    configfile.save()
    _register_main_menu()


pathLoc = _sxe.cache()
pathSpeedyCache = pathLoc
movielist_path = os.path.join(pathLoc, "movielist.txt")
tmdb_api = config.plugins.speedy_xtraEvent.tmdbAPI.value
tvdb_api = config.plugins.speedy_xtraEvent.tvdbAPI.value
fanart_api = config.plugins.speedy_xtraEvent.fanartAPI.value

_sxe.prepare_cache()


class speedy_xtraEvent(Screen, ConfigListScreen):
    logout(data="speedy_xtra class screen")
    def __init__(self, session):
        logout(data="init")
        self.session = session
        Screen.__init__(self, session)

        self.skin = _sxe.layout(_sxe_skins, "speedy_xtraEvent")

        list = []
        ConfigListScreen.__init__(self, list, session=session)

        self._art_stats = _sxe.ImageStats(self, lang)
        self['key_red'] = Label(self._art_stats.text['actions'][0])
        self['key_green'] = Label(_(lng.get(lang, '40')))
        self['key_yellow'] = Label(self._art_stats.text['backup'])
        self['key_blue'] = Label(_(lng.get(lang, '18')))
        self["actions"] = ActionMap(["speedy_xtraEventAction"],
        {
            "left": self.keyLeft,
            "down": self.keyDown,
            "up": self.keyUp,
            "right": self.keyRight,
            "red": self.exit,
            "green": self.search,
            "yellow": self.apiBackupRestoreMenu,
            "blue": self.ms,
            "cancel": self.exit,
            "ok": self.keyOK,
            #"info": self.strg,
            "menu": self.menuS
        },-1)

        self.setTitle("speedy_xtraEvent")
        self['info'] = Label()
        self['testver'] = Label(version)
        self['int_statu'] = Pixmap()
        self._signal = _sxe.NetworkStatus(self)
        self['help'] = StaticText()

        _sxe.async_messages(self, receive=False)
        self.timer = eTimer()
        _sxe.bind_timer(self, self.timer, self.speedy_xtraList)
        self.onLayoutFinish.append(self.speedy_xtraList)
        self.onLayoutFinish.append(self.intCheck)

    def intCheck(self):
        self._signal.start()

    # def getFolderSizeMB(self, folder_path):
        # try:
            # total_size = 0
            # if os.path.isdir(folder_path):
                # for current_path, folders, files in os.walk(folder_path):
                    # for fname in files:
                        # file_path = os.path.join(current_path, fname)
                        # try:
                            # total_size += os.path.getsize(file_path)
                        # except Exception:
                            # pass
            # return "{:.1f}".format(total_size / (1024.0 * 1024.0))
        # except Exception:
            # return "0.0"

    # def strg(self):
        # if config.plugins.speedy_xtraEvent.onoff.value:
            # try:
                # base_path = pathLoc.rstrip('/')
                # folders = [
                    # 'EMC', 'infos', 'infostmdbrated', 'poster',
                    # 'backdrop', 'infosomdb', 'infostmdbstar', 
                    # 'banner', 'infosomdbrated', 'logo', 
                    # 'casts', 'infosomdbsterne', 'mSearch', 'noinfos'
                # ]
                # lines = []
                # for folder_name in folders:
                    # folder_path = os.path.join(base_path, folder_name)
                    # lines.append('{:<16} {} MB'.format(folder_name + ':', self.getFolderSizeMB(folder_path)))
                # self['status'].setText(_(lng.get(lang, '48')))
                # self.session.open(MessageBox, '\n'.join(lines), MessageBox.TYPE_INFO, timeout=0)
            # except Exception as err:
                # with open('/tmp/speedy_xtraEvent.log', 'a+') as f:
                    # f.write('speedy_xtra-info-strg, %s\n' % (err))
        # else:
            # self.exit()

    def keyOK(self):
        logout(data="key ok")
        if self['config'].getCurrent()[1] is _smart.smartFont:
            from .dialogs import TextDesigner
            return self.session.open(TextDesigner,lang)
        if self['config'].getCurrent()[1] is config.plugins.speedy_xtraEvent.loc:

            self.session.openWithCallback(self.pathSelected, LocationBox, text=_('Default Folder'), currDir=config.plugins.speedy_xtraEvent.loc.getValue(), minFree=100)
        if self['config'].getCurrent()[1] is config.plugins.speedy_xtraEvent.cnfgSel:
            self.compressImg()

    def pathSelected(self, res):
        if res and os.path.isabs(res) and os.path.isdir(res):
            config.plugins.speedy_xtraEvent.loc.value = os.path.join(os.path.normpath(res), "")
            _sxe.prepare_cache()
            _sxe.images_changed()
            self.updateFinish()
        logout(data="path selected nichts gemacht")
    # ------------------------------------------------ check new folders ---------------------------
    def pathCheck(self):
        return _sxe.prepare_cache()

    def delay(self):
        logout(data="delay")
        self.timer.start(100, True)

    def speedy_xtraList(self):
        if not getattr(self, "_speedy_mail", None):
            return
        logout(data="speedy_xtraList")
        for x in self["config"].list:
            if len(x) > 1:
                x[1].save()
        words = self._art_stats.text
        list = []
# CONFIGURATION____________________________________________________________________________________________________________

        if config.plugins.speedy_xtraEvent.onoff.value:
            list.append(getConfigListEntry(lng.get(lang, "0"), config.plugins.speedy_xtraEvent.onoff, lng.get(lang, "0")))
            list.append(getConfigListEntry(lng.get(lang, '1'), config.plugins.speedy_xtraEvent.cnfg, _(lng.get(lang, '2'))))
            list.append(getConfigListEntry(words['cleanup'], config.plugins.speedy_xtraEvent.deletFiles, words['cleanup']))
            list.append(getConfigListEntry(words['logging'], config.plugins.speedy_xtraEvent.logFiles, words['logging']))

            list.append(getConfigListEntry(""))
            if config.plugins.speedy_xtraEvent.cnfg.value:
                list.append(getConfigListEntry(lng.get(lang, '3'), config.plugins.speedy_xtraEvent.loc, lng.get(lang, '4')))
                list.append(getConfigListEntry(lng.get(lang, '5'), config.plugins.speedy_xtraEvent.skinSelect, _(lng.get(lang, '19'))))
                if config.plugins.speedy_xtraEvent.skinSelect.value == 'skin_1':
                    list.append(getConfigListEntry("{}".format(lng.get(lang, '69')), config.plugins.speedy_xtraEvent.skinSelectColor, _(lng.get(lang, '19'))))
                for key in ('Accent', 'Font', 'Alpha', 'Night'):
                    list.append(getConfigListEntry((_labels['designer'][0]+'  [OK]') if key=='Font' else _labels['smart'][key], getattr(_smart, 'smart'+key), ''))
                list.append(getConfigListEntry(lng.get(lang, '6'), config.plugins.speedy_xtraEvent.opt_Images, _(lng.get(lang, '7'))))
                if config.plugins.speedy_xtraEvent.opt_Images.value:
                    list.append(getConfigListEntry(lng.get(lang, '7'), config.plugins.speedy_xtraEvent.cnfgSel, _(lng.get(lang, '21'))))
                list.append(getConfigListEntry(lng.get(lang, '22'), config.plugins.speedy_xtraEvent.apis, ''))
                if config.plugins.speedy_xtraEvent.apis.value:
                    list.append(getConfigListEntry("    TMDB API", config.plugins.speedy_xtraEvent.tmdbAPI, _(lng.get(lang, '23'))))
                    list.append(getConfigListEntry("    TVDB API", config.plugins.speedy_xtraEvent.tvdbAPI, _(lng.get(lang, '23'))))
                    list.append(getConfigListEntry("    OMDB API", config.plugins.speedy_xtraEvent.omdbAPI, _(lng.get(lang, '23'))))
                    list.append(getConfigListEntry("    FANART API", config.plugins.speedy_xtraEvent.fanartAPI, _(lng.get(lang, '23'))))
                list.append(getConfigListEntry(""))
                list.append(getConfigListEntry(lng.get(lang, '8'), config.plugins.speedy_xtraEvent.searchMOD, _(lng.get(lang, '24'))))
                list.append(getConfigListEntry(lng.get(lang, '9'), config.plugins.speedy_xtraEvent.searchNUMBER, _(lng.get(lang, '25'))))
                list.append(getConfigListEntry(lng.get(lang, '10'), config.plugins.speedy_xtraEvent.searchLang, _(lng.get(lang, '26'))))

                list.append(getConfigListEntry(lng.get(lang, '11'), config.plugins.speedy_xtraEvent.timerMod, _(lng.get(lang, '27'))))
                if config.plugins.speedy_xtraEvent.timerMod.value:
                    if config.plugins.speedy_xtraEvent.timerMod.value == "Period":
                        list.append(getConfigListEntry(lng.get(lang, '46'), config.plugins.speedy_xtraEvent.timerHour, _(lng.get(lang, '67'))))
                    elif config.plugins.speedy_xtraEvent.timerMod.value == "Clock":
                        list.append(getConfigListEntry(words['clock'], config.plugins.speedy_xtraEvent.timerClock, words['clock']))


                list.append(getConfigListEntry(""))
            list.append(getConfigListEntry(lng.get(lang, '28')))
            list.append(getConfigListEntry(""))
    # skip words
            list.append(getConfigListEntry(self._art_stats.text['skip'], config.plugins.speedy_xtraEvent.skipSportEvents, words['skip']))
    # poster__________________________________________________________________________________________________________________
            list.append(getConfigListEntry(words['columns'][0], config.plugins.speedy_xtraEvent.poster, ''))
            if config.plugins.speedy_xtraEvent.poster.value == True:
                list.append(getConfigListEntry(words['columns'][0]+' (px)', _smart.posterOutput, words['provider_size']))
                list.append(getConfigListEntry('    ' + self._art_stats.text['demand'], config.plugins.speedy_xtraEvent.onDemandPosterDownload, words['on_demand']))
                list.append(getConfigListEntry("    TMDB", config.plugins.speedy_xtraEvent.tmdb, _(" ")))
                if config.plugins.speedy_xtraEvent.tmdb.value:
                    list.append(getConfigListEntry("        TMDB {} {}".format(words['columns'][0], lng.get(lang, '49')), config.plugins.speedy_xtraEvent.TMDBpostersize, _(" ")))
                    list.append(getConfigListEntry("        {}".format(lng.get(lang, '63')), config.plugins.speedy_xtraEvent.searchType, _(" ")))
                list.append(getConfigListEntry("    TVDB", config.plugins.speedy_xtraEvent.tvdb, _(lng.get(lang, '29'))))
                if config.plugins.speedy_xtraEvent.tvdb.value:
                    list.append(getConfigListEntry("        TVDB {} {}".format(words['columns'][0], lng.get(lang, '49')), config.plugins.speedy_xtraEvent.TVDBpostersize, _(" ")))
                list.append(getConfigListEntry("    FANART", config.plugins.speedy_xtraEvent.fanart, _(lng.get(lang, '29'))))
                if config.plugins.speedy_xtraEvent.fanart.value:
                    list.append(getConfigListEntry("        FANART {} {}".format(words['columns'][0], lng.get(lang, '49')), config.plugins.speedy_xtraEvent.FANART_Poster_Resize, _(" ")))
                list.append(getConfigListEntry("    TVmaze", config.plugins.speedy_xtraEvent.maze, _(" ")))
                list.append(getConfigListEntry(""))

            list.append(getConfigListEntry(words['columns'][1], config.plugins.speedy_xtraEvent.backdrop, _(" ")))
            if config.plugins.speedy_xtraEvent.backdrop.value == True:
                list.append(getConfigListEntry('    ' + words['on_demand'], config.plugins.speedy_xtraEvent.onDemandBackdropDownload, words['on_demand']))
                list.append(getConfigListEntry("    TMDB", config.plugins.speedy_xtraEvent.tmdb_backdrop, _(" ")))
                if config.plugins.speedy_xtraEvent.tmdb_backdrop.value:
                    list.append(getConfigListEntry("        TMDB {} {}".format(words['columns'][1], lng.get(lang, '49')), config.plugins.speedy_xtraEvent.TMDBbackdropsize, _(" ")))
                    list.append(getConfigListEntry("        {}".format(lng.get(lang, '63')), config.plugins.speedy_xtraEvent.searchType, _(" ")))
                list.append(getConfigListEntry("    TVDB", config.plugins.speedy_xtraEvent.tvdb_backdrop, _(" ")))
                if config.plugins.speedy_xtraEvent.tvdb_backdrop.value:
                    list.append(getConfigListEntry("        TVDB {} {}".format(words['columns'][1], lng.get(lang, '49')), config.plugins.speedy_xtraEvent.TVDBbackdropsize, _(" ")))
                list.append(getConfigListEntry("    FANART", config.plugins.speedy_xtraEvent.fanart_backdrop, _(" ")))
                if config.plugins.speedy_xtraEvent.fanart_backdrop.value:
                    list.append(getConfigListEntry("        FANART {} {}".format(words['columns'][1], lng.get(lang, '49')), config.plugins.speedy_xtraEvent.FANART_Backdrop_Resize, _(" ")))
                list.append(getConfigListEntry("    EXTRA (tvmovie.de)", config.plugins.speedy_xtraEvent.extra, _(lng.get(lang, '30'))))
                list.append(getConfigListEntry("    EXTRA-2 (Bing/Google)", config.plugins.speedy_xtraEvent.extra2, _(lng.get(lang, '31'))))
                list.append(getConfigListEntry(""))

            list.append(getConfigListEntry(words['columns'][4], config.plugins.speedy_xtraEvent.logoFiles, _(" ")))
            if config.plugins.speedy_xtraEvent.logoFiles.value:
                list.append(getConfigListEntry('    ' + words['on_demand'], config.plugins.speedy_xtraEvent.onDemandLogoDownload, words['on_demand']))
                list.append(getConfigListEntry("    TMDB {} {}".format(words['columns'][4], lng.get(lang, '49')), config.plugins.speedy_xtraEvent.TMDBlogosize, _(" ")))
                list.append(getConfigListEntry("    {}".format(lng.get(lang, '63')), config.plugins.speedy_xtraEvent.searchType, _(" ")))
                list.append(getConfigListEntry(""))

            list.append(getConfigListEntry(words['columns'][2], config.plugins.speedy_xtraEvent.banner, _(" ")))
            if config.plugins.speedy_xtraEvent.banner.value == True:
                list.append(getConfigListEntry(words['columns'][2]+' (px)', _smart.bannerOutput, words['provider_size']))
                list.append(getConfigListEntry("    TVDB", config.plugins.speedy_xtraEvent.tvdb_banner, _(" ")))
                if config.plugins.speedy_xtraEvent.tvdb_banner.value:
                    list.append(getConfigListEntry("        TVDB {} {}".format(words['columns'][2], lng.get(lang, '49')), config.plugins.speedy_xtraEvent.TVDB_Banner_Size, _(" ")))
                list.append(getConfigListEntry("    FANART", config.plugins.speedy_xtraEvent.fanart_banner, _(" ")))
                if config.plugins.speedy_xtraEvent.fanart_banner.value:
                    list.append(getConfigListEntry("        FANART {} {}".format(words['columns'][2], lng.get(lang, '49')), config.plugins.speedy_xtraEvent.FANART_Banner_Size, _(" ")))
                list.append(getConfigListEntry(""))

            list.append(getConfigListEntry(words['columns'][5], config.plugins.speedy_xtraEvent.castsFiles, _(" ")))
            if config.plugins.speedy_xtraEvent.castsFiles.value:
                list.append(getConfigListEntry(""))

            list.append(getConfigListEntry(words['columns'][3], config.plugins.speedy_xtraEvent.info, _(lng.get(lang, '32'))))
            if config.plugins.speedy_xtraEvent.info.value:
                list.append(getConfigListEntry('    ' + lng.get(lang, '14a'), config.plugins.speedy_xtraEvent.infoProvider, lng.get(lang, '14a')))
                list.append(getConfigListEntry('    ' + words['on_demand'], config.plugins.speedy_xtraEvent.onDemandDownload, words['on_demand']))
                list.append(getConfigListEntry('    ' + words['plot'], config.plugins.speedy_xtraEvent.translatePlot, words['plot']))
                if config.plugins.speedy_xtraEvent.translatePlot.value:
                    list.append(getConfigListEntry('        ' + words['plot_lang'], config.plugins.speedy_xtraEvent.translatePlotLang, words['plot_lang']))
    # elcinema_____________________________________________________________________________________________________________
            list.append(getConfigListEntry("EXTRA-3 (elcinema.com)", config.plugins.speedy_xtraEvent.extra3, _(lng.get(lang, '64'))))
            list.append(getConfigListEntry(""))
            list.append(getConfigListEntry(words['title'], config.plugins.speedy_xtraEvent.translateEventName, words['title']))
            if config.plugins.speedy_xtraEvent.translateEventName.value:
                list.append(getConfigListEntry('    ' + words['title_lang'], config.plugins.speedy_xtraEvent.translateEventNameLang, words['title_lang']))
            list.append(getConfigListEntry(""))
        else:
            list.append(getConfigListEntry(lng.get(lang, "0"), config.plugins.speedy_xtraEvent.onoff, lng.get(lang, "0")))



        list.insert(1, getConfigListEntry(words['main_menu'], _smart.showMainMenu, words['main_menu_help']))
        self["config"].list = list
        self["config"].l.setList(list)
        self.help()

    def keyLeft(self):
        ConfigListScreen.keyLeft(self)
        self.delay()

    def keyRight(self):
        ConfigListScreen.keyRight(self)
        self.delay()

    def keyDown(self):
        self["config"].instance.moveSelection(self["config"].instance.moveDown)
        self.delay()

    def keyUp(self):
        self["config"].instance.moveSelection(self["config"].instance.moveUp)
        self.delay()

    def pageUp(self):
        self["config"].instance.moveSelection(self["config"].instance.pageDown)
        self.delay()

    def pageDown(self):
        self["config"].instance.moveSelection(self["config"].instance.pageUp)
        self.delay()

    def help(self):
        cur = self["config"].getCurrent()
        self["help"].text = cur[2] if cur and len(cur) > 2 else ""

    def menuS(self):
        logout(data="------------------ def menuS")
        if config.plugins.speedy_xtraEvent.onoff.value:
            list = [(_(lng.get(lang, '50')), self.brokenImageRemove), (_(lng.get(lang, '73')), self.removeImagesAll),\
            (_(lng.get(lang, "75")), self.update), (_(lng.get(lang, '35')), self.exit)]
            from .dialogs import SmartCenter
            list.insert(0, (_labels['smart']['center'], lambda: self.session.open(SmartCenter, _labels)))
            stats = self._art_stats
            if stats.pages[1][0]:
                list.insert(0, (stats.text['art_total' if stats.detail else 'art_details'], stats.toggle))
            self.session.openWithCallback(self.menuCallback, ChoiceBox, title=_('speedy_xtraEvent...'), list=list)
        else:
            self.exit()

    def update(self):
        from .update_ui import SpeedyUpdate
        self.session.open(SpeedyUpdate, lang)

    def updateFinish(self):
        logout(data="------------------ def updateFinish")
        logout(data="------------------ def updateFinish configfile save")
        save_settings()
        logout(data="------------------ def updateFinish configfile save ende")
        self.session.openWithCallback(self.restarte2Confirm, MessageBox, _(lng.get(lang, '70')), MessageBox.TYPE_YESNO)

    def restarte2Confirm(self, answer):
        logout(data="------------------ def restart2Confirm")
        if answer:
            self.session.open(TryQuitMainloop, 3)

    def restarte2(self, answer=None):
        logout(data="------------------ def restart2")
        self.exit()

    def apiBackupRestoreMenu(self):
        logout(data='apiBackupRestoreMenu')
        choices = [
            (self._art_stats.text['backup'], 'backup'),
            (self._art_stats.text['restore_keys'], 'restore')
        ]
        self.session.openWithCallback(self.apiBackupRestoreMenuCallback, ChoiceBox, title='API', list=choices)

    def apiBackupRestoreMenuCallback(self, choice=None):
        logout(data='apiBackupRestoreMenuCallback')
        if not choice:
            return
        action = choice[1]
        if action == 'backup':
            self.backupApiKeys()
        elif action == 'restore':
            self.restoreApiKeys()

    def backupApiKeys(self):
        logout(data='backupApiKeys')
        try:
            if not os.path.exists(API_BACKUP_DIR):
                os.makedirs(API_BACKUP_DIR)

            data = {}
            key_map = {
                'tmdb': config.plugins.speedy_xtraEvent.tmdbAPI.value,
                'tvdb': config.plugins.speedy_xtraEvent.tvdbAPI.value,
                'omdb': config.plugins.speedy_xtraEvent.omdbAPI.value,
                'fanart': config.plugins.speedy_xtraEvent.fanartAPI.value
            }
            for name, value in key_map.items():
                value = (value or '').strip()
                if value:
                    data[name] = value

            with open(API_BACKUP_FILE, 'w') as handle:
                json.dump(data, handle, indent=2, sort_keys=True)

            if data:
                msg = self._art_stats.text['saved_keys'] + '\n' + '{}\n{}'.format(', '.join(sorted(data.keys())).upper(), API_BACKUP_FILE)
            else:
                msg = self._art_stats.text['no_keys'] + '\n' + '{}'.format(API_BACKUP_FILE)
            self.session.open(MessageBox, msg, MessageBox.TYPE_INFO, timeout=8)
        except Exception as err:
            self.session.open(MessageBox, self._art_stats.text['backup_error'] + '\n' + '{}'.format(str(err)), MessageBox.TYPE_ERROR, timeout=10)

    def restoreApiKeys(self):
        logout(data='restoreApiKeys')
        try:
            if not os.path.exists(API_BACKUP_FILE):
                self.session.open(MessageBox, self._art_stats.text['no_keys'], MessageBox.TYPE_INFO, timeout=8)
                return

            with open(API_BACKUP_FILE, 'r') as handle:
                raw = handle.read().strip()

            if not raw:
                self.session.open(MessageBox, self._art_stats.text['no_keys'], MessageBox.TYPE_INFO, timeout=8)
                return

            data = json.loads(raw)
            if not isinstance(data, dict) or not data:
                self.session.open(MessageBox, self._art_stats.text['no_keys'], MessageBox.TYPE_INFO, timeout=8)
                return

            restored = []
            mapping = {
                'tmdb': config.plugins.speedy_xtraEvent.tmdbAPI,
                'tvdb': config.plugins.speedy_xtraEvent.tvdbAPI,
                'omdb': config.plugins.speedy_xtraEvent.omdbAPI,
                'fanart': config.plugins.speedy_xtraEvent.fanartAPI
            }
            for name, cfg in mapping.items():
                value = data.get(name, '')
                if value:
                    cfg.value = value
                    cfg.save()
                    restored.append(name.upper())

            save_settings()
            self.speedy_xtraList()

            if restored:
                msg = self._art_stats.text['loaded_keys'] + '\n' + '{}'.format(', '.join(restored))
            else:
                msg = self._art_stats.text['no_keys']
            self.session.open(MessageBox, msg, MessageBox.TYPE_INFO, timeout=8)
        except Exception as err:
            self.session.open(MessageBox, self._art_stats.text['restore_error'] + '\n' + '{}'.format(str(err)), MessageBox.TYPE_ERROR, timeout=10)

    def removeImagesAll(self):
        _sxe.request_cleanup(self, pathLoc)

    def compressImg(self):
        if not _sxe.storage_ready(pathLoc):
            return
        category = _smart.cnfgSel.value
        size = output_size(_smart,category)
        def work():
            import tempfile
            folder = os.path.join(pathLoc,category)
            count = old = new = 0
            with os.scandir(folder) as entries:
                for entry in entries:
                    if not entry.name.lower().endswith(('.jpg','.jpeg')):
                        continue
                    path = entry.path
                    tmp = None
                    try:
                        before = _sxe.signature(path)
                        if not before or _sxe.protected(path):
                            continue
                        length = os.stat(path).st_size
                        with Image.open(path) as image:
                            if image.width*image.height>8400000 or max(image.size)>8192:
                                continue
                            out = fit_artwork(image,size) if size else image.convert("RGB")
                            with tempfile.NamedTemporaryFile(dir=folder,prefix='.sxe-',delete=False) as handle:
                                tmp = handle.name
                                out.save(handle,'JPEG',optimize=True,quality=80)
                        if (not size and os.stat(tmp).st_size>=length):
                            continue
                        if _sxe.replace_picture(path,tmp,before):
                            old += length
                            new += os.stat(path).st_size
                            count += 1
                    except Exception:
                        continue
                    finally:
                        if tmp:
                            try:
                                os.unlink(tmp)
                            except OSError:
                                pass
            return '%d   %d KB → %d KB' % (count,old//1024,new//1024)
        def done(result):
            if getattr(self,'_speedy_mail',None):
                self['info'].setText(result or '—')
        _sxe.defer(self,work,done)

    def brokenImageRemove(self):
        _sxe.request_cleanup(self, pathLoc, ('poster', 'banner', 'backdrop', 'logo'), broken=True)

    def menuCallback(self, ret = None):
        logout(data="------------------ def menuCallback")
        if ret and callable(ret[1]):
            ret[1]()

    def search(self):
        logout(data="------------------ def search")
        if config.plugins.speedy_xtraEvent.onoff.value:
            if pathLoc != "":
                from . import speedy_xtraEventDownload as download
                if config.plugins.speedy_xtraEvent.searchMOD.value == lng.get(lang, '14'):
                    self.session.open(download.speedy_xtraEventDownloads)
                if config.plugins.speedy_xtraEvent.searchMOD.value == lng.get(lang, '13'):
                    self.session.open(speedy_xtraEventBouquets)
                elif config.plugins.speedy_xtraEvent.searchMOD.value == lng.get(lang, '14a'):
                    self.session.open(speedy_xtraEventBouquets)
            else:
                self.session.open(MessageBox, _(lng.get(lang, '4')), MessageBox.TYPE_INFO, timeout = 10)
                self.session.open(speedy_xtraEventBouquets)
        else:
            self.exit()

    def ms(self):
        if config.plugins.speedy_xtraEvent.onoff.value:
            if pathLoc != "":
                self.session.open(speedy_xtraEventManualSearch)
            else:
                self.session.open(MessageBox, _(lng.get(lang, '4')), MessageBox.TYPE_INFO, timeout = 10)
        else:
            self.exit()

    def exit(self):
        from .plugin import schedule
        save_settings()
        _sxe.reload_module(_sxe_skins)
        if not schedule.once:
            schedule.arm()
        self.close()


class speedy_xtraEventManualSearch(Screen, ConfigListScreen):
    logout(data="---------------- def manuelSearchScreen")
    logout(data=str(version))

    def __init__(self, session):
        logout(data="init")
        Screen.__init__(self, session)
        self.skin = _sxe.layout(_sxe_skins, "speedy_xtraEventManualSearch")

        self.title = ""
        self.raw_title = ""
        self.year = ""
        self.evnt = ""

        list = []
        ConfigListScreen.__init__(self, list, session=session)
        self.setTitle(_(lng.get(lang, '18')))

        self["key_red"] = StaticText(_sxe.captions(lang)['movies'])
        self["key_green"] = StaticText(_(lng.get(lang, '40')))
        self["key_yellow"] = StaticText(_(lng.get(lang, '65')))
        self["key_blue"] = StaticText(_sxe.captions(lang)['keyboard'])
        self["actions"] = ActionMap(["speedy_xtraEventAction"],
            {
                "left": self.keyLeft,
                "right": self.keyRight,
                "cancel": self.stop,
                "red": self.check_movielist,
                "ok": self.keyOK,
                "green": self.mnlSrch,
                "yellow": self.append,
                "blue": self.vk
            }, -2)
        self['status'] = Label()
        self['info'] = Label()
        self['Picture'] = Pixmap()
        self['Picture2'] = Pixmap()
        self._placeholder = _sxe.placeholder()
        self['int_statu'] = Pixmap()
        self['percent'] = Label('0 %')
        self['progress'] = ProgressBar()
        self['progress'].setRange((0, 100))
        self.safeSetProgress(0)

        testver = version
        self.testver = testver
        self._words = _sxe.captions(lang)
        self["testver"] = Label(version)
        self.isClosing = False
        _sxe.async_messages(self)
        self.timer = eTimer()
        _sxe.bind_timer(self, self.timer, self.msList)
        _sxe.bind_timer(self, self.timer, self.picShow)
        self.onLayoutFinish.append(self.msList)
        self.onLayoutFinish.append(self.intCheck)

        self.check_movielist()

    def safeSetStatus(self, text):
        if _sxe.threading.current_thread() is not _sxe.MAIN_THREAD:
            _sxe.send_ui(self, "safeSetStatus", text)
            return
        try:
            if getattr(self, "isClosing", True):
                return
            if "status" in self:
                self["status"].setText(_sxe.masked(text))
        except Exception as err:
            logout(data="safeSetStatus error={}".format(str(err)))

    def safeSetInfo(self, text):
        if _sxe.threading.current_thread() is not _sxe.MAIN_THREAD:
            _sxe.send_ui(self, "safeSetInfo", text)
            return
        try:
            if getattr(self, "isClosing", True):
                return
            if "info" in self:
                self["info"].setText(text)
        except Exception as err:
            logout(data="safeSetInfo error={}".format(str(err)))

    def safeSetProgress(self, value):
        if _sxe.threading.current_thread() is not _sxe.MAIN_THREAD:
            _sxe.send_ui(self, "safeSetProgress", value)
            return
        try:
            if getattr(self, "isClosing", True):
                return
            if "progress" in self:
                self["progress"].setValue(value)
                self["percent"].setText("%d %%" % value)
        except Exception as err:
            logout(data="safeSetProgress error={}".format(str(err)))

    def manual_file_title(self):
        return _sxe.event_title(getattr(self, "raw_title", "") or self.title)

    def get_manual_search_title(self):
        try:
            base_title = safe_str(self.title)
            cleaned_title = clean_search_title(base_title)
            logout(data="manual search title raw={}".format(base_title))
            logout(data="manual search title cleaned={}".format(cleaned_title))
            return cleaned_title or base_title
        except Exception as err:
            logout(data="get_manual_search_title error={}".format(str(err)))
            return safe_str(self.title)

    def get_manual_display_title(self):
        try:
            cleaned_title = self.get_manual_search_title()
            return cleaned_title
        except Exception as err:
            logout(data="get_manual_display_title error={}".format(str(err)))
            return safe_str(self.title)

    def check_movielist(self):
        _sxe._reads.submit((self._scan_movies, {}))

    @staticmethod
    def _scan_movies():
        if not _sxe.storage_ready(pathLoc):
            return
        logout(data="------------------ def check_movieList")
        try:
            movie_dir = config.plugins.speedy_xtraEvent.EMCloc.value
            mlst = os.listdir(movie_dir) if movie_dir and os.path.isdir(movie_dir) else []
            #logout(data="existing movie folder files")
            #logout(data=str(mlst))

            if not mlst:
                return

            movieList = [
                x for x in mlst
                if x.lower().endswith(".mp4") or x.lower().endswith(".mkv") or x.lower().endswith(".avi")
            ]
            #logout(data="filtered movie containers")
            #logout(data=str(movieList))

            file_path = movielist_path
            if isfile(file_path):
                remove(file_path)

            seen_titles = set()

            with open(file_path, 'a') as file:
                for movie in movieList:
                    movie_name = clean_movie_filename(movie)
                    if not _sxe.usable_title(movie_name):continue
                    logout(data="raw movie filename={}".format(movie))
                    logout(data="cleaned movie title={}".format(movie_name))

                    if not movie_name:
                        continue

                    if movie_name.lower() == "instant record":
                        continue

                    if movie_name in seen_titles:
                        continue
                    seen_titles.add(movie_name)

                    legacy_name = clean_movie_filename(movie,legacy=True)
                    poster_path = _sxe.cache_path(os.path.join(pathSpeedyCache,"EMC"),movie_name,"-poster.jpg",legacy_name,reserve=True)
                    backdrop_path = _sxe.cache_path(os.path.join(pathSpeedyCache,"EMC"),movie_name,"-backdrop.jpg",legacy_name,reserve=True)
                    info_path = _sxe.cache_path(os.path.join(pathSpeedyCache,"EMC"),movie_name,"-info.json",legacy_name,reserve=True)

                    poster_src_path = _sxe.lookup_file(os.path.join(pathSpeedyCache, "poster"), movie_name, ".jpg")
                    backdrop_src_path = _sxe.lookup_file(os.path.join(pathSpeedyCache, "backdrop"), movie_name, ".jpg")
                    info_src_path = _sxe.lookup_file(os.path.join(pathSpeedyCache, "infos"), movie_name, ".json")

                    if not os.path.lexists(poster_path):
                        if os.path.exists(poster_src_path):
                            _sxe.copy_new(poster_src_path, poster_path)
                            if os.path.exists(backdrop_src_path) and not os.path.lexists(backdrop_path):
                                _sxe.copy_new(backdrop_src_path, backdrop_path)
                            if os.path.exists(info_src_path) and not os.path.lexists(info_path):
                                _sxe.copy_new(info_src_path, info_path)
                        else:
                            file.write(movie_name + '\n')

        except Exception as err:
            logout(data="check_movielist error={}".format(str(err)))
            pass

    def stop(self):
        logout(data="------------------ def stop")
        save_settings()
        self.isClosing = True
        self.close()

    def intCheck(self):
        logout(data="------------------ def intCheck")
        self["testver"].setText("%s " % (self.testver))
        _sxe.check_connection(self, lng.get(lang, '68'))

    def keyOK(self):
        logout(data="------------------ def keyOK")
        if self['config'].getCurrent()[1] is config.plugins.speedy_xtraEvent.EMCloc:
            self.session.openWithCallback(self.pathSelected, LocationBox, text=_('Default Folder'), currDir=config.plugins.speedy_xtraEvent.EMCloc.getValue(), minFree=100)

    def pathSelected(self, res):
        logout(data="------------------ def pathSelected")
        if res is not None:
            config.plugins.speedy_xtraEvent.EMCloc.value = res
            pathLoc = config.plugins.speedy_xtraEvent.EMCloc.value
        return

    def delay(self):
        logout(data="------------------ def delay")
        self.timer.start(100, True)

    def msList(self):
        if not getattr(self, "_speedy_mail", None):
            return
        logout(data="------------------ def msList")
        if self["Picture2"].instance is None:
            return
        self["Picture2"].instance.setPixmapFromFile(self._placeholder)
        self["Picture2"].instance.setScale(1)
        self["Picture"].hide()
        self["Picture2"].show()
        for x in self["config"].list:
            if len(x) > 1:
                x[1].save()
        list = []
        list.append(getConfigListEntry(_(lng.get(lang, '59')), config.plugins.speedy_xtraEvent.searchModManuel))
        list.append(getConfigListEntry(_(lng.get(lang, '57')), config.plugins.speedy_xtraEvent.searchMANUELnmbr))
        if config.plugins.speedy_xtraEvent.searchModManuel.value == lng.get(lang, '17'):
            list.append(getConfigListEntry(_(lng.get(lang, '60')), config.plugins.speedy_xtraEvent.EMCloc))
        list.append(getConfigListEntry(self._words['year'], config.plugins.speedy_xtraEvent.searchMANUELyear))
        list.append(getConfigListEntry(_(lng.get(lang, '10')), config.plugins.speedy_xtraEvent.searchLang))
        list.append(getConfigListEntry(_(lng.get(lang, '61')), config.plugins.speedy_xtraEvent.PB))
        list.append(getConfigListEntry(_(lng.get(lang, '62')), config.plugins.speedy_xtraEvent.srcs))
        cfg = config.plugins.speedy_xtraEvent
        source = cfg.srcs.value
        kind = cfg.PB.value
        if source == "TMDB" and kind != "banners":
            list.append(getConfigListEntry(lng.get(lang, '63'), cfg.searchType))
        if source == "FANART":
            list.append(getConfigListEntry(lng.get(lang, '63'), cfg.FanartSearchType))
        sizes = {
            "posters": {"TMDB":cfg.TMDBpostersize, "TVDB":cfg.TVDBpostersize,
                        "FANART":cfg.FANART_Poster_Resize, "IMDB(poster)":cfg.imdb_Poster_size,
                        "Bing":cfg.posterOutput, "Google":cfg.posterOutput},
            "banners": {"TVDB":cfg.TVDB_Banner_Size, "FANART":cfg.FANART_Banner_Size,
                        "Bing":cfg.bannerOutput, "Google":cfg.bannerOutput},
            "backdrops": {"TMDB":cfg.TMDBbackdropsize, "TVDB":cfg.TVDBbackdropsize,
                          "FANART":cfg.FANART_Backdrop_Resize},
            "logos": {"TMDB":cfg.TMDBlogosize}
        }
        size = sizes.get(kind, {}).get(source)
        if size is not None:
            list.append(getConfigListEntry(lng.get(lang, '49'), size))
        elif kind == "banners":
            list.append(getConfigListEntry(self._words['banner_sources']))
        list.append(getConfigListEntry(""))
        list.append(getConfigListEntry(_(lng.get(lang, '58')), config.plugins.speedy_xtraEvent.imgNmbr))
        list.append(getConfigListEntry(""))
        self["config"].list = list
        self["config"].l.setList(list)

    def keyLeft(self):
        ConfigListScreen.keyLeft(self)
        if self['config'].getCurrent()[0] == lng.get(lang, '57'):
            self.curEpg()
        self.delay()

    def keyRight(self):
        ConfigListScreen.keyRight(self)
        if self['config'].getCurrent()[0] == lng.get(lang, '57'):
            self.curEpg()
        self.delay()

    def curEpg(self):
        logout(data="------------------ def curEpg")
        if config.plugins.speedy_xtraEvent.searchModManuel.value == lng.get(lang, '16'):
            try:
                events = ""
                ref = self.session.nav.getCurrentlyPlayingServiceReference().toString()
                events = epgcache.lookupEvent(['IBDCTSERNX', (ref, 1, -1, -1)])
                if events:
                    n = config.plugins.speedy_xtraEvent.searchMANUELnmbr.value
                    self.evnt = events[int(n)][4]
                    self.vkEdit("")
            except:
                pass
        if config.plugins.speedy_xtraEvent.searchModManuel.value == lng.get(lang, '17'):
            self.movieList()

    def movieList(self):
        logout(data="------------------ def movieList")
        try:
            movie_dir = config.plugins.speedy_xtraEvent.EMCloc.value
            logout(data="movieList dir={}".format(str(movie_dir)))

            if not movie_dir or not os.path.isdir(movie_dir):
                logout(data="movieList invalid dir")
                return

            mlst = os.listdir(movie_dir)
            logout(data=str(mlst))

            if not mlst:
                return

            movie_files = [
                x for x in mlst
                if x.lower().endswith(".mp4") or x.lower().endswith(".mkv") or x.lower().endswith(".avi")
            ]

            cleaned_movies = []
            seen_titles = set()

            for x in movie_files:
                cleaned = clean_movie_filename(x)
                if cleaned and cleaned not in seen_titles:
                    cleaned_movies.append(cleaned)
                    seen_titles.add(cleaned)

            logout(data="cleaned movielist")
            logout(data=str(cleaned_movies))

            if cleaned_movies:
                n = int(config.plugins.speedy_xtraEvent.searchMANUELnmbr.value)
                if 0 <= n < len(cleaned_movies):
                    self.evnt = cleaned_movies[n]
                    self.vkEdit("")
        except Exception as err:
            logout(data="movieList error={}".format(str(err)))
            pass

    def vk(self):
        logout(data="------------------ def vk")
        self.session.openWithCallback(self.vkEdit, VirtualKeyBoard, title=lng.get(lang, '39'), text=self.evnt)

    def vkEdit(self, text=None):
        logout(data="------------------ def vkEdit")
        try:
            if text:
                config.plugins.speedy_xtraEvent.searchMANUEL = ConfigText(default="{}".format(text), visible_width=100, fixed_size=False)
                config.plugins.speedy_xtraEvent.searchMANUEL_EMC = ConfigText(default="{}".format(text), visible_width=100, fixed_size=False)

                if config.plugins.speedy_xtraEvent.searchModManuel.value == lng.get(lang, '16'):
                    raw_title = config.plugins.speedy_xtraEvent.searchMANUEL.value
                else:
                    raw_title = config.plugins.speedy_xtraEvent.searchMANUEL_EMC.value
                    raw_title = clean_movie_filename(raw_title) or raw_title.strip()
            else:
                config.plugins.speedy_xtraEvent.searchMANUEL = ConfigText(default="{}".format(self.evnt), visible_width=100, fixed_size=False)
                config.plugins.speedy_xtraEvent.searchMANUEL_EMC = ConfigText(default="{}".format(self.evnt), visible_width=100, fixed_size=False)

                if config.plugins.speedy_xtraEvent.searchModManuel.value == lng.get(lang, '16'):
                    raw_title = config.plugins.speedy_xtraEvent.searchMANUEL.value
                else:
                    raw_title = config.plugins.speedy_xtraEvent.searchMANUEL_EMC.value
                    raw_title = clean_movie_filename(raw_title) or raw_title.strip()

            self.raw_title = safe_str(raw_title)
            self.title = clean_search_title(self.raw_title)

            logout(data="vkEdit raw title={}".format(str(self.raw_title)))
            logout(data="vkEdit cleaned title={}".format(str(self.title)))

            self['status'].setText(self._words['search'] + '  ' + str(self.title))
        except Exception as err:
            logout(data="vkEdit error={}".format(str(err)))
            self.raw_title = safe_str(text or self.evnt)
            self.title = clean_search_title(self.raw_title)
            self['status'].setText(self._words['search'] + '  ' + str(self.title))

    def mnlSrch(self):
        if not _sxe.storage_ready(pathLoc):
            return
        logout(data="------------------ def mnlSrch")
        try:
            self.title = self.get_manual_search_title()
            import tempfile
            if not _sxe.usable_title(self.manual_file_title()):return
            parent = _sxe.checked(os.path.join(pathLoc,"mSearch"))
            scratch = tempfile.TemporaryDirectory(prefix=".search-",dir=parent)
            self._manual_scratch = scratch
            self.path = ""
            start_new_thread(self.manual_artwork,(scratch,))
        except (OSError,ValueError,RuntimeError):
            self.safeSetStatus(self._words["messages"][2])

    def manual_artwork(self, scratch=None):
        self.safeSetStatus(self._words["messages"][0])
        self.safeSetProgress(0)
        try:
            cfg = config.plugins.speedy_xtraEvent
            source = cfg.srcs.value.lower()
            label = cfg.PB.value
            category = label[:-1]
            title = self.get_manual_search_title()
            kind = cfg.searchType.value
            if source == "fanart":
                kind = "movie" if cfg.FanartSearchType.value == "movies" else "tv"
            if source == "tvdb":
                kind = "tv"
            if category == "banner" and source not in ("tvdb","fanart","bing","google"):
                self.safeSetStatus(self._words["banner_sources"])
                return
            if category == "logo" and source != "tmdb":
                self.safeSetStatus(self._words["logo_only"])
                return
            year = cfg.searchMANUELyear.value or epg_year(self.manual_file_title())
            names = _sxe.cache_names(self.manual_file_title(),title,root=pathLoc,reserve=True)
            if not names:return
            ids = next((v for v in (artwork_identity(pathLoc,k) for k in names) if v),{})
            search = ArtworkSearch(requests.get, cfg, title, year, ids, kind)
            if source in ("bing", "google"):
                choices = list(search.web(category, (source,)))
            elif source == "imdb(poster)" and category == "poster":
                label = "poster"
                choices = list(self.imdb_options(search)) if not search.blocked else []
            else:
                choices = search.candidates(category, (source,))
            downloaded = 0
            for provider, url in choices:
                name = "{}-{}-{}.{}".format(names[0], label,
                                             downloaded + 1, "png" if category == "logo" else "jpg")
                path = os.path.join(scratch.name if scratch else os.path.join(pathLoc,"mSearch"),name)
                if save_artwork(requests.get, url, _sxe.checked(path), artwork_scale(search, provider, category)):
                    downloaded += 1
                    self.prgrs(downloaded, len(choices))
                    if label == "poster":
                        break
            if not downloaded:
                self.safeSetStatus(self._words["no_result"])
            else:
                cfg.imgNmbr.value = 1
                self.prgrs(downloaded, downloaded)
        except Exception as error:
            _sxe.diagnose("manual artwork " + type(error).__name__)
            self.safeSetStatus(self._words["messages"][2])

    def imdb_options(self, search):
        ident = search.ids.get("imdb_id")
        urls = ["https://www.imdb.com/title/" + ident + "/"] if ident else [
            "https://www.imdb.com/find/?s=tt&q=" + requests.utils.quote((name + " " + search.year).strip())
            for name in search.names]
        for url in urls:
            try:
                page = provider_request(requests.get,url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "de,en;q=0.8"}, timeout=(5, 10))
                for image in re.findall(r'src="(https://m.media-amazon.com/images/[^"]+)"', page.text):
                    size = 342 if output_size(config.plugins.speedy_xtraEvent,"poster","imdb") else config.plugins.speedy_xtraEvent.imdb_Poster_size.value
                    yield "imdb", image.split("._V1_")[0] + "._V1_UX{}_AL_.jpg".format(size) if "._V1_" in image else image
                    break
            except requests.RequestException:
                continue

    def picShow(self):
        if not getattr(self, "_speedy_mail", None):
            return
        logout(data="------------------ def picShow")
        try:
            self.iNmbr = config.plugins.speedy_xtraEvent.imgNmbr.value
            kind = config.plugins.speedy_xtraEvent.PB.value
            number = self.iNmbr
            if kind == "posters" and config.plugins.speedy_xtraEvent.srcs.value == "IMDB(poster)":
                kind, number = "poster", 1
            suffix = "-{}-{}.{}".format(kind, number, "png" if kind == "logos" else "jpg")
            scratch=getattr(self,"_manual_scratch",None)
            directory=scratch.name if scratch else os.path.join(pathLoc,"mSearch")
            self.path = _sxe.checked(_sxe.cache_path(directory,self.manual_file_title(),suffix,root=pathLoc))
            _sxe.preview(self, config.plugins.speedy_xtraEvent.PB.value, self.path, True)

        except Exception as err:
            logout(data="picShow error={}".format(str(err)))
            pass

    def append(self):
        if not _sxe.storage_ready(pathLoc):
            return
        logout(data="------------------ def append")
        try:
            clean_title = self.get_manual_search_title()
            self.title = clean_title

            logout(data="------------------ def append cleaned title")
            logout(data=str(clean_title))

            target_title = self.manual_file_title()
            if config.plugins.speedy_xtraEvent.searchModManuel.value == lng.get(lang, '16'):
                target_title = target_title or clean_title

            # EMC/manual movie mode:
            # find the best matching movie title from EMCloc instead of using searchMANUELnmbr index
            if config.plugins.speedy_xtraEvent.searchModManuel.value != lng.get(lang, '16'):
                try:
                    movie_dir = config.plugins.speedy_xtraEvent.EMCloc.value
                    logout(data="append emc movie dir={}".format(str(movie_dir)))

                    best_match = ""

                    if movie_dir and os.path.isdir(movie_dir):
                        movie_files = os.listdir(movie_dir)

                        cleaned_movies = []
                        for fname in movie_files:
                            if fname.lower().endswith(".mp4") or fname.lower().endswith(".mkv") or fname.lower().endswith(".avi"):
                                cleaned = clean_movie_filename(fname)
                                if cleaned:
                                    cleaned_movies.append(cleaned)

                        logout(data="append emc cleaned movie candidates={}".format(str(cleaned_movies)))

                        # A partial match must never select a different part or remake.
                        wanted = _sxe.cache_title(target_title).casefold()
                        matches = [v for v in cleaned_movies if _sxe.usable_title(v)
                                   and _sxe.cache_title(v).casefold()==wanted]
                        if not matches:
                            matches = [v for v in cleaned_movies if _sxe.usable_title(v)
                                       and re.fullmatch(re.escape(wanted)+r" (?:19|20)[0-9]{2}",_sxe.cache_title(v).casefold())]
                        if len(matches)>1:
                            self.safeSetStatus(self._words["no_result"])
                            return
                        if matches:target_title=matches[0]
                    logout(data="append emc target title={}".format(str(target_title)))

                except Exception as err:
                    logout(data="append emc title detect error={}".format(str(err)))

            if config.plugins.speedy_xtraEvent.PB.value == "posters":
                logout(data="------------------ def append poster")
                if config.plugins.speedy_xtraEvent.searchModManuel.value == lng.get(lang, '16'):
                    target = "{}poster/{}.jpg".format(pathLoc, _sxe.cache_title(target_title))
                else:
                    target = "{}EMC/{}-poster.jpg".format(pathLoc, _sxe.cache_title(target_title))

            elif config.plugins.speedy_xtraEvent.PB.value == "banners":
                target = os.path.join(pathLoc, "banner", _sxe.cache_title(target_title) + ".jpg")

            elif config.plugins.speedy_xtraEvent.PB.value == "backdrops":
                logout(data="------------------ def append backdrop")
                if config.plugins.speedy_xtraEvent.searchModManuel.value == lng.get(lang, '16'):
                    target = "{}backdrop/{}.jpg".format(pathLoc, _sxe.cache_title(target_title))
                else:
                    target = "{}EMC/{}-backdrop.jpg".format(pathLoc, _sxe.cache_title(target_title))

            elif config.plugins.speedy_xtraEvent.PB.value == "logos":
                logout(data="------------------ def append logo")
                target = "{}logo/{}.png".format(pathLoc, _sxe.cache_title(target_title))

            else:
                return

            target = _sxe.cache_path(os.path.dirname(target),target_title,
                        os.path.basename(target)[len(_sxe.cache_title(target_title)):],clean_title,reserve=True)
            import shutil
            logout(data="------------------ def append 10")

            if os.path.exists(self.path):
                if os.path.lexists(target):
                    self['status'].setText(os.path.basename(target))
                    return
                logout(data="------------------ def append 11")
                _sxe.checked(target)
                with open(self.path, "rb") as src, open(target, "xb") as dst:
                    shutil.copyfileobj(src, dst)
                logout(data=str(self.path))
                logout(data=str(target))

                if os.path.exists(target) and not _sxe.protected(target):
                    logout(data="------------------ def append 12")

                    if config.plugins.speedy_xtraEvent.PB.value == "backdrops":
                        if not config.plugins.speedy_xtraEvent.searchModManuel.value == lng.get(lang, '16'):
                            logout(data="------------------ def append 14 resize EMC backdrop")
                            im1 = Image.open(target)
                            im1 = fit_artwork(im1,(640,360))
                            im1.save(target)

                        try:
                            im1 = Image.open(target)
                            im2 = Image.open(_sxe.resource("pic/emc_background.jpg"))
                            mask = Image.new("L", im1.size, 80)
                            im = Image.composite(im1, im2, mask)
                        except:
                            pass

                    elif config.plugins.speedy_xtraEvent.PB.value == "posters":
                        logout(data="------------------ def append 16 resize poster")
                        size = output_size(_smart,"poster",_smart.srcs.value.lower()) or (185,272)
                        with Image.open(target) as im1:
                            if im1.size != size:
                                fitted = fit_artwork(im1,size)
                            else:
                                fitted = None
                        if fitted is not None:
                            fitted.save(target,quality=92)

                    elif config.plugins.speedy_xtraEvent.PB.value == "logos":
                        logout(data="------------------ def append logo saved")
                        pass

        except Exception as err:
            logout(data="append error={}".format(str(err)))
            return

    def prgrs(self, downloaded, n):
        self.safeSetStatus(lng.get(lang, '45') + '  {} / {}'.format(downloaded, n))
        try:
            if n > 0:
                self.safeSetProgress(int(100 * downloaded // n))
            else:
                self.safeSetProgress(0)
        except Exception as err:
            logout(data="prgrs error={}".format(str(err)))

class speedy_xtraEventBouquets(Screen):
    logout(data="speedy_xtraEventBouquets")
    def __init__(self, session):
        self.session = session
        Screen.__init__(self, session)

        self.skin = _sxe.layout(_sxe_skins, "speedy_xtraEventBouquets")

        self['statussearchold'] = Label('')
        sl = []
        try:
            if config.plugins.speedy_xtraEvent.searchMOD.value == lng.get(lang, '13'):
                sl = self.getBouquetList()
            elif config.plugins.speedy_xtraEvent.searchMOD.value == lng.get(lang, '14a'):
                sl = self.getProviderList()
            else:
                pass
            list = []
            for i in sl or []:
                list.append(speedy_xtraSelectionEntryComponent(i[0], 1, 0, 0))
            self["list"] = speedy_xtraSelectionList(list)
        except Exception:
            self["list"] = speedy_xtraSelectionList([])

        self["list"].l.setItemHeight(_sxe.px(42))
        self["actions"] = ActionMap(["speedy_xtraEventAction"],
            {
                "cancel": self.cancel,
                "red": self.bqtinchannelsold,
                "green": self.bqtinchannels,
                "yellow": self["list"].toggleSelection,
                "blue": self["list"].toggleAllSelection,
                "ok": self["list"].toggleSelection
            }, -1)
        self["key_red"] = Label(_sxe.captions(lang)['search'])
        self["key_green"] = Label(_sxe.captions(lang)['save'])
        self["key_yellow"] = Label(_(lng.get(lang, '43')))
        self["key_blue"] = Label(_(lng.get(lang, '44')))
        self.setTitle(_(lng.get(lang, '55')))
        self['status'] = Label()
        self['info'] = Label()

        testver = version
        self.testver = testver
        self._words = _sxe.captions(lang)
        self["testver"] = Label(version)
        self["testver"].setText("%s " % (self.testver))
# mit rot die alte liste nehmen und suchen

    def getBouquetList(self):
        logout(data="getBouquetList")

        self.statussearchold = _sxe.captions(lang)['newlist']
        logout(data="statussearchold text ")

        self['statussearchold'].setText(self.statussearchold)
        self['statussearchold'].show()

        logout(data="statussearchold")
        logout(data=str(self.statussearchold))
        if os.path.exists("{}bqts".format(pathLoc)):
            logout(data="statussearchold new")
            self.statussearchold = _sxe.captions(lang)['oldlist']
            self['statussearchold'].setText(self.statussearchold)
            self['statussearchold'].show()
            logout(data=str(self.statussearchold))
            logout(data="statussearchold ende")




        try:
            bouquets = []
            service_types_tv = '1:7:1:0:0:0:0:0:0:0:(type == 1) || (type == 17) || (type == 22) || (type == 25) || (type == 31) || (type == 134) || (type == 195)'
            serviceHandler = eServiceCenter.getInstance()
            if config.usage.multibouquet.value:
                bouquet_root = eServiceReference('1:7:1:0:0:0:0:0:0:0:FROM BOUQUET "bouquets.tv" ORDER BY bouquet')
                list = serviceHandler.list(bouquet_root)
                if list:
                    while True:
                        s = list.getNext()
                        if not s.valid():
                            break
                        if s.flags & eServiceReference.isDirectory and not s.flags & eServiceReference.isInvisible:
                            info = serviceHandler.info(s)
                            if info:
                                bouquets.append((info.getName(s), s))
                    return bouquets
            else:
                bouquet_root = '%s FROM BOUQUET "userbouquet.favourites.tv" ORDER BY bouquet'%(service_types_tv)
                info = serviceHandler.info(bouquet_root)
                if info:
                    bouquets.append((info.getName(bouquet_root), bouquet_root))
                return bouquets
            return None
        except Exception as err:
            _sxe.log('/tmp/speedy_xtraEvent.log', 'getBouquetList, %s\n' % err)

    def getProviderList(self):
        logout(data="getProviderList")
        try:
            service_types_tv = '1:7:1:0:0:0:0:0:0:0:(type == 1) || (type == 17) || (type == 22) || (type == 25) || (type == 31) || (type == 134) || (type == 195)'
            self.root = eServiceReference('%s FROM PROVIDERS ORDER BY name' % (service_types_tv))
            serviceHandler = eServiceCenter.getInstance()
            services = serviceHandler.list(eServiceReference(self.root))
            providers = services and services.getContent("NS", True)

            plists = []
            for provider in providers:
                plists.append(provider)
            return plists

        except Exception as err:
            _sxe.log('/tmp/speedy_xtraEvent.log', 'getProviderList, %s\n' % err)

    def buqChList(self, bqtNm):
        logout(data="buqChList")
        try:
            channels = []
            serviceHandler = eServiceCenter.getInstance()
            chlist = serviceHandler.list(eServiceReference('1:7:1:0:0:0:0:0:0:0:FROM BOUQUET "bouquets.tv" ORDER BY bouquet'))
            if chlist :
                while True:
                    chh = chlist.getNext()
                    if not chh.valid(): break
                    info = serviceHandler.info(chh)
                    if chh.flags & eServiceReference.isDirectory:
                        info = serviceHandler.info(chh)
                    if info.getName(chh) in bqtNm:
                        chlist = serviceHandler.list(chh)
                        while True:
                            chhh = chlist.getNext()
                            if not chhh.valid(): break
                            channels.append((chhh.toString()))
                # open("/tmp/speedy_xtraEvent/chList", "w").write(str(channels))
                return channels
            return
        except Exception as err:
            _sxe.log('/tmp/speedy_xtraEvent.log', 'chList Bouquet, %s\n' % err)

    def provChList(self, prvNm):
        logout(data="provChList")
        try:
            service_types_tv = '1:7:1:0:0:0:0:0:0:0:(type == 1) || (type == 17) || (type == 22) || (type == 25) || (type == 31) || (type == 134) || (type == 195)'
            channels = []
            serviceHandler = eServiceCenter.getInstance()
            chlist = serviceHandler.list(eServiceReference('%s FROM PROVIDERS ORDER BY name' % (service_types_tv)))
            if chlist :
                while True:
                    chh = chlist.getNext()
                    if not chh.valid(): break
                    info = serviceHandler.info(chh)
                    if chh.flags & eServiceReference.isDirectory:
                        info = serviceHandler.info(chh)
                    if info.getName(chh) in prvNm:
                        chlist = serviceHandler.list(chh)
                        while True:
                            chhh = chlist.getNext()
                            if not chhh.valid(): break
                            channels.append((chhh.toString()))
                # open("/tmp/speedy_xtraEvent/chList", "w").write(str(channels))
                return channels
            return
        except Exception as err:
            _sxe.log('/tmp/speedy_xtraEvent.log', 'chList Bouquet, %s\n' % err)

    def bqtinchannelsold(self):
        path = os.path.join(_sxe.cache(), 'bqts')
        if not os.path.isfile(path) or os.path.islink(path):
            self['statussearchold'].setText(self._words['newlist'])
            return
        choices = [(lng.get(lang, '53'), self.withPluginDownload),
                   (lng.get(lang, '54'), self.withTimerDownload),
                   (lng.get(lang, '35'), None)]
        self.session.openWithCallback(self.menuCallback, ChoiceBox, title=lng.get(lang, '45'), list=choices)

    def bqtinchannels(self):
        import tempfile
        lookup = (self.buqChList if config.plugins.speedy_xtraEvent.searchMOD.value == lng.get(lang, '13')
                  else self.provChList)
        refs = []
        for item in self["list"].list:
            if item[0][3]:
                refs.extend(lookup(item[0][0]) or [])
        if not refs:
            self['statussearchold'].setText(self._words['newlist'])
            return
        # Keep the last working selection until the replacement is complete.
        try:
            folder = _sxe.cache()
            if not _sxe.storage_ready(folder):
                raise OSError('cache unavailable')
            fd, tmp = tempfile.mkstemp(dir=folder, prefix='.bqts-')
            try:
                with os.fdopen(fd, 'w', encoding='utf-8') as stream:
                    for ref in dict.fromkeys(str(ref) for ref in refs):
                        stream.write(ref + '\n')
                os.replace(tmp, os.path.join(folder, 'bqts'))
            finally:
                if os.path.exists(tmp):
                    os.unlink(tmp)
            self.bqtinchannelsold()
        except (OSError, ValueError):
            self.session.open(MessageBox, self._words['art_error'], MessageBox.TYPE_ERROR)

    def withPluginDownload(self):
        logout(data="withPluginDownload")
        from . import speedy_xtraEventDownload as download
        self.session.open(download.speedy_xtraEventDownloads)

    def withTimerDownload(self):
        logout(data="withTimerDownload")
        enabled = config.plugins.speedy_xtraEvent.timerMod.value in ("Period", "Clock")
        question = _sxe.captions(lang)['restart_download' if enabled else 'restart_once']
        self.session.openWithCallback(self.restart, MessageBox, question, MessageBox.TYPE_YESNO, timeout=20)

    def menuCallback(self, ret = None):
        logout(data="menuCallback")
        if ret and callable(ret[1]):
            ret[1]()

    def restart(self, answer):
        logout(data="restart")
        if answer is True:
            save_settings()
            from .plugin import request_download
            try:
                request_download()
            except OSError:
                self.session.open(MessageBox, _sxe.captions(lang)['art_error'], MessageBox.TYPE_ERROR)
                return
            from .plugin import cancel_request
            try:
                self.session.openWithCallback(cancel_request, TryQuitMainloop, 3)
            except Exception:
                cancel_request()
                raise

    def cancel(self):
        logout(data="cancel")
        self.close(self.session, False)


# The updater keeps plugin.py immutable. Add only the optional menu provider;
# the regular plugin-browser and session descriptors remain independent.
def _open_main_menu(session, *args, **kwargs):
    from .plugin import main
    return main(session)


def _main_menu_entries(menuid=None, **kwargs):
    menu = menuid or kwargs.get('menuID') or kwargs.get('menuId')
    if menu != 'mainmenu' or not config.plugins.speedy_xtraEvent.showMainMenu.value:
        return []
    return [('speedy_xtraEvent', _open_main_menu, 'speedy_xtraevent', 50)]


def _register_main_menu():
    try:
        from Components.PluginComponent import plugins
        where = PluginDescriptor.WHERE_MENU
        if any(getattr(item, 'fnc', None) is _main_menu_entries or
               getattr(item, '_speedy_mainmenu', False) is True
               for item in plugins.getPlugins(where)):
            return
        args = dict(name='speedy_xtraEvent', description='Poster, Backdrop, Banner, Info',
                    where=where, fnc=_main_menu_entries)
        try:
            descriptor = PluginDescriptor(internal=True, needsRestart=False, **args)
        except TypeError:
            descriptor = PluginDescriptor(**args)
            descriptor.internal = True
            descriptor.needsRestart = False
        descriptor._speedy_mainmenu = True
        plugins.addPlugin(descriptor)
    except Exception as error:
        # A missing menu API must not prevent the regular plugin from loading.
        _sxe.diagnose('main menu registration: ' + type(error).__name__)


_register_main_menu()
