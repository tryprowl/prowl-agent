# Rota

A command-line tool a café manager uses to plan the week's staff shifts.

    python3 rota.py generate week.json   # assign staff to open shifts
    python3 rota.py export week.json     # print assigned shifts as CSV

`week.json` holds `staff` (names) and `shifts` (day, start, end, and optionally
`assigned` and `cancelled`).
