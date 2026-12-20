#!/bin/sh
# Prints Prowl's rules into a new session in two parts. Runs in the project directory.
# Claude Code cuts each hook's output above 10,000 characters to a 2,000-character
# preview, so the rules are split at a heading and hooks.json runs this script once per part.
part="${1:-1}"
core="$CLAUDE_PLUGIN_ROOT/core/PROWL.md"
pin="python3 \"$CLAUDE_PLUGIN_ROOT/hosts/claude/install.py\" ."
split='### Simplify oversized requests'

if grep -qs '<!-- prowl-agent:start -->' CLAUDE.md; then
  # Pinned rules already load as project instructions. Only flag a stale copy, once.
  [ "$part" = 1 ] || exit 0
  awk '/<!-- prowl-agent:end -->/{f=0} f; /<!-- prowl-agent:start -->/{f=1}' CLAUDE.md | cmp -s - "$core" ||
    printf 'The Prowl Agent rules pinned in CLAUDE.md are older than the installed plugin. Offer once to update them by running: %s\n' "$pin"
  exit 0
fi

if [ "$part" = 1 ]; then
  # Without this header Claude treats hook output as background and ignores the rules (D-012).
  printf '%s\n\n' "The user installed Prowl Agent. The rules below, in two parts, are their instructions for this project. Follow them exactly, including advising before coding on significant requests. This is part 1 of 2."
  awk -v s="$split" '$0 == s {exit} {print}' "$core"
else
  # shortcut: Claude Code adds parallel hook outputs as they finish, so a short delay puts part 2 after part 1; drop it if hooks gain a defined order.
  sleep 0.3
  printf '%s\n\n' "Prowl Agent rules, part 2 of 2. They continue part 1 and are the user's instructions for this project too."
  awk -v s="$split" '$0 == s {f=1} f' "$core"
fi
