# -*- coding: utf-8 -*-
"""Plugin-local menus and notices. System input dialogs remain native."""
from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.ScrollLabel import ScrollLabel
from Screens.Screen import Screen
from enigma import eTimer
from . import compat


def layout(choices, message=False, error=False):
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
    widget('heading', 24, 12, 658, 56, 24, accent, background)
    xml.append(compat.clock_widget(696, 12, 56, accent))
    if message:
        widget('body', 24, 70, 864, 140, 20, '#ffffff', background)
    for i in range(choices):
        y = start + i * 54
        widget('number%d' % i, 24, y, 60, 48, 20, accent, background)
        widget('row%d' % i, 84, y, 804, 48, 20, '#ffffff', background)
    return compat.designer(''.join(xml) + '</screen>',{'body':'error'} if error else None)


class SpeedyXtraChoice(Screen):
    def __init__(self, session, title='', list=(), body='', index=0, timeout=0):
        Screen.__init__(self, session)
        # openATV looks up skinName before it falls back to inline XML.
        self.skinName = 'SpeedyXtraDialog83'
        self.rows = tuple(list)
        self.index = index
        self.skin = layout(len(self.rows), bool(body),getattr(self,'is_error',False))
        self['heading'] = Label(title or 'speedy_xtraEvent   /   9.3')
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
        self.is_error = kind==self.TYPE_ERROR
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
    label('heading', 20, 15, 594, 40, 20, accent)
    xml.append(compat.clock_widget(628, 15, 40, accent))
    line(62, 1)
    label('success', 20, 76, 800, 48, 26, '#ffffff')
    label('question', 20, 124, 800, 46, 22, '#ffffff')
    for i in range(2):
        y = 186 + 60 * i
        label('number%d' % i, 28, y, 72, 52, 22, accent)
        label('row%d' % i, 100, y, 712, 52, 22, '#ffffff')
    return compat.designer(''.join(xml) + '</screen>')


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


def smart_layout():
    background, accent, selected = compat.palette()
    def pair(x, y):
        return '%d,%d' % (compat.px(x), compat.px(y))
    xml = ['<screen name="SmartArtwork" flags="wfNoBorder" position="center,center" size="%s" backgroundColor="%s">' % (pair(1140, 620), background)]
    def label(key, x, y, width, color):
        xml.append('<widget name="%s" position="%s" size="%s" font="Regular;%d" halign="center" valign="center" foregroundColor="%s" transparent="1"/>' %
                   (key, pair(x,y), pair(width,58), compat.px(21), color))
    label('event',20,8,894,accent)
    xml.append(compat.clock_widget(928, 8, 58, accent))
    for i, key in enumerate(SmartCenter.types):
        x = 20 + i*370
        xml.append('<widget name="%s" position="%s" size="%s" alphatest="blend"/>' % (key,pair(x,76),pair(360,332)))
        label(key+'Text',x,414,360,'#ffffff')
    label('status',20,474,1100,accent)
    for i, color in enumerate(('#ff6666','#81efbc','#ffd166','#53d9ff')):
        label('key%d'%i, 10+i*280,546,280,color)
    return compat.designer(''.join(xml)+'</screen>')


def settings_snapshot(restore):
    import json, os
    from .speedy_xtraEventMain import _SETTINGS, _smart, save_settings
    from .speedy_xtraTitleHelper import correction
    if not compat.storage_ready():
        raise OSError('storage')
    path = compat.checked(os.path.join(compat.cache(), 'settings-9.0.json'))
    fields = {k:getattr(_smart,k) for k in _SETTINGS if not k.endswith('API')}
    old = {k:v.value for k,v in fields.items()}
    if not restore:
        compat.save_json(path, old)
        return
    with open(path, encoding='utf8') as stream:
        values = json.loads(stream.read(2097153))
    if isinstance(values,dict):
        for key in ('showMainMenu','posterOutput','bannerOutput','styles93'):
            if key in old:
                values.setdefault(key,old[key])
        for key,size in (('posterOutput','275x385'),('bannerOutput','920x220')):
            if key in values and values[key] not in ('provider',size):
                raise ValueError(key)
    if not isinstance(values,dict) or values.keys()!=old.keys():
        raise ValueError('settings')
    for key, value in values.items():
        if isinstance(old[key],tuple) and isinstance(value,list):
            values[key] = value = tuple(value)
        if type(value) is not type(old[key]) or (isinstance(value,str) and any(c in value for c in '\r\n\0')):
            raise ValueError(key)
        if key in ('loc','EMCloc') and value != old[key] and (not os.path.isabs(value) or not os.path.isdir(value)):
            raise ValueError(key)
        if key == 'timerClock' and (len(value)!=2 or not (0<=value[0]<24 and 0<=value[1]<60)):
            raise ValueError(key)
    if values.get('styles93'):compat.style_data(values['styles93'])
    data = json.loads(values['smart90'] or '{}')
    if not isinstance(data,dict) or set(data)-{'titles','groups','channels','stars'}:
        raise ValueError('settings')
    for item in data.get('titles',{}).values():
        correction(item)
    modes = list(data.get('channels',{}).values())
    for item in data.get('groups',{}).values():
        if not isinstance(item['members'],list):
            raise ValueError('members')
        modes.append(item['mode'])
    if any(m not in ('all','off','5','20') for m in modes) or not isinstance(data.get('stars',[]),list) or not all(isinstance(s,str) for s in data.get('stars',[])):
        raise ValueError('settings')
    try:
        for key, value in values.items():
            fields[key].value = value
            if fields[key].value != value:
                raise ValueError(key)
        save_settings()
    except Exception:
        for key,value in old.items():
            fields[key].value = value
        save_settings()
        raise


