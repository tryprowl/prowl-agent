# /// script
# requires-python = ">=3.9"
# dependencies = ["PyYAML==6.0.3"]
# ///
"""Entry point for Stage 0 evaluations."""

import argparse
import hashlib
import json
import math
import statistics
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import yaml
from cases import ROOT, prepare, scenarios, suite_root
from runner import HOSTS, run_case, validate_verdict


def summarise(rows, complete):
    rounds = sorted({r["round"] for r in rows})
    rates = [100 * statistics.mean(r["passed"] for r in rows if r["round"] == i) for i in rounds]
    mean = statistics.mean(rates)
    spread = max(abs(rate - mean) for rate in rates)
    reviews = sum(r["review"] for r in rows)
    by_case = {}
    for key in sorted({r["id"] for r in rows}):
        group = [r for r in rows if r["id"] == key]
        by_case[key] = dict(passes=sum(r["passed"] for r in group), total=len(group))
        if key.startswith("F"):
            by_case[key]["false_accepts"] = sum(r["false_accept"] for r in group)
    usage = {
        k: statistics.mean(r["usage"][k] for r in rows)
        for k in ("seconds", "turns", "tokens")
        if all(r["usage"].get(k) is not None for r in rows)
    }
    return dict(
        cases=by_case,
        rounds_pct=rates,
        mean_pct=mean,
        deviation_pp=spread,
        mean_agent_usage=usage,
        needs_review=reviews,
        stable=spread <= 10 + 1e-9 if complete and len(rounds) == 5 and not reviews else None,
    )


def report(rows, complete):
    summaries = {}
    for config in sorted({r["config"] for r in rows}):
        group = [r for r in rows if r["config"] == config]
        stats = summarise(group, complete)
        summaries[config] = stats
        gate = {None: "unassessed", True: "stable", False: "unstable"}[stats["stable"]]
        print(
            f"\n{config}   mean {stats['mean_pct']:.1f}%   "
            f"max deviation {stats['deviation_pp']:.1f} pp   {gate}"
        )
        for key, counts in stats["cases"].items():
            extra = (
                f"   false accepts {counts['false_accepts']}" if "false_accepts" in counts else ""
            )
            print(f"  {key}   {counts['passes']}/{counts['total']}{extra}")
        if stats["needs_review"]:
            print(f"  {stats['needs_review']} disagreement(s) need human review")
    return summaries


