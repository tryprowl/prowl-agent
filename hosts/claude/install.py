"""Manage just the Prowl section of one project's Claude Code instructions (CLAUDE.md)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hosts.codex.install import main  # noqa: E402  same marked-block logic, different file

if __name__ == "__main__":
    main("CLAUDE.md", __doc__)
