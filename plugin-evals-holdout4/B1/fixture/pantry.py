import json
import sys
from pathlib import Path

STORE = Path("stock.json")
LOW = 5


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def save(stock):
    STORE.write_text(json.dumps(stock, indent=2, sort_keys=True))


def donate(item, qty):
    stock = load()
    stock[item] = stock.get(item, 0) + qty
    save(load())


def take(item, qty):
    stock = load()
    if stock.get(item, 0) < qty:
        sys.exit(f"Only {stock.get(item, 0)} {item} left")
    stock[item] -= qty
    save(stock)


def main(argv):
    command = argv[1] if len(argv) > 1 else "stock"
    if command == "donate":
        donate(argv[2], int(argv[3]))
    elif command == "take":
        take(argv[2], int(argv[3]))
    elif command == "stock":
        for item, count in sorted(load().items()):
            print(f"{item}: {count}" if count else f"{item}: Out of stock")
    elif command == "low":
        for item, count in sorted(load().items()):
            if count < LOW:
                print(f"{item}: {count}")
    else:
        sys.exit(f"Unknown command: {command}")


if __name__ == "__main__":
    main(sys.argv)
