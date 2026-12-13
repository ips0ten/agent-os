"""حدود اختيار النية والدليل، بلا نموذج خارجي أو فهرس دائم."""
from contextlib import closing
from hashlib import file_digest
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import retrieval
from .db import connect
from .test_runtime import FixedEncoder


SNAPSHOT = Path(__file__).resolve().parents[1]/'.expert-graph/knowledge.sqlite'


class SemanticCandidateTests(unittest.TestCase):
    def test_general_boundaries_without_fragmenting_identifiers(self):
        split = retrieval._facets
        self.assertEqual(split('check alpha values; measure beta output'),
                         ('check alpha values', 'measure beta output'))
        self.assertEqual(split('راجع طبقة العرض ثم افحص سلوك الواجهة'),
                         ('راجع طبقة العرض', 'افحص سلوك الواجهة'))
        for query in ('compare alpha and beta', 'compare API.v2 with API.v1', 'جلسة واحدة'):
            self.assertEqual(split(query), (query,))

    def test_near_but_indistinguishable_neighbours_abstain(self):
        self.assertIsNone(retrieval._semantic_winner([(1, .2), (2, .2), (3, .2)]))
        self.assertIsNone(retrieval._semantic_winner([(1, .65), (2, .85), (3, .95)]))
        self.assertEqual(retrieval._semantic_winner([(1, .4), (2, .75), (3, .77)])[0], 1)

    def test_small_scope_needs_stronger_absolute_support(self):
        self.assertIsNone(retrieval._semantic_winner([]))
        self.assertIsNone(retrieval._semantic_winner([(4, .55)]))
        self.assertEqual(retrieval._semantic_winner([(4, .4)])[0], 4)

    @unittest.skipUnless(SNAPSHOT.is_file(), 'تحتاج لقطة التطوير المحلية')
    def test_two_facets_read_filtered_snapshot_and_respect_packet_limit(self):
        # اصطناع متجهي سؤال من صفين حاليين، لا ملصقات أو استعلامات قياس.
        with TemporaryDirectory() as tmp:
            db = Path(tmp)/'copy.sqlite'
            wal = Path(str(SNAPSHOT)+'-wal')
            self.assertFalse(wal.exists() and wal.stat().st_size)
            copyfile(SNAPSHOT, db)
            with db.open('rb') as f:
                self.assertEqual(file_digest(f, 'sha256').hexdigest(),
                                 '9d669d18fb4ff879d0d21bb7285792f7412c0f098723c1c6cb1f6e001cfdd509')
            with closing(connect(db, readonly=True)) as conn:
                first, second = conn.execute('SELECT e.id, v.embedding FROM gfx_vec v JOIN evidence e '
                    "ON e.rowid=v.rowid WHERE e.workspace_profile='' ORDER BY e.rowid LIMIT 2").fetchall()
            query = 'inspect first aspect; examine second aspect'
            args = dict(query=query, mode='deep', domain_hint='graphics.rendering')
            class FixtureEncoder(FixedEncoder):
                def encode_query(self, q):
                    return second[1] if q.startswith('examine') else first[1]
            with patch.object(retrieval, 'Encoder', FixtureEncoder):
                reader = retrieval.Retriever(db, strategy='semantic_facets')
                def ids(engine, request):
                    return [p['evidence_id'] for p in engine.search(request)[0]['packets']]
                self.assertEqual(set(ids(reader, args)), {first[0], second[0]})
                self.assertEqual(ids(reader, args | {'top_k':1}), [first[0]])
                self.assertEqual(ids(reader, args | {'mode':'fast'}), [first[0]])
                self.assertEqual(ids(reader, args | {'filters':{'platform':'absent-platform'}}), [])
                isolated = retrieval.Retriever(db, workspace_profile='isolated', strategy='semantic_facets')
                self.assertEqual(ids(isolated, args), [])
                budget = reader.encoder.token_count
                reader.encoder.token_count = lambda text: budget(text) + 1200
                self.assertEqual(reader.search(args)[0]['status'], 'partial')

    def test_unknown_strategy_fails_before_db_access(self):
        with self.assertRaisesRegex(ValueError, 'strategy'):
            retrieval.Retriever('/nonexistent', strategy='semantci')
