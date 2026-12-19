"""اختبارات نصية فقط دون إنشاء مشهد أو تنفيذ رندر."""
import unittest
from cinema import CATALOG, ROOT, reference
from prompt_compiler import compile_prompt
from agent_os_mcp import agent_os_search, agent_os_read


CASES = [
    ('screenwriting', 'human-writing-and-comms', 'كتابة السيناريو', 'Screenwriting'),
    ('directing', 'video-production', 'الإخراج السينمائي', 'Cinematic Directing'),
    ('acting', 'character-pipeline', 'الأداء التمثيلي', 'Character Acting'),
    ('lookdev', 'blender-production', 'تطوير المظهر الواقعي', 'Photorealistic Look Development'),
    ('cinematography', 'blender-production', 'التصوير السينمائي', 'Cinematography'),
    ('facial', 'character-pipeline', 'تحريك الوجه', 'Facial Animation'),
    ('environment', 'blender-production', 'تصميم البيئات', 'Environment Art'),
    ('fx', 'blender-production', 'المحاكاة الفيزيائية', 'FX Simulation'),
    ('compositing', 'video-production', 'الدمج البصري', 'VFX Compositing'),
    ('grading', 'video-production', 'التلوين السينمائي', 'Color Grading'),
    ('editing', 'video-production', 'المونتاج الدرامي', 'Film Editing'),
    ('sound', 'audio-post', 'تصميم الصوت', 'Sound Design'),
    ('production', 'project-operations', 'إدارة الإنتاج السينمائي', 'Film Production Management'),
    ('review', 'video-production', 'مراجعة الجودة البصرية', 'Visual Quality Review'),
]


class CinemaTests(unittest.TestCase):
    def test_bilingual_briefs(self):
        self.assertEqual(len(CATALOG), 14)
        for slug, owner, ar, en in CASES:
            for request in (ar, en):
                with self.subTest(request=request):
                    out = compile_prompt(request, lambda _: {})
                    self.assertEqual(out.get('owner'), owner)
                    self.assertEqual(out.get('specialties'), [slug])
                    self.assertIn(out['references'][0], out['prompt'])
                    self.assertEqual(out['retrieval']['state'], 'no_evidence')
                    product = out['work_products'][0]
                    self.assertEqual(product['output'], out['requested_output'])
                    self.assertEqual(product['status'], 'not_run')
                    self.assertIn(product['acceptance'], out['prompt'])
                    self.assertTrue(out['questions'])
                    self.assertNotIn('حضّر بروفة', out['prompt'])

    def test_knowledge(self):
        for item in CATALOG:
            key = reference(item)
            with self.subTest(key=key):
                doc = agent_os_read(key)['text']
                self.assertIn('## اختبار تشخيصي', doc)
                self.assertIn('## دليل القبول والتسليم', doc)
                self.assertIn(key.split('/')[-1], (ROOT/key).parent.joinpath('composition-map.md').read_text())
                for title in doc.splitlines()[0][2:].split(' | '):
                    result = agent_os_search(title, item['owner'], 5)
                    self.assertIn(key, [row['key'] for row in result['evidence']])

    def test_scope(self):
        for request in ('فيلم قصير مع تصميم الصوت', 'أخرج فيلمًا مع تحريك الوجه ومكساج',
                        'Make a short film with sound design'):
            out = compile_prompt(request, lambda _: {})
            self.assertEqual(out['owner'], 'video-production')
            self.assertTrue(out['specialties'])
        self.assertEqual(compile_prompt('Create a film grain shader in Blender', lambda _: {})['owner'],
                         'blender-production')
        for request in ('interactive film', 'سيناريو اختبار تسجيل الدخول', 'Blender film grain shader'):
            self.assertNotIn('specialties', compile_prompt(request, lambda _: {}))
        out = compile_prompt('تحريك الوجه وتصميم الصوت', lambda _: {}, goal='اعتماد التوقيت')
        self.assertEqual(out['specialties'], ['facial', 'sound'])
        self.assertEqual(out['questions'], [])
        override = compile_prompt('تصميم الصوت', lambda _: {}, deliverable='market-evidence-report')
        self.assertEqual(override['owner'], 'market-research')
        self.assertNotIn('specialties', override)

    def test_primary_deliverable(self):
        for q in ('Create a video with sound design', 'فيديو مع تصميم الصوت'):
            self.assertEqual(compile_prompt(q, lambda _: {})['owner'], 'video-production')
        for q in ('music for a film', 'موسيقى الفيلم', 'تصميم الصوت'):
            self.assertEqual(compile_prompt(q, lambda _: {})['owner'], 'audio-post')
