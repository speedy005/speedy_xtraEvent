# -*- coding: utf-8 -*-
from __future__ import absolute_import
import json
import re
import sys
import threading
try:
    from queue import Queue, Empty
except ImportError:
    from Queue import Queue, Empty
from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.ScrollLabel import ScrollLabel
from .dialogs import MessageBox, SpeedyRestart
from Screens.Screen import Screen
from enigma import eTimer, getDesktop
from . import compat, online_update as engine


def layout(width):
    scale = 2 if width >= 2560 else 1.5 if width >= 1920 else 1
    def size(n):
        return int(n * scale)
    def widget(name, x, y, w, h, font, style=''):
        return ('<widget name="%s" position="%d,%d" size="%d,%d" font="Regular;%d" %s />'
                % (name, size(x), size(y), size(w), size(h), size(font), style))
    screen = '<screen name="SpeedyXtraUpdate83" flags="wfNoBorder" position="center,center" size="%d,%d" backgroundColor="#101e30">' % (size(1000), size(580))
    screen += '<eLabel position="0,0" size="%d,%d" backgroundColor="#69ffcf"/>' % (size(1000), size(4))
    screen += widget('versions', 30, 18, 734, 46, 25, 'transparent="1" foregroundColor="#69ffcf" valign="center"')
    screen += compat.clock_widget(778, 18, 46, '#69ffcf')
    screen += widget('status', 30, 72, 940, 74, 23, 'transparent="1" foregroundColor="#90ddff" valign="center"')
    screen += widget('notes', 30, 154, 940, 330, 21, 'backgroundColor="#101e30" foregroundColor="#e5eefb"')
    for i, (name, color) in enumerate((('exit', '65283d'), ('go', '125040'), ('back', '604919'))):
        screen += widget(name, 30 + 318*i, 506, 304, 52, 23,
                         'halign="center" valign="center" foregroundColor="#ffffff" backgroundColor="#%s"' % color)
    bg, accent, selection = compat.palette()
    return compat.designer((screen + '</screen>').replace('#101e30', bg).replace('#69ffcf', accent).replace('#90ddff', accent))


def text(s):
    if sys.version_info[0] < 3 and isinstance(s, unicode):
        return s.encode('utf-8')
    return s


