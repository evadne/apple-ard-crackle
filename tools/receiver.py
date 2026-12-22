"""Explore a receiver-only recurrence signal on the preserved tone captures."""
import argparse
import csv
import gzip
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from replay import ROOT, check, detect, verify


def pairs(offsets, anchor=240):
    """Count returns to a narrow band at each candidate lag.

    At least one of the two maxima must land on the common edge.
    Missing or low-level packets have no offset. Input must be continuous.
    """
    edge = {i for i, x in enumerate(offsets) if x is not None and abs(x-anchor) <= 1}
    near = {i for i, x in enumerate(offsets) if x is not None and anchor-40 <= x <= anchor+1}
    return {lag: sum(i+lag in near and (i in edge or i+lag in edge) for i in near)
            for lag in (7, 9, 16, 29)}


def score(rows):
    # Packet positions are retained even when the level gate excludes a packet.
    # Never use the tone hit labels, tone purity or sender timestamps in the score.
    for i, r in enumerate(rows[1:], 1):
        p = rows[i-1]
        check(int(r["unit"]) == int(p["unit"])+1 and
              int(r["rtp"]) == (int(p["rtp"])+480) % (1 << 32), "Discontinuous capture")
    offsets = [int(r["offset"]) if i >= 13 and int(r["n"]) == 480
               and float(r["level"]) > .00025 else None for i, r in enumerate(rows)]
    for start in range(0, len(rows)-999, 1000):
        window = offsets[start:start+1000]
        yield start, max(pairs(window).values()), max(pairs(window, 120).values())


def measure(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
        rows = list(csv.DictReader(f))
    scores = list(score(rows))
    _, hits = detect(rows)  # Reference only, after the position test.
    for start, count, other in scores:
        yield sum(start <= i < start+1000 for i in hits), count, other


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path, help="optional CSV or CSV.gz trials")
    parser.add_argument("--threshold", type=int, default=3, help="minimum pairs at one lag")
    args = parser.parse_args()
    if not args.files:
        verify(ROOT, ROOT/"SHA256SUMS")
    files = args.files or sorted((ROOT/"receiver").glob("*.csv.gz"))
    print("capture   windows  tone_positive  flagged  both  control120  score_range")
    for path in files:
        results = list(measure(path))
        if not results:
            print(path.name[:8], 0, "incomplete")
            continue
        hits = {i for i, (h, _, _) in enumerate(results) if h}
        flags = {i for i, (_, n, _) in enumerate(results) if n >= args.threshold}
        shifted = sum(c >= args.threshold for _, _, c in results)
        counts = [n for _, n, _ in results]
        print(path.name[:8], len(results), len(hits), len(flags), len(hits & flags),
              shifted, f"{min(counts)}..{max(counts)}")


if __name__ == "__main__":
    main()
