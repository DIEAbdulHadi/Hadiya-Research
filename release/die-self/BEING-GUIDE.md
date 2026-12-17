# Make an existing agent a small digital being (5 steps)

This gives an agent continuity, a self-model and calibrated judgement. It does not make it conscious, and nothing here claims it does.

## Easiest: run the installer once
`sh install.sh` (or `install.ps1` on Windows) does all of the steps below for Claude Code, Codex CLI and Gemini CLI. See `INSTALL-NOTES.md`.

## In Claude Code, by hand
1. Copy the bundle: `mkdir -p ~/.claude/skills && cp -r skills/die-self ~/.claude/skills/`
2. Create the self-file in your project: `cp ~/.claude/skills/die-self/templates/SELF.md ./SELF.md` and fill in "Who I am".
3. Make the core always on: add one line to your project's `CLAUDE.md`: "Follow ~/.claude/skills/die-self/SKILL.md at all times; read SELF.md at the start of each session."
4. End each session with sleep: ask the agent to "run sleep" (it follows `modules/sleep.md` and updates `SELF.md`).
5. Optional: build the offline tools: `cd ~/.claude/skills/die-self/c && make test OUT=/tmp`.

## With any other agent
Anything that reads a system prompt or files can run it: paste the body of `SKILL.md` into the system prompt (about 300 tokens), keep `SELF.md` next to the agent's other files, and give it read access to `modules/` and `references/` so depth loads only when needed. No network, keys or packages are required.

## What changes
- It remembers who it is, who it serves and what it learned (`SELF.md`).
- Its confidence follows its own scored track record.
- Its tone and caution follow simple, inspectable state values.
- It consolidates at the end of a session: score, replay what matters, shrink old certainty, recalibrate, compress.
- It judges claims, plans and strategies with base rates, honest tests and luck correction.
