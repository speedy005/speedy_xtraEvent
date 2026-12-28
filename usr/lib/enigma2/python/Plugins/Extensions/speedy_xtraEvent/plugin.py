#!/usr/bin/python
# -*- coding: utf-8 -*-

# by digiteng...(digiteng@gmail.com)
# https://github.com/digiteng/
# 06.2020 - 11.2020(v2.0) - 11.2021(v3.x)
# mod by mnasr...03.2026
from __future__ import absolute_import
import os
import stat
import time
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
        self.once = False
        self.attempts = 0
        self.timer = eTimer()
        compat.bind_timer(self, self.timer, self.fire)

    def arm(self, startup=False):
        self.timer.stop()
        self.once = False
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

    def resume(self):
        if self.once:
            return
        # A confirmed "now and on timer" request survives just the GUI restart.
        pending = False
        try:
            stamp = os.lstat(REQUEST)
            pending = (stat.S_ISREG(stamp.st_mode) and stamp.st_uid == os.geteuid()
                       and 0 <= time.time() - stamp.st_mtime < 900)
            os.unlink(REQUEST)
        except OSError:
            pass
        self.attempts = 0
        self.once = pending
        if pending:
            compat.diagnose('timer restart request consumed')
            self.timer.start(30000, True)
        else:
            self.arm(startup=True)

    def fire(self):
        settings = config.plugins.speedy_xtraEvent
        if not settings.onoff.value:
            self.once = False
            self.attempts = 0
            return
        if not self.once and settings.timerMod.value not in ("Clock", "Period"):
            return
        try:
            if compat.storage_ready(compat.cache()):
                job = download.speedy_xtraEventDownloads(None)
                job.save()
                if job.launched:
                    compat.diagnose('timer worker launched')
                    self.attempts = 0
                    self.arm()
                    return
            compat.diagnose('timer waiting for storage or EPG')
        except Exception as error:
            compat.diagnose('timer error=' + type(error).__name__)
        self.attempts += 1
        if self.attempts < 5:
            self.timer.start(30000, True)
        else:
            self.attempts = 0
            self.arm()


REQUEST = '/tmp/speedy_xtraEvent-83-restart'


def cancel_request(answer=False, *args):
    """TryQuitMainloop returned to this session without restarting."""
    if answer:
        return
    try:
        os.unlink(REQUEST)
    except FileNotFoundError:
        pass


def request_download():
    try:
        os.unlink(REQUEST)
    except FileNotFoundError:
        pass
    os.close(os.open(REQUEST, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    compat.diagnose('timer restart requested')


schedule = DownloadSchedule()


def session_start(reason, **kwargs):
    if reason == 0:
        schedule.resume()
    else:
        schedule.timer.stop()


def main(session, **kwargs):
    session.open(main_screen.speedy_xtraEvent)


def Plugins(**kwargs):
    return [PluginDescriptor(where=PluginDescriptor.WHERE_SESSIONSTART, fnc=session_start),
            PluginDescriptor(name="speedy_xtraEvent " + main_screen.version,
                             description="Poster, Backdrop, Banner, Info",
                             where=PluginDescriptor.WHERE_PLUGINMENU,
                             icon="speedy_xtraEvent.png", fnc=main)]
