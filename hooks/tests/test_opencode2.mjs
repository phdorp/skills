// Tests of the OpenCode 2 plugin package. Run: node --test hooks/tests/test_opencode2.mjs
import assert from "node:assert/strict"
import { execFileSync } from "node:child_process"
import { mkdtempSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { test } from "node:test"

import plugin from "../opencode2/index.js"

const PROCEDURAL =
  "You are implementing issue 01 in a Python repo. Read docs/issues/01-min-count.md. " +
  "Write tests first, run python3 -m unittest, commit on your branch."

function repo() {
  const dir = mkdtempSync(join(tmpdir(), "skills-opencode2-"))
  const git = (...args) => execFileSync("git", args, { cwd: dir, encoding: "utf8" }).trim()
  git("init", "-q")
  git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "init")
  return dir
}

/** Runs setup against a fake OpenCode 2 plugin context and returns the registered hooks. */
async function load(directory, sessions = {}) {
  const hooks = {}
  const register = (domain) => async (name, callback) => {
    hooks[`${domain}.${name}`] = callback
    return { dispose: async () => {} }
  }
  await plugin.setup({
    location: { directory, project: { directory } },
    options: {},
    tool: { hook: register("tool") },
    session: {
      hook: register("session"),
      get: async ({ sessionID }) => ({ id: sessionID, ...(sessions[sessionID] ?? {}) }),
    },
  })
  return hooks
}

async function before(hooks, tool, input) {
  const call = { tool, sessionID: "ses_1", callID: "call_1", input }
  await hooks["tool.execute.before"](call)
  return call.input
}

async function context(hooks, text, sessionID = "ses_1") {
  const input = {
    sessionID,
    system: [{ type: "text", text: "base" }],
    messages: [{ id: "msg_1", role: "user", content: [{ type: "text", text }] }],
  }
  await hooks["session.context"](input)
  return input.system
}

test("the default export is an OpenCode 2 plugin definition", () => {
  assert.equal(typeof plugin.id, "string")
  assert.equal(typeof plugin.setup, "function")
})

test("the subagent tool is denied when it hands out an issue", async () => {
  const hooks = await load("/")
  await assert.rejects(
    before(hooks, "subagent", { agent: "implementer", description: "Implement issue 01", prompt: PROCEDURAL }),
    /session/,
  )
})

test("a subagent call that hands out no issue runs unchanged", async () => {
  const hooks = await load("/")
  const input = { agent: "explore", description: "Find code", prompt: "List the parser files." }
  assert.deepEqual(await before(hooks, "subagent", { ...input }), input)
})

test("the review gate fails gh pr create in the shell tool", async () => {
  const hooks = await load(repo())
  await assert.rejects(before(hooks, "shell", { command: "gh pr create --fill" }), /No review is recorded/)
})

test("other shell commands run unchanged", async () => {
  const hooks = await load(repo())
  assert.deepEqual(await before(hooks, "shell", { command: "git status" }), { command: "git status" })
})

test("an MCP delegate_task that hands out an issue gets the skill line", async () => {
  const hooks = await load("/")
  const input = await before(hooks, "t3-code_delegate_task", { task: PROCEDURAL })
  assert.ok(input.task.endsWith("Use the executing-plans skill."))
})

test("the prompt route adds its line to the system context of an issue prompt", async () => {
  const hooks = await load("/")
  const system = await context(hooks, "implement #22")
  assert.equal(system.length, 2)
  assert.match(system[1].text, /executing-plans/)
})

test("the prompt route leaves other prompts alone", async () => {
  const hooks = await load("/")
  assert.equal((await context(hooks, "what does this repo do?")).length, 1)
})

test("the prompt route skips a subagent session", async () => {
  const hooks = await load("/", { ses_child: { parentID: "ses_1" } })
  assert.equal((await context(hooks, "implement #22", "ses_child")).length, 1)
})
