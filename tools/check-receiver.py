"""Retrospective checks and counterexamples for receiver.py. No audio I/O."""
from random import Random
from receiver import ROOT, check, measure, pairs, score


def main():
    clean = affected = 0
    for path in sorted((ROOT/"receiver").glob("*.csv.gz")):
        for hits, count, shifted in measure(path):
            if hits:
                affected += 1
                check(count >= 10, "Expected persistent recurrence")
            else:
                clean += 1
                check(count == 0, "Unexpected clean tone flag")
            check(shifted >= 3, "Expected packet-aligned reference peak at 120")
    check((clean, affected) == (5, 122), "Unexpected window count")

    # This is a null model for the positions, not a model of music or AAC.
    rng = Random(9186)
    maxima = [max(pairs([rng.randrange(480) for _ in range(1000)]).values())
              for _ in range(10000)]
    for threshold in (3, 10):
        print("Uniform positions, threshold", threshold, "flags",
              sum(x >= threshold for x in maxima), "of", len(maxima))

    # An intentional percussive event at a fixed phase every 160 ms would
    # provide the same observation. The score has no access to intent.
    rhythm = [240 if i % 16 == 0 else 120 for i in range(1000)]
    check(pairs(rhythm)[16] == 62, "Expected rhythmic false alarm")
    print("Intentional 160 ms position sequence: 62 returns")

    rows = [dict(unit=i, rtp=(2**32-480+i*480) % 2**32, level=0, n=480, offset=240)
            for i in range(1000)]
    check(list(score(rows)) == [(0, 0, 0)], "Silence or RTP wrap")
    rows[42]["unit"] += 1
    try:
        list(score(rows))
    except ValueError as error:
        check(str(error) == "Discontinuous capture", "Unexpected failure")
    else:
        raise ValueError("Lost packet should invalidate the run")
    print("Tone windows, silence, wrap and gap checks passed.")


if __name__ == "__main__":
    main()
