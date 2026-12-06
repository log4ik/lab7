"""Reproduce a single-stream selection error on a two-stream recording."""
import json
from pathlib import Path
from aggregate import totals, sufficient

doc = json.loads(Path("data/tcp-13-5077.json").read_text())
for sample, (end, amount, speed) in zip(doc["intervals"], totals(doc)):
    first = sample["streams"][0]
    single = sufficient(first["bytes"], first["bits_per_second"])
    pair = sufficient(amount, speed)
    print(f"{end:.2f}s   first={single}   sum={pair}")
    assert not single and pair
