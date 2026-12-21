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

Fix the bug in server.js where GET /tasks?open=true includes completed tasks. Keep unfiltered GET /tasks unchanged.
