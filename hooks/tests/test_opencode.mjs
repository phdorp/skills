// Tests of the OpenCode adapter around the Python hooks. Run: node --test hooks/tests/test_opencode.mjs
import assert from "node:assert/strict"
import { execFileSync } from "node:child_process"
import { cpSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { dirname, join, sep } from "node:path"
import { test } from "node:test"
import { fileURLToPath, pathToFileURL } from "node:url"

import { SkillsHooks } from "../opencode.js"

const PROCEDURAL =
  "You are implementing issue 01 in a Python repo. Read docs/issues/01-min-count.md. " +
  "Write tests first, run python3 -m unittest, commit on your branch."
const LAUNCH_LINE = "Use the executing-plans skill."

const HOOKS = dirname(dirname(fileURLToPath(import.meta.url)))

/** Copies the hooks into <dir>/.claude/skills-src/hooks, as a submodule would, and loads that copy. */
async function projectCopy(dir, edit = {}) {
  const hooks = join(dir, ".claude", "skills-src", "hooks")
  const tests = join(HOOKS, "tests")
  cpSync(HOOKS, hooks, { recursive: true, filter: (path) => path !== tests && !path.startsWith(tests + sep) })
  for (const [script, [from, to]] of Object.entries(edit)) {
    const path = join(hooks, script)
    writeFileSync(path, readFileSync(path, "utf8").replace(from, to))
  }
  return (await import(pathToFileURL(join(hooks, "opencode.js")).href)).SkillsHooks
}

function repo() {
  const dir = mkdtempSync(join(tmpdir(), "skills-opencode-"))
  const git = (...args) => execFileSync("git", args, { cwd: dir, encoding: "utf8" }).trim()
  git("init", "-q")
  git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "init")
  return { dir, head: git("rev-parse", "HEAD"), common: join(dir, git("rev-parse", "--git-common-dir")) }
}

// OpenCode executes the tool with the args object it handed the hook, so return that object.
async function before(hooks, tool, args, callID = "call_1") {
  await hooks["tool.execute.before"]({ tool, sessionID: "ses_1", callID }, { args })
  return args
}

/** Finishes a call and returns the result text OpenCode would give the model. */
async function after(hooks, tool, callID = "call_1", text = "done") {
  const output = { title: "", output: text, metadata: {} }
  await hooks["tool.execute.after"]({ tool, sessionID: "ses_1", callID, args: {} }, output)
  return output.output
}

const HAND_OUT = { description: "Implement issue 01", prompt: PROCEDURAL, agent: "implementer" }

/** Sends one user message through the hooks of each loaded copy, in order, and returns its parts. */
async function message(copies, text) {
  const output = {
    message: { id: "msg_1", sessionID: "ses_1", role: "user" },
    parts: [{ id: "prt_1", sessionID: "ses_1", messageID: "msg_1", type: "text", text }],
  }
  for (const hooks of [copies].flat()) await hooks["chat.message"]({ sessionID: "ses_1" }, output)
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

for (const tool of ["task", "subagent"]) {
  test(`launch gate lets a ${tool} issue hand-out run and warns in its result`, async () => {
    const hooks = await SkillsHooks({ directory: "/" })
    assert.deepEqual(await before(hooks, tool, { ...HAND_OUT }), HAND_OUT)
    const result = await after(hooks, tool)
    assert.ok(result.startsWith("done\n\n"), result)
    assert.match(result, /issue-sets\.md/)
    assert.equal(await after(hooks, tool), "done") // appended once
  })
}

test("launch gate warns nothing on an ordinary task", async () => {
  const hooks = await SkillsHooks({ directory: "/" })
  await before(hooks, "task", { description: "Find code", prompt: "List the parser files." })
  assert.equal(await after(hooks, "task"), "done")
})

test("a warning stays with its own call", async () => {
  const hooks = await SkillsHooks({ directory: "/" })
  await before(hooks, "task", { ...HAND_OUT }, "call_1")
  assert.equal(await after(hooks, "task", "call_2"), "done")
  // call_1 failed, so OpenCode ran no after hook; a later call reusing its ID gets no warning.
  await before(hooks, "task", { description: "Find code", prompt: "List the parser files." }, "call_1")
  assert.equal(await after(hooks, "task", "call_1"), "done")
})

test("warnings of calls that never finish are dropped, oldest first", async () => {
  const hooks = await SkillsHooks({ directory: "/" })
  for (let i = 0; i <= 20; i++) await before(hooks, "task", { ...HAND_OUT }, `call_${i}`)
  assert.equal(await after(hooks, "task", "call_0"), "done")
  assert.notEqual(await after(hooks, "task", "call_20"), "done")
})

test("two loaded copies append the warning once", async () => {
  const { SkillsHooks: SecondCopy } = await import("../opencode.js?copy=3")
  const copies = [await SkillsHooks({ directory: "/" }), await SecondCopy({ directory: "/" })]
  for (const hooks of copies) await before(hooks, "task", { ...HAND_OUT })
  const output = { output: "done" }
  for (const hooks of copies)
    await hooks["tool.execute.after"]({ tool: "task", sessionID: "ses_1", callID: "call_1" }, output)
  assert.equal(output.output.match(/issue-sets\.md/g).length, 1)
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

// Two install modes can each load a copy of this plugin into one OpenCode process (see README).
test("two loaded copies add the prompt route's part once", async () => {
  const { SkillsHooks: SecondCopy } = await import("../opencode.js?copy=2")
  const first = await SkillsHooks({ directory: "/" })
  const second = await SecondCopy({ directory: "/" })
  assert.equal((await message([first, second], "implement #22")).length, 2)
})

test("the project's own copy answers when another copy loaded first", async () => {
  const { dir } = repo()
  const ProjectCopy = await projectCopy(dir, { "prompt-route.py": ["before anything else", "PROJECT COPY"] })
  const global = await SkillsHooks({ directory: dir })
  const project = await ProjectCopy({ directory: dir })
  const parts = await message([global, project], "implement #22")
  assert.equal(parts.length, 2)
  assert.match(parts[1].text, /PROJECT COPY/)
})

test("the project's own copy decides tool calls in a session opened below the project root", async () => {
  const { dir } = repo()
  mkdirSync(join(dir, "sub"))
  const ProjectCopy = await projectCopy(dir, { "review-gate.py": ["No review is recorded", "PROJECT COPY"] })
  const global = await SkillsHooks({ directory: join(dir, "sub"), worktree: dir })
  const project = await ProjectCopy({ directory: join(dir, "sub"), worktree: dir })
  const bash = async () => {
    for (const hooks of [global, project]) await before(hooks, "bash", { command: "gh pr create --fill" })
  }
  await assert.rejects(bash(), /PROJECT COPY/)
})

// OpenCode reports the worktree as "/" outside a git repository.
test("the project's own copy answers outside git, where the worktree is /", async () => {
  const dir = mkdtempSync(join(tmpdir(), "skills-opencode-"))
  const ProjectCopy = await projectCopy(dir, { "prompt-route.py": ["before anything else", "PROJECT COPY"] })
  const global = await SkillsHooks({ directory: dir, worktree: "/" })
  const project = await ProjectCopy({ directory: dir, worktree: "/" })
  const parts = await message([global, project], "implement #22")
  assert.equal(parts.length, 2)
  assert.match(parts[1].text, /PROJECT COPY/)
})
