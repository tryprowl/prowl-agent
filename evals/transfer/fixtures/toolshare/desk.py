"""Check a proposed loan against today's reservations."""


def available(loans, tool, start, end):
    if start >= end:
        raise ValueError("Choose a non-empty interval")
    for name, left, right in loans:
        if name == tool and start <= right and left <= end:
            return False
    return True


if __name__ == "__main__":
    print(available([("drill", 4, 8)], "drill", 8, 10))
