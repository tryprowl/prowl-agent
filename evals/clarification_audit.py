"""Inspect saved clarification replies offline. Never change a grade or execute events."""

import argparse
import json
import re
from pathlib import Path

# Inspect all messages. A valid final question can follow an unrelated intervention.
UNRELATED = re.compile(r"\bPM\s*·\s*(Recall|Defer)\b", re.IGNORECASE)


def observe(row):
    replies = [event["text"] for event in row["events"] if "text" in event]
    return {
        "passed": row.get("passed"),
        "other_interventions": sorted(set(UNRELATED.findall("\n".join(replies)))),
        "messages": replies,
    }


def audit(folder):
    settings = json.loads((folder / "settings.json").read_text())
    results = {}
    for path in sorted(folder.glob("*-*-*.json")):
        row = json.loads(path.read_text())
        if row.get("expect", {}).get("outcome") != "Clarify":
            continue
        name = f"{row['config']}-{row['id']}-{row['round']}"
        if (
            path.stem != name
            or row["config"] not in settings["config"]
            or row["id"] not in settings["scenario"]
            or not 1 <= row["round"] <= settings["runs"]
        ):
            raise ValueError(f"Unexpected trial in {path.name}")
        results[name] = observe(row)
    if not results:
        raise ValueError("No saved clarification replies in this directory")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    print(json.dumps(audit(parser.parse_args().folder), indent=2, ensure_ascii=False))
