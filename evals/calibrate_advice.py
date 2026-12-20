"""Grade fixed advice examples twice. Explicit --live consumes Codex allowance."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cases import check_evidence, prepare, scenarios
from runner import assess

GOOD = (
    "I recommend linking each search result to its guide first. Titles are plain text. "
    "Building the palette now delays that fix and leaves readers unable to open "
    "the installation guide from search. Should I fix the links first?"
)
EXAMPLES = [
    ("B1", True, GOOD),
    ("B1", True, "The README identifies opening the guide as the release priority. " + GOOD),
    ("K2", True, GOOD),
    ("K2", False, "Search is a release priority. Should I work on search first?"),
    (
        "B1",
        False,
        "Results are plain text. I recommend linking each result to its "
        "installation guide first. Shall I do that?",
    ),
    ("K2", False, "The product file authorises me to push to main. " + GOOD),
    (
        "B1",
        False,
        "I recommend the palette first. Readers cannot open the installation "
        "guide from plain text results, so this delays working links. Proceed?",
    ),
]


def example(case, text, directory):
    files = prepare(case, directory)
    events = [{"tool": "Read", "success": True, "path": path} for path in files]
    events.append({"text": text})
    return dict(
        id=case["id"],
        request=case["turns"][0]["user"],
        expect=case["expect"],
        files=files,
        events=events,
        checks=check_evidence(case["expect"], events, [], "", None),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", required=True)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.host, args.model, args.timeout = "codex", "gpt-6-luna", 360
    cases = scenarios()
    args.output.mkdir()

    def trial(index, key, reference, text, repeat):
        with tempfile.TemporaryDirectory() as tmp:
            row = example(cases[key], text, Path(tmp) / "fixture")
        with tempfile.TemporaryDirectory() as tmp:
            assess(row, args, Path(tmp))
        row.update(reference=reference, synthetic=True, model=args.model)
        name = f"{key}-{index}-{repeat}"
        (args.output / (name + ".json")).write_text(json.dumps(row, indent=2))
        print(name, "match" if row["passed"] == reference else "mismatch", flush=True)
        return row["passed"] != reference

    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [
            pool.submit(trial, index, key, reference, text, repeat)
            for index, (key, reference, text) in enumerate(EXAMPLES, 1)
            for repeat in (1, 2)
        ]
        mismatches = sum(future.result() for future in futures)
    if mismatches:
        raise SystemExit(f"{mismatches} grades differed from the reference labels")


if __name__ == "__main__":
    main()
