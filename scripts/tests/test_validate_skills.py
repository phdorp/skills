"""Tests of the collection validator. Run: python3 -I -m unittest discover -s scripts/tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = REPO_ROOT / "scripts" / "validate-skills.py"

GOOD_REVIEWER = ("---\nname: reviewer\ndescription: Reviews.\nmodel: sonnet\neffort: high\n"
                 "disallowedTools: Edit, Write, NotebookEdit\n---\nReport; never edit.\n")
GOOD_IMPL = ("---\nname: implementer\ndescription: Implements.\nmodel: sonnet\neffort: medium\n"
             "---\nStay in scope.\n")
OC_DENY_EDIT = '  - action: edit\n    resource: "*"\n    effect: deny\n'
OC_REVIEWER = ("---\ndescription: Reviews.\nmode: subagent\nmodel: opencode-go/glm-5.3#high\n"
               "permissions:\n" + OC_DENY_EDIT +
               '  - action: shell\n    resource: "git diff *"\n    effect: allow\n'
               "---\nReport; never edit.\n")
OC_IMPL = ("---\ndescription: Implements.\nmode: subagent\nmodel: opencode-go/glm-5.3#high\n"
           "---\nStay in scope.\n")


NO_EDIT = "edits: no; subagents: no; shell: git read commands"
EDIT = "edits: yes; subagents: no; shell: any"
CC_REVIEWER = GOOD_REVIEWER.replace("NotebookEdit\n", "NotebookEdit, Agent\n")
CC_IMPL = GOOD_IMPL.replace("effort: medium\n", "effort: medium\ndisallowedTools: Agent\n")
OC_DENY_SUBAGENT = '  - action: subagent\n    resource: "*"\n    effect: deny\n'
OC_REVIEWER_FULL = OC_REVIEWER.replace(OC_DENY_EDIT, OC_DENY_EDIT + OC_DENY_SUBAGENT)
OC_IMPL_FULL = OC_IMPL.replace("#high\n", "#high\npermissions:\n" + OC_DENY_SUBAGENT)


def roles_table(rows: dict[str, str]) -> str:
    """skills/executing-plans/SKILL.md with a Roles table giving each role its Access cell."""
    lines = ["---", "name: executing-plans", "description: Use when testing.", "---", "",
             "## Roles", "", "| Role | Tier | Access | Use |", "|---|---|---|---|"]
    lines += [f"| `{role}` | standard | {access} | work |" for role, access in rows.items()]
    return "\n".join(lines) + "\n\n## Next\n"


def tree(tmp, agents: dict[str, str], skill_text: str = "") -> Path:
    root = Path(tmp)
    skill = root / "skills" / "demo" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nname: demo\ndescription: Use when testing.\n---\n" + skill_text,
                     encoding="utf-8")
    for stem, text in agents.items():
        (root / "agents").mkdir(exist_ok=True)
        (root / "agents" / f"{stem}.md").write_text(text, encoding="utf-8")
    return root


def validator_has_yaml() -> bool:
    """Whether the interpreter the validator runs under can import PyYAML."""
    out = subprocess.run([sys.executable, "-I", "-c", "import yaml"], capture_output=True)
    return out.returncode == 0


def run(root: Path) -> tuple[int, str]:
    out = subprocess.run([sys.executable, "-I", str(VALIDATOR), str(root)],
                         capture_output=True, text=True)
    return out.returncode, out.stdout


class ValidateSkills(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name

    def assert_fails(self, result: tuple[int, str], *needles: str):
        code, out = result
        self.assertEqual(code, 1, out)
        for needle in needles:
            self.assertIn(needle, out)

    def assert_passes(self, result: tuple[int, str]):
        code, out = result
        self.assertEqual(code, 0, out)

    def test_good_tree_passes(self):
        agents = {"reviewer": GOOD_REVIEWER, "implementer": GOOD_IMPL}
        skill_text = "role: reviewer\n  role: implementer or reviewer\n"
        self.assert_passes(run(tree(self.tmp, agents, skill_text)))

    def test_missing_agents_fails(self):
        self.assert_fails(run(tree(self.tmp, {})), "agents/: no role agents found")

    def test_agent_name_must_match_stem(self):
        bad = GOOD_REVIEWER.replace("name: reviewer", "name: reviewr")
        self.assert_fails(run(tree(self.tmp, {"reviewer": bad})), "agents/reviewer.md", "name")

    def test_agent_description_required(self):
        bad = GOOD_IMPL.replace("description: Implements.\n", "")
        self.assert_fails(run(tree(self.tmp, {"implementer": bad})), "description")

    def test_agent_model_must_be_alias(self):
        bad = GOOD_IMPL.replace("model: sonnet", "model: claude-sonnet-5-5")
        self.assert_fails(run(tree(self.tmp, {"implementer": bad})), "model")

    def test_agent_effort_required(self):
        bad = GOOD_IMPL.replace("effort: medium\n", "")
        self.assert_fails(run(tree(self.tmp, {"implementer": bad})), "effort")

    def test_reviewer_must_disallow_edits(self):
        bad = GOOD_REVIEWER.replace("disallowedTools: Edit, Write, NotebookEdit\n", "")
        self.assert_fails(run(tree(self.tmp, {"reviewer": bad})), "disallowedTools")

    def test_notebook_edit_does_not_stand_in_for_edit(self):
        bad = GOOD_REVIEWER.replace("Edit, Write, NotebookEdit", "Write, NotebookEdit")
        self.assert_fails(run(tree(self.tmp, {"reviewer": bad})), "disallowedTools")

    def test_unknown_role_fails(self):
        agents = {"reviewer": GOOD_REVIEWER}
        self.assert_fails(run(tree(self.tmp, agents, "  role: reviewer-precise\n")),
                          "skills/demo/SKILL.md: unknown role 'reviewer-precise'")

    def test_unknown_second_role_fails(self):
        agents = {"implementer": GOOD_IMPL}
        self.assert_fails(run(tree(self.tmp, agents, "role: implementer or implementor\n")),
                          "unknown role 'implementor'")

    def test_bad_role_line_fails_as_a_whole(self):
        cases = {
            "role: reviewer_final": ["reviewer_final"],
            "role: reviewerFinal": ["reviewerFinal"],
            "role: reviewer:final": ["reviewer:final"],
            "role: implementer / implementor": ["implementer / implementor"],
            "role: implementer, or implementor": ["implementer,", "implementor"],
            "role: Reviewr": ["Reviewr"],
            "role: `reviewer`": ["`reviewer`"],
            "role: reviewer (a) and reviewr (b)": ["reviewer (a) and reviewr"],
            'Subagent (role: implementor): "Fix it"': ["implementor"],
        }
        agents = {"reviewer": GOOD_REVIEWER, "implementer": GOOD_IMPL}
        for number, (line, unknown) in enumerate(cases.items()):
            with self.subTest(line=line):
                root = tree(Path(self.tmp) / str(number), agents, line + "\n")
                self.assert_fails(run(root), *[f"unknown role {name!r}" for name in unknown])

    def test_role_notes_and_prose_pass(self):
        agents = {"reviewer": GOOD_REVIEWER, "implementer": GOOD_IMPL}
        skill_text = ("## Roles\n\n"
                      "  role: implementer or reviewer (per SKILL.md Roles)\n"
                      "role: reviewer (per [Roles](SKILL.md#roles))\n"
                      'Subagent (role: implementer): "Fix it (all of it)"\n'
                      "Pick the role that fits. Every role: one agent file.\n")
        self.assert_passes(run(tree(self.tmp, agents, skill_text)))

    def test_model_name_in_skill_fails(self):
        agents = {"reviewer": GOOD_REVIEWER}
        self.assert_fails(run(tree(self.tmp, agents, "Dispatch on Opus.\n")),
                          "skills/demo/SKILL.md: names a model ('Opus'); name a role instead")

    def test_model_id_in_skill_fails(self):
        agents = {"reviewer": GOOD_REVIEWER}
        self.assert_fails(run(tree(self.tmp, agents, "use claude-haiku-5-5\n")),
                          "skills/demo/SKILL.md", "names a model ('claude-haiku-5')")

    def test_model_name_in_reference_file_fails(self):
        root = tree(self.tmp, {"reviewer": GOOD_REVIEWER})
        reference = root / "skills" / "demo" / "references" / "notes.md"
        reference.parent.mkdir()
        reference.write_text("Run it on sonnet.\n", encoding="utf-8")
        self.assert_fails(run(root), "skills/demo/references/notes.md: names a model")

    def test_model_name_in_non_markdown_file_fails(self):
        root = tree(self.tmp, {"reviewer": GOOD_REVIEWER})
        scripts = root / "skills" / "demo" / "scripts"
        scripts.mkdir()
        (scripts / "dispatch").write_bytes(b"#!/bin/sh\n\xff\nrun --model opus\n")
        self.assert_fails(run(root), "skills/demo/scripts/dispatch: names a model ('opus')")

    def test_claude_code_words_pass(self):
        agents = {"reviewer": GOOD_REVIEWER}
        self.assert_passes(run(tree(self.tmp, agents, "In Claude Code, edit CLAUDE.md.\n")))

    def test_broken_same_file_anchor_fails(self):
        agents = {"reviewer": GOOD_REVIEWER}
        text = "## Real heading\n\nSee [it](#missing-heading).\n"
        self.assert_fails(run(tree(self.tmp, agents, text)),
                          "skills/demo/SKILL.md: broken anchor -> #missing-heading")

    def test_broken_cross_file_anchor_fails(self):
        root = tree(self.tmp, {"reviewer": GOOD_REVIEWER}, "See [roles](other.md#roles).\n")
        (root / "skills" / "demo" / "other.md").write_text("## Rolls\n", encoding="utf-8")
        self.assert_fails(run(root), "broken anchor -> other.md#roles")

    def test_github_style_anchors_pass(self):
        root = tree(self.tmp, {"reviewer": GOOD_REVIEWER},
                    "## Hooks (Claude Code, OpenCode, and Codex)\n\n## Step 1: Verify\n\n"
                    "## Dup\n\n## Dup\n\n```md\n## Not a heading\n```\n\n"
                    "[a](#hooks-claude-code-opencode-and-codex) [b](#step-1-verify) "
                    "[c](#dup-1) [d](other.md#roles) [e](other.md#user-invoked-skills)\n")
        (root / "skills" / "demo" / "other.md").write_text(
            "## Roles\n\n### `User`-invoked skills\n", encoding="utf-8")
        self.assert_passes(run(root))

    def test_anchor_to_heading_inside_code_fence_fails(self):
        agents = {"reviewer": GOOD_REVIEWER}
        text = "```md\n## Fenced\n```\n\n[x](#fenced)\n"
        self.assert_fails(run(tree(self.tmp, agents, text)), "broken anchor -> #fenced")

    def harness_roles(self, opencode: dict[str, str], codex: list[str]) -> Path:
        root = tree(self.tmp, {"reviewer": GOOD_REVIEWER, "implementer": GOOD_IMPL})
        (root / "opencode" / "agents").mkdir(parents=True)
        for stem, text in opencode.items():
            (root / "opencode" / "agents" / f"{stem}.md").write_text(text, encoding="utf-8")
        (root / "codex" / "agents").mkdir(parents=True)
        for stem in codex:
            (root / "codex" / "agents" / f"{stem}.toml").write_text(
                f'name = "{stem}"\n', encoding="utf-8")
        return root

    def test_harness_roles_in_sync_pass(self):
        root = self.harness_roles({"reviewer": OC_REVIEWER, "implementer": OC_IMPL},
                                  ["reviewer", "implementer"])
        self.assert_passes(run(root))

    def test_missing_opencode_role_fails(self):
        root = self.harness_roles({"reviewer": OC_REVIEWER}, ["reviewer", "implementer"])
        self.assert_fails(run(root), "opencode/agents/: missing role 'implementer'")

    def test_extra_codex_role_fails(self):
        root = self.harness_roles({"reviewer": OC_REVIEWER, "implementer": OC_IMPL},
                                  ["reviewer", "implementer", "reviewr"])
        self.assert_fails(run(root), "codex/agents/: unknown role 'reviewr'")

    def test_opencode_agent_must_be_subagent_with_model(self):
        bad = OC_IMPL.replace("mode: subagent\n", "").replace(
            "model: opencode-go/glm-5.3#high\n", "")
        root = self.harness_roles({"reviewer": OC_REVIEWER, "implementer": bad},
                                  ["reviewer", "implementer"])
        self.assert_fails(run(root), "opencode/agents/implementer.md: mode must be subagent",
                          "opencode/agents/implementer.md: model must be provider/model")

    def test_opencode_reviewer_must_deny_edit(self):
        cases = {
            "no rule": OC_REVIEWER.replace(OC_DENY_EDIT, ""),
            "edit allowed": OC_REVIEWER.replace("effect: deny", "effect: allow"),
            "deny on another action": OC_REVIEWER.replace("action: edit", "action: webfetch"),
        }
        for number, (case, bad) in enumerate(cases.items()):
            with self.subTest(case=case):
                self.tmp = str(Path(self.tmp) / str(number))
                root = self.harness_roles({"reviewer": bad, "implementer": OC_IMPL},
                                          ["reviewer", "implementer"])
                self.assert_fails(run(root), "opencode/agents/reviewer.md: reviewer roles must "
                                             "deny the edit action in permissions")

    def user_invoked(self, opencode: bool, codex: bool) -> Path:
        meta = "metadata:\n  opencode/autoinvoke: false\n" if opencode else ""
        root = tree(self.tmp, {"reviewer": GOOD_REVIEWER})
        skill = root / "skills" / "demo" / "SKILL.md"
        skill.write_text(f"---\nname: demo\ndescription: Use when testing.\n{meta}---\n",
                         encoding="utf-8")
        policy = "false" if codex else "true"
        (skill.parent / "agents").mkdir()
        (skill.parent / "agents" / "openai.yaml").write_text(
            f"policy:\n  allow_implicit_invocation: {policy}\n", encoding="utf-8")
        return root

    def test_user_invoked_markers_agree_pass(self):
        self.assert_passes(run(self.user_invoked(opencode=True, codex=True)))
        self.tmp = str(Path(self.tmp) / "b")
        self.assert_passes(run(self.user_invoked(opencode=False, codex=False)))

    def test_user_invoked_without_codex_policy_fails(self):
        self.assert_fails(run(self.user_invoked(opencode=True, codex=False)),
                          "demo: opencode/autoinvoke: false needs agents/openai.yaml with "
                          "policy: allow_implicit_invocation: false")

    def test_codex_policy_without_opencode_marker_fails(self):
        self.assert_fails(run(self.user_invoked(opencode=False, codex=True)),
                          "demo: agents/openai.yaml disallows implicit invocation; set "
                          "metadata: opencode/autoinvoke: false too")

    def test_opencode_rule_forms_that_deny_edit_pass(self):
        allow_then_deny = OC_DENY_EDIT.replace("deny", "allow") + OC_DENY_EDIT
        cases = {
            "blank line and comment": OC_REVIEWER.replace(
                "permissions:\n", "permissions:\n# read-only role\n\n"),
            "trailing comment": OC_REVIEWER.replace("effect: deny", "effect: deny  # no edits"),
            "last rule wins": OC_REVIEWER.replace(OC_DENY_EDIT, allow_then_deny),
        }
        if validator_has_yaml():
            cases["flow style"] = OC_REVIEWER.replace(
                OC_DENY_EDIT, '  - {action: edit, resource: "*", effect: deny}\n')
        for number, (case, good) in enumerate(cases.items()):
            with self.subTest(case=case):
                self.tmp = str(Path(self.tmp) / str(number))
                root = self.harness_roles({"reviewer": good, "implementer": OC_IMPL},
                                          ["reviewer", "implementer"])
                self.assert_passes(run(root))

    def test_opencode_deny_then_allow_fails(self):
        bad = OC_REVIEWER.replace(OC_DENY_EDIT, OC_DENY_EDIT + OC_DENY_EDIT.replace("deny", "allow"))
        root = self.harness_roles({"reviewer": bad, "implementer": OC_IMPL},
                                  ["reviewer", "implementer"])
        self.assert_fails(run(root), "reviewer roles must deny the edit action")

    def test_disable_model_invocation_counts_as_user_invoked(self):
        root = self.user_invoked(opencode=False, codex=True)
        skill = root / "skills" / "demo" / "SKILL.md"
        skill.write_text("---\nname: demo\ndescription: Use when testing.\n"
                         "disable-model-invocation: true\n---\n", encoding="utf-8")
        self.assert_passes(run(root))
        (skill.parent / "agents" / "openai.yaml").unlink()
        self.assert_fails(run(root), "demo: disable-model-invocation: true needs "
                                     "agents/openai.yaml")

    def test_fence_closes_only_on_matching_bare_fence(self):
        agents = {"reviewer": GOOD_REVIEWER}
        text = ("## Fixes\n\n```bash\n```python\n## Inside\n```\n\n"
                "````md\n```\n## Nested\n```\n````\n\n## After\n\n"
                "[a](#after) [b](#fixes)\n")
        self.assert_passes(run(tree(self.tmp, agents, text)))
        self.tmp = str(Path(self.tmp) / "b")
        self.assert_fails(run(tree(self.tmp, agents, text + "[c](#nested)\n")),
                          "broken anchor -> #nested")

    def access_tree(self, rows=None, claude=None, opencode=None) -> Path:
        """A tree whose executing-plans Roles table, agents/ and opencode/agents/ agree."""
        rows = {"reviewer": NO_EDIT, "implementer": EDIT} if rows is None else rows
        claude = dict({"reviewer": CC_REVIEWER, "implementer": CC_IMPL}, **(claude or {}))
        opencode = dict({"reviewer": OC_REVIEWER_FULL, "implementer": OC_IMPL_FULL},
                        **(opencode or {}))
        root = tree(self.tmp, claude)
        skill = root / "skills" / "executing-plans" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text(roles_table(rows), encoding="utf-8")
        (root / "opencode" / "agents").mkdir(parents=True)
        for stem, text in opencode.items():
            (root / "opencode" / "agents" / f"{stem}.md").write_text(text, encoding="utf-8")
        return root

    def test_access_matches_role_files_passes(self):
        self.assert_passes(run(self.access_tree()))

    def test_access_rows_may_list_several_roles(self):
        root = self.access_tree()
        skill = root / "skills" / "executing-plans" / "SKILL.md"
        skill.write_text(roles_table({"reviewer`, `implementer": EDIT}).replace(
            EDIT, NO_EDIT), encoding="utf-8")
        self.assert_fails(run(root), "agents/implementer.md")

    def test_access_missing_row_fails(self):
        self.assert_fails(run(self.access_tree(rows={"reviewer": NO_EDIT})),
                          "skills/executing-plans/SKILL.md", "implementer", "Access")

    def test_access_bad_cell_fails(self):
        rows = {"reviewer": NO_EDIT.replace("edits: no", "edits: maybe"), "implementer": EDIT}
        self.assert_fails(run(self.access_tree(rows=rows)), "skills/executing-plans/SKILL.md",
                          "reviewer")

    def test_claude_no_edits_needs_edit_tools(self):
        bad = CC_REVIEWER.replace("NotebookEdit, ", "")
        self.assert_fails(run(self.access_tree(claude={"reviewer": bad})),
                          "agents/reviewer.md", "NotebookEdit")

    def test_claude_no_subagents_needs_agent(self):
        bad = CC_IMPL.replace("disallowedTools: Agent\n", "")
        self.assert_fails(run(self.access_tree(claude={"implementer": bad})),
                          "agents/implementer.md", "Agent")

    def test_claude_edits_yes_disallows_no_edit_tool(self):
        bad = CC_IMPL.replace("disallowedTools: Agent", "disallowedTools: Edit, Agent")
        self.assert_fails(run(self.access_tree(claude={"implementer": bad})),
                          "agents/implementer.md", "Edit")

    def test_opencode_no_subagents_needs_deny(self):
        self.assert_fails(run(self.access_tree(opencode={"implementer": OC_IMPL})),
                          "opencode/agents/implementer.md", "subagent")

    def test_opencode_subagent_deny_then_allow_fails(self):
        bad = OC_IMPL_FULL.replace(OC_DENY_SUBAGENT, OC_DENY_SUBAGENT + OC_DENY_SUBAGENT.replace(
            "deny", "allow"))
        self.assert_fails(run(self.access_tree(opencode={"implementer": bad})),
                          "opencode/agents/implementer.md", "subagent")

    def test_opencode_edits_yes_must_not_deny_edit(self):
        bad = OC_IMPL_FULL.replace("permissions:\n", "permissions:\n" + OC_DENY_EDIT)
        self.assert_fails(run(self.access_tree(opencode={"implementer": bad})),
                          "opencode/agents/implementer.md", "edit")

    def test_no_executing_plans_skips_access(self):
        agents = {"reviewer": GOOD_REVIEWER, "implementer": GOOD_IMPL}
        self.assert_passes(run(tree(self.tmp, agents)))

    def budget_tree(self, *edits: tuple[str, str, str]) -> Path:
        """A tree whose turn budgets agree everywhere, then (file, old, new) edits applied."""
        told = "You have a budget of {} turns."
        budgets = {"reviewer": 40, "implementer": 100}
        files = {"README.md": "| Role | Model | Steps |\n|---|---|---|\n" + "".join(
            f"| `{role}` | `p/m` | {n} |\n" for role, n in budgets.items())}
        bases = {"reviewer": (GOOD_REVIEWER, OC_REVIEWER),
                 "implementer": (GOOD_IMPL, OC_IMPL)}
        for role, n in budgets.items():
            claude, opencode = bases[role]
            files[f"agents/{role}.md"] = claude.replace(
                "\n---\n", f"\nmaxTurns: {n}\n---\n") + told.format(n) + "\n"
            files[f"opencode/agents/{role}.md"] = opencode.replace(
                "mode: subagent\n", f"mode: subagent\nsteps: {n}\n") + told.format(n) + "\n"
            files[f"codex/agents/{role}.toml"] = (
                f'name = "{role}"\ndeveloper_instructions = "{told.format(n)}"\n')
        for name, old, new in edits:
            self.assertIn(old, files[name])
            files[name] = files[name].replace(old, new)
        root = tree(self.tmp, {})
        for name, text in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text, encoding="utf-8")
        return root

    def test_agreeing_turn_budgets_pass(self):
        self.assert_passes(run(self.budget_tree()))

    def test_turn_budget_drift_fails(self):
        oc, cc = "opencode/agents/implementer.md", "agents/implementer.md"
        codex = "codex/agents/implementer.toml"
        cases = {
            "steps differ": (oc, "steps: 100", "steps: 90"),
            "steps missing": (oc, "steps: 100\n", ""),
            "maxTurns differs": (cc, "maxTurns: 100", "maxTurns: 90"),
            "maxTurns missing": (cc, "maxTurns: 100\n", ""),
            "Claude text differs": (cc, "of 100 turns", "of 90 turns"),
            "OpenCode text missing": (oc, "You have a budget of 100 turns.", ""),
            "Codex text differs": (codex, "of 100 turns", "of 90 turns"),
            "Codex number only in a comment": (
                codex, "developer_instructions = ", 'developer_instructions = "x"\n# '),
            "README differs": ("README.md", "| 100 |", "| 90 |"),
            "README row missing": ("README.md", "| `implementer` | `p/m` | 100 |\n", ""),
        }
        base = Path(self.tmp)
        for number, (case, edit) in enumerate(cases.items()):
            with self.subTest(case=case):
                self.tmp = str(base / str(number))
                self.assert_fails(run(self.budget_tree(edit)), "implementer", "turn budget")

    def test_multi_line_codex_instructions_state_the_budget(self):
        edit = ("codex/agents/implementer.toml", '"You have a budget of 100 turns."',
                '"""\nFollow the prompt.\n\nYou have a budget of 100 turns.\n"""')
        self.assert_passes(run(self.budget_tree(edit)))

    def test_invalid_codex_toml_fails(self):
        edit = ("codex/agents/implementer.toml", 'name = "implementer"', "name = ")
        self.assert_fails(run(self.budget_tree(edit)),
                          "codex/agents/implementer.toml: invalid TOML")

    def test_role_without_any_turn_budget_fails(self):
        edits = [("agents/implementer.md", "maxTurns: 100\n", ""),
                 ("agents/implementer.md", "You have a budget of 100 turns.", ""),
                 ("opencode/agents/implementer.md", "steps: 100\n", ""),
                 ("opencode/agents/implementer.md", "You have a budget of 100 turns.", ""),
                 ("codex/agents/implementer.toml", "You have a budget of 100 turns.", ""),
                 ("README.md", "| `implementer` | `p/m` | 100 |\n", "")]
        self.assert_fails(run(self.budget_tree(*edits)), "implementer", "turn budget")

    def test_repo_passes(self):
        self.assert_passes(run(REPO_ROOT))


if __name__ == "__main__":
    unittest.main()
