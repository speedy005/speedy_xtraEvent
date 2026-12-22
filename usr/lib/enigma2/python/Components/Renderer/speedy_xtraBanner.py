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

class speedy_xtraBanner(Renderer):

    def __init__(self):
        Renderer.__init__(self)

    GUI_WIDGET = ePixmap
    def changed(self, what):
        if not self.instance:
            return
        else:
            if what[0] != self.CHANGED_CLEAR:
                evnt = ''
                pstrNm = ''
                evntNm = ''
                try:
                    event = self.source.event
                    if event:
                        evnt = event.getEventName()

                        # Live-Kennzeichnungen entfernen.
                        evnt = evnt.replace('\xc2\x86', '').replace('\xc2\x87', '')
                        evnt = re.sub(r'^live\s*:?\s+', '', evnt, flags=re.IGNORECASE).strip()

                        # Zuerst den vollstaendigen Titel suchen (z.B. Bad Santa 2).
                        # Danach bereinigen, aber Filmnummern erhalten.
                        # Zuletzt die bisherige Bereinigung als Rueckfall verwenden.
                        banner_dir = os.path.join(pathLoc, 'speedy_xtraEvent', 'banner')
                        candidates = (evnt, REGEX_KEEP_NUMBERS.sub('', evnt).strip(),
                                      REGEX.sub('', evnt).strip())
                        pstrNm = ''
                        for evntNm in candidates:
                            if not evntNm or '/' in evntNm or '\\' in evntNm:
                                continue
                            candidate = os.path.join(banner_dir, evntNm + '.jpg')
                            if os.path.isfile(candidate):
                                pstrNm = candidate
                                break
                        if pstrNm:
                            size = self.instance.size()
                            self.picload = ePicLoad()
                            sc = AVSwitch().getFramebufferScale()
                            if self.picload:
                                self.picload.setPara((size.width(), size.height(),  sc[0], sc[1], False, 1, '#00000000'))
                            result = self.picload.startDecode(pstrNm, 0, 0, False)
                            if result == 0:
                                ptr = self.picload.getData()
                                if ptr != None:
                                    self.instance.setPixmap(ptr)
                                    self.instance.show()
                            del self.picload
                        else:
                            self.instance.hide()
                    else:
                        self.instance.hide()
                except Exception:
                    self.instance.hide()
            else:
                self.instance.hide()
                return
