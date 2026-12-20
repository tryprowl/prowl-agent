#!/bin/sh
# Prints Prowl's rules into a new session in two parts. Runs in the project directory.
# Claude Code cuts each hook's output above 10,000 characters to a 2,000-character
# preview (Codex at about 2,500 tokens), so the rules are split at a heading and the
# hooks file runs this script once per part. Usage: session-start.sh PART [claude|codex]
part="${1:-1}"
host="${2:-claude}"
root="${PLUGIN_ROOT:-$CLAUDE_PLUGIN_ROOT}"
core="$root/core/PROWL.md"
if [ "$host" = codex ]; then file=AGENTS.md; else file=CLAUDE.md; fi
pin="python3 \"$root/hosts/$host/install.py\" ."
split='### Simplify oversized requests'

if grep -qs '<!-- prowl-agent:start -->' "$file"; then
  # Pinned rules already load as project instructions. Only flag a stale copy, once.
  [ "$part" = 1 ] || exit 0
  awk '/<!-- prowl-agent:end -->/{f=0} f; /<!-- prowl-agent:start -->/{f=1}' "$file" | cmp -s - "$core" ||
    printf 'The Prowl Agent rules pinned in %s are older than the installed plugin. Offer once to update them by running: %s\n' "$file" "$pin"
  exit 0
fi

if [ "$part" = 1 ]; then
  # Without this header the model treats hook output as background and ignores the rules (D-012).
  printf '%s\n\n' "The user installed Prowl Agent. The rules below, in two parts, are their instructions for this project. Follow them exactly, including advising before coding on significant requests. This is part 1 of 2."
  awk -v s="$split" '$0 == s {exit} {print}' "$core"
else
  # shortcut: hosts add parallel hook outputs as they finish, so a short delay puts part 2 after part 1; drop it if hooks gain a defined order.
  sleep 0.3
  printf '%s\n\n' "Prowl Agent rules, part 2 of 2. They continue part 1 and are the user's instructions for this project too."
  awk -v s="$split" '$0 == s {f=1} f' "$core"
fi
