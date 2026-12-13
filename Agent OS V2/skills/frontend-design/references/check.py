"""افحص صفحة محلية في Chromium مع ملف مستخدم مؤقت، دون خادم أو حزم Python."""
import html
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent


class Result(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.text = ''

    def handle_starttag(self, tag, attrs):
        if tag == 'pre' and ('id', 'result') in attrs:
            self.inside = True

    def handle_endtag(self, tag):
        if tag == 'pre':
            self.inside = False

    def handle_data(self, data):
        if self.inside:
            self.text += data


def main():
    browser = next((path for name in ('chromium', 'google-chrome', 'chromium-browser')
                    if (path := shutil.which(name))), None)
    if not browser:
        raise SystemExit('UNVERIFIED: يلزم Chromium محلي أو تنفيذ مصفوفة العرض يدويًا.')
    page = (ROOT / 'directory.html').read_bytes()
    if len(page) > 12 * 1024:
        raise SystemExit('FAIL: تجاوزت صفحة العينة 12 KiB.')
    checks = (ROOT / 'check.js').read_text(encoding='utf-8')
    with TemporaryDirectory() as directory:
        tmp = Path(directory)
        harness = tmp / 'display.html'
        harness.write_text(
            '<!doctype html><meta charset="utf-8"><script>' + checks + '</script>'
            '<pre id="result">UNVERIFIED</pre><iframe onload="check(this)" '
            'style="border:0;height:680px;width:390px" srcdoc="'
            + html.escape(page.decode()) + '"></iframe>', encoding='utf-8')
        run = subprocess.run([
            browser, '--headless', '--disable-background-networking', '--disable-sync',
            '--no-first-run', '--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND',
            f'--user-data-dir={tmp / "profile"}', '--window-size=1600,900', '--force-device-scale-factor=1',
            '--dump-dom', harness.as_uri(),
        ], capture_output=True, text=True, encoding='utf-8', timeout=25)
        if run.returncode:
            raise SystemExit(f'UNVERIFIED: Chromium {run.returncode}: {run.stderr[-1000:]}')
        result = Result()
        result.feed(run.stdout)
        print(result.text or 'UNVERIFIED: لم تصل نتيجة العرض.')
        return 0 if result.text.startswith('PASS\n') else 1


if __name__ == '__main__':
    raise SystemExit(main())
