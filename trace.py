"""Find the first divergence in one ordered, normalized boot or resume trace."""
import csv
import sys
from pathlib import Path


def read(path):
    with Path(path).open(newline="") as stream:
        data = [(int(row["ms"]), row["event"], row["status"])
                for row in csv.DictReader(stream)]
    if not data or data[0][0] < 0 or any(b[0] < a[0] for a, b in zip(data, data[1:])):
        raise ValueError("expected non-empty monotonic trace")
    return data


def compare(reference, sample, tolerance=10):
    """Compare milestones first, then look for excess time within each step."""
    previous_a = previous_b = 0
    for i, (a, event, status) in enumerate(reference):
        if i >= len(sample):
            return f"trace ends before {event}"
        b, actual, result = sample[i]
        if actual != event:
            return f"expected {event}, saw {actual}"
        if result != status:
            return f"{event}: expected {status}, saw {result}"
        extra = (b - previous_b) - (a - previous_a)
        if extra > tolerance:
            return f"{event}: interval grew by {extra} ms"
        previous_a, previous_b = a, b
    if len(sample) > len(reference):
        return f"unexpected event: {sample[len(reference)][1]}"
    return "within tolerance"


if __name__ == "__main__":
    print(compare(read(sys.argv[1]), read(sys.argv[2])))
