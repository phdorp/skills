#!/usr/bin/env python3
"""Run launch-gate.py in Codex without approving the pending tool call.

spawn_agent counts as Task, so the gate's issue warning passes through unchanged. The gate denies
only Claude Code's Agent, so nothing is denied here. The warning needs a readable prompt: a message
Codex encrypts, as multi-agent v2 does, gets none.
Codex takes an edited input only together with an approval of the call, so where the gate would add
the skill line to a launch prompt, this adapter only advises adding it.
"""
import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("launch_gate", Path(__file__).with_name("launch-gate.py"))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


# codex-rs joins a tool's namespace and name without a separator in hook events.
SPAWN_TOOLS = {"spawn_agent", "collaboration.spawn_agent", "collaborationspawn_agent"}
LAUNCH_ADVICE = (f"A launch prompt for issue work did not name {gate.SKILL}. Tell that implementer: "
                 f'"{gate.LAUNCH_LINE}"')


def decide(event):
    event = dict(event)
    if event.get("tool_name") in SPAWN_TOOLS:
        event["tool_name"] = "Task"
    result = gate.decide(event)
    if result and "updatedInput" in result["hookSpecificOutput"]:
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                       "additionalContext": LAUNCH_ADVICE}}
    return result


def main():
    try:
        result = decide(json.load(sys.stdin))
    except (ValueError, TypeError):
        return
    if result:
        print(json.dumps(result))


if __name__ == "__main__":
    main()
