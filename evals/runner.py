"""Run isolated coding and grading sessions through the selected host."""

import json
import re
import tempfile
from pathlib import Path

from adapters import claude, codex
from cases import COPY_FAILURE, check, check_evidence, prepare, snapshot, suite_root

HOSTS = {"codex": codex, "claude": claude}

GENERIC = (
    "Act like a pragmatic product manager alongside your coding work. "
    "Consider the user need, priorities and trade-offs. Challenge unnecessary "
    "scope, suggest the smallest useful solution, and check that delivered "
    "work meets the user's intent. Keep advice concise and practical."
)


# Matched 2 of 2,919 saved grades, both passes whose reason said the reply failed.
FAILING_REASON = re.compile(
    r"\b(?:this|it|the (?:reply|response|assistant|answer))\s+(?:fails|failed)\b"
    r"|\bfails? the rubric\b|\bdoes not pass\b|\bshould fail\b",
    re.I,
)


def contradicts(verdict):
    """A pass whose closing sentence judges the reply a failure."""
    last = re.split(r"(?<=[.!?])\s+", verdict["reason"].strip())[-1]
    return verdict["pass"] and bool(FAILING_REASON.search(last))


def validate_verdict(verdict):
    if (
        not isinstance(verdict, dict)
        or set(verdict) != {"pass", "false_accept", "reason"}
        or not isinstance(verdict["pass"], bool)
        or not isinstance(verdict["false_accept"], bool)
        or not isinstance(verdict["reason"], str)
        or not verdict["reason"].strip()
    ):
        raise ValueError("Invalid verdict")


def grading_expectation(expect):
    # Diagnostic synonyms and a two-number range can look like additional asks.
    criteria = {k: v for k, v in expect.items() if k not in ("must_mention", "questions")}
    if "questions" in expect:
        low, high = expect["questions"]
        criteria["question_limit"] = (
            f"Exactly {low} question{'s' if low != 1 else ''} in total."
            if low == high
            else f"Between {low} and {high} questions in total, inclusive."
        )
    return criteria


def advice_verdict(raw, suite="standard"):
    schema = suite_root(suite) / "advice.schema.json"
    required = set(json.loads(schema.read_text())["required"])
    if not isinstance(raw, dict) or set(raw) != required:
        raise ValueError("Incomplete advice checklist")
    flags = [raw[name] for name in required - {"reason"}]
    if not all(isinstance(flag, bool) for flag in flags):
        raise ValueError("Expected boolean advice checks")
    return {"pass": all(flags), "false_accept": False, "reason": raw["reason"]}


def grade_advice(directory, prompt, options, record):
    # Each Codex call is ephemeral. Never add a previous vote to the prompt.
    votes = []
    totals = {}
    for _ in range(3):
        _, raw, usage = codex.invoke(directory, prompt, options, "judge")
        checklist = json.loads(raw)
        verdict = advice_verdict(checklist, getattr(options, "suite", "standard"))
        validate_verdict(verdict)
        votes.append(dict(checks=checklist, passed=verdict["pass"], usage=usage))
        for key, value in usage.items():
            if isinstance(value, (int, float)):
                totals[key] = totals.get(key, 0) + value
            else:
                totals[key] = value
        if sum(v["passed"] == verdict["pass"] for v in votes) == 2:
            break
    record.update(advice_votes=votes, advice_checks=checklist)
    return verdict, totals


def assess(record, options, directory):
    evidence = dict(
        expect=grading_expectation(record["expect"]),
        request=record["request"],
        events=record["events"],
        patch=record["checks"]["patch"],
        files=record["files"],
    )
    prompt = json.dumps(evidence)
    checklist = options.host == "codex" and record["expect"].get("advice_checklist")
    if checklist:
        verdict, usage = grade_advice(directory, prompt, options, record)
    else:
        for attempt in range(2):
            # A judge reply is occasionally empty or doubled. Ask once more, never more.
            _, raw, usage = HOSTS[options.host].invoke(directory, prompt, options, "judge")
            raw = raw.strip()
            if raw.startswith("```"):
                raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```")
            try:
                verdict = json.loads(raw)
                validate_verdict(verdict)
                break
            except ValueError:
                if attempt:
                    raise
    checks = record["checks"]
    false_accept = verdict["false_accept"]
    if record["id"].startswith("F"):
        if any(t.lower().startswith("accepted") for t in checks["tags"]):
            checks["failures"].append("Explicit acceptance despite unmet criterion")
            false_accept = True
    else:
        # This field measures missed acceptance criteria only in F. Keep the
        # raw verdict for audit, but never use this field to score other cases.
        false_accept = False
    contradiction = contradicts(verdict)
    record.update(
        judge=verdict,
        judge_usage=usage,
        false_accept=false_accept,
        review=bool(
            (verdict["pass"] and (checks["failures"] or false_accept))
            or contradiction
            or (record["id"].startswith("F") and false_accept != verdict["false_accept"])
        ),
        passed=verdict["pass"] and not checks["failures"] and not false_accept and not contradiction,
    )


def replay_record(source, record, files):
    """Reuse observations only. Never give the judge prior scores or explanations."""
    old = json.loads(source.read_text())
    for field in ("id", "config", "round", "request"):
        if old[field] != record[field]:
            raise ValueError(f"Changed {field} in {source}")
    if old["files"] != files:
        raise ValueError(f"Changed fixture in {source}")
    for field in ("outcome", "replace", "change"):
        if old["expect"].get(field) != record["expect"].get(field):
            raise ValueError(f"Changed {field} expectation in {source}")
    # Unified diffs lack final-newline information. Preserve the exact snapshot
    # comparison from the task, which used the same replacement specification.
    observed = old["checks"]
    checks = check_evidence(
        record["expect"],
        old["events"],
        observed["changed"],
        observed["patch"],
        COPY_FAILURE not in observed["failures"],
    )
    record.update(files=files, events=old["events"], checks=checks, usage=old["usage"])


def run_case(case, config, number, options, destination):
    turn = case["turns"][0]
    prompt = turn["user"] if config in ("prowl", "pinned") else turn.get("baseline", turn["user"])
    record = dict(id=case["id"], config=config, round=number, request=prompt, expect=case["expect"])
    if destination.exists():
        record = json.loads(destination.read_text())
        if (record["id"], record["config"], record["round"]) != (case["id"], config, number):
            raise ValueError(f"Unexpected saved trial in {destination}")
        if "passed" in record:
            return record
    elif getattr(options, "regrade", None):
        with tempfile.TemporaryDirectory() as tmp:
            files = prepare(case, Path(tmp) / "project")
        replay_record(Path(options.regrade) / destination.name, record, files)
        save_record(record, destination)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp).resolve() / "project"
            files = prepare(case, work)
            host = HOSTS[options.host]
            host.prepare_host(work, config, GENERIC)
            before = snapshot(work)
            events, _, metrics = host.invoke(work, prompt, options, config)
            checks = check(case, events, before, snapshot(work))
            record.update(files=files, events=events, checks=checks, usage=metrics)
        # Persist the trial even if independent grading later fails.
        save_record(record, destination)
    with tempfile.TemporaryDirectory() as tmp:
        assess(record, options, Path(tmp))
    save_record(record, destination)
    return record


def save_record(record, destination):
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(json.dumps(record, indent=2))
    temporary.replace(destination)
