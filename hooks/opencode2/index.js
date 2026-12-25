// OpenCode 2 plugin: runs the collection's hooks through the OpenCode 1 adapter in ../opencode.js.
//
// OpenCode 2 loads a plugin from a directory whose default export is {id, setup}, and its hooks
// differ from OpenCode 1's. This file only maps them; ../opencode.js and the Python scripts keep
// the rules:
//   tool "execute.before"   shell -> the adapter's bash rule; subagent and MCP launches as before
//   tool "execute.after"    the launch gate's warning joins a completed subagent call's content
//   session "context"       the prompt route's line joins the system context of an issue prompt
// OpenCode 2 has no hook for expanded slash commands, so the prompt route sees those too; the
// route itself skips prompts that start with "/".
import { SkillsHooks } from "../opencode.js"

// OpenCode 2 tool names that differ from the names ../opencode.js matches.
const TOOL_NAMES = { shell: "bash" }

/** The user's text in the latest user message, skipping synthetic parts. */
function latestUserText(messages) {
  const message = [...(messages ?? [])].reverse().find((m) => m.role === "user")
  return (message?.content ?? [])
    .filter((part) => part.type === "text" && !part.synthetic)
    .map((part) => part.text)
    .join("\n")
}

/** A result's content with the text added. OpenCode shows `output` only while content is empty. */
function withText({ content, output }, text) {
  const items = typeof content === "string" ? (content ? [{ type: "text", text: content }] : []) : [...(content ?? [])]
  if (!items.length && output !== undefined) {
    items.push({ type: "text", text: typeof output === "string" ? output : JSON.stringify(output) })
  }
  return [...items, { type: "text", text }]
}

export default {
  id: "phdorp-skills.hooks",
  setup: async (ctx) => {
    const directory = ctx.location?.directory ?? process.cwd()
    // The OpenCode 1 adapter asks the client whether a session has a parent.
    const client = {
      session: {
        get: async ({ path }) => ({ data: await ctx.session.get({ sessionID: path.id }) }),
      },
    }
    const hooks = await SkillsHooks({ directory, worktree: ctx.location?.project?.directory, client })

    await ctx.tool.hook("execute.before", async (call) => {
      const output = { args: call.input ?? {} }
      await hooks["tool.execute.before"](
        { tool: TOOL_NAMES[call.tool] ?? call.tool, sessionID: call.sessionID, callID: call.id },
        output,
      )
      call.input = output.args
    })

    await ctx.tool.hook("execute.after", async (call) => {
      // The adapter appends its warning to the output it is given; here it starts out empty.
      const warning = { output: "" }
      await hooks["tool.execute.after"](
        { tool: call.tool, sessionID: call.sessionID, callID: call.id },
        warning,
      )
      if (!warning.output || call.status !== "completed") return
      call.result = { ...call.result, content: withText(call.result, warning.output) }
    })

    await ctx.session.hook("context", async (input) => {
      const text = latestUserText(input.messages)
      if (!text) return
      const output = {
        message: { id: "context", sessionID: input.sessionID, role: "user" },
        parts: [{ type: "text", text }],
      }
      await hooks["chat.message"]({ sessionID: input.sessionID }, output)
      for (const part of output.parts.slice(1)) input.system.push({ type: "text", text: part.text })
    })
  },
}
