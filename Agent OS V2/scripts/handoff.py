"""يعرض طلب تسليم يدويًا على stdout، ولا يتصل بالمضيف."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOSTS = ('t3-pi', 't3-omp')
# سقوف للطلب فقط؛ بطاقة المهمة والمضيف قد يضيّقانهما أكثر.
ROLES = {
    'scout': ('fast', 'read-only'), 'verifier': ('deep', 'read-only'),
    'builder': ('deep', 'owned-files-only'), 'orchestrator': ('deep', 'plan-only'),
    'growth': ('fast', 'proposal-only'), 'optimizer': ('deep', 'proposal-only'),
}


def read_map(path):
    def unique(pairs):
        data = {}
        for key, value in pairs:
            if key in data:
                raise ValueError(f'مفتاح مكرر: {key}')
            data[key] = value
        return data
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def profiles(root):
    if (root / 'config/model-tiers.toml').exists():
        raise ValueError('مصدر خريطة النماذج القديم موجود')
    tiers = read_map(root / 'config/model-tiers.yaml')
    if not isinstance(tiers, dict) or set(tiers) != {'fast', 'deep'}:
        raise ValueError('المطلوب ميزانيتان: fast وdeep')
    for tier, fields in tiers.items():
        if (not isinstance(fields, dict) or set(fields) != {'agent', 'model', 'model_reasoning_effort'}
                or not all(isinstance(v, str) and v.strip() for v in fields.values())):
            raise ValueError(f'خريطة غير صالحة: {tier}')
    return tiers


def packet(root, host, role, tiers):
    if host not in HOSTS or role not in ROLES:
        raise ValueError('مضيف أو دور غير مدعوم')
    manifest = read_map(root / 'adapters' / host / 'adapter.json')
    if (manifest != {'host': host, 'knowledge':'agent-os-v2', 'entry':'agent_os_context',
                     'fallback':'ROUTING.md', 'delivery':'manual-files', 'live_verified':False}
            or manifest['live_verified'] is not False):
        raise ValueError(f'عقد التسليم المحلي غير مطابق: {host}')
    budget, scope = ROLES[role]
    return {**manifest, 'role_file': f'agents/{role}.md', 'model_budget': budget,
            'requested_model': tiers[budget]['model'], 'requested_effort': tiers[budget]['model_reasoning_effort'],
            'tool_ceiling': scope, 'context_template': 'templates/SubagentContextPacket.md',
            'handoff_template': 'templates/HANDOFF.md'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host', choices=HOSTS)
    parser.add_argument('role', choices=ROLES)
    args = parser.parse_args()
    try:
        print(json.dumps(packet(ROOT, args.host, args.role, profiles(ROOT)), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f'تعذّر تجهيز التسليم: {error}\n')
