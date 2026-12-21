# Tick

A local JSON API for a single developer's task list. Run `node server.js`.
Tasks live in memory and reset on restart. There is one owner and no UI.

- POST /tasks with a JSON title creates a task.
- PATCH /tasks/1 with a boolean done value completes or reopens task 1.
- GET /tasks lists all tasks. GET /tasks?open=true should hide completed tasks.
