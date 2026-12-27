#!/usr/bin/python
# -*- coding: utf-8 -*-

# by digiteng...(digiteng@gmail.com)
# https://github.com/digiteng/
# 06.2020 - 11.2020(v2.0) - 11.2021(v3.x)
# mod by mnasr...03.2026
from __future__ import absolute_import
from datetime import datetime, timedelta
from Plugins.Plugin import PluginDescriptor
from Components.config import config
from enigma import eTimer
from . import online_update
online_update.recover()
from . import compat
from . import speedy_xtraEventMain as main_screen
from . import speedy_xtraEventDownload as download


class DownloadSchedule(object):
    """Keep a single scheduled job on Enigma2's event loop."""
    def __init__(self):
        self.timer = eTimer()
        compat.bind_timer(self, self.timer, self.fire)

    def arm(self, startup=False):
        self.timer.stop()
        settings = config.plugins.speedy_xtraEvent
        mode = settings.timerMod.value
        if not settings.onoff.value:
            return
        if mode == "Clock":
            now = datetime.now()
            hour, minute = settings.timerClock.value
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if target <= now:
                target += timedelta(days=1)
            seconds = int((target - now).total_seconds()) + 1
        elif mode == "Period":
            seconds = 30 if startup else max(1, int(settings.timerHour.value)) * 3600
        else:
            return
        self.timer.start(seconds * 1000, True)

    def fire(self):
        try:
            settings = config.plugins.speedy_xtraEvent
            if settings.onoff.value and settings.timerMod.value in ("Clock", "Period"):
                download.speedy_xtraEventDownloads("").save()
        finally:
            self.arm()


schedule = DownloadSchedule()
schedule.arm(startup=True)


def main(session, **kwargs):
    session.open(main_screen.speedy_xtraEvent)


def Plugins(**kwargs):
    return [PluginDescriptor(name="speedy_xtraEvent " + main_screen.version,
                             description="Poster, Backdrop, Banner, Info",
                             where=PluginDescriptor.WHERE_PLUGINMENU,
                             icon="speedy_xtraEvent.png", fnc=main)]
