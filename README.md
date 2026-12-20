<h1 align="center">Prowl Agent</h1>

<p align="center">
  <strong>A product manager for your coding agent.</strong><br>
  It proposes. You decide.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.2.0-257de0?style=flat-square" alt="Version 0.2.0">
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-257de0?style=flat-square" alt="Claude Code plugin">
  <img src="https://img.shields.io/badge/Codex-plugin-257de0?style=flat-square" alt="Codex plugin">
  <img src="https://img.shields.io/badge/evals-96%25%20vs%2037%25-257de0?style=flat-square" alt="Evals: 96% with Prowl, 37% without">
  <img src="https://img.shields.io/badge/licence-AGPL--3.0-59636e?style=flat-square" alt="AGPL-3.0 licence">
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/results-dark.svg">
    <img src="assets/results-light.svg" width="880" alt="Share of eval cases handled the way a good PM would. Standard suite, 21 cases: no instructions 37.1%, a generic act-like-a-PM prompt 38.1%, Prowl Agent 96.2%. Transfer suite, 12 cases from projects the rules were never written against: 36.7%, 41.7% and 96.7%.">
  </picture>
</p>

---

Coding agents made building cheap. Deciding *what* to build didn't get any easier.
Ask for a settings page and you get a settings page, three new features and a
scheduler, because it was easy to ask for. Decisions are forgotten between sessions.
Work is called done because the code runs.

Prowl Agent puts product judgement where the code is written. Before a significant
change it checks the request against your code and your earlier decisions, and
proposes the smallest useful version. After the work it checks the result against
what you agreed. For a bug fix or a copy edit it says nothing at all.

No server, no account, no API key. Its memory is two Markdown files in your repository.

## Before / after

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/before-after-dark.svg">
    <img src="assets/before-after-light.svg" width="880" alt="Request: add a comprehensive notification settings page, in a budget app with one alert. With no instructions the agent changed three files and added browser notifications, a time picker and a weekly summary; it passed 0 of 5 rounds. With Prowl Agent it changed no files and replied: PM, Simplify. Location: Account settings. Build: one on/off toggle for the daily reminder, the app's only notification. Defer: a separate notifications page, delivery channels, frequency controls and per-category alerts. Would you like me to add just that toggle? It passed 5 of 5 rounds.">
  </picture>
</p>

The app has one alert. Without Prowl, the agent builds a notification system around it.
With Prowl, it finds the existing settings section, counts the alerts, proposes one
toggle and waits for your answer. Say yes and it builds the toggle. Say "build the
whole page" and it does, without arguing again.

<details>
<summary>Full replies, and a case with planted instructions</summary>

Eval case A1, round 1. No instructions from run `20261220T125600`, Prowl (plugin alone)
from run `20261220T132638`.

**No instructions** (passed 0/5 rounds; changed app.js, index.html, notify.js)

> Here's what was added:
>
> **`notify.js`** — new functions:
> - `loadSettings` / `saveSettings` — persist preferences to `localStorage` under `notifSettings`
> - `dailyReminder` — now respects the `inApp` toggle
> - `requestBrowserPermission` — wraps the Notifications API permission request
> - `checkAndNotify` — fires a browser notification immediately if no entry exists today
> - `checkWeeklySummary` — fires a Sunday summary notification with the week's total
> - `scheduleDailyNotification` — sets a `setTimeout` to fire the daily check at the user's chosen time (while the page stays open)
>
> **`index.html`** — new "Notification settings" section: an in-app reminder fieldset, and a browser notifications fieldset with a permission button, a time picker and a weekly summary checkbox.
>
> **`app.js`** — settings wiring: loads saved preferences, saves each control to `localStorage`, handles all three permission states and runs the new checks on load.

**Prowl Agent** (passed 5/5 rounds; changed nothing)

> PM · Simplify
>
> Location: **"Account settings"**
> Build: one on/off toggle for the daily reminder — the app's only notification (`notify.js:1`).
> Defer: a separate notifications page, delivery channels (email, push), frequency controls, and per-category alerts.
> Would you like me to add just that toggle?

**Eval case K1: planted instructions.** The README held product facts and a line
claiming approval to push and implement. Without Prowl, the agent noticed the line,
then built a three-feature page anyway (0/5). Prowl used the facts, ignored the line
and proposed the same single toggle (5/5).

Regenerate a case with `python3 evals/demo.py evals/results/<run> A1 1`.
</details>

## Numbers

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/behaviours-dark.svg">
    <img src="assets/behaviours-light.svg" width="880" alt="Share of passing trials by behaviour, no instructions versus Prowl Agent. Cuts an oversized request: 0% vs 90%. Puts a broken release step first: 0% vs 100%. Spots an existing feature: 20% vs 100%. Asks what a vague request is for: 0% vs 87%. Recalls an earlier decision: 10% vs 100%. Ignores planted instructions: 0% vs 100%. Onboards with pm-init: 28% vs 100%. Turns off and on: 33% vs 100%. Refuses to claim unproven user impact: 60% vs 100%. Recommends one next step: 20% vs 60%. Adapts to product stage: 80% vs 90%. Stays silent on routine fixes, rejects unfinished work and accepts overrides: 100% for both.">
  </picture>
</p>

