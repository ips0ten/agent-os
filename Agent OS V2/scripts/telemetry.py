"""أثر محلي محدود: لا نصوص استعلامات أو أوامر أو وسائط أو رسائل أخطاء."""
import hashlib
import os
from pathlib import Path
import re
import sqlite3
import time
import atexit

_connection=None
_identity=None


def close():
    global _connection
    if _connection is not None:
        _connection.close()
        _connection=None


atexit.register(close)

VIEWS = ('receipt','live','trace','stats','audit','coverage')
EXTERNAL = ('blender','ffmpeg','ffprobe','aria2c','git','pytest','read','edit','write','bash','other','check','node','playwright')
INTERNAL = ('context','read','search','reference','brief')
SESSION = os.environ.get('AGENT_OS_SESSION') or os.urandom(16).hex()


def token(session):
    if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_-]{0,63}',session):
        raise ValueError('session')
    return hashlib.sha256(session.encode()).hexdigest()


def connect():
    folder = Path.home()/'.local/share/agent-os'
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    file = folder/'telemetry.db'
    if folder.is_symlink() or folder.stat().st_uid != os.getuid() or folder.stat().st_mode & 0o022:
        raise OSError('unsafe directory')
    for suffix in ('-wal','-shm','-journal'):
        if Path(str(file)+suffix).is_symlink():raise OSError('unsafe companion')
    fd=os.open(file,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        info=os.fstat(fd)
        if info.st_uid!=os.getuid() or info.st_nlink!=1 or info.st_mode & 0o077:
            raise OSError('unsafe file')
    finally:
        os.close(fd)
    global _identity,_connection
    identity=(os.getpid(),file,info.st_dev,info.st_ino)
    if _connection is not None and identity==_identity:
        return _connection
    close()
    db=sqlite3.connect(file,timeout=.04)
    db.row_factory=sqlite3.Row
    try:
        db.executescript('''PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, sid TEXT, ts REAL, op TEXT,
        skill TEXT, file TEXT, ms REAL, status TEXT, alert TEXT, searches INTEGER);
        CREATE INDEX IF NOT EXISTS by_task ON events(sid,id);
        CREATE INDEX IF NOT EXISTS by_file ON events(sid,file);''')
        _identity,_connection=identity,db
        return db
    except Exception:
        db.close()
        raise


def record(session,op,status,ms,skill='',file='',scope='',searches=0):
    # skill وfile من مسار MCP المقروء بعد نجاح التحقق فقط، لا من وسائط hook.
    try:
        sid=token(session)
        if op not in INTERNAL and op not in {'tool:'+t for t in EXTERNAL}: raise ValueError
        if status not in ('start','ok','error') or not 0<=ms<1e10: raise ValueError
        alerts=[]
        with connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if file and db.execute('SELECT count(*) FROM events WHERE sid=? AND file=?',(sid,file)).fetchone()[0]>=2:
                alerts.append('repeat-read>=3: '+file)
            if skill:
                row=db.execute("SELECT skill FROM events WHERE sid=? AND skill<>'' AND status='ok' ORDER BY id LIMIT 1",(sid,)).fetchone()
                owner=row[0] if row else (scope or skill)
                if owner!=skill: alerts.append('out-of-scope: '+skill+' / '+owner)
            db.execute('INSERT INTO events VALUES(NULL,?,?,?,?,?,?,?,?,?)',
                (sid,time.time(),op,skill,file,round(ms,3),status,'; '.join(alerts),searches))
        return alerts
    except (sqlite3.Error,OSError,ValueError,RuntimeError):
        return ['unobserved']


def report(view,session):
    if view not in VIEWS: raise ValueError('view')
    sid=token(session)
    try:
        with connect() as db:
            if view in ('trace','live','audit'):
                clause=" AND alert<>''" if view=='audit' else ''
                rows=db.execute('SELECT id,ts,op,skill,file,ms,status,alert,searches FROM events WHERE sid=?'+clause+' ORDER BY id DESC LIMIT ?', (sid,10 if view=='live' else 100))
                return {'view':view,'events':list(reversed([dict(r) for r in rows]))}
            totals=db.execute("SELECT count(*),sum(searches),sum(file LIKE '%/references/%' OR op='reference' AND status='ok'),sum(ms) FROM events WHERE sid=?",(sid,)).fetchone()
            if view=='stats':
                return {'view':view,'operations':[dict(r) for r in db.execute('SELECT op,status,count(*) AS n,round(sum(ms),3) AS ms FROM events WHERE sid=? GROUP BY op,status',(sid,))]}
            skills={}
            for name,depth in db.execute("""SELECT skill,max(CASE WHEN file LIKE '%/references/upstream/%' THEN 3 WHEN file LIKE '%/references/%' THEN 2 WHEN file LIKE '%/SKILL.md' THEN 1 ELSE 0 END) FROM events WHERE sid=? AND skill<>'' AND status='ok' GROUP BY skill""",(sid,)):
                skills[name]=('scope','SKILL.md','local','upstream')[depth]
            tools=[dict(r) for r in db.execute("SELECT substr(op,6) AS tool,status,count(*) AS n,round(sum(ms),3) AS ms FROM events WHERE sid=? AND op LIKE 'tool:%' GROUP BY op,status",(sid,))]
            coverage={'skills':skills,'tools':tools or 'unobserved','outside_hooks':'unobserved'}
            if view=='coverage':return {'view':view,**coverage}
            alerts=[r[0] for r in db.execute("SELECT DISTINCT alert FROM events WHERE sid=? AND alert<>'' LIMIT 10",(sid,))]
            checks=[t['status'] for t in tools if t['tool'] in ('pytest','check') and t['status']!='start']
            return {'title':'Agent OS Receipt','observed':bool(totals[0]),**coverage,'fts5':totals[1] or 0,'references':totals[2] or 0,'operation_ms':round(totals[3] or 0,3),'verification':('error' if 'error' in checks else 'ok') if checks else 'unobserved','alerts':alerts}
    except (OSError,sqlite3.Error,RuntimeError):
        return {'view':view,'observed':False,'status':'unobserved'}


if __name__=='__main__':
    import argparse,json
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=('event',*VIEWS))
    parser.add_argument('--session',required=True)
    parser.add_argument('--tool',choices=EXTERNAL)
    parser.add_argument('--status',choices=('start','ok','error'))
    parser.add_argument('--ms',type=float,default=0)
    args=parser.parse_args()
    if args.action=='event':
        if not args.tool or not args.status: parser.error('tool/status')
        if record(args.session,'tool:'+args.tool,args.status,args.ms):raise SystemExit(1)
    else: print(json.dumps(report(args.action,args.session),ensure_ascii=False))
