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

    def test_unresolved(self):
        self.assertIsNone(compile_prompt('شيء مرتب',empty)['prompt'])
