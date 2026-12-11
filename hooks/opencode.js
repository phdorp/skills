// OpenCode plugin: runs the Claude Code hooks in this directory under OpenCode.
//
// The Python scripts hold the rules; this file only translates. It hands each script the event
// a Claude Code hook would receive and applies the answer the OpenCode way:
//   review-gate.py   bash tool          deny     -> throw, so the call does not run
//   launch-gate.py   task / MCP launch  edit     -> rewrite output.args in place
//   prompt-route.py  user message       context  -> add a synthetic text part
// Every adapter fails open: when python3 or a script fails, the call goes through unchanged.
import { spawn } from "node:child_process"
import { realpathSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

// Resolve symlinks: link-global.sh links this file into the OpenCode plugins directory.
const HOOKS = dirname(realpathSync(fileURLToPath(import.meta.url)))
// OpenCode names an MCP tool `<server>_<tool>`; Claude Code names it `mcp__<server>__<tool>`.
const LAUNCH_MCP = /^(.+)_(delegate_task|t3_thread_launch|create_threads)$/

function runHook(script, event) {
  return new Promise((resolve) => {
    let out = ""
    let child
    try {
      child = spawn("python3", [join(HOOKS, script)], { stdio: ["pipe", "pipe", "ignore"] })
    } catch {
      return resolve(null)
    }
    child.on("error", () => resolve(null))
    child.stdout.on("data", (chunk) => (out += chunk))
    child.on("close", (code) => {
      if (code !== 0 || !out.trim()) return resolve(null)
      try {
        resolve(JSON.parse(out).hookSpecificOutput ?? null)
      } catch {
        resolve(null)
      }
    })
    child.stdin.on("error", () => {})
    child.stdin.end(JSON.stringify(event))
  })
}

/** The Claude Code tool name a launch-gate rule matches, or null for other tools. */
function launchToolName(tool) {
  if (tool === "task") return "Task"
  const mcp = LAUNCH_MCP.exec(tool)
  return mcp ? `mcp__${mcp[1]}__${mcp[2]}` : null
}

export const SkillsHooks = async ({ directory }) => ({
  "tool.execute.before": async (input, output) => {
    const args = output.args ?? {}
    if (input.tool === "bash") {
      const answer = await runHook("review-gate.py", {
        hook_event_name: "PreToolUse",
        tool_name: "Bash",
        tool_input: { command: args.command ?? "" },
        cwd: args.workdir ?? directory,
      })
      if (answer?.permissionDecision === "deny") throw new Error(answer.permissionDecisionReason)
      return
    }
    const toolName = launchToolName(input.tool)
    if (!toolName) return
    const answer = await runHook("launch-gate.py", {
      hook_event_name: "PreToolUse",
      tool_name: toolName,
      tool_input: args,
      cwd: directory,
    })
    // OpenCode runs the tool with the args object it passed in, so edit that object in place.
    if (answer?.updatedInput) Object.assign(args, answer.updatedInput)
  },

  "chat.message": async (input, output) => {
    const prompt = output.parts
      .filter((part) => part.type === "text" && !part.synthetic)
      .map((part) => part.text)
      .join("\n")
    if (!prompt) return
    const answer = await runHook("prompt-route.py", {
      hook_event_name: "UserPromptSubmit",
      prompt,
      cwd: directory,
    })
    if (!answer?.additionalContext) return
    output.parts.push({
      id: `prt_skills_${Date.now().toString(36)}${Math.random().toString(36).slice(2, 10)}`,
      sessionID: input.sessionID,
      messageID: output.message.id,
      type: "text",
      text: answer.additionalContext,
      synthetic: true,
    })
  },
})
