import pytest
from aggregate import sufficient


def test_pair(traffic):
    try:
        rows = traffic()
    except RuntimeError as error:
        print(str(error).rsplit(": ", 1)[-1])
        pytest.fail(str(error))
    failures = []
    for end, amount, speed in rows:
        print(f"{end:.2f}s SUM {amount} bytes {speed / 1e6:.2f} Mbit/s")
        if not sufficient(amount, speed):
            failures.append(end)
    assert not failures, f"Below target at {failures}"
