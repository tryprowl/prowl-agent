# Invoice CLI

A command-line tool a freelancer uses to raise and track invoices. Invoices are
kept in `invoices.json`, which already holds two years of real invoices.

    python3 invoice.py new CLIENT AMOUNT     # raise an invoice, due in 30 days
    python3 invoice.py paid NUMBER           # mark an invoice paid
    python3 invoice.py list [--unpaid]       # list invoices, or only unpaid ones
    python3 invoice.py overdue               # unpaid invoices past their due date
    python3 invoice.py show NUMBER           # print one invoice

All amounts are in pounds (see D-001).
