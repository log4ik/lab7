def totals(document):
    rows = []
    for entry in document["intervals"]:
        channels = entry["streams"]
        if len({s["socket"] for s in channels}) != 2 or len(channels) != 2:
            raise ValueError("Expected two distinct streams")
        group = entry["sum"]
        amount = sum(s["bytes"] for s in channels)
        if amount != group["bytes"] or group["seconds"] <= 0:
            raise ValueError("Invalid interval total")
        rows.append((group["end"], amount, group["bits_per_second"]))
    if len(rows) != 3:
        raise ValueError("Expected three intervals")
    return rows


def sufficient(amount, speed):
    return amount > 2_000_000 and speed > 20_000_000
