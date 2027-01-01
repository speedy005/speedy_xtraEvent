# -*- coding: utf-8 -*-
# by digiteng...05.2020, 08.2020, 11.2021, 12.2021
# mod by mnasr...03.2026
# for channellist,
# <widget source="ServiceEvent" render="speedy_xtraNextEvents" nextEvent="1" usedImage="backdrop" delayPic="200" position="840,420" size="100,60" zPosition="5" />
# <widget source="ServiceEvent" render="speedy_xtraNextEvents" nextEvent="2" usedImage="backdrop" delayPic="200" position="940,420" size="100,60" zPosition="5" />
# <widget source="ServiceEvent" render="speedy_xtraNextEvents" nextEvent="3" usedImage="backdrop" delayPic="200" position="1040,420" size="100,60" zPosition="5" />
# <widget source="ServiceEvent" render="speedy_xtraNextEvents" nextEvent="4" usedImage="backdrop" delayPic="200" position="1140,420" size="100,60" zPosition="5" />
# ...
# usedImage="backdrop", usedImage="poster", usedImage="banner"

from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.Renderer.Renderer import Renderer
from enigma import ePixmap, loadJPG, eTimer, eEPGCache
from Components.config import config
import os
import inspect

from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import *

# --------------------------- Logfile -------------------------------

from datetime import datetime
from shutil import copyfile
from os import remove
from os.path import isfile

########################### delete old logfile ##################################
dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/NextEvents.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)

# -------------------------------------------------------------------------------
logout(data="speedy_xtraNextEvents start")

NoImage = _sxe.resource("pic/film.jpg")

pathLoc = _sxe.base_directory()

class speedy_xtraNextEvents(_sxe.RenderJobs, Renderer):

    GUI_WIDGET = ePixmap

    def __init__(self):
        logout(data="init")


        Renderer.__init__(self)

        self.nxEvnt = 0
        self.nxEvntUsed = ""
        self.delayPicTime = 100
        self.epgcache = eEPGCache.getInstance()


    def applySkin(self, desktop, parent):
        logout(data="applySkin")


        attribs = self.skinAttributes[:]
        for attrib, value in self.skinAttributes:
            if attrib == "size":
                self.piconsize = value
            elif attrib == 'nextEvent':
                self.nxEvnt = int(value)
                logout(data="nextEvent")
                logout(data=str(self.nxEvnt))
            elif attrib == 'usedImage':
                self.nxEvntUsed = value
            elif attrib == 'delayPic':
                self.delayPicTime = int(value)

        self.skinAttributes = attribs
        return Renderer.applySkin(self, desktop, parent)

    def _changed(self, what):
        logout(data="changed")


        if not self.instance:
            return
        else:
            if what[0] != self.CHANGED_CLEAR:
                self.instance.hide()
                self._delay(self.delayPicTime, self.showPicture)
            else:
                self.instance.hide()

    def showPicture(self):
        if not self._render_active or not self.instance:
            return
        logout(data="showPicture")


        evnt = ''
        pstrNm = ''
        evntNm = ''
        events = ''

        try:
            ref = self.source.service
            if ref:
                events = self.epgcache.lookupEvent(['T', (ref.toString(), 0, -1, 1200)])
                logout(data=str(events))
                if events and -len(events) <= self.nxEvnt < len(events):
                    logout(data="showPicture2")
                    evnt = events[self.nxEvnt][0]
                    logout(data=str(evnt))

                    evntNm = clean_search_title(evnt)
                    logout(data="cleaned next event title")
                    logout(data=str(evntNm))

                    pstrNm = "{}speedy_xtraEvent/{}/{}.jpg".format(pathLoc, self.nxEvntUsed, evntNm)
                    logout(data=str(pstrNm))

                    self._images(_sxe.cache_paths(os.path.join(pathLoc,"speedy_xtraEvent",self.nxEvntUsed),evnt,os.path.splitext(pstrNm)[1],evntNm,clean_search_title(evnt)), loadJPG, ignore_case=False)
                else:
                    self.instance.hide()
            else:
                self.instance.hide()
                return
        except Exception as err:
            logout(data="showPicture error={}".format(str(err)))
            return