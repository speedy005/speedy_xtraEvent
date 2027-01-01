# -*- coding: utf-8 -*-
# by digiteng
# v1 07.2020, 11.2021

# <ePixmap pixmap="speedy_xtra/star_b.png" position="560,367" size="200,20" alphatest="blend" zPosition="2" transparent="1" />
# <widget render="speedy_xtraStar" source="session.Event_Now" pixmap="speedy_xtra/star.png" position="560,367" size="200,20" alphatest="blend" transparent="1" zPosition="3" />
from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.Renderer.Renderer import Renderer
from Components.VariableValue import VariableValue
from enigma import eSlider
from Components.config import config
import os
import re
import json

# --------------------------- Logfile -------------------------------

from datetime import datetime
from shutil import copyfile
from os import remove
from os.path import isfile


########################### log file loeschen ##################################

import os
########################### log file loeschen ##################################
dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/EmcStar.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)


# ----------------------------- so muss das commando aussehen , um in den file zu schreiben  ------------------------------
logout(data="start")


try:
    pathLoc = _sxe.base_directory()
    logout(data="start pathloc")
    logout(data=str(pathLoc))
except:
    pathLoc = _sxe.base_directory()

REGEX = re.compile(
        r'([\(\[]).*?([\)\]])|'
        r'(: odc.\d+)|'
        r'(\d+: odc.\d+)|'
        r'(\d+ odc.\d+)|(:)|'
        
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
        r'\d{1,3}(-я|-й|\sс-н).+|'
        r'\sح\s*\d+|'                # Entfernt Episodennummern in arabischen Serien
        r'\sج\s*\d+|'                # Entfernt Staffelangaben in arabischen Serien
        r'\sم\s*\d+|'                # Entfernt weitere Staffelangaben in arabischen Serien
        r'\d+$'                     # Entfernt Zahlen am Ende
        , re.DOTALL)

class speedy_xtraStarEmc(_sxe.RenderJobs, VariableValue, Renderer):
    def __init__(self):
        logout(data="init")
        Renderer.__init__(self)
        VariableValue.__init__(self)
        self.__start = 0
        self.__end = 100

    GUI_WIDGET = eSlider
    def _clear_view(self):
        (self.range, self.value) = ((0, 1), 0)

    def _changed(self, what):
        event = self.source.event
        if not event:
            self._clear_view()
            return
        title = REGEX.sub('', event.getEventName()).strip()
        path = _sxe.cache_path(os.path.join(pathLoc,"speedy_xtraEvent","EMC"),event.getEventName(),"-info.json",title)
        self._request(lambda: _sxe.json_data(path), self._rating)

    def _rating(self, data):
        try:
            score = max(0, min(100, int(10 * float(data['results'][0]['vote_average']))))
        except (KeyError, IndexError, TypeError, OverflowError, ValueError):
            score = 0
        self.range, self.value = (0, 100), score

    def postWidgetCreate(self, instance):
        logout(data="postWidgetCreate")
        instance.setRange(self.__start, self.__end)

    def setRange(self, range):
        logout(data="setrange")
        (self.__start, self.__end) = range
        if self.instance is not None:
            self.instance.setRange(self.__start, self.__end)

    def getRange(self):
        logout(data="getRange")
        return self.__start, self.__end

    range = property(getRange, setRange)
