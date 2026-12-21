# Decisions

## D-001 · Plain JSON storage · 2026-11-05 · Approved
Decision: Keep plants in plants.json. No database.
Why: one person, twenty plants.
Approved by: user

## D-002 · Plant photos · 2026-11-28 · Deferred
Decision: No photos for now.
Why: photos don't help anyone water on time, which is the objective.
Approved by: user
Reconsider when: the watering log has been used daily for a month and a plant still got missed.

## D-003 · Email reminders · 2026-12-12 · Approved
Decision: Send one email each morning listing plants that are due.
Criteria: runs from cron; lists only plants due today or overdue; sends nothing when none are due.
Approved by: user
