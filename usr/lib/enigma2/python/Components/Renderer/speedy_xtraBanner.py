# -*- coding: utf-8 -*-
# by digiteng...06.2020 - 08.2020 - 11.2021
# <widget source="session.Event_Now" render="speedy_xtraBanner" position="0,0" size="762,141" zPosition="1" />
from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.Renderer.Renderer import Renderer
from enigma import ePixmap, ePicLoad, eEPGCache
from Components.AVSwitch import AVSwitch
from Components.Pixmap import Pixmap
from Components.config import config
import os
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraTitleHelper import clean_search_title
import re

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
    r'(\"|\"\.|\"\,)\s.+|'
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
    r'\sح\s*\d+|'  # Entfernt arabische Episodennummern
    r'\sج\s*\d+|'  # Entfernt arabische Staffelangaben
    r'\sم\s*\d+|'  # Entfernt weitere Staffelangaben
    r'\d+$',       # Nur fuer die bisherige Rueckfalloption
    re.DOTALL
)

# Gleiche Titelbereinigung, jedoch ohne Entfernen abschliessender Zahlen.
REGEX_KEEP_NUMBERS = re.compile(REGEX.pattern.rsplit('|', 1)[0], re.DOTALL)

class speedy_xtraBanner(_sxe.RenderJobs, Renderer):

    def __init__(self):
        Renderer.__init__(self)

    GUI_WIDGET = ePixmap
    def _changed(self, what):
        event = self.source.event
        title = _sxe.event_title(event.getEventName()) if event else ''
        title = re.sub(r'^live\s*:?\s+', '', title, flags=re.IGNORECASE).strip()
        names = _sxe.cache_names(event.getEventName() if event else '',title, REGEX_KEEP_NUMBERS.sub('', title).strip(), REGEX.sub('', title).strip(), clean_search_title(title))
        files = [os.path.join(pathLoc, 'speedy_xtraEvent', 'banner', n + '.jpg')
                 for n in names if n and '/' not in n and '\\' not in n]
        size = self.instance.size()
        w, h = size.width(), size.height()
        if not files or w <= 0 or h <= 0:
            self.instance.hide()
            return
        def decode(filename):
            sc = AVSwitch().getFramebufferScale()
            loader = ePicLoad()
            loader.setPara((w, h, sc[0], sc[1], False, 1, '#00000000'))
            if loader.startDecode(filename, 0, 0, False) in (0, None):
                return loader.getData()
        self._images(files, decode, None)
