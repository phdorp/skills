import json
import re
import subprocess
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'codex-dispatch.py'


def run(event):
    p = subprocess.run(['python3', str(SCRIPT)], input=json.dumps(event), text=True,
                       capture_output=True, check=True)
    return json.loads(p.stdout) if p.stdout else None


SETTINGS = SCRIPT.with_name('codex-settings.json')
SPAWN_NAMES = ('spawn_agent', 'collaboration.spawn_agent', 'collaborationspawn_agent')
LINE = 'Use the executing-plans skill.'


class CodexDispatchTest(unittest.TestCase):
    def advice(self, event):
        """The added context of an answer that decides nothing and has only keys Codex accepts."""
        out = run(event)
        self.assertEqual(set(out), {'hookSpecificOutput'})
        hso = out['hookSpecificOutput']
        self.assertEqual(set(hso), {'hookEventName', 'additionalContext'})
        self.assertEqual(hso['hookEventName'], 'PreToolUse')
        return hso['additionalContext']

    def test_issue_spawn_is_warned_under_every_name(self):
        for name in SPAWN_NAMES:
            for message in ('Implement issue #42', 'Implement issue #42\n' + LINE):
                with self.subTest(name=name, message=message):
                    text = self.advice({'tool_name': name, 'tool_input': {'message': message}})
                    self.assertIn('whole issue', text)

    def test_encrypted_message_gives_no_output(self):
        self.assertIsNone(run({'tool_name': 'collaborationspawn_agent', 'tool_input': {
            'task_name': 'task_a', 'message': 'gAAAAABpQ3xk9Zr2mT7vLw0sHc4yNf1dKe8uJb6oXa5iVg=='}}))

    def test_matcher_fires_for_every_spawn_name(self):
        matchers = [h['matcher'] for h in json.loads(SETTINGS.read_text())['hooks']['PreToolUse']
                    if 'codex-dispatch.py' in h['hooks'][0]['command']]
        for name in SPAWN_NAMES:
            with self.subTest(name):
                self.assertTrue(re.search(matchers[0], name))

    def test_launch_without_the_skill_line_is_advised_not_denied(self):
        for tool, field in (('delegate_task', 'task'), ('t3_thread_launch', 'message')):
            with self.subTest(tool):
                text = self.advice({'tool_name': 'mcp__t3_code__' + tool,
                                    'tool_input': {field: 'Implement issue #42'}})
                self.assertIn(LINE, text)

    def test_launch_with_the_skill_line_passes(self):
        self.assertIsNone(run({'tool_name': 'mcp__t3_code__delegate_task',
                               'tool_input': {'task': 'Implement issue #42\n' + LINE}}))

    def test_reviews_pass(self):
        for event in ({'tool_name': 'spawn_agent', 'tool_input': {'message': 'Review issue #42'}},
                      {'tool_name': 'mcp__t3_code__delegate_task',
                       'tool_input': {'task': 'Review issue #42'}}):
            self.assertIsNone(run(event))
