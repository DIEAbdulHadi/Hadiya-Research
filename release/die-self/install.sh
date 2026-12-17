#!/bin/sh
# DIE Self installer: run once, and the core is always on in every supported AI tool.
#   sh install.sh             install or update (safe to run again)
#   sh install.sh --dry-run   show what would change, change nothing
#   sh install.sh --uninstall remove only the DIE Self blocks, the hook and the skill copy
# POSIX sh; python3 is used only to edit Claude Code's settings.json if it is present.
set -eu
MODE=install; UN=0
for a in "$@"; do case "$a" in --dry-run) MODE=dry;; --uninstall) UN=1;; esac; done
HERE=$(cd "$(dirname "$0")" && pwd)
SRC="$HERE/skills/die-self"
HOMEDIR=${HOME:?HOME not set}
DEST="$HOMEDIR/.die-self"
BEGIN='<!-- BEGIN DIE-SELF (managed by install.sh; remove with --uninstall) -->'
END='<!-- END DIE-SELF -->'
STAMP=$(date +%Y%m%d%H%M%S)
say() { printf '%s\n' "$*"; }
[ -f "$SRC/SKILL.md" ] || { say "SKILL.md not found next to this script: nothing changed"; exit 3; }

strip_block() { # remove our block from file $1 (in place)
  [ -f "$1" ] || return 0
  tmp="$1.die-self.tmp"
  awk -v b="BEGIN DIE-SELF" -v e="END DIE-SELF" 'index($0,b){skip=1} !skip{l[++n]=$0} index($0,e){skip=0} END{while(n>0 && l[n]=="") n--; for(i=1;i<=n;i++) print l[i]}' "$1" > "$tmp" && mv "$tmp" "$1"
}
core_block() {
  say "$BEGIN"
  awk 'BEGIN{n=0} /^---$/{n++; next} n>=2{print}' "$SRC/SKILL.md" | sed "s#\`SELF.md\`#\`$DEST/SELF.md\`#; s#\`templates/SELF.md\`#\`$DEST/templates/SELF.md\`#; s#\`modules/\`#\`$DEST/modules/\`#; s#\`references/\`#\`$DEST/references/\`#; s#\`c/\`#\`$DEST/c/\`#"
  say "$END"
}
patch_file() { # $1 = instruction file for one tool
  f=$1
  if [ "$MODE" = dry ]; then say "would add the core to $f"; return; fi
  mkdir -p "$(dirname "$f")"
  if [ -f "$f" ]; then cp "$f" "$f.die-self.bak.$STAMP"; strip_block "$f"; fi
  { [ -s "$f" ] && printf '\n'; core_block; } >> "$f"
  say "core added to $f"
}
unpatch_file() {
  f=$1; [ -f "$f" ] || return 0
  grep -q 'BEGIN DIE-SELF' "$f" || return 0
  if [ "$MODE" = dry ]; then say "would remove the block from $f"; return; fi
  cp "$f" "$f.die-self.bak.$STAMP"; strip_block "$f"
  say "block removed from $f"
}
hook() { # $1 = add | remove ; Claude Code SessionStart hook that prints the self-file
  s="$HOMEDIR/.claude/settings.json"
  command -v python3 >/dev/null 2>&1 || { say "python3 not found: add the SessionStart hook by hand (see INSTALL-NOTES.md)"; return 0; }
  if [ "$MODE" = dry ]; then say "would $1 the SessionStart hook in $s"; return; fi
  [ -f "$s" ] && cp "$s" "$s.die-self.bak.$STAMP"
  python3 -I - "$s" "$1" "$DEST/SELF.md" <<'PY'
import json, os, sys
path, action, selfmd = sys.argv[1:]
data = {}
if os.path.exists(path):
    with open(path) as f:
        txt = f.read().strip()
    data = json.loads(txt) if txt else {}
hooks = data.setdefault("hooks", {})
lst = [h for h in hooks.get("SessionStart", []) if "die-self" not in json.dumps(h)]
if action == "add":
    lst.append({"hooks": [{"type": "command", "command": 'cat "%s" 2>/dev/null || true  # die-self' % selfmd}]})
if lst: hooks["SessionStart"] = lst
else: hooks.pop("SessionStart", None)
if not hooks: data.pop("hooks", None)
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w") as f:
    json.dump(data, f, indent=2); f.write("\n")
PY
  say "SessionStart hook ${1}ed in $s"
}

TARGETS=""
[ -d "$HOMEDIR/.claude" ] && TARGETS="$TARGETS $HOMEDIR/.claude/CLAUDE.md"
[ -d "$HOMEDIR/.codex" ] && TARGETS="$TARGETS $HOMEDIR/.codex/AGENTS.md"
[ -d "$HOMEDIR/.gemini" ] && TARGETS="$TARGETS $HOMEDIR/.gemini/GEMINI.md"

if [ "$UN" = 1 ]; then
  for f in $HOMEDIR/.claude/CLAUDE.md $HOMEDIR/.codex/AGENTS.md $HOMEDIR/.gemini/GEMINI.md; do unpatch_file "$f"; done
  [ -f "$HOMEDIR/.claude/settings.json" ] && hook remove
  if [ "$MODE" != dry ]; then rm -rf "$HOMEDIR/.claude/skills/die-self"; fi
  [ "$MODE" = dry ] && { say "dry run: nothing removed"; exit 0; }
  say "DIE Self removed. Your self-file and lessons stay in $DEST (delete that folder yourself if you want them gone)."
  exit 0
fi

if [ "$MODE" = dry ]; then say "would copy the bundle to $DEST and $HOMEDIR/.claude/skills/die-self"; else
  mkdir -p "$DEST"
  for d in modules references templates c py; do [ -d "$SRC/$d" ] && rm -rf "$DEST/$d" && cp -R "$SRC/$d" "$DEST/$d"; done
  cp "$SRC/SKILL.md" "$DEST/SKILL.md"
  [ -f "$DEST/SELF.md" ] || cp "$SRC/templates/SELF.md" "$DEST/SELF.md"
  if [ -d "$HOMEDIR/.claude" ]; then mkdir -p "$HOMEDIR/.claude/skills"; rm -rf "$HOMEDIR/.claude/skills/die-self"; cp -R "$SRC" "$HOMEDIR/.claude/skills/die-self"; fi
  say "bundle copied to $DEST"
fi
[ -n "$TARGETS" ] || say "no Claude Code, Codex or Gemini CLI folder found; see INSTALL-NOTES.md for other tools"
for f in $TARGETS; do patch_file "$f"; done
[ -d "$HOMEDIR/.claude" ] && hook add
say "Done. Open your AI tool as usual: the core is on from the first message."
