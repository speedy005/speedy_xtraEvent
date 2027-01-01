# -*- coding: utf-8 -*-
# by digiteng
# mod by mnasr...03.2026
# patched for TMDB star support + stronger title cleaning
# <widget source="ServiceEvent" render="speedy_xtraStar" position="750,390" size="200,20" alphatest="blend" transparent="1" zPosition="3" />
# or
# <widget source="ServiceEvent" render="speedy_xtraStar" pixmap="speedy_xtra/star.png" position="750,390" size="200,20" alphatest="blend" transparent="1" zPosition="3" />

from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.Renderer.Renderer import Renderer
from Components.VariableValue import VariableValue
from Components.config import config
from enigma import ePoint, eWidget, eSize, eSlider, loadPNG
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import *

import re
import json
import os
# --------------------------- Logfile -------------------------------

from datetime import datetime
from shutil import copyfile
from os import remove
from os.path import isfile
########################### log file loeschen ##################################
dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/star.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)

# ----------------------------- This is what the command must look like to write to the file.  ------------------------------
logout(data="start speedy_xtraStar")
pathLoc = _sxe.base_directory()

star = _sxe.resource("pic/star/star.png")
starBackgrund = _sxe.resource("pic/star/star_back.png")

def get_star_rating_from_json(data):
    """
    Priority:
    1) dedicated TMDB star json -> {"star": "..."}
    2) OMDB info json -> {"imdbRating": "..."}
    3) TMDB details json -> {"vote_average": ...}
    """
    try:
        if not isinstance(data, dict):
            return None

        if data.get("star") not in (None, ""):
            return float(data.get("star"))

        if data.get("imdbRating") not in (None, "", "N/A"):
            return float(data.get("imdbRating"))

        if data.get("vote_average") not in (None, ""):
            return float(data.get("vote_average"))

    except:
        pass

    return None

class speedy_xtraStar(_sxe.RenderJobs, VariableValue, Renderer):
    GUI_WIDGET = eWidget

    def __init__(self):
        Renderer.__init__(self)
        VariableValue.__init__(self)
        self.star = None
        self.pxmp = None
        self.szX = 200
        self.szY = 20

    def applySkin(self, desktop, screen):
        attribs = self.skinAttributes[:]
        for attrib, value in self.skinAttributes:
            if attrib == 'size':
                self.szX = int(value.split(',')[0])
                self.szY = int(value.split(',')[1])
            elif attrib == 'pixmap':
                self.pxmp = value

        self.skinAttributes = attribs
        return Renderer.applySkin(self, desktop, screen)

    def _changed(self, what):
        if not self.instance:
            return

        if what[0] == self.CHANGED_CLEAR:
            if self.star:
                self.star.hide()
            return

        event = self.source.event
        if not event:
            if self.star:
                self.star.hide()
            return

        try:
            evnt = event.getEventName()
            logout(data="event")
            logout(data=str(evnt))
            evnt = safe_str(evnt).replace('\xc2\x86', '').replace('\xc2\x87', '')
            evntNm = evnt if _sxe.usable_title(evnt) else ""

            if not evntNm:
                self.star.hide()
                return

            try:
                prefer_tmdb = bool(config.plugins.speedy_xtraEvent.tmdb.value)
            except:
                prefer_tmdb = True

            rating_files = get_star_json_candidates(pathLoc, evntNm, prefer_tmdb=prefer_tmdb)

            def find():
                for path in rating_files:
                    rating = get_star_rating_from_json(_sxe.json_data(path))
                    if rating is not None:
                        return rating
            self._request(find, self._show_stars)
        except Exception:
            self._clear_view()

    def _clear_view(self):
        if self.star:
            self.star.hide()

    def _show_stars(self, rating_value):
        try:
            if rating_value is None:
                self.star.hide()
                return

            rtng = int(10 * float(rating_value))
            if rtng < 0:
                rtng = 0
            if rtng > 100:
                rtng = 100

            self.star.setValue(rtng)

            background = loadPNG(starBackgrund)
            if not background:
                self.star.hide()
                return
            _sxe.set_pixmap(self.star, loadPNG(self.pxmp or star))
            self.star.setBackgroundPixmap(background)

            self.star.move(ePoint(0, 0))
            self.star.resize(eSize(self.szX, self.szY))
            self.star.setAlphatest(2)
            self.star.setRange(0, 100)
            self.star.show()

        except:
            self.star.hide()
            return

    _child_widgets = ('star',)

    def GUIcreate(self, parent):
        self.instance = eWidget(parent)
        self.star = eSlider(self.instance)