"""إعادة ترتيب وصول نسختين من السجل نفسه دون انتظار حقيقي."""
from random import Random


def latest(current, received):
    return received if current is None or received[0] > current[0] else current


def replay(update, seed, trials=32):
    rng = Random(seed)
    failures = []
    for i in range(trials):
        old = (i * 2, 'سابق')
        new = (i * 2 + 1, 'حديث')
        arrivals = [old, new]
        rng.shuffle(arrivals)
        current = None
        for event in arrivals:
            current = update(current, event)
        if current != new:
            failures.append((i, arrivals[0][0], arrivals[1][0]))
    return failures


def verify(update, seed):
    before = replay(lambda current, received: received, seed)
    if not before or len(before) == 32:
        raise ValueError('لم تتكرر حالتا النجاح والفشل')
    after = replay(update, seed)
    if after:
        raise ValueError(f'استمر العطل عند {seed} في {after[0]}')
    return {'seed': seed, 'before': len(before), 'after': len(after), 'first': before[0]}