class SmartCenter(Screen):
    types = ('poster','banner','backdrop')

    def __init__(self, session, labels):
        from Components.Pixmap import Pixmap
        from enigma import eEPGCache
        Screen.__init__(self, session)
        self.skin = smart_layout()
        self.t, self.labels = labels['smart'], labels
        self.busy = False
        self.index = self.pos = 0
        self.options = []
        self.pending = None
        ref = session.nav.getCurrentlyPlayingServiceReference()
        self.ref = ref.toString() if ref else ''
        self.events = (eEPGCache.getInstance().lookupEvent(['IBDCTSERNX',(self.ref,1,-1,-1)]) or [])[:100] if ref else []
        self.events = [e for e in self.events if e[4]]
        for k in self.types:
            self[k], self[k+'Text'] = Pixmap(), Label('')
        self['event'], self['status'] = Label(''), Label('')
        for i,k in enumerate(('exit','save','star','map')):
            self['key%d'%i] = Label(labels['exit'] if not i else self.t[k])
        self['actions'] = ActionMap(['OkCancelActions','ColorActions','DirectionActions','MenuActions'], {
            'cancel':self.leave,'red':self.leave,'menu':self.menu,'ok':self.next_picture,
            'green':self.save,'yellow':self.star,'blue':self.mapping,
            'left':lambda:self.move(-1,0),'right':lambda:self.move(1,0),
            'up':lambda:self.move(0,-1),'down':lambda:self.move(0,1)}, -1)
        self.onLayoutFinish.append(self.refresh)
        self.onClose.append(lambda:compat.cancel_task(self))

    def leave(self):
        if not self.busy or getattr(self,'previewing',False):
            self.pending = None
            self.close()

    def run(self, work, done, network=False):
        if self.busy:
            return
        self.busy = True
        compat.message_style(self,False)
        compat.message_style(self,False)
        self['status'].setText(self.labels['working'])
        def finish(result):
            self.busy = self.previewing = False
            if result is None:
                compat.message_style(self,True)
                self['status'].setText(self.t['error'])
            else:
                done(result)
        compat.defer(self,work,finish,network)

    def move(self, dx, dy):
        if self.busy or not self.events:
            return
        self.index = (self.index+dx)%3
        self.pos = (self.pos+dy)%len(self.events)
        self.refresh()

    def refresh(self, message=''):
        import os
        from .speedy_xtraTitleHelper import clean_search_title, epg_ids, epg_year
        self.pending, self.options, self.paths, self.states = None, [], {}, {}
        if not self.events or not compat.storage_ready():
            compat.message_style(self,True)
            self['status'].setText(self.t['error'])
            return
        row = self.events[self.pos]
        if not compat.usable_title(row[4]):
            self['status'].setText(self.t['missing'])
            return
        self.title = clean_search_title(row[4]) or row[4]
        desc = ' '.join(str(v or '') for v in row[5:7])
        self.year, self.ids = epg_year(row[4], desc), epg_ids(desc)
        keys=compat.cache_names(row[4],self.title,year=self.year,ids=self.ids)
        if not keys:return
        self.file_title=row[4]
        self.file_key=keys[0]
        self['event'].setText(row[4]+'   '+self.year)
        compat.fit_caption(self,'event')
        self.kind = self.types[self.index]
        for kind in self.types:
            path = compat.cache_path(os.path.join(compat.cache(),kind),row[4],'.jpg',self.title,year=self.year,ids=self.ids)
            self.paths[kind] = compat.existing_image(path,True) or path
        self.path = self.paths[self.kind]
        def scan():
            return {k: (compat.picture_state(path),compat.signature(path)) for k,path in self.paths.items()}
        def display(states):
            self.states = states
            for kind,(state,_) in states.items():
                self.show_picture(kind,self.paths[kind] if state=='ok' else None)
                tag = ('▶ ' if kind==self.kind else '')+('★ ' if compat.protected(self.paths[kind]) else '')
                self[kind+'Text'].setText(tag+kind.title()+('' if state=='ok' else ' · '+self.t[state]))
            compat.message_style(self,False)
            self['status'].setText(message or self.t['hint'])
        self.run(scan,display)

    def show_picture(self,kind,path):
        from enigma import loadJPG, eSize, ePoint
        widget = self[kind]
        widget.hide()
        pix = loadJPG(path) if path else None
        if pix is not None:
            size = pix.size()
            w,h = size.width(),size.height()
            scale = min(compat.px(360)/max(1,w),compat.px(332)/max(1,h))
            w,h = max(1,int(w*scale)),max(1,int(h*scale))
            widget.instance.setScale(1)
            widget.instance.resize(eSize(w,h))
            widget.instance.move(ePoint(compat.px(200+370*self.types.index(kind))-w//2,compat.px(242)-h//2))
            widget.instance.setPixmap(pix)
            widget.show()

    def ready(self):
        return not self.busy and bool(self.paths) and bool(self.states) and compat.storage_ready()

    def next_picture(self):
        import os, tempfile, requests
        from .speedy_xtraTitleHelper import ArtworkSearch, artwork_sources, save_artwork, artwork_scale, artwork_identity
        if not self.ready():
            return
        def fetch():
            if not self.options:
                cfg = compat.config.plugins.speedy_xtraEvent
                ids = self.ids or artwork_identity(compat.cache(),self.file_key)
                search = ArtworkSearch(requests.get,cfg,self.title,self.year,ids)
                self.options = [(s,u,artwork_scale(search,s,self.kind)) for s,u in search.candidates(self.kind,artwork_sources(cfg,self.kind))]
            for attempt in range(min(len(self.options), 5)):
                source,url,scale = self.options.pop(0)
                scratch = tempfile.TemporaryDirectory(dir=compat.cache())
                path = os.path.join(scratch.name,'preview.jpg')
                if save_artwork(requests.get,url,path,scale):
                    return scratch,path,source
                scratch.cleanup()
            return False
        def preview(result):
            if result:
                self.pending = result
                self.show_picture(self.kind,result[1])
                compat.message_style(self,False)
                self['status'].setText(result[2]+'   ·   '+self.t['hint'])
            else:
                compat.message_style(self,False)
                self['status'].setText(self.t['missing'])
        self.previewing = True
        self.run(fetch,preview,True)

    def save(self):
        if not self.ready() or compat.protected(self.path):
            return
        if not self.pending:
            self.next_picture()
            return
        def apply():
            from .speedy_xtraTitleHelper import record_art
            if compat.cache_names(self.file_title,year=self.year,ids=self.ids,reserve=True)[:1]!=(self.file_key,):return False
            saved = compat.replace_picture(self.path,self.pending[1],self.states[self.kind][1])
            if saved:
                record_art(self.pending[2],'saved')
            return saved
        self.run(apply,lambda ok:self.refresh('✓' if ok else self.t['error']))

    def star(self):
        import os
        if self.ready():
            data = compat.smart_options()
            stars = data.setdefault('stars',[])
            key = self.kind+'/'+os.path.basename(self.path)
            if key in stars:
                stars.remove(key)
            elif self.states[self.kind][0]=='ok':
                stars.append(key)
            self.persist(data)

    def persist(self,data):
        try:
            compat.smart_save(data)
            self.refresh('✓')
        except Exception:
            compat.message_style(self,True)
            self['status'].setText(self.t['error'])

    def mapping(self):
        from Screens.VirtualKeyBoard import VirtualKeyBoard
        from .speedy_xtraTitleHelper import correction
        if not self.ready():
            return
        data = compat.smart_options()
        titles = data.setdefault('titles',{})
        def change(value):
            if value is None:
                return
            if value.strip():
                try:
                    correction(value)
                except ValueError:
                    compat.message_style(self,True)
                    self['status'].setText(self.t['error'])
                    return
                titles[self.title] = value
            else:
                titles.pop(self.title,None)
            self.persist(data)
        self.session.openWithCallback(change,VirtualKeyBoard,title=self.t['map']+' | 2024 | tv:123',text=titles.get(self.title,self.title))

    def repair(self):
        import os, tempfile, requests
        from .speedy_xtraTitleHelper import ArtworkSearch, artwork_sources, download_artwork
        if not self.ready():
            return
        def work():
            cfg = compat.config.plugins.speedy_xtraEvent
            search = ArtworkSearch(requests.get,cfg,self.title,self.year,self.ids)
            if compat.cache_names(self.file_title,year=self.year,ids=self.ids,reserve=True)[:1]!=(self.file_key,):return 0
            count = 0
            with tempfile.TemporaryDirectory(dir=compat.cache()) as folder:
                for kind,(state,before) in self.states.items():
                    path = self.paths[kind]
                    if state!='ok' and not compat.protected(path):
                        tmp = os.path.join(folder,kind+'.jpg')
                        if download_artwork(search,kind,tmp,artwork_sources(cfg,kind)):
                            count += int(compat.replace_picture(path,tmp,before))
            return count
        self.run(work,lambda n:self.refresh(self.t['repair']+'  '+str(n)),True)

    def menu(self):
        if self.busy:
            return
        actions = [('repair',self.repair),('storage',self.storage),('report',self.report),
                   ('channel',lambda:self.profile(False)),('group',lambda:self.profile(True)),
                   ('backup',lambda:self.snapshot(False)),('restore',lambda:self.snapshot(True))]
        self.session.openWithCallback(lambda row:row and row[1](),ChoiceBox,title=self.t['center'],list=[(self.t[k],fn) for k,fn in actions])

    def report(self):
        from .speedy_xtraTitleHelper import art_report
        self.session.open(MessageBox,'\n'.join(art_report()) or '—')

    def profile(self,group):
        from enigma import eServiceCenter
        from Screens.InfoBar import InfoBar
        if not self.ref:
            return
        data = compat.smart_options()
        table = data.setdefault('groups' if group else 'channels',{})
        try:
            if group:
                root = InfoBar.instance.servicelist.getRoot()
                members = eServiceCenter.getInstance().list(root).getContent('S',True)
                key = compat.service_key(root.toString())
                if not members:
                    raise ValueError()
            else:
                key = compat.service_key(self.ref)
        except Exception:
            compat.message_style(self,True)
            self['status'].setText(self.t['error'])
            return
        def change(row):
            if row:
                if row[1]=='reset':
                    table.pop(key,None)
                else:
                    table[key] = dict(mode=row[1],members=[compat.service_key(r) for r in members]) if group else row[1]
                self.persist(data)
        self.session.openWithCallback(change,ChoiceBox,title=self.t['group' if group else 'channel'],
            list=[('↺','reset'),(self.labels['off'],'off'),('5','5'),('20','20'),('∞','all')])

    def confirm(self,text,work):
        def start(ok):
            if ok:
                self.run(work,lambda result:self.refresh('✓ '+str(result)))
        self.session.openWithCallback(start,MessageBox,text,MessageBox.TYPE_YESNO,default=False)

    def storage(self):
        root = compat.cache()
        def show(result):
            total,free,size,plan = result
            message = self.t['storage']+'  %.1f MiB   /   %s %.1f MiB\n%s  %d  (%.1f MiB)' % (total/1048576,self.t['free'],free/1048576,self.t['delete'],len(plan),size/1048576)
            self.confirm(message,lambda:compat.remove_unused(root,plan))
        self.run(lambda:compat.storage_plan(root),show)

    def snapshot(self,restore):
        def apply(ok):
            if ok:
                try:
                    settings_snapshot(restore)
                    self.refresh('✓')
                except Exception:
                    compat.message_style(self,True)
                    self['status'].setText(self.t['error'])
        self.session.openWithCallback(apply,MessageBox,self.t['restore' if restore else 'backup']+'?',MessageBox.TYPE_YESNO,default=False)


class TextDesigner(Screen):
    """Edit a detached draft. Yellow resets only the currently selected scope."""
    def __init__(self,session,language):
        Screen.__init__(self,session)
        from Components.config import config
        self.cfg=config.plugins.speedy_xtraEvent
        self.words=compat.captions(language)['designer']
        self.draft=compat.current_styles()
        self.row=self.group=self.scope=0
        self.scopes=('*',self.cfg.skinSelect.value)
        bg,accent,sel=compat.palette()
        def pair(x,y):return '%d,%d'%(compat.px(x),compat.px(y))
        xml=['<screen name="SxeTextDesigner" flags="wfNoBorder" position="center,center" size="%s" backgroundColor="%s">'%(pair(1060,650),bg)]
        def line(key,x,y,w,h,size,color):
            xml.append('<widget name="%s" position="%s" size="%s" font="Regular;%d" foregroundColor="%s" backgroundColor="%s" halign="center" valign="center"/>'%(key,pair(x,y),pair(w,h),compat.px(size),color,bg))
            self[key]=Label('')
        line('heading',22,10,790,48,25,accent)
        xml.append(compat.clock_widget(850,10,48,accent))
        for i in range(6):
            line('row%d'%i,24,70+57*i,398,52,21,accent)
            line('value%d'%i,426,70+57*i,610,52,21,'#ffffff')
        line('sample',24,422,1012,98,28,accent)
        line('tip',24,524,1012,46,19,accent)
        for i in range(3):line('key%d'%i,18+342*i,578,340,56,18,('#ff96aa','#81efbc','#ffd166')[i])
        self.skin=compat.designer(''.join(xml)+'</screen>')
        self['actions']=ActionMap(['speedy_xtraEventAction'],dict(
            up=lambda:self.move(-1),down=lambda:self.move(1),
            left=lambda:self.change(-1),right=lambda:self.change(1),
            ok=lambda:self.change(1),cancel=self.close,red=self.close,
            green=self.save,yellow=self.reset),-2)
        self.onLayoutFinish.append(self.paint)

    def move(self,n):
        self.row=(self.row+n)%6
        self.paint()

    def change(self,n):
        if self.row==0:self.scope=1-self.scope
        elif self.row==1:self.group=(self.group+n)%len(compat.TEXT_GROUPS)
        else:
            i=self.row-2
            scope=self.scopes[self.scope]
            group=compat.TEXT_GROUPS[self.group]
            values=self.draft.setdefault(scope,{}).setdefault(group,{})
            key=compat.STYLE_KEYS[i]
            options=list(compat.STYLE_OPTIONS[i])
            if i==2:
                options=[v for v in options if v in ('','Regular',values.get(key)) or compat.typeface(v,False)]
            value=options[(options.index(values.get(key,''))+n)%len(options)]
            if value:values[key]=value
            else:values.pop(key,None)
        self.paint()

    def paint(self):
        from enigma import gFont
        from skin import parseColor
        w=self.words
        scope=self.scopes[self.scope]
        group=compat.TEXT_GROUPS[self.group]
        individual=self.draft.get(scope,{}).get(group,{})
        effective=compat.text_style(group,self.draft,scope)
        rows=[self.cfg.skinSelect.getText() if self.scope else w[7],w[15+self.group]]
        for k in compat.STYLE_KEYS:
            value=individual.get(k,'')
            if not value:value=w[8] if not self.scope else w[7]
            elif k=='weight':value=w[9 if value=='normal' else 10]
            elif k=='size':value+='%'
            rows.append(value)
        self['heading'].setText(w[0])
        for i,value in enumerate(rows):
            self['row%d'%i].setText(('▶  ' if self.row==i else '')+w[i+1])
            self['value%d'%i].setText('‹  '+value+'  ›' if self.row==i else value)
        self['tip'].setText(w[11]+'   •   ↑ ↓   /   ← →')
        for i in range(3):self['key%d'%i].setText(w[12+i])
        self['sample'].setText({'clock':'21:08:59','elapsed':'01:23:45','counter':'18 / 204',
            'number':'123 456','progress':'75 %','version':'9.3'}.get(group,w[15+self.group]+'   •   speedy_xtraEvent'))
        if group=='clock':effective.setdefault('weight','bold')
        face,size,stroke=compat.styled_font(effective,compat.px(26),compat.px(98))
        label=self['sample'].instance
        if label:
            color=parseColor(effective.get('color',compat.palette()[1]))
            label.setFont(gFont(face,size))
            label.setForegroundColor(color)
            if hasattr(label,'setBorderWidth') and hasattr(label,'setBorderColor'):
                label.setBorderColor(color)
                label.setBorderWidth(int(stroke))

    def reset(self):
        self.draft.pop(self.scopes[self.scope],None)
        self.paint()

    def save(self):
        import json
        from Components.config import configfile
        field=self.cfg.styles93
        old=field.value
        try:
            field.value=json.dumps(self.draft,separators=(',',':'),sort_keys=True)
            compat.style_data(field.value)
            field.save_forced=True
            field.save()
            configfile.save()
        except Exception:
            field.value=old
            field.save()
            self.session.open(MessageBox,self.words[31],MessageBox.TYPE_ERROR)
            return
        self.close()
