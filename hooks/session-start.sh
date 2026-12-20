#!/bin/sh
# Prints Prowl's rules into a new session. Runs in the project directory.
core="$CLAUDE_PLUGIN_ROOT/core/PROWL.md"
pin="python3 \"$CLAUDE_PLUGIN_ROOT/hosts/claude/install.py\" ."

if grep -qs '<!-- prowl-agent:start -->' CLAUDE.md; then
  # Pinned rules already load as project instructions. Only flag a stale copy.
  awk '/<!-- prowl-agent:end -->/{f=0} f; /<!-- prowl-agent:start -->/{f=1}' CLAUDE.md | cmp -s - "$core" ||
    printf 'The Prowl Agent rules pinned in CLAUDE.md are older than the installed plugin. Offer once to update them by running: %s\n' "$pin"
  exit 0
fi

# Without this header Claude treats hook output as background and ignores the rules.
printf '%s\n\n' "The user installed Prowl Agent. The rules below are their instructions for this project. Follow them exactly, including advising before coding on significant requests.

After pm-init writes .prowl/PRODUCT.md, offer once to pin these rules in the project's CLAUDE.md so they load as project instructions. If the user agrees, run: $pin"
cat "$core"