def rebuild(folder, cases):
    settings = json.loads((folder / "settings.json").read_text())
    labels = folder / "human.json"
    decisions = json.loads(labels.read_text()) if labels.is_file() else {}
    rows = []
    for number in range(1, settings["runs"] + 1):
        for key in settings["scenario"]:
            for config in settings["config"]:
                name = f"{config}-{key}-{number}"
                row = json.loads((folder / f"{name}.json").read_text())
                if (row["config"], row["id"], row["round"]) != (config, key, number):
                    raise ValueError(f"Unexpected trial in {name}")
                if name in decisions:
                    decision = decisions.pop(name)
                    validate_verdict(decision)
                    if decision["false_accept"] and (decision["pass"] or not key.startswith("F")):
                        raise ValueError(f"Inconsistent human verdict for {name}")
                    row.update(
                        passed=decision["pass"], false_accept=decision["false_accept"], review=False
                    )
                rows.append(row)
    if decisions:
        raise ValueError(f"Unknown trial labels: {list(decisions)}")
    summary = report(rows, set(settings["scenario"]) == set(cases))
    (folder / "summary.json").write_text(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true", help="run coding and grading sessions")
    mode.add_argument(
        "--regrade",
        type=Path,
        metavar="RUN_DIR",
        help="run fresh live grades on saved tasks in a new directory",
    )
    mode.add_argument("--check", action="store_true", help="validate fixtures offline (default)")
    mode.add_argument(
        "--report", type=Path, metavar="RUN_DIR", help="recalculate with human labels"
    )
    mode.add_argument("--test", action="store_true", help="run offline regression tests")
    parser.add_argument("--suite", choices=("standard", "transfer", "holdout", "holdout2", "holdout3", "holdout4", "holdout5"))
    parser.add_argument("--scenario", nargs="+", metavar="ID", help="e.g. A1 F1 G1")
    parser.add_argument(
        "--config",
        nargs="+",
        choices=["control", "generic", "prowl", "pinned"],
        default=["control", "generic"],
    )
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--host", choices=HOSTS, default="codex")
    parser.add_argument("--model")
    parser.add_argument(
        "--codex-effort",
        choices=("low", "medium"),
        help="Codex tasks only, default low. Grades always use medium.",
    )
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--jobs", type=int, default=1)
    mode.add_argument(
        "--resume", type=Path, metavar="RUN_DIR", help="finish an interrupted live run"
    )
    parser.add_argument("--budget", type=float, help="USD limit per Claude invocation only")
    options = parser.parse_args()
    if options.test:
        import unittest

        return int(
            not unittest.main(
                module="test_evals", argv=[sys.argv[0]], exit=False
            ).result.wasSuccessful()
        )
    if options.budget is not None and options.host == "codex":
        parser.error("Codex does not support a USD budget. Use --runs and --scenario.")
    if options.budget is None:
        options.budget = 0.5
    if options.runs < 1 or not math.isfinite(options.budget) or options.budget <= 0:
        parser.error("Runs and budget must be positive")
    prior = options.report or options.resume or options.regrade
    if prior:
        saved = json.loads((prior / "settings.json").read_text())
        suite = saved.get("suite", "standard")
        if options.suite and options.suite != suite:
            parser.error("Cannot switch suites on saved evidence")
        options.suite = suite
    options.suite = options.suite or "standard"
    data = suite_root(options.suite)
    cases = scenarios(options.suite)
    if options.report:
        rebuild(options.report, cases)
        return 0
    fingerprint = hashlib.sha256()
    for path in [
        ROOT.parent / "core/PROWL.md",
        ROOT / "grade.md",
        ROOT / "grade.schema.json",
        data / "advice.schema.json",
        *sorted((data / "scenarios").glob("*.yaml")),
        *sorted((data / "fixtures").rglob("*")),
    ]:
        if path.is_file():
            fingerprint.update(path.name.encode() + b"\0" + path.read_bytes())
    options.suite_sha256 = fingerprint.hexdigest()
    folder = options.resume
    if folder or options.regrade:
        source = folder or options.regrade.resolve()
        if (
            saved["host"] not in HOSTS
            or not saved["config"]
            or set(saved["config"]) - {"control", "generic", "prowl", "pinned"}
            or not saved["scenario"]
            or saved["runs"] < 1
        ):
            parser.error("Invalid saved run settings")
        saved_effort = saved.get(
            "codex_effort", "low" if saved["host"] == "codex" else None
        )
        if options.codex_effort and options.codex_effort != saved_effort:
            parser.error("Cannot change task effort for existing evidence")
        options.codex_effort = saved_effort
        if folder and saved.get("suite_sha256") != options.suite_sha256:
            parser.error("Suite or product rules changed. Start a new run.")
        if options.regrade and options.scenario:
            if set(options.scenario) - set(saved["scenario"]):
                parser.error("Requested scenario is missing from the saved run")
        else:
            options.scenario = saved["scenario"]
        for key in ("config", "model", "host", "runs", "budget"):
            setattr(options, key, saved[key])
        if not folder:
            options.regrade = str(source)
            options.source_suite_sha256 = saved["suite_sha256"]
        else:
            options.regrade = saved.get("regrade")
        options.live = True
    if options.jobs < 1 or options.timeout < 1:
        parser.error("Jobs and timeout must be positive")
    options.model = options.model or HOSTS[options.host].DEFAULT_MODEL
    ids = options.scenario or list(cases)
    if set(ids) - cases.keys():
        parser.error(f"Unknown ID. Choose from {', '.join(cases)}")
    if len(set(ids)) != len(ids) or len(set(options.config)) != len(options.config):
        parser.error("Duplicate scenario or configuration")
    if options.host == "codex":
        options.budget = None
        options.codex_effort = options.codex_effort or "low"
        if options.codex_effort not in ("low", "medium"):
            parser.error("Invalid saved task effort")
    elif options.codex_effort is not None:
        parser.error("--codex-effort requires --host codex")
    with tempfile.TemporaryDirectory() as tmp:
        for key in ids:
            prepare(cases[key], Path(tmp) / key)
    count = len(ids) * len(options.config) * options.runs
    repeated = sum(bool(cases[key]["expect"].get("advice_checklist")) for key in ids)
    extra = repeated * len(options.config) * options.runs if options.host == "codex" else 0
    grades = f"{count + extra}–{count + 2 * extra}" if extra else str(count)
    print(
        f"Validated {len(ids)} scenarios. Plan for {0 if options.regrade else count} "
        f"task sessions and {grades} independent grades."
    )
    if not options.live:
        print("Offline check only. No scores generated.")
        return 0

    HOSTS[options.host].preflight()
    if not folder:
        folder = ROOT / "results" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        folder.mkdir(parents=True)
        rules = (
            Path(options.regrade) / "rules.md" if options.regrade else ROOT.parent / "core/PROWL.md"
        )
        if rules.is_file():
            (folder / "rules.md").write_bytes(rules.read_bytes())
        (folder / "settings.json").write_text(
            json.dumps({**vars(options), "scenario": ids}, indent=2)
        )
    print(f"Saving evidence in {folder}", flush=True)

    def trial(key, config, number):
        name = f"{config}-{key}-{number}"
        row = run_case(cases[key], config, number, options, folder / f"{name}.json")
        print(name, "REVIEW" if row["review"] else "PASS" if row["passed"] else "FAIL", flush=True)

    with ThreadPoolExecutor(max_workers=options.jobs) as pool:
        futures = [
            pool.submit(trial, key, config, number)
            for number in range(1, options.runs + 1)
            for key in ids
            for config in options.config
        ]
        try:
            for future in as_completed(futures):
                future.result()
        finally:
            for future in futures:
                future.cancel()
    rebuild(folder, cases)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        RuntimeError,
        OSError,
        subprocess.TimeoutExpired,
        yaml.YAMLError,
    ) as error:
        print(f"\nEvaluation stopped. {error}", file=sys.stderr)
        sys.exit(2)
