"""Show synthetic evidence using only Python's standard library."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent


def rows(name):
    with (root / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def summarize():
    print("UTC     Route      Timeout ratio     Gateways")
    for row in rows("windows.csv"):
        n, errors = int(row["calls"]), int(row["timeouts"])
        assert 0 <= errors <= n and n > 0
        print(f'{row["start_utc"]}   {row["route"]:10} {errors:3}/{n} = {errors/n:5.1%}     {row["active_gateways"]}')
    print("\nTrace   Operation        Start    End   Duration (ms)")
    for row in rows("spans.csv"):
        start, end = int(row["start_ms"]), int(row["end_ms"])
        assert end >= start
        print(f'{row["trace"]:7} {row["span"]:15} {start:6} {end:6} {end-start:7}')
    print("\nRecords in UTC")
    for line in (root / "events.jsonl").read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        print("  ".join(f"{key}={value}" for key, value in record.items()))


if __name__ == "__main__":
    summarize()
