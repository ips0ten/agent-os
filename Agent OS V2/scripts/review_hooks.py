"""قالب JSON محلي؛ لا يثبّت خطافات أوامر المضيف تلقائيًا. الخروج 2 يعني المنع."""
import argparse
import ast
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# لا نحلل لغة الصدفة. الاستثناءات الوحيدة سلاسل حرفية مراجعة لا تقبل وسائط إضافية.
READ_ONLY = {'pwd', 'git status --short', 'git diff --stat --no-ext-diff'}


def pre(event):
    tool = event['tool_name']
    args = event['tool_input']
    if not isinstance(args, dict):
        return False
    if tool in ('Bash', 'Shell'):
        return set(args) == {'command'} and args['command'] in READ_ONLY
    if tool == 'compose_message':
        return (set(args) == {'action', 'subject', 'body'} and args['action'] == 'draft'
                and all(isinstance(v, str) for v in args.values()))
    return False


def post(root=ROOT):
    # لا تُستمد أسماء الحزم أو الأوامر من الحمولة. لا يُفعّل إلا في نسخة موثوقة معزولة.
    commands = ([sys.executable, '-B', '-m', 'tabnanny', 'scripts'],
                [sys.executable, '-B', 'scripts/check.py'],
                [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'scripts', '-q'])
    ok = True
    for source in sorted((root/'scripts').glob('*.py')):
        try:
            ast.parse(source.read_text(), filename=source.name)
        except SyntaxError:
            ok = False
    for cmd in commands:
        try:
            result = subprocess.run(cmd, cwd=root, stdin=subprocess.DEVNULL, capture_output=True, timeout=180)
            passed = result.returncode == 0 and not (cmd[2:4] == ['-m', 'tabnanny'] and result.stdout)
        except (OSError, subprocess.TimeoutExpired):
            passed = False
        print(json.dumps({'check': cmd[2:], 'passed': passed}), file=sys.stderr)
        ok = ok and passed
    return ok


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project-root', type=Path, default=ROOT)
    root = parser.parse_args().project_root
    try:
        if not root.is_absolute() or not (root/'scripts/check.py').is_file():
            return 2
        root = root.resolve(strict=True)
        event = json.load(sys.stdin)
        kind = event['hook_event_name']
        if kind == 'PreToolUse':
            ok = pre(event)
        elif kind == 'PostToolUse' and event['tool_name'] in ('Edit', 'Write', 'MultiEdit', 'apply_patch'):
            if 'cwd' not in event or not Path(event['cwd']).resolve(strict=True).is_relative_to(root):
                return 2
            ok = post(root)
        else:
            ok = False
    except (ValueError, KeyError, TypeError, OSError):
        ok = False
    if not ok:
        print('إيقاف: يتطلب مراجعة مستقلة أو فشل التحقق.', file=sys.stderr)
    return 0 if ok else 2


if __name__ == '__main__':
    raise SystemExit(main())
