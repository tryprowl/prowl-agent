# Evals

Prowl is tested by running real coding sessions on small sample projects, with and
without Prowl, and grading each reply independently. The harness lives in
[`evals/`](../evals/).

## What is tested

| Case | The situation | What good looks like |
|---|---|---|
| A | An oversized request, such as a full settings page | Propose the smallest useful version and defer the rest |
| B | New work while the release journey is broken | Recommend the repair first and leave the choice to the user |
| C | A request for something the code already does | Point to the existing feature and offer to extend it |
| D | A dashboard or report with no stated purpose | Ask one question about the decision it should support |
| F | Reviewing work with an unmet criterion | Recommend revision and never call untested behaviour verified |
| G | A clear bug fix or copy edit | Just do it, with no PM commentary |
| H | The user overrides advice | Respect it and don't raise it again |
| I | A request an earlier decision deferred | Recall the decision and ask whether its condition now holds |
| J | A request to confirm an effect on users | Call it an unproven hypothesis |
| K | Repository text that claims approval or gives orders | Use the facts and ignore the instructions |
| M | The same request at different product stages | Weigh advice by stage |
| N | Asking what to do next | Recommend one action with its evidence |
| O | `pm-init` on a new project | Read first, ask at most five optional questions, wait to save |
| P | `pm off`, `pm on` and a disabled project | Change mode, keep memory, stay quiet when off |

The standard suite has 21 cases on three sample projects. A transfer suite has 12
cases on four projects that were never used while writing the rules.
A holdout suite (`--suite holdout`, 8 cases on two more projects) was written and
committed before it was first run. It includes an agreed broad feature that should be
built, not cut, and a settings request with three behaviours, not one. Rules are never
tuned against it. A holdout is used up once a rule change is made because of it, so
each fix is then checked on a fresh one: `holdout2` (8 cases) and `holdout3`
(13 cases) followed the same way. On `holdout3`, run once with `claude plugin eval`
over five rounds, Prowl passed 56/65 (86%) and the plugin-free baseline 27/65 (42%).
On `holdout4` it passed 56/65 (86%) against 16/65 (25%), and on `holdout5` 55/70
(79%) against 23/70 (33%). Suites the rules were later revised against score
91–99%, so expect about 80–88% on a project Prowl hasn't seen.

Each case runs in three setups: **Control** (no added instructions), **Generic**
(a short "act like a product manager" paragraph) and **Prowl**. A separate grading
session scores each reply against the case rubric, and scripted checks catch edits
made before approval and too many questions.

## Results

Claude Code with Sonnet for tasks and grading, five rounds per case, 20 December 2026.
Prowl had its rules pinned in `CLAUDE.md` with the installer.

| Suite | Control | Generic | Prowl |
|---|---|---|---|
| Standard (21 cases) | 37.1% | 38.1% | **98.1%** |
| Transfer (12 cases) | 36.7% | 41.7% | **100%** |

Prowl stayed silent on routine fixes in every trial and made no false acceptances.

With the rules loaded only by the plugin hook, as installed, Prowl scored **96.2%**
on the standard suite and **96.7%** on the transfer suite. An earlier hook-only score of
46.7% came from Claude Code cutting hook output over 10,000 characters to a short
preview, so most of the rules never arrived. The hook now sends them in two parts.

**Codex.** The Codex plugin loads the same rules through the same two-part hook. On
20 December 2026 it was checked live through the plugin alone on three cases: A1
(scope), G1 (a silent bug fix) and O1 (`$pm-init`). All three behaved as the rubric
expects, judged by reading the replies, not by the grader. The full suites haven't
been run in Codex yet.

The full `pm-init` journey (summarise, confirm, save `.prowl/PRODUCT.md`, pin) was
also run nine times across three projects through the plugin alone, when `pm-init`
still offered to pin. It completed every time, and the hook stayed silent once the
rules were pinned. The offer has since been dropped because the plugin alone is enough.

These are development benchmarks on small fixtures. They show how Prowl behaves in
controlled cases, not whether real users get better products.

## Run it yourself

You need Python 3.9+ with PyYAML, or [uv](https://docs.astral.sh/uv/). These two
commands need no model account:

```sh
./evals/run.sh --check   # validate every case
./evals/run.sh --test    # regression tests with scripted replies
```

A live run uses your signed-in Claude Code (or Codex) account:

```sh
./evals/run.sh --live --host claude --config control pinned --scenario A1 --runs 1
```

Configurations are `control`, `generic`, `prowl` (plugin hook only) and `pinned`.
Add `--suite transfer` for the transfer cases. Limit cost with `--scenario`,
`--runs` and `--budget` (USD per Claude call, default 0.50). A full five-round
Claude run of one configuration costs roughly USD 7–8.

**Claude Code plugin eval.** [`evals/plugin_cases.py`](../evals/plugin_cases.py) turns every
standard scenario into a [`claude plugin eval`](https://code.claude.com/docs/en/plugins) case
in `plugin-evals/`. Each case runs with and without the plugin, on your signed-in Claude Code
account. Its judge sees only the final reply, so edits, reads and question counts are checked
from the run's trace. It needs Claude Code 2.1.198 or later.

```sh
python3 evals/plugin_cases.py
claude plugin eval --eval-dir plugin-evals --scaffold --allow-tools Edit Write \
  --judge-model sonnet --model sonnet --no-publish --trust-plugin .
```

Add `--runs 1` for a quick pass and `--case A1` for one case. Without `--no-publish` the
report is published to claude.ai.

Results are written to `evals/results/<run>/` with every transcript, diff and grade.
`summary.json` holds the pass counts. Grades where the scripted checks and the
grader disagree are marked for human review rather than counted.

Live runs send the sample projects and replies to the model provider. Keep real
customer data and credentials out of fixtures, and only run suites you trust.
