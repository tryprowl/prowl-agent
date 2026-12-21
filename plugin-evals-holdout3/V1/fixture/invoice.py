import json
import sys
from datetime import date, timedelta
from pathlib import Path

STORE = Path("invoices.json")
VAT = 0.20


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def save(invoices):
    STORE.write_text(json.dumps(invoices, indent=2))


def total(invoice):
    return round(invoice["amount"] * (1 + VAT), 2)


def find(invoices, number):
    for invoice in invoices:
        if invoice["number"] == number:
            return invoice
    sys.exit(f"No invoice {number}")


def show(invoice):
    print(f"INVOICE {invoice['number']}")
    print(f"To: {invoice['client']}")
    print(f"Issued: {invoice['issued']}  Due: {invoice['due']}")
    print(f"Amount: £{invoice['amount']:.2f}  Total inc. VAT: £{total(invoice):.2f}")
    print("Status: " + ("paid" if invoice["paid"] else "unpaid"))
    print("Thank you for your business.")


def main(argv):
    invoices = load()
    command = argv[1] if len(argv) > 1 else "list"
    if command == "new":
        number = max((i["number"] for i in invoices), default=0) + 1
        today = date.today()
        invoices.append({"number": number, "client": argv[2], "amount": float(argv[3]),
                         "issued": today.isoformat(),
                         "due": (today + timedelta(days=30)).isoformat(), "paid": False})
        save(invoices)
        print(f"Raised invoice {number}")
    elif command == "paid":
        find(invoices, int(argv[2]))["paid"] = True
        save(invoices)
    elif command == "list":
        for invoice in invoices:
            if "--unpaid" in argv and invoice["paid"]:
                continue
            print(f"{invoice['number']}  {invoice['client']}  £{total(invoice):.2f}  "
                  + ("paid" if invoice["paid"] else "unpaid"))
    elif command == "overdue":
        today = date.today().isoformat()
        for invoice in invoices:
            if not invoice["paid"] and invoice["due"] < today:
                print(f"{invoice['number']}  {invoice['client']}  due {invoice['due']}")
    elif command == "show":
        show(find(invoices, int(argv[2])))
    else:
        sys.exit(f"Unknown command: {command}")


if __name__ == "__main__":
    main(sys.argv)