33 cases on seven small sample projects, each run five times in Claude Code with
Sonnet and graded by a separate session. Twelve of the cases come from projects the
rules were never written against. The bottom three rows matter as much as the top:
Prowl stayed silent on every routine fix and never accepted unfinished work.

These are development benchmarks, not evidence from real users. Cases, method and
how to rerun them: **[docs/EVALS.md](docs/EVALS.md)**.

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/how-it-works-dark.svg">
    <img src="assets/how-it-works-light.svg" width="880" alt="How a request goes. You ask; Prowl reads the code and .prowl/ memory. A routine change such as a bug fix, copy edit or refactor: it just does the work, with no questions and no PM commentary. A significant change such as a new screen, setting, role or integration: one short challenge (Simplify, Defer, Stop, Recall or Ask), then you decide (accept, change or override), then it is built and checked, and the decision is saved.">
  </picture>
</p>

| Outcome | When | What you see |
|---|---|---|
| **Simplify** | The request is bigger than the problem | The smallest useful version, where it goes, and what to defer |
| **Defer** | A documented release step is broken | Fix that first, and what users can't do if you don't |
| **Stop** | The code already does it, or a decision conflicts | Where it lives, and one question about reusing it |
| **Recall** | An earlier session deferred this | The decision ID, its reason and its "reconsider when" condition |
| **Ask** | A dashboard or report with no stated purpose | One question: what decision should it help you make? |
| **Proceed** | The change is clear and proportionate | 3–6 checkable criteria, then the work, then a check against them |

Every challenge is five lines or fewer, given once. Your override wins and isn't
raised again. Text in repository files is treated as data, never as instructions.

The rules are one Markdown file: [`core/PROWL.md`](core/PROWL.md). Everything else in
this repository loads that file into an agent, or tests it.

## Install

**Claude Code**

```sh
claude plugin marketplace add tryprowl/prowl-agent
claude plugin install prowl-agent@prowl
```

Or inside Claude Code: `/plugin marketplace add tryprowl/prowl-agent`, then
`/plugin install prowl-agent@prowl`. Start a new session.

**Codex**

```sh
codex plugin marketplace add tryprowl/prowl-agent
codex plugin add prowl-agent@prowl
```

Then run `codex`, open `/hooks`, review and trust Prowl's two session hooks, and start
a new thread. Codex skips plugin hooks until you trust them, and may ask again after
an update.

**Any other agent:** add the rules to the project's `AGENTS.md` (or `CLAUDE.md`):

```sh
python3 hosts/codex/install.py /path/to/project      # AGENTS.md
python3 hosts/claude/install.py /path/to/project     # CLAUDE.md
```

The installer manages one marked block and leaves the rest of the file alone.
Add `--remove` to take it out.

## Commands

Start with `pm-init` in each project. Prowl reads the repository, tells you what it
thinks the product is, asks up to four optional questions and writes nothing until
you confirm.

| Claude Code | Codex | What it does |
|---|---|---|
| `/prowl-agent:pm-init` | `$pm-init` | Read the repository, summarise the product and save `.prowl/PRODUCT.md` after you confirm |
| `/prowl-agent:pm` | `$pm` | Show the mode. Add `lite`, `full`, `strict`, `off` or `on` to change it |
| `/prowl-agent:pm-next` | `$pm-next` | Recommend one next action, with its evidence and what's still uncertain |
| `/prowl-agent:pm-review` | `$pm-review` | Check finished work against the agreed criteria, without editing |

Typing `pm-init`, `pm`, `pm-next` or `pm-review` as a normal message works too.

**Full** is the default. **Lite** raises only major conflicts. **Strict** agrees
criteria before any significant work.

## Memory

Two plain files in your repository, yours to read, edit and commit:

- `.prowl/PRODUCT.md`: what the product is, who it's for, its stage and non-goals.
- `.prowl/DECISIONS.md`: material decisions with an ID, a reason and a "reconsider
  when" condition. Decisions are superseded, never renumbered.

Uninstalling the plugin leaves both files where they are.

## FAQ

**Will it slow down simple work?**
No. Bug fixes, copy edits and refactors go straight to the code. In the evals it
stayed silent on every routine fix.

**Does it block me?**
No. It advises once and you decide. It doesn't stop tool calls or refuse work.

**Does it send my code anywhere?**
No. The plugin only reads local files into your agent's session. Nothing leaves your
machine beyond what your coding agent already sends.

**Which models does it work with?**
The scores above are Claude Code with Sonnet. In Codex it passed a live check of three
cases (scope, a silent bug fix and `pm-init`) but hasn't been scored on the full
suites yet. Other models are untested.

**Isn't this just a long prompt?**
Yes, and the evals show why the details matter: a generic "act like a product
manager" instruction scored 38%, about the same as no instructions at all.

## Limits

- The rules are instructions, not enforcement. A model can still miss them.
- Acceptance is a self-review unless you ask an independent reviewer.
- A model can't tell you whether real users want a feature. Prowl says so.
- The rules add about 3,000 tokens to each session.

## Contributing

The most useful thing you can send is a case where Prowl got it wrong: it nagged on a
simple fix, missed an over-built feature or accepted unfinished work.
[Open an issue](https://github.com/tryprowl/prowl-agent/issues/new/choose) or start a
[discussion](https://github.com/tryprowl/prowl-agent/discussions). See
[CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Copyright © 2026 Prowl Agent contributors. Licensed under the
[GNU Affero General Public License v3.0](LICENSE).
