import unittest
from check_infra_runbook import validate_infra_runbook


class InfraRunbookTests(unittest.TestCase):
    def test_valid_runbook_passes(self):
        ok, errs = validate_infra_runbook({
            "service_name": "rag-stack",
            "ollama_bind": "127.0.0.1:11434",
            "healthchecks": ["docker compose config", "caddy validate", "curl -s http://127.0.0.1:11434/api/tags"],
            "rollback_steps": ["systemctl stop rag-stack", "restore backup unit"],
            "live_host_change": False,
        })
        self.assertTrue(ok, errs)

    def test_rejects_unauthenticated_ollama_and_missing_rollback(self):
        ok, errs = validate_infra_runbook({
            "service_name": "unsafe-stack",
            "ollama_bind": "0.0.0.0:11434",
            "proxy_auth": False,
            "healthchecks": [],
            "rollback_steps": [],
            "live_host_change": True,
        })
        self.assertFalse(ok)
        self.assertEqual(len(errs), 4)


if __name__ == "__main__":
    unittest.main()
