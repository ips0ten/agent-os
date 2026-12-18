"""مقارنة موقع إنذار SARIF 2.1.0 بسلوك قراءة مصطنعة قبل الإصلاح وبعده."""
def assess(report, checks):
    if report['version'] != '2.1.0':
        raise ValueError('إصدار غير مدعوم')
    findings = {}
    for run in report['runs']:
        for result in run['results']:
            location, = result['locations']
            site = location['physicalLocation']
            key = (result['ruleId'], site['artifactLocation']['uri'], site['region']['startLine'])
            if key in findings or key not in checks:
                raise ValueError('موقع غير محسوم')
            before, after = checks[key]
            if after('A') != 'A' or after('B') is not None or before('A') != 'A':
                raise ValueError('فشل العزل أو تعطلت القراءة المشروعة')
            findings[key] = 'إنذار كاذب' if before('B') is None else 'خطر أزيل'
    if not findings or findings.keys() != checks.keys():
        raise ValueError('تغطية غير كاملة')
    return findings
