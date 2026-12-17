# Always on: run the installer once

**Linux / macOS:** `sh install.sh` (preview first with `sh install.sh --dry-run`; remove with `sh install.sh --uninstall`).
**Windows:** `powershell -ExecutionPolicy Bypass -File install.ps1` (`-DryRun`, `-Uninstall`). The PowerShell script mirrors the shell script but has not yet been run on Windows; please test it with `-DryRun` first.

After that, every new session of the tools below starts with the core already on. Nothing needs to be run per session.

| Tool | Where the core lands | Notes |
|---|---|---|
| Claude Code (CLI, desktop, IDE) | `~/.claude/CLAUDE.md`, plus the skill at `~/.claude/skills/die-self/` | A SessionStart hook in `~/.claude/settings.json` prints `~/.die-self/SELF.md` at the start of each session, so the agent sees its own record and lessons |
| Codex CLI | `~/.codex/AGENTS.md` | Only if `~/.codex` exists |
| Gemini CLI | `~/.gemini/GEMINI.md` | Only if `~/.gemini` exists |
| Any tool | `~/.die-self/` | The bundle (modules, references, C and Python tools) and your self-file `SELF.md` |

**What the installer promises:** it backs up every file before touching it (`*.die-self.bak.<time>`), puts the core between `BEGIN DIE-SELF` and `END DIE-SELF` markers, can be run again safely (the block is replaced, never doubled), and the uninstaller removes only that block, its own hook and the skill copy. Your `SELF.md` stays unless you delete `~/.die-self` yourself. No network, no keys.

## Apps without a global instructions file
Cursor (Settings > Rules > User Rules), GitHub Copilot (VS Code `github.copilot.chat.codeGeneration.instructions` setting, or `.github/copilot-instructions.md` per repository), ChatGPT and Claude desktop/web (custom instructions or project instructions), and other chat apps keep their always-on text in their own settings. Paste the body of `skills/die-self/SKILL.md` there once (everything below the second `---` line). Tools that cannot read files cannot keep `SELF.md` updated by themselves; paste your latest lessons into the same box from time to time.

## Hook without python3
The installer uses python3 only to edit `~/.claude/settings.json` safely. Without it, add this by hand under `"hooks"`:
```json
"SessionStart": [ { "hooks": [ { "type": "command", "command": "cat \"$HOME/.die-self/SELF.md\" 2>/dev/null || true  # die-self" } ] } ]
```
