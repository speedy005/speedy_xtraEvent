# -*- coding: utf-8 -*-
# by digiteng...05.2020, 08.2020, 11.2021, 12.2021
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
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import clean_search_title
import re
import inspect

# --------------------------- Logfile -------------------------------

from datetime import datetime
from shutil import copyfile
from os import remove
from os.path import isfile


########################### log file loeschen ##################################

import os
########################### log file loeschen ##################################
dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/NextEventPoster.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)


# ----------------------------- so muss das commando aussehen , um in den file zu schreiben  ------------------------------
logout(data="start")


NoImage = _sxe.resource("pic/film.jpg")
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

class speedy_xtraNextEventsPoster(_sxe.RenderJobs, Renderer):

    def __init__(self):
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
            elif attrib == 'nextEvent':          # 0(current), 1, 2, 3.........
                self.nxEvnt = int(value)
                logout(data="nextEvent")
                logout(data=str(self.nxEvnt))
            elif attrib == 'usedImage':          # poster, banner, backdrop
                self.nxEvntUsed = value
            elif attrib == 'delayPic':          # delay time(ms) for poster-banner-backdrop showing...
                self.delayPicTime = int(value)

        self.skinAttributes = attribs
        return Renderer.applySkin(self, desktop, parent)

    GUI_WIDGET = ePixmap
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


        evnt = ''
        pstrNm = ''
        evntNm = ''
        events = ''
        try:
            ref = self.source.service
            if ref:
                events = self.epgcache.lookupEvent(['T', (ref.toString(), 0, -1, 1200)])
                if events and -len(events) <= self.nxEvnt < len(events):
                    logout(data="showPicture")
                    evnt = events[self.nxEvnt][0]
                    logout(data=str(evnt))

                    # hier live: entfernen
                    Name = evnt.replace('\xc2\x86', '').replace('\xc2\x87', '').replace("live: ", "").replace("LIVE ", "")
                    evnt = Name.replace("live: ", "").replace("LIVE ", "").replace("LIVE: ", "").replace("live ", "")
                    logout(data="name live rausnehmen")
                    logout(data=evnt)

                    # hier versuch name nur vor dem :
                    #name1 = evnt.split(": ", 1)
                    #Name = name1[0]
                    #logout(data="name   : abtrennen ")
                    #logout(data=Name)

                    evnt = Name
                    # -------------------------------

                    evntNm = REGEX.sub('', evnt).strip()
                    logout(data=str(evntNm))
                    pstrNm = "{}speedy_xtraEvent/poster/{}{}.jpg".format(pathLoc, self.nxEvntUsed, evntNm)
                    #pstrNm = "{}speedy_xtraEvent/{}/{}.jpg".format(pathLoc, self.nxEvntUsed, evntNm)
                    logout(data=str(pstrNm))
                    self._images([pstrNm, os.path.join(os.path.dirname(pstrNm), _sxe.cache_title(clean_search_title(evnt)) + os.path.splitext(pstrNm)[1])], loadJPG, ignore_case=True)
                else:
                    self.instance.hide()
            else:
                self.instance.hide()
                return
        except:
            return
