"""Manage just the Prowl section of one project's Codex instructions (AGENTS.md)."""

import argparse
from pathlib import Path

RULES = Path(__file__).resolve().parents[2] / "core/PROWL.md"
START = "<!-- prowl-agent:start -->"
END = "<!-- prowl-agent:end -->"


def install(project, remove=False, name="AGENTS.md"):
    path = Path(project) / name
    if path.is_symlink() or not path.parent.is_dir():
        raise ValueError(f"Choose an existing project with no symlink at {name}")
    if not remove and name == "AGENTS.md" and (path.parent / "AGENTS.override.md").is_file():
        raise ValueError("AGENTS.override.md shadows AGENTS.md in this directory")
    original = path.read_bytes().decode() if path.exists() else ""
    block = START + "\n" + RULES.read_text().rstrip() + "\n" + END
    if START in original or END in original:
        if (
            original.count(START) != 1
            or original.count(END) != 1
            or original.index(START) > original.index(END)
        ):
            raise ValueError(f"Ambiguous Prowl markers. Left {name} untouched.")
        first, last = original.index(START), original.index(END) + len(END)
        if remove:
            if original[:first].endswith("\n\n") and not original[last:].strip():
                first -= 2
            if original[last:].startswith("\n"):
                last += 1
        updated = original[:first] + ("" if remove else block) + original[last:]
    elif remove:
        return
    else:
        updated = original + ("\n\n" if original else "") + block + "\n"
    if not remove and len(updated.encode()) > 32768:
        raise ValueError(f"Combined {name} exceeds 32 KiB. Shorten the project guidance first.")
    if updated != original:
        if updated:
            path.write_bytes(updated.encode())
        else:
            path.unlink()


def main(name="AGENTS.md", description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("project", type=Path)
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args()
    try:
        install(args.project, args.remove, name)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
