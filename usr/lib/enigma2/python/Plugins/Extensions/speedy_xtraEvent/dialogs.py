# -*- coding: utf-8 -*-
"""Plugin-local menus and notices. System input dialogs remain native."""
from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.ScrollLabel import ScrollLabel
from Screens.Screen import Screen
from enigma import eTimer
from . import compat


def layout(choices, message=False):
    background, accent, selected = compat.palette()
    start = 218 if message else 82
    def pair(x, y):
        return '%d,%d' % (compat.px(x), compat.px(y))
    xml = ['<screen name="SpeedyXtraDialog83" flags="wfNoBorder" position="center,center" size="%s" backgroundColor="%s">' %
           (pair(912, start + 54 * choices + 20), background),
           '<eLabel position="0,0" size="%s" backgroundColor="%s"/>' % (pair(912, 4), accent)]
    def widget(name, x, y, w, h, font, color, bg):
        xml.append('<widget name="%s" position="%s" size="%s" font="Regular;%d" foregroundColor="%s" backgroundColor="%s" transparent="0" halign="center" valign="center"/>' %
                   (name, pair(x, y), pair(w, h), compat.px(font), color, bg))
    widget('heading', 24, 12, 864, 56, 24, accent, background)
    if message:
        widget('body', 24, 70, 864, 140, 20, '#ffffff', background)
    for i in range(choices):
        y = start + i * 54
        widget('number%d' % i, 24, y, 60, 48, 20, accent, background)
        widget('row%d' % i, 84, y, 804, 48, 20, '#ffffff', background)
    return ''.join(xml) + '</screen>'


class SpeedyXtraChoice(Screen):
    def __init__(self, session, title='', list=(), body='', index=0, timeout=0):
        Screen.__init__(self, session)
        # openATV looks up skinName before it falls back to inline XML.
        self.skinName = 'SpeedyXtraDialog83'
        self.rows = tuple(list)
        self.index = index
        self.skin = layout(len(self.rows), bool(body))
        self['heading'] = Label(title or 'speedy_xtraEvent   /   8.9')
        if body:
            self['body'] = ScrollLabel(body)
        for i, row in enumerate(self.rows):
            self['number%d' % i] = Label(str(i + 1))
            self['row%d' % i] = Label(row[0])
        actions = {'up': self.up, 'down': self.down, 'left': self.up, 'right': self.down,
                   'cancel': self.cancel, 'ok': self.select, 'red': self.cancel,
                   'green': self.select}
        for i in range(min(5, len(self.rows))):
            actions[str(i+1)] = lambda i=i: self.choose(i)
        self['actions'] = ActionMap(['speedy_xtraEventAction'], actions, -2)
        self.onLayoutFinish.append(self.paint)
        self.onShow.append(self.paint)
        if timeout:
            self.timeout_timer = eTimer()
            compat.bind_timer(self, self.timeout_timer, self.cancel)
            self.onClose.append(self.stop)
            self.timeout_timer.start(timeout * 1000, True)

    def stop(self):
        compat.stop_timers(self)

    def paint(self):
        background, accent, selected = compat.palette()
        for i in range(len(self.rows)):
            active = i == self.index
            self['number%d' % i].setText('> %d' % (i+1) if active else str(i+1))
            # Both opaque labels form one row. A color change alone can leave
            # the previous pixels visible when the caption stays unchanged.
            for prefix in ('number', 'row'):
                instance = getattr(self[prefix + str(i)], 'instance', None)
                if instance is not None:
                    from skin import parseColor
                    instance.setBackgroundColor(parseColor(selected if active else background))
                    instance.invalidate()

    def up(self):
        self.choose((self.index - 1) % len(self.rows), False)

    def down(self):
        self.choose((self.index + 1) % len(self.rows), False)

    def choose(self, index, accept=True):
        self.index = index
        self.paint()
        if accept:
            self.select()

    def select(self):
        self.close(self.rows[self.index])

    def cancel(self):
        self.close(None)


class SpeedyXtraMessage(SpeedyXtraChoice):
    TYPE_INFO, TYPE_ERROR, TYPE_YESNO = range(3)

    def __init__(self, session, message, kind=TYPE_INFO, timeout=0, default=False):
        from .speedy_xtraEventMain import lang
        labels = compat.captions(lang)['confirm']
        rows = [(labels[0], True), (labels[1], False)] if kind == self.TYPE_YESNO else [('OK', True)]
        SpeedyXtraChoice.__init__(self, session, body=message, list=rows,
                                  index=int(len(rows) == 2 and not default), timeout=timeout)

    def select(self):
        self.close(self.rows[self.index][1])

    def cancel(self):
        self.close(False)


ChoiceBox = SpeedyXtraChoice
MessageBox = SpeedyXtraMessage


def restart_layout():
    """The opaque selection spans both the number and the caption."""
    bg, accent, _ = compat.palette()
    def xy(x, y):
        return '%d,%d' % (compat.px(x), compat.px(y))
    xml = ['<screen name="SpeedyRestart87" flags="wfNoBorder" position="center,center" size="%s" backgroundColor="%s">' %
           (xy(840, 322), bg)]
    def line(y, h):
        xml.append('<eLabel position="%s" size="%s" backgroundColor="%s"/>' %
                   (xy(0, y), xy(840, h), accent))
    def label(name, x, y, w, h, font, color):
        xml.append('<widget name="%s" position="%s" size="%s" font="Regular;%d" foregroundColor="%s" backgroundColor="%s" transparent="0" halign="center" valign="center"/>' %
                   (name, xy(x, y), xy(w, h), compat.px(font), color, bg))
    line(0, 5)
    label('heading', 20, 15, 800, 40, 20, accent)
    line(62, 1)
    label('success', 20, 76, 800, 48, 26, '#ffffff')
    label('question', 20, 124, 800, 46, 22, '#ffffff')
    for i in range(2):
        y = 186 + 60 * i
        label('number%d' % i, 28, y, 72, 52, 22, accent)
        label('row%d' % i, 100, y, 712, 52, 22, '#ffffff')
    return ''.join(xml) + '</screen>'


class SpeedyRestart(SpeedyXtraChoice):
    def __init__(self, session, labels, old, new):
        yes, no = labels['confirm']
        title = u'speedy_xtraEvent     /     %s   →   %s' % (old, new)
        SpeedyXtraChoice.__init__(self, session, title=title,
                                  list=((yes, True), (no, False)), index=1)
        self.skinName = 'SpeedyRestart87'
        self.skin = restart_layout()
        self['success'] = Label(labels['update_success'])
        self['question'] = Label(labels['restart_question'])

    def select(self):
        self.close(self.rows[self.index][1])

    def cancel(self):
        self.close(False)
