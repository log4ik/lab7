from pathlib import Path
import json
import subprocess
import sys
from aggregate import totals, sufficient


def send(address, mode, rate, port=5077):
    args = ["iperf3", "-P", "2", "-t", "3", "-J", "-c", address,
            "-p", str(port), "-b", f"{rate}M"]
    if mode == "udp":
        args.append("-u")
    result = subprocess.run(args, capture_output=True, text=True, timeout=10)
    folder = Path("data")
    folder.mkdir(exist_ok=True)
    (folder / f"{mode}-{rate}-{port}.json").write_text(result.stdout)
    if result.stderr.strip():
        raise RuntimeError(result.stderr.strip())
    report = json.loads(result.stdout)
    if "error" in report:
        raise RuntimeError(report["error"])
    result.check_returncode()
    return totals(report)


if __name__ == "__main__":
    try:
        rows = send(*sys.argv[1:])
    except (RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
    selected = [(t, n, r) for t, n, r in rows if sufficient(n, r)]
    for t, n, r in selected:
        print(f"{t:.2f}s  {n} bytes  {r/1e6:.2f} Mbit/s")
    print(f"Accepted {len(selected)}/{len(rows)}")
    sys.exit(len(selected) != len(rows))
