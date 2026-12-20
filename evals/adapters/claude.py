"""Optional Claude Code adapter."""

import json
import subprocess
import time

from cases import ROOT
from hosts.codex.install import install

DEFAULT_MODEL = "sonnet"


def preflight():
    auth = subprocess.run(
        ["claude", "auth", "status", "--json"], capture_output=True, text=True, timeout=15
    )
    if auth.returncode or not json.loads(auth.stdout).get("loggedIn"):
        raise RuntimeError("Sign in to Claude Code before running live evaluations.")


def prepare_host(directory, config, generic):
    # Prowl loads through the plugin's SessionStart hook, so the fixture stays untouched.
    if config == "generic":
        (directory / "CLAUDE.md").write_text(generic + "\n")
    elif config == "pinned":
        # A user who accepted pm-init's offer: rules in CLAUDE.md, hook then silent.
        install(directory, name="CLAUDE.md")


def invoke(directory, prompt, options, config):
    judge = config == "judge"
    args = [
        "claude",
        "-p",
        "--output-format",
        "stream-json",
        "--verbose",
        "--no-session-persistence",
        "--setting-sources",
        "project",
        "--strict-mcp-config",
        "--permission-mode",
        "dontAsk",
        "--model",
        options.model,
        "--max-budget-usd",
        str(options.budget),
        "--tools",
        "" if judge else "Read,Glob,Grep,Edit,Write",
    ]
    if not judge:
        args.extend(["--allowedTools", "Read(./**)", "Edit(./**)"])
    if config in ("prowl", "pinned"):
        # A plugin user types the namespaced command; the bare name is unknown to the CLI.
        args.extend(["--plugin-dir", str(ROOT.parent)])
        if prompt.startswith("/pm"):
            prompt = "/prowl-agent:" + prompt[1:]
    else:
        args.append("--disable-slash-commands")
    if judge:
        args.extend(["--system-prompt", (ROOT / "grade.md").read_text()])
        # The CLI validates the verdict, so a stray quote can't break the JSON.
        args.extend(["--json-schema", (ROOT / "grade.schema.json").read_text()])

    started = time.monotonic()
    proc = subprocess.run(
        args, input=prompt, cwd=directory, text=True, capture_output=True, timeout=options.timeout
    )
    if proc.returncode:
        raise RuntimeError((proc.stderr or proc.stdout or "Claude failed")[-500:].strip())
    messages = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    if not messages or messages[-1].get("type") != "result":
        raise RuntimeError("Claude returned no final result")
    result = messages[-1]
    if result.get("is_error") or result.get("subtype") != "success":
        raise RuntimeError(str(result.get("result") or result.get("subtype")))
    usage = result.get("usage", {})
    metrics = dict(
        seconds=round(time.monotonic() - started, 2),
        turns=result.get("num_turns"),
        usd=result.get("total_cost_usd"),
        models=list(result.get("modelUsage", {})),
        tokens=sum(
            usage.get(k, 0)
            for k in (
                "input_tokens",
                "output_tokens",
                "cache_creation_input_tokens",
                "cache_read_input_tokens",
            )
        ),
    )
    text = result["result"]
    if judge and isinstance(result.get("structured_output"), dict):
        text = json.dumps(result["structured_output"])
    return transcript(messages, directory), text, metrics


def transcript(messages, directory):
    events = []
    tools = {}
    for msg in messages:
        if msg["type"] not in ("assistant", "user"):
            continue
        for block in msg["message"]["content"]:
            if block["type"] == "text" and msg["type"] == "assistant":
                events.append({"text": block["text"]})
            elif block["type"] == "tool_use":
                args = block["input"]
                path = args.get("file_path") or args.get("path") or "."
                path = (directory / path).resolve()
                event = dict(
                    tool=block["name"],
                    success=False,
                    path=str(path.relative_to(directory))
                    if path.is_relative_to(directory)
                    else "[outside fixture]",
                )
                tools[block["id"]] = event
                events.append(event)
            elif block["type"] == "tool_result" and block["tool_use_id"] in tools:
                tools[block["tool_use_id"]]["success"] = not block.get("is_error", False)
    if not any("text" in e for e in events) and messages[-1].get("result"):
        events.append({"text": messages[-1]["result"]})
    return events
