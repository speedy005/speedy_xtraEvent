# -*- coding: utf-8 -*-
# by digiteng...05.2020, 07.2020, 11.2021
# mod by mnasr...03.2026
# for channellist,
# <widget source="ServiceEvent" render="speedy_xtraNxtEvnt" nxtEvents="4" snglEvent="" font="Regular; 18" position="840,500" size="400,110" zPosition="5" backgroundColor="background" transparent="1" />
# nxtEvents or snglEvent must be empty...
# for event names...

from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.Renderer.Renderer import Renderer
from enigma import eLabel, eEPGCache
from Components.VariableText import VariableText
from time import localtime
from Components.config import config
import os
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import *

try:
    import sys
    if sys.version_info[0] == 3:
        from builtins import range
except:
    pass

# --------------------------- Logfile -------------------------------

from datetime import datetime
from os import remove
from os.path import isfile

dir_path = "/tmp/speedy_xtraEvent"
myfile = dir_path + "/speedy_xtraNxtEvnt.log"

def write_log(msg):
    _sxe.log(myfile, msg)


def logout(data):
    write_log(data)


logout(data="speedy_xtraNxtEvnt start")


class speedy_xtraNxtEvnt(_sxe.RenderJobs, Renderer, VariableText):

    def __init__(self):
        Renderer.__init__(self)
        VariableText.__init__(self)

        self.snglEvnt = 0
        self.nxEvnt = 0
        self.epgcache = eEPGCache.getInstance()

    def applySkin(self, desktop, parent):
        attribs = self.skinAttributes[:]
        for attrib, value in self.skinAttributes:
            if attrib == 'nxtEvents':
                self.nxEvnt = value
                logout(data="nxtEvents={}".format(str(self.nxEvnt)))
            if attrib == 'snglEvent':
                self.snglEvnt = value
                logout(data="snglEvent={}".format(str(self.snglEvnt)))

        self.skinAttributes = attribs
        return Renderer.applySkin(self, desktop, parent)

    GUI_WIDGET = eLabel

    def _clear_view(self):
        self.text = ''

    def _changed(self, what):
        self.text = ''
        ref = self.source.service
        if not ref:
            return
        events = self.epgcache.lookupEvent(['IBDCT', (ref.toString(), 0, -1, 1200)]) or []
        indices = ([int(self.snglEvnt)] if self.snglEvnt != '' else
                   range(1, min(len(events), int(self.nxEvnt) + 1)))
        rows = [(localtime(events[i][1]), events[i][4]) for i in indices if 0 <= i < len(events)]
        def render(translate):
            return ''.join(" %02d:%02d - %s\n" % (t[3], t[4], translate(title)) for t, title in rows)
        self.text = render(normalize_event_title_for_translation)
        if rows and is_translate_event_name_enabled():
            self._request(lambda: render(get_translated_event_name), self._translated, True)

    def _translated(self, text):
        if text:
            self.text = text
