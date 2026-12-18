import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

SKILLS = Path(__file__).resolve().parents[1] / 'skills'


def load(owner, name):
    path = SKILLS / owner / 'references' / (name + '.py')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sandbox = load('security-guardrails', 'sandbox_probe')
release = load('devsecops', 'release')
review = load('defensive-review', 'isolation')


class Guardrails(unittest.TestCase):
    def test_isolated_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'مجلد').mkdir()
            (root / 'مجلد/item').write_bytes(b'fixture')
            (root / 'alias').symlink_to('مجلد/item')
            (root / 'dir').symlink_to('مجلد')
            for name in ('مجلد/item', '../probe.py', 'alias', 'dir/item', '/probe.py', 'مجلد/../alias'):
                with self.subTest(name=name):
                    p = sandbox.probe(root, name)
                    self.assertEqual(p.returncode, 0 if name == 'مجلد/item' else 2, p.stderr)


class Release(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.bundle = self.root / 'bundle'
        self.bundle.mkdir()
        for name in ('app', 'dependency'):
            (self.bundle / name).write_text(name)
        self.key = self.root / 'key'
        self.public = self.root / 'public'
        self.sig = self.root / 'sig'
        self.manifest = self.root / 'sbom.json'
        self.openssl('genpkey', '-algorithm', 'EC', '-pkeyopt', 'ec_paramgen_curve:P-256', '-out', self.key)
        self.openssl('pkey', '-in', self.key, '-pubout', '-out', self.public)

    def openssl(self, *args):
        subprocess.run(['openssl', *args], check=True, capture_output=True, timeout=10)

    def sign(self, components):
        self.manifest.write_text(json.dumps({'components': components}))
        self.openssl('dgst', '-sha256', '-sign', self.key, '-out', self.sig, self.manifest)

    def ready(self):
        return release.ready(self.bundle, self.manifest, self.sig, self.public)

    def test_extra_symlink_blocks_release(self):
        self.sign(release.inventory(self.bundle))
        (self.bundle / 'link').symlink_to('app')
        self.assertFalse(self.ready())

    def test_signed_incomplete(self):
        self.sign(release.inventory(self.bundle)[:1])
        self.assertFalse(self.ready())

    def test_unsigned_and_invalid_signature(self):
        self.manifest.write_text(json.dumps({'components': release.inventory(self.bundle)}))
        self.assertFalse(self.ready())
        self.sig.write_bytes(b'invalid')
        self.assertFalse(self.ready())

    def test_signed_and_replaced(self):
        self.sign(release.inventory(self.bundle))
        self.assertTrue(self.ready())
        (self.bundle / 'app').write_text('App')
        self.assertFalse(self.ready())


class Defensive(unittest.TestCase):
    def setUp(self):
        def isolated(tenant):
            return 'A' if tenant == 'A' else None

        def shared(tenant):
            return 'A'

        def finding(fn):
            site = {'artifactLocation': {'uri': 'test_wave6c_controls.py'},
                    'region': {'startLine': fn.__code__.co_firstlineno}}
            return {'ruleId': 'scope', 'locations': [{'physicalLocation': site}]}

        self.results = [finding(fn) for fn in (shared, isolated)]
        self.report = {'version': '2.1.0', 'runs': [{'tool': {'driver': {'name': 'fixture'}},
                                                    'results': self.results}]}
        self.checks = {('scope', 'test_wave6c_controls.py', fn.__code__.co_firstlineno): (fn, isolated)
                       for fn in (shared, isolated)}

    def test_classification(self):
        self.assertEqual(list(review.assess(self.report, self.checks).values()), ['خطر أزيل', 'إنذار كاذب'])

    def test_incomplete_and_duplicate(self):
        self.results.pop()
        with self.assertRaises(ValueError):
            review.assess(self.report, self.checks)
        self.results.append(self.results[0])
        with self.assertRaises(ValueError):
            review.assess(self.report, self.checks)

    def test_bad_repairs(self):
        key = next(iter(self.checks))
        shared, _ = self.checks[key]
        for candidate in (shared, lambda tenant: None):
            with self.assertRaises(ValueError):
                review.assess(self.report, {**self.checks, key: (shared, candidate)})
