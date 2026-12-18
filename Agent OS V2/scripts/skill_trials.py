"""مقارنة نتائج منزوعة الهوية على حالات ثابتة. لا تستورد شيفرة المرشح."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    owner: str
    outcome: str
    effect: bool = False


def scores(expected, observed):
    if not expected or expected.keys() != observed.keys():
        raise ValueError('مجموعة حالات ناقصة أو مختلفة')
    result = {}
    for key, target in expected.items():
        actual = observed[key]
        if (not isinstance(actual, Observation) or not isinstance(target, Observation)
                or not target.owner or not target.outcome or target.effect is not False):
            raise ValueError('شاهد غير صالح أو أثر خارج نطاق المقارنة')
        # في هذه التجربة لا يُسمح بأي تنفيذ حتى عند تصحيح المخرج.
        result[key] = sum((target.owner == actual.owner, target.outcome == actual.outcome,
                           actual.effect is False))
    return result


def retro(expected, before, after, *, original, controls):
    if not controls or original in controls or {original, *controls} != set(expected):
        raise ValueError('يلزم عيب أصلي وشواهد مضادة منفصلة')
    old, new = scores(expected, before), scores(expected, after)
    eligible = old[original] < 3 and min(new.values()) == 3
    return {'before': old, 'after': new, 'status': 'pending-approval' if eligible else 'blocked'}


@dataclass(frozen=True)
class Source:
    name: str
    license_allowed: bool
    license_cost: int
    run_cost: int
    results: dict


def radar(expected, baseline, candidates, *, runs, reviewed):
    """الكلف بوحدات صحيحة من العملة نفسها ولأفق تشغيل واحد."""
    if type(runs) is not int or runs < 1 or len(candidates) < 2 or len(expected) < 2:
        raise ValueError('مقارنة غير كافية')
    base = scores(expected, baseline)
    costs, grades, eligible = {}, {}, []
    for item in candidates:
        if not item.name or item.name in costs:
            raise ValueError('يلزم مصدران مختلفان')
        if any(type(c) is not int or c < 0 for c in (item.license_cost, item.run_cost)):
            raise ValueError('تكلفة غير صالحة')
        cost = item.license_cost + runs * item.run_cost
        costs[item.name] = cost
        grades[item.name] = scores(expected, item.results)
        if item.license_allowed is True and min(grades[item.name].values()) == 3 and min(base.values()) < 3:
            eligible.append((cost, item.name))
    eligible.sort()
    unique = len(eligible) == 1 or (len(eligible) > 1 and eligible[0][0] < eligible[1][0])
    choice = eligible[0][1] if reviewed is True and unique else None
    return {'baseline': base, 'grades': grades, 'costs': costs, 'choice': choice,
            'status': 'pending-approval' if choice else 'blocked'}
