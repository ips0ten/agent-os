"""تشغيل بوابات العينات المحلية دون مزود أو اتصال خارجي."""
from pathlib import Path
import subprocess
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
GATES = {
    'contract-review': 'test_contract_memo.ContractMemo',
    'prompt-engineering': 'test_wave6c_prompt.GroundedPrompt',
    'security-guardrails': 'test_wave6c_controls.Guardrails',
    'defensive-review': 'test_wave6c_controls.Defensive',
    'devsecops': 'test_wave6c_controls.Release',
    'systematic-debugging': 'test_wave6c_trials.Debugging',
    'skill-radar': 'test_wave6c_trials.Radar',
    'skill-retro': 'test_wave6c_trials.Retro',
}


def main():
    subprocess.run([sys.executable, '-B', ROOT / 'skills/contract-review/check.py'], check=True)
    passed = 0
    for owner, name in GATES.items():
        start = time.monotonic()
        suite = unittest.defaultTestLoader.loadTestsFromName(name)
        result = unittest.TextTestRunner(verbosity=0).run(suite)
        ok = result.wasSuccessful() and result.testsRun > 0 and not result.skipped and not result.expectedFailures
        passed += int(ok)
        print(owner, 'PASS' if ok else 'FAIL', f'{time.monotonic()-start:.3f}s', flush=True)
    print(f'{passed}/8')
    return int(passed != len(GATES) or passed != 8)


if __name__ == '__main__':
    sys.exit(main())
