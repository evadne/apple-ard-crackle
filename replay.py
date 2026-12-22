#!/usr/bin/env python3
"""Reproduce the packet test directly from the preserved measurements. No audio I/O."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess

ROOT = Path(__file__).resolve().parent / "evidence"
AFFECTED = "A6F504BC-A9AB-4EC2-BDCD-98B9A7932DA7"
CLEAN = "E9A8BA2E-81E8-4BB1-81E2-092FA21AD70A"
WINDOWS = ("start", "early", "late", "clean-start")
READ, WRITE, LOOP = 0x21040118, 0x2104011c, 0x21040009
STAGES = (0x2104002d, 0x21040031, 0x21040032, 0x2104002e)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(directory, manifest):
    for line in manifest.read_text().splitlines():
        digest, filename = line.split(maxsplit=1)
        check(hashlib.sha256((directory/filename).read_bytes()).hexdigest() == digest,
              f"Checksum mismatch for {filename}")


def detect(rows):
    """Mirror the original threshold, continuity and warm-up rules. Fail on loss."""
    usable, hits = set(), set()
    streak = 0
    for i, row in enumerate(rows):
        if i:
            prev = rows[i-1]
            check(int(row["unit"]) == int(prev["unit"])+1 and
                  int(row["rtp"]) == (int(prev["rtp"])+480) % 2**32, f"Gap at {i}")
        valid = int(row["n"]) == 480 and float(row["level"]) > .00025 and float(row["purity"]) > .85
        streak = streak+1 if valid else 0
        if streak > 12:
            usable.add(i)
            if float(row["ratio"]) > .08 and i-1 not in hits:
                hits.add(i)
    return usable, hits


def receiver(uid):
    with gzip.open(ROOT/"receiver"/(uid+".csv.gz"), "rt") as file:
        rows = list(csv.DictReader(file))
    usable, hits = detect(rows)
    return rows, usable, hits


def decode(window, raw):
    with gzip.open(ROOT/"traces"/(window+".json.gz"), "rb") as f:
        events = json.load(f)
    if raw:
        output = subprocess.check_output(["/usr/bin/ktrace", "trace", "-R", str(raw/window/"audio.ktrace"),
                                          "-f", "S0x2104", "-N", "--json-64"])
        fresh = json.loads(output)
        # Wall time presentation depends on time zone. Keep original records untouched.
        keys = ("timestampns", "debugid", "args", "threadid", "pid", "cpuid", "execname")
        check(len(fresh) == len(events) and all(a[k] == b[k] for a,b in zip(fresh,events) for k in keys),
              f"Different decode in {window}")
    return events


def source_starts(events, writes):
    """Require a unique, ordered Source callback inside each observed writer cycle."""
    loops = [e["timestampns"] for e in events if e["debugid"] == LOOP
             and e["threadid"] == writes[0]["threadid"]]
    stages = [[e["timestampns"] for e in events if e["execname"] == "Source" and e["debugid"] == code]
              for code in STAGES]
    starts = []
    last = -1
    for w in writes:
        end = w["timestampns"]
        j = bisect_right(loops, end)-1
        if j < 0 and not starts:
            starts.append(None)
            continue
        check(j > last, "Ambiguous writer cycle")
        last = j
        times = []
        for stage in stages:
            begin = bisect_left(stage, loops[j])
            check(bisect_right(stage, end) == begin+1, "Incomplete source cycle")
            times.append(stage[begin])
        check(times == sorted(times), "Source stage order")
        starts.append(times[0])
    return starts


def join(events, uid, receiver_data):
    rows, usable, hits = receiver_data
    origin, unit = (424, 61100) if uid == AFFECTED else (218, 13282)
    check(int(rows[0]["unit"]) == unit, "Receiver epoch")
    check(all(a["timestampns"] <= b["timestampns"] for a,b in zip(events, events[1:])), "Trace order")
    reads, writes = ([e for e in events if e["debugid"] == kind] for kind in (READ, WRITE))
    for stream, sizes in [(reads, (480,)), (writes, (139,140))]:
        check(len({(e["pid"],e["threadid"],e["args"][0]) for e in stream}) == 1, "Ambiguous context")
        check(all(e["args"][2] in sizes and e["args"][3] == 0 for e in stream), "Unexpected counts")
        for a,b in zip(stream,stream[1:]):
            if stream is writes and b["timestampns"] < reads[0]["timestampns"]:
                continue  # writer reset during startup
            check(sum(a["args"][1:3]) == b["args"][1], "Discontinuous sample range")
    starts = source_starts(events, writes)
    times = [w["timestampns"] for w in writes]
    joined = []
    for r in reads:
        tick = r["timestampns"]
        j = bisect_right(times, tick)-1
        index, rem = divmod(r["args"][1]-origin, 480)
        check(rem == 0 and index >= 0, "Read epoch")
        if index not in usable:
            continue
        check(0 <= j < len(writes)-1, "Missing bracketing write")
        end = sum(r["args"][1:3])
        published = sum(writes[j]["args"][1:3])
        check(sum(writes[j+1]["args"][1:3]) >= end, "Next write still short")
        sample = rows[index]
        joined.append(dict(unit=int(sample["unit"]), rtp=int(sample["rtp"]), walltime=r["walltime"],
                           read_ns=tick, source_next_ns=starts[j+1], read_end=end, write_end=published,
                           margin=published-end, ratio=float(sample["ratio"]), offset=int(sample["offset"]),
                           hit=int(index in hits)))
    return joined


def evaluate(key, data, rx, output):
    if output:
        output.mkdir(exist_ok=True, parents=True)
        with (output/(key+".csv")).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=data[0])
            w.writeheader()
            w.writerows(data)
    margins = [p["margin"] for p in data]
    short = [p for p in data if p["margin"] < 0]
    fp = sum(not p["hit"] for p in short)
    fn = sum(p["hit"] for p in data if p["margin"] >= 0)
    print(f"{key:12} {len(data):6} {min(margins):5} {median(margins):5g} {max(margins):5} "
          f"{len(short):6} {sum(r['hit'] for r in data):6} {fp:4} {fn:4}")
    rows, usable, hits = rx
    for shift in (-1, 1):
        check(not any(p["unit"]-int(rows[0]["unit"])+shift in hits for p in short), "Shift control")
    check(not fp and not fn, f"Prediction failed in {key}")
    return short


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="optional directory of original .ktrace folders, macOS only")
    parser.add_argument("--out", type=Path, help="write per-read joins to this directory")
    args = parser.parse_args()
    verify(ROOT, ROOT/"SHA256SUMS")
    if args.raw:
        verify(args.raw, ROOT/"raw.sha256")
    print("window        reads   min   med   max  short   hits   FP   FN")
    rx = {uid: receiver(uid) for uid in (AFFECTED,CLEAN)}
    short = {}
    for key in WINDOWS:
        uid = CLEAN if key == "clean-start" else AFFECTED
        data = join(decode(key, args.raw), uid, rx[uid])
        short[key] = evaluate(key, data, rx[uid], args.out)
    training = short["start"]
    test = short["early"] + short["late"]
    separate = sum(p["source_next_ns"] > p["read_ns"] for p in training+test)
    print(f"{separate}/{len(training+test)} deficits preceded the next Source client work section.")

    def error(p, anchor, sign):
        return min(abs(p["offset"]-anchor), abs(p["offset"]-anchor-sign*p["margin"]))

    anchor = min(range(480), key=lambda k: sum(error(p,k,1) for p in training))
    scores = [sum(error(p,anchor,s) <= 1 for p in test) for s in (1,0,-1)]
    print(f"Startup anchor {anchor}. Within one sample on {len(test)} held-out hits:")
    print(f"tail model {scores[0]}, common edge alone {scores[1]}, reverse {scores[2]}.")
    check(anchor == 240 and scores == [1019,501,501] and separate == 1104, "Unexpected edge or timing result")
    check([len(short[k]) for k in WINDOWS] == [275,511,508,0], "Unexpected shortfall count")
    for uid in (AFFECTED, CLEAN, "EA1A231F-1F6A-4187-A662-C560D804503F"):
        rows, usable, hits = rx[uid] if uid in rx else receiver(uid)
        h = sorted(hits)
        gaps = Counter(10*(b-a) for a,b in zip(h,h[1:]))
        print(uid, len(rows), "packets,", len(usable), "eligible,", len(h), "peaks, top intervals (ms, count)", gaps.most_common(4))
    print("All checks passed.")


if __name__ == "__main__":
    main()
