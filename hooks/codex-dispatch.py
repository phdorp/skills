#!/usr/bin/env python3
"""Enforce issue routing in Codex without approving the pending tool call.

spawn_agent counts as Task, so launch-gate.py denies an issue hand-out to it; that deny passes
through. A launch the gate would edit is denied instead, with the line to add.
"""
import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("launch_gate", Path(__file__).with_name("launch-gate.py"))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


def decide(event):
    event = dict(event)
    if event.get("tool_name") in ("spawn_agent", "collaboration.spawn_agent"):
        event["tool_name"] = "Task"
    result = gate.decide(event)
    if result and "updatedInput" in result["hookSpecificOutput"]:
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                "permissionDecision": "deny", "permissionDecisionReason":
                "Add 'Use the executing-plans skill.' to each issue implementation prompt and retry."}}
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
