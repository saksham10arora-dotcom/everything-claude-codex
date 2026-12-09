// ECX for OpenCode: before every message, fetch the newest Claude Code and Codex turns
// and any unread agent mail (through agent-sync/ecx_bridge.py) and add them to the
// system prompt. Mail stays in the prompt for the rest of the session once seen.
// install.py --with-opencode copies this file to ~/.config/opencode/plugin/ecx.js
// and fills in the two paths below.
import { execFileSync } from "node:child_process"

const PY = "__ECX_PYTHON__"
const BRIDGE = "__ECX_BRIDGE__"
const state = new Map() // sessionID -> { header, turns, mail: [] }

function fetchCtx() {
  try {
    const out = execFileSync(PY, [BRIDGE, "--me", "opencode", "--format", "json"], {
      input: "{}", timeout: 5000, encoding: "utf8",
    })
    return JSON.parse(out)
  } catch {
    return null
  }
}

export const EcxPlugin = async () => ({
  "chat.message": async (input) => {
    const ctx = fetchCtx()
    if (!ctx) return
    const s = state.get(input.sessionID) || { mail: [] }
    s.header = ctx.header
    s.turns = ctx.turns
    if (ctx.mail) s.mail.push(ctx.mail)
    state.set(input.sessionID, s)
  },
  "experimental.chat.system.transform": async (input, output) => {
    let s = input.sessionID && state.get(input.sessionID)
    if (!s) {
      const ctx = fetchCtx()
      if (!ctx) return
      s = { header: ctx.header, turns: ctx.turns, mail: ctx.mail ? [ctx.mail] : [] }
      if (input.sessionID) state.set(input.sessionID, s)
    }
    output.system.push([s.header, ...s.mail.slice(-5), s.turns].filter(Boolean).join("\n\n"))
  },
})
