"""بناء ذراعي GraphRAG التجريبيين في مجلد /tmp خاص، دون كتابة فهرس المشروع."""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / '.expert-graph/knowledge.sqlite'


def checksum(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def snapshot(source, destination):
    with (closing(sqlite3.connect(source.resolve().as_uri() + '?mode=ro', uri=True)) as conn,
          closing(sqlite3.connect(destination)) as output):
        conn.backup(output)


def ingest(database, prepared, check_only=False):
    args = [sys.executable, '-B', '-m', 'expert_graph.ingest', '--db', str(database),
            '--input', str(prepared/'input.jsonl'), '--evaluations', str(prepared/'evaluations.json'),
            '--model-dir', str(ORIGINAL.parent/'model')]
    if check_only:
        args.append('--check-only')
    env = dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    return json.loads(subprocess.check_output(args, cwd=ROOT, env=env, timeout=240))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prepared', type=Path, required=True)
    prepared = p.parse_args().prepared.resolve(strict=True)
    start = checksum(ORIGINAL)
    directory = Path(tempfile.mkdtemp(dir='/tmp', prefix='agent-os-pilot-index-'))
    control, pilot = directory/'control.sqlite', directory/'pilot.sqlite'
    frozen = ingest(pilot, prepared, check_only=True)
    if pilot.exists() or frozen['rejected'] or not frozen['validated']:
        raise RuntimeError('لم تتطابق دفعة الفحص مع الوحدات المجتازة؛ لا بناء للنسختين')
    snapshot(ORIGINAL, control)
    snapshot(control, pilot)
    initial = checksum(control)
    result = ingest(pilot, prepared)
    if (result.get('inserted') != frozen['validated'] or result.get('rejected') or result.get('updated')
            or checksum(ORIGINAL) != start or checksum(control) != initial):
        raise RuntimeError('تغير الأصل أو نقصت الدفعة؛ لا تعتمد هذه التجربة')
    report = {'directory':str(directory), 'original_sha256':start, 'control_sha256':initial,
              'pilot_sha256':checksum(pilot), 'prepared_sha256':checksum(prepared/'input.jsonl'),
              'evaluation_sha256':checksum(prepared/'evaluations.json'), 'pilot_publication':result,
              'check_only':frozen, 'original_written':False}
    (directory/'stage.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
