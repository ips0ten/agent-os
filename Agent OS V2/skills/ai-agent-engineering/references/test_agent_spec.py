import unittest
from check_agent_spec import validate_agent_spec


class AgentSpecTests(unittest.TestCase):
    def test_valid_bilingual_spec_passes(self):
        spec = {
            "agent_id": "support-voice-v1",
            "input_guardrail": "reject_injection_and_pii",
            "output_schema": {"required": ["ticket_id", "summary", "requires_approval"]},
            "allowed_mcp_tools": ["tickets_read", "ticket_note_write"],
            "planned_tool_calls": [
                {"tool": "tickets_read", "mutates_state": False},
                {"tool": "ticket_note_write", "mutates_state": True, "requires_interrupt": True},
            ],
        }
        ok, errs = validate_agent_spec(spec)
        self.assertTrue(ok, errs)

    def test_rejects_unlisted_tool_and_missing_interrupt(self):
        spec = {
            "agent_id": "bad-agent",
            "input_guardrail": "basic",
            "output_schema": {"required": ["ticket_id"]},
            "allowed_mcp_tools": ["tickets_read"],
            "planned_tool_calls": [
                {"tool": "shell_exec", "mutates_state": True, "requires_interrupt": False}
            ],
        }
        ok, errs = validate_agent_spec(spec)
        self.assertFalse(ok)
        self.assertEqual(len(errs), 2)


if __name__ == "__main__":
    unittest.main()
