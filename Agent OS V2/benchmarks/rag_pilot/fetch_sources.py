"""تنزيل قائمة مغلقة من 12 وثيقة أولية عامة لتجربة محلية فقط."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
from urllib.request import HTTPRedirectHandler, Request, build_opener

SOURCES = (
    ('gfx-transform', 'graphics.rendering', 'KhronosGroup/glTF', 'extensions/2.0/Khronos/KHR_texture_transform/README.md'),
    ('gfx-emissive', 'graphics.rendering', 'KhronosGroup/glTF', 'extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md'),
    ('gfx-variants', 'graphics.rendering', 'KhronosGroup/glTF', 'extensions/2.0/Khronos/KHR_materials_variants/README.md'),
    ('gfx-basisu', 'graphics.rendering', 'KhronosGroup/glTF', 'extensions/2.0/Khronos/KHR_texture_basisu/README.md'),
    ('infra-probes', 'infra.reliability', 'kubernetes/website', 'content/en/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes.md'),
    ('infra-spread', 'infra.reliability', 'kubernetes/website', 'content/en/docs/concepts/scheduling-eviction/topology-spread-constraints.md'),
    ('infra-eviction', 'infra.reliability', 'kubernetes/website', 'content/en/docs/concepts/scheduling-eviction/node-pressure-eviction.md'),
    ('infra-statefulset', 'infra.reliability', 'kubernetes/website', 'content/en/docs/concepts/workloads/controllers/statefulset.md'),
    ('a11y-listbox', 'design.accessibility', 'w3c/aria-practices', 'content/patterns/listbox/listbox-pattern.html'),
    ('a11y-dialog', 'design.accessibility', 'w3c/aria-practices', 'content/patterns/dialog-modal/dialog-modal-pattern.html'),
    ('a11y-checkbox', 'design.accessibility', 'w3c/aria-practices', 'content/patterns/checkbox/checkbox-pattern.html'),
    ('a11y-spinbutton', 'design.accessibility', 'w3c/aria-practices', 'content/patterns/spinbutton/spinbutton-pattern.html'),
)
MAX_BYTES = 512 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def get(opener, url):
    request = Request(url, headers={'User-Agent': 'Agent-OS-RAG-local-pilot', 'Accept-Encoding': 'identity'})
    with opener.open(request, timeout=25) as response:
        data = response.read(MAX_BYTES + 1)
    if not data or len(data) > MAX_BYTES:
        raise ValueError('وثيقة فارغة أو تجاوزت الحد المعلن')
    return data


def fetch(destination, revision_file=None):
    os.umask(0o077)
    destination.mkdir(mode=0o700)
    opener = build_opener(NoRedirect())
    repos = {repo for _, _, repo, _ in SOURCES}
    revisions = (json.loads(revision_file.read_text(encoding='utf-8')) if revision_file else
                 {repo:json.loads(get(opener, f'https://api.github.com/repos/{repo}/commits/HEAD'))['sha']
                  for repo in sorted(repos)})
    if set(revisions) != repos or not all(re.fullmatch('[a-f0-9]{40}', sha) for sha in revisions.values()):
        raise ValueError('مراجع المشروع ليست بصمات Git مثبتة')
    documents = []
    for key, domain, repo, path in SOURCES:
        sha = revisions[repo]
        url = f'https://raw.githubusercontent.com/{repo}/{sha}/{path}'
        data = get(opener, url)
        data.decode('utf-8')
        local = key + Path(path).suffix
        (destination / local).write_bytes(data)
        documents.append(dict(id=key, domain=domain, repository=repo, revision=sha, path=path,
                              bytes=len(data), file=local, uri=f'https://github.com/{repo}/blob/{sha}/{path}',
                              sha256=hashlib.sha256(data).hexdigest()))
    (destination / 'manifest.json').write_text(json.dumps(documents, indent=2) + '\n', encoding='utf-8')
    (destination / 'revisions.json').write_text(json.dumps(revisions, indent=2) + '\n', encoding='utf-8')
    print(f'{len(documents)} وثيقة عامة مثبّتة؛ {sum(d["bytes"] for d in documents)} بايت')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='مجلد جديد خاص للتجربة؛ لا يُستبدل مجلد موجود')
    parser.add_argument('--revisions', type=Path, help='ملف البصمات السابق لإعادة التجربة')
    opts = parser.parse_args()
    fetch(opts.destination, opts.revisions)
