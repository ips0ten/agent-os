import collections
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from expert_index import load, ACTIVE, CAP, location
from expert_corpus import CORPUS,quality_issue
from expert_reranker import verify
import agent_os_mcp
from hybrid_gate import Lexical, fuse, select, response, unsupported_identifier


class Hybrid(unittest.TestCase):
    def test_sparse_exact_terms_fts_syntax_and_arabic(self):
        index = Lexical(['النسخ الاحتياطي للملفات', 'Reactive SwiftUI list', 'Excel workbook'])
        self.assertEqual(index.rank('SwiftUI " OR NEAR(*)'), [1])
        self.assertEqual(index.rank('النَّسخ الإحتياطي'), [0])
        self.assertEqual(index.rank('" * :!'), [])
        self.assertTrue(unsupported_identifier('layout in SwiftUI', {'layout', 'excel'}))
        self.assertFalse(unsupported_identifier('layout in SwiftUI', {'swiftui'}))

    def test_fusion_uses_independent_ranks(self):
        self.assertEqual(fuse([0, 1, 2], [3, 1])[:2], [1, 0])
        self.assertEqual(fuse([0, 1], []), [0, 1])
        self.assertEqual(fuse([], [3]), [3])

    def test_reject_each_row_no_fill_and_no_evidence(self):
        rows=[{'score':s} for s in (0.93, 0.95, 0.8, 0.79)]
        self.assertEqual([r['score'] for r in select(rows, 0.8, 10)], [0.95, 0.93])
        self.assertEqual(len(select(rows, 0.8, 1)), 1)
        self.assertEqual(response(select(rows, 0.95, 10))['status'], 'no_evidence')
        self.assertEqual(response([])['evidence'], [])
        with self.assertRaises(ValueError):select([{'score':math.nan}], 0, 1)

    def test_unavailable_is_not_a_negative_judgment(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(agent_os_mcp,'ROOT',Path(temp)):
            result=agent_os_mcp.agent_os_search('نقل النسخ',semantic=True)
        self.assertEqual(result['status'],'unavailable')
        self.assertNotIn('abstained',result)

    def test_model_tampering_rejected_before_loading(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'model.onnx';path.write_bytes(b'bad')
            with self.assertRaises(ValueError):verify(path,3,'0'*64)
            link=Path(temp)/'alias.onnx';link.symlink_to(path)
            with self.assertRaises(ValueError):verify(link,3,'0'*64)

    def test_headers_are_not_operational_evidence(self):
        self.assertTrue(quality_issue('---\nname: animation\ndescription: Use this to render an animation.',''))
        self.assertTrue(quality_issue('.ie n .ds m header',''))
        self.assertTrue(quality_issue('Use this file only when permitted.','License'))

    def test_new_namespace_and_source_lock(self):
        original, old=load();key, rows=load(ACTIVE)
        self.assertNotEqual(location(original),location(key))
        self.assertEqual(len(old),652)
        self.assertEqual({r['domain'] for r in old},{r['domain'] for r in rows})
        counts=collections.Counter(r['domain'] for r in rows)
        self.assertTrue(250<=CAP<=300 and max(counts.values())<=CAP)
        self.assertGreater(max(counts.values()),48)
        self.assertNotRegex(json.dumps(rows),r'(?i)rfc[ -]?9110|rfc-editor|ardge-hf|system prompt')
        summary=json.loads((CORPUS/f'{ACTIVE}.json').read_text())
        self.assertEqual(len(rows)+sum(summary['excluded'].values()),8661)
