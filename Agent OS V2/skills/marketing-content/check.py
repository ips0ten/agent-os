"""يفحص عقد دفعة المحتوى ويختبر قرارات التجربة ببيانات محلية."""
import json
from pathlib import Path


def outcome(control, treatment, minimum, lift_points):
    if {k for k in control if control[k] != treatment[k]} - {'hook', 'opens', 'visitors'}:
        return 'اختلاط عامل ثانٍ'
    if min(control['visitors'], treatment['visitors']) < minimum:
        return 'عينة ناقصة'
    lift = 100 * (treatment['opens'] / treatment['visitors'] - control['opens'] / control['visitors'])
    return 'عتبة مكتملة' if lift >= lift_points else 'دون العتبة'


def main():
    campaign = json.loads(Path(__file__).with_name('campaign.json').read_text())
    source, posts, experiment = (campaign[k] for k in ('source', 'posts', 'experiment'))
    assert source['rights'] and len(posts) == 3
    for post in posts:
        assert post['source'] == source['id']
        for language in ('ar', 'en'):
            assert len(post[language]) == 3 and all(post[language])
    assert experiment['factor'] == 'hook'
    baseline = experiment['baseline']
    control = dict(baseline, hook=experiment['control']['ar'], channel='منشور نصي', cta=posts[0]['ar'][2])
    treatment = dict(control, hook=posts[0]['ar'][0], opens=16)
    def check(arm):
        return outcome(control, arm, experiment['min_per_arm'], experiment['lift_points'])
    assert check(treatment) == 'عتبة مكتملة'
    assert check(dict(treatment, visitors=199)) == 'عينة ناقصة'
    assert check(dict(treatment, cta='زر مختلف')) == 'اختلاط عامل ثانٍ'
    assert check(dict(treatment, opens=10)) == 'دون العتبة'
    print('نجحت: 3 منشورات ثنائية اللغة و4 حالات لقرار التجربة')


if __name__ == '__main__':
    main()
