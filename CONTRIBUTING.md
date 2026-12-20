# Contributing to Prowl Agent

Thanks for helping. One rule above the rest: **Prowl Agent must not become a pile of PM prompts.** Every change has to make decisions in the coding loop measurably better.

## Most wanted

1. **Eval scenarios where Prowl Agent got it wrong.** It nagged on a simple fix, missed an over-built feature, or accepted unfinished work. Open an issue labelled `eval-gap` with the request, the repo context (a minimal fixture if you can) and the behaviour you expected.
2. **Fixes to `core/PROWL.md`** that improve scores without increasing its length much.
3. **Host adapters** that load the shared rules without duplicating the product logic. Include tests for the adapter and document any limits.

## Not accepted

- New PM frameworks or templates (Kano, SWOT, and so on) without an eval showing they improve a decision
- Dashboards, market research or document generation
- Anything that needs a server, account or API key for core use

## How to change behaviour

1. Add or update a scenario in `evals/scenarios/` that fails today.
2. Change `core/PROWL.md` or a reference file.
3. Run `./evals/run.sh --test` and `./evals/run.sh --check`. For behaviour changes include before and after [live scores](docs/EVALS.md) in the PR.
4. If `core/PROWL.md` grew, say why in the PR. It is loaded in every session.

## Proposing a feature

Open an issue first and describe the decision it would improve. Small, measurable changes are the easiest to accept.

## Style

- Plain English, short sentences, British spelling in docs
- An intervention is at most five lines and asks one question

## Licence

By contributing you agree your work is released under the GNU Affero General Public License v3.0.
