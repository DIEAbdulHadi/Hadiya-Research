#!/bin/sh
# Tests install.sh in throwaway home folders; touches nothing of yours.
HERE=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); T2=$(mktemp -d); pass=0; fail=0
ck() { if eval "$2"; then echo "PASS $1"; pass=$((pass+1)); else echo "FAIL $1"; fail=$((fail+1)); fi; }
mkdir -p "$T/.claude" "$T/.codex" "$T/.gemini"
printf 'My own rule: be brief.\n' > "$T/.claude/CLAUDE.md"; cp "$T/.claude/CLAUDE.md" "$T/orig.md"
printf '{\n  "model": "keep-me",\n  "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}\n}\n' > "$T/.claude/settings.json"
HOME=$T sh "$HERE/install.sh" --dry-run >/dev/null
ck "dry run changes nothing" "cmp -s '$T/.claude/CLAUDE.md' '$T/orig.md' && [ ! -d '$T/.die-self' ]"
HOME=$T sh "$HERE/install.sh" >/dev/null; HOME=$T sh "$HERE/install.sh" >/dev/null
ck "core present exactly once after two installs" "[ \$(grep -c 'BEGIN DIE-SELF' '$T/.claude/CLAUDE.md') -eq 1 ]"
ck "your own CLAUDE.md text kept" "grep -q 'My own rule: be brief.' '$T/.claude/CLAUDE.md'"
ck "Codex and Gemini CLI files get the core" "grep -q 'BEGIN DIE-SELF' '$T/.codex/AGENTS.md' && grep -q 'BEGIN DIE-SELF' '$T/.gemini/GEMINI.md'"
ck "self-file, modules and Claude Code skill installed" "[ -f '$T/.die-self/SELF.md' ] && [ -f '$T/.die-self/modules/coding.md' ] && [ -f '$T/.claude/skills/die-self/SKILL.md' ]"
if command -v python3 >/dev/null 2>&1; then
ck "one DIE Self hook added, your hook and settings kept" "python3 -c \"import json;d=json.load(open('$T/.claude/settings.json'));h=d['hooks']['SessionStart'];assert d['model']=='keep-me' and sum('die-self' in json.dumps(e) for e in h)==1 and 'echo mine' in json.dumps(h)\""
fi
ck "backups written" "ls '$T/.claude/'CLAUDE.md.die-self.bak.* >/dev/null 2>&1"
echo lesson >> "$T/.die-self/SELF.md"
HOME=$T sh "$HERE/install.sh" --dry-run --uninstall >/dev/null
ck "dry-run uninstall changes nothing" "grep -q 'BEGIN DIE-SELF' '$T/.claude/CLAUDE.md'"
HOME=$T sh "$HERE/install.sh" --uninstall >/dev/null
ck "uninstall restores CLAUDE.md exactly" "cmp -s '$T/.claude/CLAUDE.md' '$T/orig.md'"
if command -v python3 >/dev/null 2>&1; then
ck "uninstall removes only the DIE Self hook" "python3 -c \"import json;s=json.dumps(json.load(open('$T/.claude/settings.json')));assert 'die-self' not in s and 'echo mine' in s and 'keep-me' in s\""
fi
ck "uninstall keeps your self-file and lessons" "grep -q lesson '$T/.die-self/SELF.md' && [ ! -d '$T/.claude/skills/die-self' ]"
HOME=$T2 sh "$HERE/install.sh" >/dev/null
ck "no AI tool folders: bundle installed, nothing else touched" "[ -f '$T2/.die-self/SELF.md' ] && [ ! -e '$T2/.claude' ]"
rm -rf "$T" "$T2"
echo; [ $fail -eq 0 ] && echo "all tests passed" || echo "$fail test(s) failed"; [ $fail -eq 0 ]
