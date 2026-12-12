"""نسخ احتياطي باتجاه واحد؛ يتوقف عند تعارض الفروع أو وجود تغييرات مرحّلة يدويًا."""
import os, re, subprocess, sys, tempfile, time
from pathlib import Path

REPO = 'ips0ten/agent-os'
URL = 'https://github.com/' + REPO + '.git'
os.chdir(Path.home()/'agent-os')
os.environ.update(GH_CONFIG_DIR=str(Path.home()/'.config/gh-agent-os'), GIT_TERMINAL_PROMPT='0', GH_PROMPT_DISABLED='1')
for key in ('GH_TOKEN','GITHUB_TOKEN','GH_HOST'):
    os.environ.pop(key, None)

def run(*args):
    return subprocess.check_output(args).decode().strip()

def git(*args):
    return run('git',*args)

def require(ok, message):
    if not ok:
        raise SystemExit(message)

pattern = re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[\w]{35,}|\bsk-[A-Za-z0-9_-]{27,}|AKIA(?!IOSFODNN7EXAMPLE)[A-Z0-9]{16}|-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----|AIza[\w-]{35}|xox[baprs]-[\w-]{20,}|https?://[^/\s:]+:[^/\s@]+@|eyJ[\w-]{12,}\.eyJ[\w-]{12,}\.[\w-]{12,}')

def scan(tree):
    entries = subprocess.check_output(['git','ls-tree','-rz',tree]).split(b'\0')
    with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
        for entry in filter(None,entries):
            meta,name=entry.split(b'\t',1)
            mode,kind,sha=meta.split()
            require(kind==b'blob','مستودع متداخل: '+os.fsdecode(name))
            p.stdin.write(sha+b'\n'); p.stdin.flush()
            size=int(p.stdout.readline().split()[2])
            require(size<20_000_000,'ملف كبير: '+os.fsdecode(name))
            data=p.stdout.read(size+1)
            if pattern.search(data) or re.search(rb'(^|/)(\.env($|\.)|\.ssh/|\.expert-graph/|\.backups/|id_rsa$|id_ed25519$|auth\.json$|credentials\.json$|[^/]+\.(pem|key|pfx|db|sqlite|tar\.gz)$)',name,re.I):
                raise SystemExit('راجع احتمال وجود بيانات خاصة: '+os.fsdecode(name))
        p.stdin.close()

def sync():
    require(git('branch','--show-current')=='main' and git('remote','get-url','--push','origin')==URL,'فرع أو وجهة غير متوقعة')
    require(not any(Path('.git',x).exists() for x in ['MERGE_HEAD','CHERRY_PICK_HEAD','REVERT_HEAD','rebase-merge','rebase-apply','index.lock']),'عملية Git أخرى')
    require(not git('diff','--cached','--name-only'),'توجد تغييرات مرحّلة يدويًا')
    before=git('rev-parse','HEAD')
    tracked = ('-u','--','.',':(exclude).ai/**',':(exclude)**/.ai/**',':(exclude)legacy/**',':(exclude).github/**')
    if git('diff','--name-only',*tracked[1:]):
        with tempfile.TemporaryDirectory() as d:
            os.environ['GIT_INDEX_FILE']=d+'/index'
            git('read-tree',before);git('add',*tracked)
            tree=git('write-tree');scan(tree)
            time.sleep(5)
            git('add',*tracked)
            require(tree==git('write-tree'),'التعديلات لا تزال مستمرة')
            del os.environ['GIT_INDEX_FILE']
            lock=Path('.git/index.lock')
            with lock.open('xb') as f:
                try:
                    require(git('rev-parse','HEAD')==before and not git('diff','--cached','--name-only') and git('branch','--show-current')=='main','تغيرت حالة Git')
                    f.write(Path(d+'/index').read_bytes());f.flush()
                    commit=git('commit-tree',tree,'-p',before,'-m','مزامنة تعديلات Agent OS '+time.strftime('%Y-%m-%d %H:%M:%S'))
                    git('update-ref','-m','مزامنة Agent OS','refs/heads/main',commit,before)
                except BaseException:
                    lock.unlink()
                    raise
                os.replace(lock,'.git/index')
    head=git('rev-parse','HEAD')
    prev=git('for-each-ref','--format=%(objectname)','refs/remotes/origin/main')
    if prev==head or sys.argv[1:]==['--local-only']: return
    require(run('gh','api','user','--jq','.login')=='ips0ten','تحقق من الحساب')
    require(run('gh','api','repos/'+REPO,'--jq','.full_name')==REPO,'المستودع غير متاح')
    require(prev and subprocess.run(['git','merge-base','--is-ancestor',prev,head]).returncode==0,'راجع تباعد الفرعين قبل الرفع')
    subprocess.run([str(Path.home()/'.local/lib/agent-os/gitleaks'),'git','--redact','--ignore-gitleaks-allow','--max-archive-depth=1','--config',str(Path.home()/'.local/lib/agent-os/gitleaks.toml'),'--log-opts='+prev+'..'+head,'.'],check=True)
    commits=git('rev-list',head,*(['^'+prev] if prev else [])).splitlines()
    for sha in commits: scan(sha)
    git('-c','credential.helper=','-c','credential.helper=!/usr/bin/gh auth git-credential','push','origin',head+':refs/heads/main')
    print('تم رفع',head)

if __name__=='__main__':
    if sys.argv[1:]==['--check']:
        scan(git('write-tree'));print('SCAN_OK')
    else: sync()
