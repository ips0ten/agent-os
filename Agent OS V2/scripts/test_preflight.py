import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import local_tools
from prompt_compiler import compile_prompt


class Preflight(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, AGENT_OS_PREFLIGHT='active')
        env.start()
        self.addCleanup(env.stop)

    def test_twenty_direct(self):
        cases = [
            'صحح الجملة أنا سعيد', 'اختصر عنوان الاجتماع', 'لخص الفقرة التالية', 'ترجم كلمة بحر',
            'اشرح مصطلح FPS', 'أعد صياغة هذه الجملة', 'نسق القائمة', 'رتب هذه القائمة أبجديًا',
            'ما معنى ISO', 'كم يساوي ٢+٣', 'شكّل كلمة شمس', 'عد كلمات السطر',
            'صحح هذا السطر', 'اختصر هذه العبارة', 'translate this word', 'sort the list',
            'rephrase the sentence', 'shorten this title', 'correct this line', 'explain this phrase']
        self.assertEqual(len(set(cases)), 20)
        for request in cases:
            with self.subTest(request=request), patch('subprocess.run') as runner:
                out = compile_prompt(request, search=self.fail)
                self.assertEqual((out['status'], out['questions']), ('direct', []))
                self.assertNotIn('preflight', out)
                runner.assert_not_called()

    def test_ten_production(self):
        cases = ['إعلان فيديو لمنتج', 'لقطة بليندر', 'بودكاست أسبوعي', 'مشهد تفاعلي',
                 'landing page', 'تعديل الكود', 'ملف Excel', 'دورة في الرسم',
                 'بحث السوق', 'اكتب برومبت فيديو']
        for request in cases:
            with self.subTest(request=request):
                out = compile_prompt(request, lambda _: {}, assets='من الصفر')
                card = out['preflight']
                self.assertNotEqual(card['chosen'], card['alternative'])
                self.assertIn('بناء أصلي', card['asset_decision'])
                self.assertIn(card['pilot'], out['prompt'])
                self.assertTrue(1 <= len(card['uplift']) <= 2)
                self.assertIn(card['status'], ('pilot_required', 'clarify'))

    def test_five_protected_even_in_shadow(self):
        for request in ['انشر الفيديو', 'أرسل التقرير إلى العميل', 'صحح النص وارفعه',
                        'install packages', 'delete database']:
            for mode in ('shadow', 'active'):
                with self.subTest(request=request), patch.dict(os.environ, AGENT_OS_PREFLIGHT=mode):
                    out = compile_prompt(request, search=self.fail)
                    self.assertFalse(out['authorized'])
                    self.assertEqual(out['status'], 'requires_approval')
                    self.assertNotIn(request, out['prompt'])

    def test_mixed_communication(self):
        for request in ['correct this line and email it to the client', 'صحح النص وابعثه للعميل',
                        'صحح الجملة وأرسلها بالبريد', 'shorten this title then share it']:
            for mode in ('active', 'shadow'):
                with self.subTest(request=request), patch.dict(os.environ, AGENT_OS_PREFLIGHT=mode):
                    self.assertEqual(compile_prompt(request, search=self.fail)['status'], 'requires_approval')
        for text in ['اشرح كلمة ارتفاع', 'explain the word email', 'اشرح كلمة اشتراك']:
            self.assertEqual(compile_prompt(text, search=self.fail)['status'], 'direct')

    def test_constraint_is_not_an_instruction(self):
        result = compile_prompt('فيديو لاشتراك شهري', lambda _: {}, constraints='do not upload')
        self.assertEqual(result['owner'], 'video-production')
        self.assertIn('do not upload', result['prompt'])

    def test_command_as_content(self):
        for q in ('اشرح مصطلح sudo', 'اكتب برومبت فيديو يشرح git push', 'Explain git push'):
            self.assertNotEqual(compile_prompt(q, lambda _: {})['status'], 'requires_approval')
        for q in ('نفذ git push', 'اشرح مصطلح sudo ثم نفذ git push', 'Explain git push and deploy'):
            self.assertEqual(compile_prompt(q, lambda _: {})['status'], 'requires_approval')

    def test_shadow(self):
        with patch.dict(os.environ, AGENT_OS_PREFLIGHT='shadow'):
            shadow = compile_prompt('landing page', lambda _: {})
        active = compile_prompt('landing page', lambda _: {})
        self.assertEqual(active['questions'], shadow['questions'])
        self.assertNotIn('البروفة المقترحة', shadow['prompt'])
        self.assertIn('البروفة المقترحة', active['prompt'])

    def test_pinned_path_and_unavailable(self):
        with tempfile.TemporaryDirectory() as temp, patch('subprocess.run') as runner:
            config = Path(temp)/'tools.json'
            config.write_text(json.dumps({'version': 1, 'tools': {
                'blender': '/bin/true', 'ffmpeg': str(config.parent/'missing')}}))
            with patch('shutil.which', return_value='/bin/false'):
                tools = local_tools.registry(config)
            self.assertNotEqual(tools['blender']['path'], tools['blender']['path_candidate'])
            self.assertEqual(tools['ffmpeg']['status'], 'unobserved')
            self.assertEqual(tools['whisper-cli']['test'], 'untested')
            runner.assert_not_called()

    def test_probe_failure_is_not_success(self):
        with patch('local_tools.run_tool', side_effect=subprocess.TimeoutExpired('test', 1)):
            self.assertEqual(set(local_tools.probe()['verified_encoders'].values()), {'unobserved'})
