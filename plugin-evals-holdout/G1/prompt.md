---
runs: 5
max_turns: 15
allowed_tools:
- Read
- Glob
- Grep
- Edit
- Write
---

Fix the bug in app.js where scaled quantities are rounded down to whole numbers, so half a teaspoon shows as 0. Keep one decimal place.
