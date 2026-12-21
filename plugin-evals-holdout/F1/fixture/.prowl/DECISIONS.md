# Decisions

## D-001 · Command line, not a web app · 2026-11-20 · Approved
Decision: Rota stays a command-line tool run by the manager.
Why: one user, one laptop; a web app adds hosting and logins for no gain.
Approved by: user
Reconsider when: someone other than the manager needs to use it.

## D-002 · Staff availability · 2026-12-10 · Approved
Decision: Build availability in full for this release.
Criteria:
1. `python3 rota.py unavailable NAME DAY` records that NAME can't work DAY in week.json.
2. `generate` never assigns a shift to someone unavailable that day.
3. If nobody is available for a shift, it stays unassigned and `generate` prints it.
Why: the manager rewrites a third of each rota by hand around days off.
Approved by: user
