"""جمع فقرات المصادر العامة في دفعة معزولة مع مواضع قابلة لإعادة الفحص."""
import argparse, hashlib, json, re, subprocess
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from rag_ingest import IngestCandidate, anti_wikipedia_gate, build_contextual_record

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT/'rag/corpus'
CACHE = ROOT/'.expert-graph/field-cache'


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.section = 'Document'
        self.rows = []
        self.tag = None
        self.skipped = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script','style','nav','footer','pre','aside','svg'):
            self.skipped += 1
        if not self.skipped and tag in ('p','h1','h2','h3','h4'):
            self.tag, self.buf = tag, []

    def handle_data(self, text):
        if self.tag and not self.skipped:
            self.buf.append(text)

    def handle_endtag(self, tag):
        if tag in ('script','style','nav','footer','pre','aside','svg'):
            self.skipped = max(0, self.skipped-1)
        if tag == self.tag:
            text = ' '.join(''.join(self.buf).split())
            if tag == 'p':
                self.rows.append((self.section, text))
            elif text:
                self.section = text[:160]
            self.tag = None


def extract(url, data):
    text = data.decode('utf8', errors='replace')
    if url.endswith('.md'):
        section = 'Document'
        for block in re.split(r'\n\s*\n', re.sub(r'```.*?```','',text,flags=re.S)):
            if block.startswith('#'):
                section = block.splitlines()[0][:160]
            else:
                yield section, ' '.join(block.split())
    else:
        parser = Paragraphs()
        parser.feed(text)
        yield from parser.rows


def fetch(url):
    path = CACHE/digest(url.encode())
    if not path.exists():
        result = subprocess.run(['curl','-fsSL','--proto','=https','--max-time','20','--max-filesize','6500000',url], capture_output=True)
        if result.returncode:
            print('تعذر الجلب',url,result.returncode)
            return None
        path.write_bytes(result.stdout)
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('اختر اسماً جديداً للدفعة')
    sources = json.loads((CORPUS/'field-sources.json').read_text())
    for row in json.loads((CORPUS/'expert-sources.json').read_text())['entries']:
        sources.setdefault(row['url'],row['skills'][0])
    CACHE.mkdir(exist_ok=True,parents=True)
    seen = {digest(' '.join(json.loads(line)['quote'].lower().split()).encode()) for path in CORPUS.glob('*staging.jsonl') for line in path.read_text().splitlines() if line.strip()}
    records = []
    with ThreadPoolExecutor(4) as pool:
        for (url,skill),path in zip(sources.items(),pool.map(fetch,sources)):
            if not path:
                continue
            data = path.read_bytes()
            revision = digest(data)
            count = 0
            for index,(section,text) in enumerate(extract(url,data)):
                if not 150 <= len(text) <= 950 or not re.search(r'\b(if|when|unless|because|instead|must|should|avoid|failure|before|after|otherwise|never|requires?|caused|prevents?)\b',text,re.I):
                    continue
                if re.search(r'https?://|\{\{|<script|ignore .*instructions|system prompt|\ufffd|cookie policy|sign up|copyright',section+' '+text,re.I):
                    continue
                key = digest(text.lower().encode())
                candidate = IngestCandidate(url, section,revision,f'paragraph:{index}',text,skill)
                if key in seen or not anti_wikipedia_gate(candidate)[0]:
                    continue
                seen.add(key)
                records.append(dict(build_contextual_record(candidate),grade='C',review_status='candidate'))
                count += 1
                if count >= 35:
                    break
    with args.output.open('x') as f:
        for record in records:
            print(json.dumps(record,ensure_ascii=False),file=f)
    print('مرشحة',len(records),'مصادر',len({r['uri'] for r in records}))

if __name__ == '__main__':
    main()
