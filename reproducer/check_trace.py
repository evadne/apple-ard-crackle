#!/usr/bin/env python3
"""Screen a short Core Audio trace from a single High Performance session."""
import argparse
from bisect import bisect_right
from collections import Counter
import gzip
import json
from pathlib import Path
from statistics import median
import subprocess


def screen(events):
    reads = [e for e in events if e["debugid"] == 0x21040118]
    writes = [e for e in events if e["debugid"] == 0x2104011c]
    for stream, name, allowed in [(reads, "reads", {480}), (writes, "writes", {139,140})]:
        contexts = {(e["pid"], e["args"][0]) for e in stream}
        sizes = Counter(e["args"][2] for e in stream)
        print(name, dict(sizes), "PID and context", sorted(contexts))
        if len(contexts) != 1 or not set(sizes) <= allowed:
            raise ValueError("Missing, multiple or unfamiliar streams. Inspect manually.")
        if any(a["timestampns"] >= b["timestampns"] for a,b in zip(stream,stream[1:])):
            raise ValueError("Ambiguous ordering")
    end = lambda e: e["args"][1]+e["args"][2]
    for stream in [reads, writes]:
        for a,b in zip(stream,stream[1:]):
            if b["timestampns"] >= reads[0]["timestampns"] and end(a) != b["args"][1]:
                raise ValueError("Discontinuity during reading")
    ticks = [w["timestampns"] for w in writes]
    margins = []
    for r in reads:
        k = bisect_right(ticks, r["timestampns"])
        if 0 < k < len(writes):
            margins.append(end(writes[k-1])-end(r))
    if not margins:
        raise ValueError("No bracketed reads")
    print("Bracketed reads", len(margins), "logged margin min / median / max in 48 kHz frames",
          min(margins), median(margins), max(margins), "negative", sum(m < 0 for m in margins))
    return margins


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="native .ktrace or supplied .json.gz")
    file = parser.parse_args().trace
    if file.name.endswith(".json.gz"):
        with gzip.open(file, "rb") as f:
            events = json.load(f)
    else:
        events = json.loads(subprocess.check_output(
            ["/usr/bin/ktrace","trace","-R",str(file),"-f","S0x2104","-N","--json-64"]))
    screen(events)
