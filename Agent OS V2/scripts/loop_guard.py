"""سجل محلي للحلقات؛ لا ينفذ أوامر من مدخلات الوكيل."""
import argparse
import fcntl
import hashlib
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def advance(events, action, now, value=''):
    if not events:
        if action != 'init' or not value.strip():
            raise ValueError('ابدأ بمعيار قبول محدد')
        return {'state': 'ready', 'goal': value, 'deadline': now + 1800, 'attempts': 0, 'stalls': 0}
    last = events[-1]
    if last['state'] not in ('ready', 'running'):
        raise ValueError('انتهت الحلقة؛ لا إعادة تلقائية')
    if now >= last['deadline'] or now < last['time']:
        return {**last, 'state': 'expired'}
    if last['state'] == 'ready':
        if action != 'start' or not value.strip():
            raise ValueError('المحاولة تحتاج فرضية جديدة')
        if any(e.get('hypothesis') == value for e in events):
            raise ValueError('لا تكرر الفرضية نفسها')
        return {**last, 'state': 'running', 'attempts': last['attempts'] + 1, 'hypothesis': value}
    if action not in ('pass', 'progress', 'stall', 'blocked') or not value:
        raise ValueError('محاولة معلقة؛ افحص أثرها وسجل الدليل قبل الإعادة')
    repeated = any(e.get('evidence') == value for e in events)
    if repeated and action in ('pass', 'progress'):
        raise ValueError('الدليل السابق لا يثبت تقدماً جديداً')
    stalls = last['stalls'] + 1 if action == 'stall' else 0
    state = {'pass': 'pending-verification', 'blocked': 'blocked'}.get(action, 'ready')
    if state == 'ready' and (stalls >= 2 or last['attempts'] >= 4):
        state = 'limit'
    return {**last, 'state': state, 'stalls': stalls, 'evidence': value}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    parser.add_argument('action', choices=['init','start','status','pass','progress','stall','blocked'])
    parser.add_argument('value', nargs='?', default='')
    args = parser.parse_args()
    if not re.fullmatch('[a-z0-9_-]{1,64}', args.run):
        parser.error('معرّف غير صالح')
    folder = ROOT / '.ai/loops'
    folder.mkdir(mode=0o700, exist_ok=True)
    path = folder / (args.run + '.jsonl')
    if path.is_symlink() or folder.resolve() != folder:
        parser.error('لا تستخدم روابط رمزية للسجل')
    with path.open('a+' if args.action == 'init' else 'r+', encoding='utf8') as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        log.seek(0)
        events = [json.loads(line) for line in log]
        now = int(time.time())
        if args.action == 'status':
            print(json.dumps(events[-1], ensure_ascii=False))
            return
        value = args.value.strip()
        if args.action not in ('init', 'start'):
            evidence = (ROOT / value).resolve()
            if not evidence.is_relative_to(ROOT) or not evidence.is_file() or not 0 < evidence.stat().st_size <= 2_000_000:
                parser.error('يلزم ملف دليل محلي غير فارغ')
            value = hashlib.sha256(evidence.read_bytes()).hexdigest()
        try:
            event = advance(events, args.action, now, value)
        except ValueError as exc:
            parser.error(str(exc))
        event.update(time=now, action=args.action)
        if args.action not in ('init', 'start'):
            event['file'] = str(evidence.relative_to(ROOT))
        line = json.dumps(event, ensure_ascii=False)
        log.seek(0, 2)
        log.write(line + '\n')
        print(line)
        if event['state'] in ('limit', 'expired', 'blocked'):
            raise SystemExit(2)


if __name__ == '__main__':
    main()
