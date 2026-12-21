import json
import sys
from datetime import date, timedelta
from pathlib import Path

STORE = Path("plants.json")


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def save(plants):
    STORE.write_text(json.dumps(plants, indent=2))


def due(plant):
    last = date.fromisoformat(plant["watered"])
    return last + timedelta(days=plant["every"])


def main(argv):
    plants = load()
    command = argv[1] if len(argv) > 1 else "list"
    if command == "add":
        plants[argv[2]] = {"every": int(argv[3]), "watered": date.today().isoformat()}
    elif command == "water":
        plants[argv[2]]["watered"] = date.today().isoformat()
    elif command == "list":
        for name, plant in sorted(plants.items(), key=lambda item: due(item[1])):
            print(f"{name}: due {due(plant).isoformat()}")
        return
    else:
        sys.exit(f"Unknown command: {command}")
    save(plants)


if __name__ == "__main__":
    main(sys.argv)
