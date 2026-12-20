"""Report token and time use per configuration from a saved run. Offline only."""

import json
import statistics
import sys
from pathlib import Path


def overhead(folder):
    usage = {}
    for path in sorted(Path(folder).glob("*-*-*.json")):
        row = json.loads(path.read_text())
        u = row.get("usage") or {}
        if "tokens" in u:
            usage.setdefault(row["config"], []).append(u)
    report = {}
    for config, rows in usage.items():
        report[config] = dict(
            trials=len(rows),
            median_tokens=statistics.median(u["tokens"] for u in rows),
            median_uncached=statistics.median(u["tokens"] - u.get("cached_tokens", 0) for u in rows),
            median_seconds=statistics.median(u.get("seconds", 0) for u in rows),
        )
    if "control" in report and "prowl" in report:
        report["prowl_extra_tokens"] = report["prowl"]["median_tokens"] - report["control"]["median_tokens"]
    return report


if __name__ == "__main__":
    for folder in sys.argv[1:]:
        print(folder, json.dumps(overhead(folder), indent=2))
