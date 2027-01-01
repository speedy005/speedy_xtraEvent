# -*- coding: utf-8 -*-
# by digiteng...07.2020 - 08.2020 - 10.2021
# mod by mnasr...03.2026
# <widget source="Service" render="speedy_xtraEmcPoster" delayPic="500" position="0,0" size="185,278" zPosition="0"/>
from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.Renderer.Renderer import Renderer
from enigma import ePixmap, loadJPG
from Components.Sources.ServiceEvent import ServiceEvent
from Components.Sources.CurrentService import CurrentService
from Components.config import config
import os

from Plugins.Extensions.speedy_xtraEvent.speedy_xtraEventMain import clean_movie_filename
# --------------------------- Logfile -------------------------------

from datetime import datetime
from shutil import copyfile
from os import remove
from os.path import isfile

########################### log file loeschen ##################################
dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/EmcPoster.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)

# ----------------------------- so muss das commando aussehen , um in den file zu schreiben  ------------------------------
logout(data="start")


try:
    pathLoc = _sxe.base_directory()

except:
    pathLoc = _sxe.base_directory()

class speedy_xtraEmcPoster(_sxe.RenderJobs, Renderer):

    def __init__(self):
        Renderer.__init__(self)
        self.piconsize = (0,0)

    GUI_WIDGET = ePixmap
    def _changed(self, what):
        if not self.instance:
            return
        else:
            if what[0] != self.CHANGED_CLEAR:
                movieNm = ""
                try:
                    service = self.source.getCurrentService()
                    if service:
                        evnt = service.getPath()
                        raw_name = os.path.basename(evnt)
                        logout(data="raw movie path={}".format(str(evnt)))
                        logout(data="raw movie filename={}".format(str(raw_name)))

                        movieNm = clean_movie_filename(raw_name)
                        logout(data="cleaned movie name={}".format(str(movieNm)))

                        if not movieNm:
                            self.instance.hide()
                            return

                        pstrNm = "{}speedy_xtraEvent/EMC/{}-poster.jpg".format(pathLoc, movieNm.strip())
                        logout(data=str(pstrNm))
                        self._images(_sxe.cache_paths(os.path.join(pathLoc,"speedy_xtraEvent","EMC"),movieNm.strip(),"-poster.jpg",clean_movie_filename(raw_name,legacy=True)), loadJPG)
                    else:
                        self.instance.hide()
                except Exception as err:
                    logout(data="speedy_xtraEmcPoster error={}".format(str(err)))
                    self.instance.hide()
            else:
                self.instance.hide()
                return
