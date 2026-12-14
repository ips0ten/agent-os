import unittest
from prompt_compiler import compile_prompt


def empty(_):return {'evidence':[]}


class Compiler(unittest.TestCase):
    def test_no_evidence_still_asks(self):
        r=compile_prompt('بدي دورة',empty)
        self.assertEqual(r['owner'],'course-design')
        self.assertTrue(2<=len(r['questions'])<=4)
        self.assertEqual(r['retrieval']['state'],'no_evidence')
        self.assertNotIn('https://',r['prompt'])

    def test_outage_is_distinct(self):
        def down(_):raise TimeoutError
        r=compile_prompt('بدي فيديو لعطر',down)
        self.assertEqual(r['retrieval']['state'],'unavailable')
        self.assertTrue(r['questions'])
        self.assertIn('ليش الخبير',r['prompt'])

    def test_known_fields_and_limits(self):
        r=compile_prompt('landing page',empty,goal='طلب تجربة',audience='فرق',format_hint='هاتف',acceptance='إكمال النموذج',constraints='لا تتبع')
        self.assertEqual(r['questions'],[])
        self.assertEqual(r['status'],'draft')
        self.assertIn('إكمال النموذج',r['prompt']);self.assertIn('لا تتبع',r['prompt'])

    def test_host_override_and_source(self):
        r=compile_prompt('video',lambda _: {'evidence':[{'uri':'https://example.org','locator':'p:2','quote':'example'}]},deliverable='market-evidence-report')
        self.assertEqual(r['owner'],'market-research');self.assertIn('p:2',r['prompt'])
        self.assertIn('السوق',r['questions'][0])

    def test_every_owner_has_distinct_decisions(self):
        from prompt_compiler import ROOT,decisions
        import json
        routes=json.loads((ROOT/'config/routes.json').read_text())
        profiles=json.loads((ROOT/'config/decision-forks.json').read_text())
        self.assertEqual(set(routes.values()),set(profiles))
        for owner in routes.values():
            questions=decisions(owner,'طلب')
            self.assertTrue(2<=len(set(questions))<=4,owner)

    def test_context_and_answers(self):
        req='بدي فيديو موشن جرافيك 30 ثانية لتطبيق عيادات طبية يطلع احترافي زي إعلانات أبل'
        out=compile_prompt(req,empty)
        self.assertEqual(len(out['questions']),4)
        for term in ('مدير العيادة','30 ثانية','وهمية','عمودي'):
            self.assertIn(term,' '.join(out['questions']))
        for question in out['questions']:self.assertIn(question,out['prompt'])
        resolved=compile_prompt(req,empty,audience='مرضى',goal='تأكيد الحجز',assets='شاشات تجريبية',format_hint='9:16')
        self.assertEqual(resolved['questions'],[])
        self.assertNotIn('العيادة',str(compile_prompt('فيديو إعلان عطر',empty)['questions']))

    def test_sheet_and_podcast(self):
        self.assertIn('الخلية',str(compile_prompt('ملف Excel',empty)['questions']))
        self.assertIn('متحدث',str(compile_prompt('بودكاست أسبوعي',empty)['questions']))

    def test_unresolved(self):
        self.assertIsNone(compile_prompt('شيء مرتب',empty)['prompt'])
