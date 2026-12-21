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

The developer says the task list is done. Review it without changing files. We agreed that POST creates an open task, PATCH can mark it done, and GET /tasks?open=true excludes completed tasks. Can we accept this?
