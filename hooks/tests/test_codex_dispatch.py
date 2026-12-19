import json
import subprocess
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'codex-dispatch.py'


def run(event):
    p = subprocess.run(['python3', str(SCRIPT)], input=json.dumps(event), text=True,
                       capture_output=True, check=True)
    return json.loads(p.stdout) if p.stdout else None


class CodexDispatchTest(unittest.TestCase):
    def test_issue_dispatch_is_blocked_until_skill_is_named(self):
        event = {'tool_name': 'spawn_agent', 'tool_input': {'message': 'Implement issue #42'}}
        self.assertEqual(run(event)['hookSpecificOutput']['permissionDecision'], 'deny')
        event['tool_input']['message'] += '\nUse the executing-plans skill.'
        self.assertIsNone(run(event))

    def test_mcp_and_read_only_dispatches(self):
        event = {'tool_name': 'mcp__t3_code__delegate_task',
                 'tool_input': {'task': 'Implement issue #42'}}
        self.assertEqual(run(event)['hookSpecificOutput']['permissionDecision'], 'deny')
        event['tool_input']['task'] = 'Review issue #42'
        self.assertIsNone(run(event))
