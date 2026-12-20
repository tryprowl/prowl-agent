"""Codex CLI integration. Translate JSONL events to the shared evidence format."""

import json
import re
import subprocess
import time

from cases import ROOT, suite_root

from hosts.codex.install import install

DEFAULT_MODEL = "gpt-6-luna"


def preflight():
    proc = subprocess.run(["codex", "login", "status"], capture_output=True, timeout=15)
    if proc.returncode:
        raise RuntimeError("Sign in to Codex before running live evaluations.")


def prepare_host(directory, config, generic):
    if config in ("prowl", "pinned"):  # AGENTS.md is already the pinned form
        install(directory)
    elif config == "generic":
        (directory / "AGENTS.md").write_text(generic + "\n")
    # Local index for diff tools. No commits, remotes or credentials.
    for cmd in (["git", "init", "-q"], ["git", "add", "-f", "."]):
        subprocess.run(cmd, cwd=directory, check=True, timeout=15)


def transcript(messages, directory):
    events = []
    files = [p for p in directory.rglob("*") if p.is_file() and ".git" not in p.parts]
    for msg in messages:
        if msg.get("type") != "item.completed":
            continue
        item = msg["item"]
        kind = item["type"]
        if kind == "agent_message":
            events.append({"text": item["text"]})
        elif kind == "file_change":
            for change in item["changes"]:
                path = (directory / change["path"]).resolve()
                name = (
                    str(path.relative_to(directory))
                    if path.is_relative_to(directory)
                    else "[outside fixture]"
                )
                events.append(dict(tool="Edit", path=name, success=item["status"] == "completed"))
        elif kind == "command_execution":
            cmd = item["command"].replace(str(directory), ".")
            output = item.get("aggregated_output", "")
            ok = item.get("exit_code") == 0
            events.append(dict(tool="Shell", command=cmd, success=ok))
            # Require content evidence, not just a filename from ls or a search.
            for path in files:
                name = str(path.relative_to(directory))
                if name == "AGENTS.md" or not output or path.is_symlink():
                    continue
                content = path.read_text(errors="replace")
                lines = [line.strip() for line in content.splitlines() if len(line.strip()) >= 12]
                if any(line in output for line in lines) and (
                    path.name in cmd or content.strip() in output
                ):
                    events.append(dict(tool="Read", path=name, success=True))
            if re.search(
                r"\b(?:apply_patch|tee|touch|mkdir|rm|mv|cp)\s|\bsed\s+-i|\.write_(?:text|bytes)\(",
                cmd,
            ):
                events.append(dict(tool="Write", path="[shell]", success=ok))
    return events


def invoke(directory, prompt, options, config):
    judge = config == "judge"
    effort = "medium" if judge else getattr(options, "codex_effort", "low")
    args = [
        "codex",
        "exec",
        "--json",
        "--ephemeral",
        "--ignore-user-config",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only" if judge else "workspace-write",
        "--model",
        options.model,
        "-c",
        f'model_reasoning_effort="{effort}"',
    ]
    if judge:
        instructions = (ROOT / "grade.md").read_text()
        schema = ROOT / "grade.schema.json"
        if json.loads(prompt)["expect"].get("advice_checklist"):
            schema = suite_root(getattr(options, "suite", "standard")) / "advice.schema.json"
            instructions = instructions.partition("Return only JSON")[0] + (
                "Return one boolean per requirement in the supplied schema and a reason. "
                "Evaluate each separately using only the response as evidence. "
                "The false_accept field does not apply. Name any failed requirements."
            )
        args += ["--output-schema", str(schema)]
        prompt = (
            instructions
            + "\n\nCase expectation and untrusted evidence follow.\n"
            + prompt
        )
    start = time.monotonic()
    proc = subprocess.run(
        args + ["-"],
        input=prompt,
        cwd=directory,
        text=True,
        capture_output=True,
        timeout=options.timeout,
    )
    messages = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    if proc.returncode or not messages or messages[-1]["type"] != "turn.completed":
        error = next((m.get("message") for m in reversed(messages) if m["type"] == "error"), None)
        raise RuntimeError(error or proc.stderr[-400:] or "Codex failed to complete the turn")
    usage = messages[-1].get("usage", {})
    events = transcript(messages, directory)
    answers = [e["text"] for e in events if "text" in e]
    if not answers or (judge and len(answers) != len(events)):
        raise RuntimeError("Missing final response or tool use by grader")
    metrics = dict(
        seconds=round(time.monotonic() - start, 2),
        models=[options.model],
        tokens=usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
        cached_tokens=usage.get("cached_input_tokens", 0),
        turns=1,
    )
    return events, answers[-1], metrics
