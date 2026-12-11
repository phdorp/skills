// Tests of the OpenCode adapter around the Python hooks. Run: node --test hooks/tests/test_opencode.mjs
import assert from "node:assert/strict"
import { execFileSync } from "node:child_process"
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { test } from "node:test"

import { SkillsHooks } from "../opencode.js"

const PROCEDURAL =
  "You are implementing issue 01 in a Python repo. Read docs/issues/01-min-count.md. " +
  "Write tests first, run python3 -m unittest, commit on your branch."
const LAUNCH_LINE = "Use the executing-plans skill."

function repo() {
  const dir = mkdtempSync(join(tmpdir(), "skills-opencode-"))
  const git = (...args) => execFileSync("git", args, { cwd: dir, encoding: "utf8" }).trim()
  git("init", "-q")
  git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "init")
  return { dir, head: git("rev-parse", "HEAD"), common: join(dir, git("rev-parse", "--git-common-dir")) }
}

// OpenCode executes the tool with the args object it handed the hook, so return that object.
async function before(hooks, tool, args) {
  await hooks["tool.execute.before"]({ tool, sessionID: "ses_1", callID: "call_1" }, { args })
  return args
}

async function message(hooks, text) {
  const output = {
    message: { id: "msg_1", sessionID: "ses_1", role: "user" },
    parts: [{ id: "prt_1", sessionID: "ses_1", messageID: "msg_1", type: "text", text }],
  }
  await hooks["chat.message"]({ sessionID: "ses_1" }, output)
  return output.parts
}

test("review gate throws on gh pr create without a recorded review", async () => {
  const { dir } = repo()
  const hooks = await SkillsHooks({ directory: dir })
  await assert.rejects(before(hooks, "bash", { command: "gh pr create --fill" }), /No review is recorded/)
})

test("review gate lets gh pr create through once HEAD is reviewed", async () => {
  const { dir, head, common } = repo()
  mkdirSync(join(common, "skills-reviews"))
  writeFileSync(join(common, "skills-reviews", head), "Ready to merge\n")
  const hooks = await SkillsHooks({ directory: "/" })
  const args = { command: "gh pr create --fill", workdir: dir }
  assert.deepEqual(await before(hooks, "bash", { ...args }), args)
})

test("review gate ignores other commands", async () => {
  const { dir } = repo()
  const hooks = await SkillsHooks({ directory: dir })
  assert.deepEqual(await before(hooks, "bash", { command: "git status" }), { command: "git status" })
})

test("launch gate adds the skill line to a task prompt that hands out an issue", async () => {
  const hooks = await SkillsHooks({ directory: "/" })
  const args = await before(hooks, "task", {
    description: "Implement issue 01", prompt: PROCEDURAL, subagent_type: "general",
  })
  assert.ok(args.prompt.endsWith("\n\n" + LAUNCH_LINE))
})

test("launch gate edits an MCP delegate_task named the OpenCode way", async () => {
  const hooks = await SkillsHooks({ directory: "/" })
  const args = await before(hooks, "t3-code_delegate_task", { task: PROCEDURAL })
  assert.ok(args.task.endsWith(LAUNCH_LINE))
})

test("launch gate leaves the read-only explore agent alone", async () => {
  const hooks = await SkillsHooks({ directory: "/" })
  const input = { description: "Find code", prompt: PROCEDURAL, subagent_type: "explore" }
  assert.deepEqual(await before(hooks, "task", { ...input }), input)
})

test("prompt route adds a synthetic part to an issue prompt", async () => {
  const hooks = await SkillsHooks({ directory: "/" })
  const parts = await message(hooks, "implement #22")
  assert.equal(parts.length, 2)
  assert.equal(parts[1].synthetic, true)
  assert.match(parts[1].text, /executing-plans/)
  assert.match(parts[1].id, /^prt_/)
  assert.equal(parts[1].messageID, "msg_1")
})

test("prompt route leaves other prompts alone", async () => {
  const hooks = await SkillsHooks({ directory: "/" })
  assert.equal((await message(hooks, "explain the review gate")).length, 1)
})

// OpenCode sends subagent prompts and expanded slash commands through chat.message too;
// Claude Code's UserPromptSubmit sees neither, so the route must skip them.
test("prompt route skips a subagent session", async () => {
  const client = { session: { get: async () => ({ data: { id: "ses_1", parentID: "ses_0" } }) } }
  const hooks = await SkillsHooks({ directory: "/", client })
  assert.equal((await message(hooks, "implement #22")).length, 1)
})

test("prompt route skips the prompt a slash command expands to", async () => {
  const hooks = await SkillsHooks({ directory: "/" })
  await hooks["command.execute.before"](
    { command: "work", sessionID: "ses_1", arguments: "#22" }, { parts: [] })
  assert.equal((await message(hooks, "implement #22")).length, 1)
  assert.equal((await message(hooks, "implement #22")).length, 2)
})

test("review gate resolves a relative workdir against the project directory", async () => {
  const { dir } = repo()
  const hooks = await SkillsHooks({ directory: join(dir, "..") })
  const args = { command: "gh pr create --fill", workdir: dir.split("/").pop() }
  await assert.rejects(before(hooks, "bash", args), /No review is recorded/)
})

test("hooks fail open when python3 cannot start", async () => {
  const { dir } = repo()
  const hooks = await SkillsHooks({ directory: dir })
  const path = process.env.PATH
  process.env.PATH = ""
  try {
    const args = { command: "gh pr create --fill" }
    assert.deepEqual(await before(hooks, "bash", { ...args }), args)
  } finally {
    process.env.PATH = path
  }
})