class SpeedyUpdate(Screen):
    def __init__(self, session, language):
        self.skin = layout(getDesktop(0).size().width())
        Screen.__init__(self, session)
        self.skinName = "SpeedyXtraUpdate83"
        with open(compat.resource('update.json'), 'rb') as f:
            languages = json.loads(f.read().decode('utf-8'))
        self.language = language if language in languages else 'en'
        self.t = languages[self.language]
        with open(compat.resource('changelog.json'), 'rb') as f:
            history = json.loads(f.read().decode('utf-8'))
        self.history = u'\n\n'.join(v + u'\n' + history[v][self.language]
                                    for v in sorted(history, key=engine.number, reverse=True))
        self.setTitle(text(u'speedy_xtraEvent  ·  ' + self.t['update']))
        self.current = engine.installed()
        self.completed_version = None
        self.release = None
        self.busy = self.pending = self.done = self.closed = False
        self.queue = Queue()
        self.timer = eTimer()
        compat.bind_timer(self, self.timer, self.poll)
        self['versions'] = Label(text('speedy_xtraEvent    /    ' + self.t['installed'] + u' ' + self.current))
        self['status'] = Label('')
        self['notes'] = ScrollLabel('')
        for key, name in [('exit', 'exit'), ('go', 'check'), ('back', 'rollback')]:
            self[key] = Label(text(self.t[name]))
        self['actions'] = ActionMap(['speedy_xtraEventAction'], {
            'green': self.green, 'ok': self.green, 'yellow': self.previous,
            'red': self.leave, 'cancel': self.leave,
            'up': lambda: self.scroll('pageUp', 'moveUp'),
            'down': lambda: self.scroll('pageDown', 'moveDown')}, -1)
        self.onLayoutFinish.append(self.check)
        self.onClose.append(self.stop)

    def scroll(self, page, line):
        widget = self['notes']
        method = getattr(widget, page, None) or getattr(widget, line, None)
        if method:
            method()

    def stop(self):
        self.closed = True
        compat.stop_timers(self)

    def leave(self):
        if not self.busy and not self.pending:
            self.close()

    def green(self):
        if self.completed_version:
            self.ask_restart()
        elif self.ready():
            if self.release:
                self.ask('install', self.release['version'])
            else:
                self.check()

    def ask_restart(self):
        if self.closed or self.pending or self.busy or not self.completed_version:
            return
        self.pending = True
        def answer(yes):
            if self.closed or not self.pending:
                return
            self.pending = False
            if yes is True:
                from Screens.Standby import TryQuitMainloop
                self.session.open(TryQuitMainloop, 3)
        try:
            self.session.openWithCallback(answer, SpeedyRestart, self.t,
                                          self.current, self.completed_version)
        except Exception:
            self.pending = False
            raise

    def ready(self):
        return not (self.pending or self.busy or self.done or self.closed)

    def previous(self):
        if self.ready():
            self.run('previous', engine.rollback_version)

    def check(self):
        if self.ready():
            self['notes'].setText(text(self.history))
            self.run('check', engine.latest)

    def ask(self, action, version):
        self.pending = True
        offer = self.release
        def answer(yes):
            if getattr(self, "closed", True) or not self.pending:
                return
            self.pending = False
            if yes is True:
                if action == 'install':
                    self.run(action, engine.install, offer)
                else:
                    self.run(action, engine.rollback, version)
        self.session.openWithCallback(answer, MessageBox,
            text(self.t[action].format(version)), MessageBox.TYPE_YESNO, default=False)

    def run(self, action, fn, *args):
        self.busy = True
        compat.message_style(self,False)
        self['status'].setText(text(self.t['working']))
        self['go'].setText('')
        self['back'].setText('')
        results = self.queue
        def worker():
            try:
                result = (action, fn(*args), None)
            except engine.UpdateError as error:
                result = (action, error.paths, str(error))
            except Exception:
                result = (action, None, 'invalid')
            results.put(result)
        job = threading.Thread(target=worker)
        job.daemon = True
        job.start()
        self.timer.start(200, True)

    def poll(self):
        if getattr(self, "closed", True) or self.done:
            return
        try:
            action, result, error = self.queue.get_nowait()
        except Empty:
            self.timer.start(200, True)
            return
        self.busy = False
        status = error or 'current'
        if error and result:
            # Only paths from the fixed local manifest schema can reach this list.
            self['notes'].setText(text(self.t[error] + u' (' + str(len(result)) +
                                       u')\n\n' + u'\n'.join(result)))
        if not error:
            if action == 'check':
                sections = re.split(r'(?m)^## ([a-z]{2})[ \t]*\r?$', result['notes'])
                notes = dict(zip(sections[1::2], sections[2::2]))
                body = notes.get(self.language, notes.get('en', result['notes'])).strip()
                self['notes'].setText(text(self.t['changes'] + u' ' + result['version'] + u'\n\n' + body + u'\n\n' + self.history))
                if engine.number(result['version']) > engine.number(self.current):
                    self.release = result
                    status = 'available'
                    self['versions'].setText(text(self.t['installed'] + u' ' + self.current +
                                                    u'   →   ' + result['version']))
            elif action == 'previous':
                status = 'none'
                if result:
                    status = 'available' if self.release else 'check'
                    self.ask('rollbackAsk', result)
            elif action == 'install':
                self.done = True
                status = 'invalid'
                try:
                    valid = (self.release and result == self.release['version']
                             and engine.number(result) > engine.number(self.current)
                             and engine.installed() == result)
                except Exception:
                    valid = False
                if valid:
                    self.completed_version = result
                    self['versions'].setText(text(self.t['installed'] + u' ' + self.current + u'   →   ' + result))
                    self['go'].setText(text(self.t['restart_button']))
                    status = 'update_success'
            elif action == 'rollbackAsk':
                self.done = True
                self['versions'].setText(text(self.t['installed'] + u' ' + result))
                status = 'restart'
        if error in ('recovery', 'restored'):
            self.done = True
        if not self.done:
            self['go'].setText(text(self.t['update' if self.release else 'check']))
            self['back'].setText(text(self.t['rollback']))
        compat.message_style(self,bool(error))
        self['status'].setText(text(self.t.get(status, self.t['invalid'])))
        if self.completed_version:
            self.ask_restart()
