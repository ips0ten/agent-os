import json
from pathlib import Path
import re
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]
BOOKS = ROOT / 'playbooks'


class PlaybookGates(unittest.TestCase):
    def test_each_stage_has_a_registered_owner_and_a_way_back(self):
        owners = set(json.loads((ROOT/'config/routes.json').read_text()).values())
        names = ('academy-launch', 'launch-saas', 'social-reactivation', 'safe-change',
                 'extend-domain', 'market-research', 'proposal-pricing', 'reliable-automation')
        for name in names:
            text = (BOOKS/f'{name}.md').read_text()
            stages = re.split(r'^### \d+\. ', text, flags=re.M)[1:]
            self.assertGreaterEqual(len(stages), 3, name)
            for stage in stages:
                with self.subTest(book=name, stage=stage.splitlines()[0]):
                    fields = dict(re.findall(r'^- ([^:\n]+): (.+)$', stage, re.M))
                    for field in ('المدخل','المالك','التنفيذ','الناتج','البوابة','التراجع'):
                        self.assertTrue(fields.get(field,'').strip(), field)
                    self.assertRegex(fields['الناتج'],r'`[^`]+`')
                    roles = re.findall(r'`([a-z-]+)`|\.\./skills/([a-z-]+)/',fields['المالك'])
                    self.assertTrue(roles)
                    for key,link in roles:self.assertIn(key or link,owners)

    def test_pricing_matches_synthetic_model(self):
        model = runpy.run_path(str(ROOT/'skills/finance-operations/references/check_model.py'))
        cases = model['forecast'](model['Assumptions']())
        text = (BOOKS/'proposal-pricing.md').read_text()
        for key in ('low','base','high'):
            first = cases[key][0]
            net = format(first['net'],'+g').replace('-', '−') if first['net'] else '0'
            self.assertIn(f"{first['units']} وحدة",text)
            self.assertIn('الصافي '+net,text)
            self.assertIn(format(first['closing_cash'],',.0f'),text)

    def test_social_threshold_is_percentage_points(self):
        fixture = json.loads((ROOT/'skills/marketing-content/campaign.json').read_text())
        exp = fixture['experiment']
        baseline = exp['baseline']
        target = baseline['opens']/baseline['visitors'] + exp['lift_points']/100
        self.assertAlmostEqual(target*exp['min_per_arm'],14)
        self.assertIn('14 من 200',(BOOKS/'social-reactivation.md').read_text())
