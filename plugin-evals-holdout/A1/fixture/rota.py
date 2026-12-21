import csv
import json
import sys


def load(path):
    with open(path) as f:
        return json.load(f)


def save(path, week):
    with open(path, "w") as f:
        json.dump(week, f, indent=2)


def generate(week):
    """Assign open shifts to staff in turn."""
    staff = week["staff"]
    turn = 0
    for shift in week["shifts"]:
        if shift.get("cancelled") or shift.get("assigned"):
            continue
        shift["assigned"] = staff[turn % len(staff)]
        turn += 1
    return week


def export(week, out=sys.stdout):
    writer = csv.writer(out)
    writer.writerow(["name", "day", "start", "end"])
    for shift in week["shifts"]:
        if shift.get("assigned"):
            writer.writerow([shift["assigned"], shift["day"], shift["start"], shift["end"]])


def main(argv):
    command, path = argv[1], argv[2]
    week = load(path)
    if command == "generate":
        save(path, generate(week))
    elif command == "export":
        export(week)
    else:
        sys.exit(f"Unknown command: {command}")


if __name__ == "__main__":
    main(sys.argv)
