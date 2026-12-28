"""Read-only Enigma2 process sampling on Linux. No packages required."""
import json
import os
import sys
import time
from pathlib import Path

PROC = Path('/proc')
VERSION = Path('/usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/version')
HZ = os.sysconf('SC_CLK_TCK')
PAGE = os.sysconf('SC_PAGE_SIZE')
RESTART_LIMIT = 60
NAMES = {'enigma2', 'enigma2.bin', 'enigma2.real'}
ERRORS = (OSError, ValueError, IndexError, KeyError)


def emit(**values):
    print(json.dumps(values), flush=True)


def name(value):
    return os.path.basename(value.strip().lower().removesuffix(' (deleted)'))


def identity(node):
    # Some builds rename the main thread. Never match arbitrary command arguments.
    try:
        if name(os.readlink(node/'exe')) in NAMES:
            return 'exe'
    except OSError:
        pass
    for field in ('comm', 'cmdline'):
        try:
            with (node/field).open('rb') as f:
                value = f.read(4096).split(b'\0', 1)[0].decode('utf-8', 'replace')
            if name(value) in NAMES:
                return field
        except OSError:
            pass
    return None


def counters(node):
    try:
        vals = dict(line.split(':', 1) for line in (node/'io').read_text().splitlines() if ':' in line)
        return {k:int(vals[k]) for k in ('read_bytes','write_bytes','rchar','wchar') if k in vals}
    except ERRORS:
        return {}


def stat_fields(node):
    # After the final ")" the list starts at field 3 (state).
    text = (node/'stat').read_bytes()
    fields = text.rsplit(b')', 1)[1].split()
    if fields[0] in (b'Z', b'X', b'x'):
        raise ValueError('Prozess beendet')
    return fields


def read_sample(node, via):
    fields = stat_fields(node)
    ticks = int(fields[11]) + int(fields[12])
    start = int(fields[19])
    rss = int(fields[21]) * PAGE
    io = counters(node)
    if start != int(stat_fields(node)[19]):
        raise ValueError('PID inzwischen neu vergeben')
    return dict(pid=int(node.name), start=start, ticks=ticks, rss=rss, io=io, via=via)


def snapshot(previous=None):
    if previous:
        node = PROC/str(previous['pid'])
        try:
            data = read_sample(node, previous['via'])
            if data['start'] == previous['start']:
                return data, ''
        except ERRORS:
            pass
    count, errors, found = 0, [], []
    for node in PROC.iterdir():
        if not node.name.isdigit():
            continue
        count += 1
        via = identity(node)
        if via:
            try:
                found.append(read_sample(node, via))
            except ERRORS as exc:
                errors.append('PID %s stat: %s' % (node.name, exc))
    if found:
        return max(found, key=lambda s:(s['via']=='exe', s['start'], s['rss'])), ''
    why = 'Enigma2 nicht messbar: %d Prozesse unter /proc geprueft (exe, comm, cmdline).' % count
    if errors:
        why += ' ' + '; '.join(errors[:3])
    return None, why


def metrics(data, prev, interval):
    result = dict(pid=data['pid'], start_ticks=data['start'], detected_by=data['via'],
                  rss_mib=round(data['rss']/1048576, 2))
    io = data['io']
    result['io_status'] = ('storage' if 'read_bytes' in io and 'write_bytes' in io else
                           'logical_only' if 'rchar' in io and 'wchar' in io else 'unavailable')
    if not prev or (data['pid'],data['start']) != (prev['pid'],prev['start']):
        result['event'] = 'baseline'
        return result
    if interval <= 0 or data['ticks'] < prev['ticks']:
        raise ValueError('Ungueltiges CPU-Messintervall')
    result['interval_s'] = round(interval, 5)
    result['cpu_one_core_pct'] = round(100*(data['ticks']-prev['ticks'])/(HZ*interval), 2)
    for k,v in io.items():
        old = prev['io'].get(k)
        if old is not None and v >= old:
            result[k] = v-old
    return result


def measure(seconds):
    if not 1 <= seconds <= 86400:
        raise ValueError('Messdauer 1 bis 86400 Sekunden')
    prev, why = snapshot()
    if prev is None:
        raise RuntimeError(why+' GUI starten und Berechtigungen pruefen. Messung abgebrochen.')
    start = last = time.monotonic()
    status = metrics(prev,None,0)['io_status']
    emit(version=VERSION.read_text().strip() if VERSION.exists() else 'unknown',
         seconds=seconds, clock_ticks=HZ, page_size=PAGE, **metrics(prev,None,0))
    if status != 'storage':
        emit(event='warning', message='Keine vollstaendigen Speicher-I/O-Zaehler in /proc/%s/io. CPU und RAM werden gemessen.' % prev['pid'])
    due = start + 1
    gap = None
    samples = 0
    last_pid = prev['pid']
    while due <= start + seconds:
        time.sleep(max(0, due-time.monotonic()))
        data, why = snapshot(prev)
        now = time.monotonic()
        elapsed = round(now-start, 3)
        if data is None:
            if gap is None:
                gap = now
                emit(elapsed=elapsed,event='waiting_for_gui',previous_pid=last_pid,detail=why)
            if now-gap >= RESTART_LIMIT:
                raise RuntimeError(why+' GUI nach 60 Sekunden nicht wieder gestartet.')
        else:
            report = metrics(data,prev,now-last)
            if report.get('event') == 'baseline':
                report.update(event='new_process_baseline',previous_pid=last_pid)
            else:
                samples += 1
            if report['io_status'] != status:
                status = report['io_status']
                report['io_changed'] = True
            emit(elapsed=elapsed,**report)
            last_pid = data['pid']
            gap = None
        prev, last = data, now
        due += 1
        if due < now:
            due = now + 1
    if not samples or gap is not None:
        raise RuntimeError('Messung unvollstaendig: kein gueltiges Intervall oder GUI noch nicht zurueck.')


if __name__ == '__main__':
    try:
        measure(int(sys.argv[1]) if len(sys.argv)>1 else 180)
    except (RuntimeError,OSError,ValueError) as error:
        emit(event='error',message=str(error))
        sys.exit('FEHLER: '+str(error))
