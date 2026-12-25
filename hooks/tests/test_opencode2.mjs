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

async function before(hooks, tool, input, id = "call_1") {
  const call = { tool, sessionID: "ses_1", id, input }
  await hooks["tool.execute.before"](call)
  return call.input
}

/** Finishes a call and returns the event OpenCode 2 reads back. */
async function after(hooks, result, { id = "call_1", tool = "subagent", status = "completed" } = {}) {
  const call = { tool, sessionID: "ses_1", id, status }
  if (status === "completed") call.result = result
  else call.error = { message: "failed" }
  await hooks["tool.execute.after"](call)
  return call
}

const HAND_OUT = { agent: "implementer", description: "Implement issue 01", prompt: PROCEDURAL }
const text = (value) => ({ type: "text", text: value })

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

test("an issue hand-out runs and the warning joins its result", async () => {
  const hooks = await load("/")
  for (const [content, output, kept] of [
    ["done", { a: 1 }, [text("done")]],
    [[text("one"), text("two")], undefined, [text("one"), text("two")]],
    [[], { a: 1 }, [text('{"a":1}')]],
    ["", "raw", [text("raw")]],
    [undefined, undefined, []],
  ]) {
    assert.deepEqual(await before(hooks, "subagent", { ...HAND_OUT }), HAND_OUT)
    const { result } = await after(hooks, { content, output, metadata: { m: 1 } })
    assert.deepEqual(result.content.slice(0, -1), kept)
    assert.equal(result.content.at(-1).type, "text")
    assert.match(result.content.at(-1).text, /issue-sets\.md/)
    assert.deepEqual([result.output, result.metadata], [output, { m: 1 }])
  }
})

test("an ordinary subagent result is left as it is", async () => {
  const hooks = await load("/")
  await before(hooks, "subagent", { agent: "explore", prompt: "List the parser files." })
  const result = { content: "done" }
  assert.equal((await after(hooks, result)).result, result)
})

test("a warning is not carried to another or a later call", async () => {
  const hooks = await load("/")
  const result = { content: "done" }
  await before(hooks, "subagent", { ...HAND_OUT }, "call_1")
  assert.equal((await after(hooks, result, { id: "call_2" })).result, result)
  const failed = await after(hooks, undefined, { status: "error" })
  assert.deepEqual(failed.error, { message: "failed" })
  assert.equal((await after(hooks, result)).result, result)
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
