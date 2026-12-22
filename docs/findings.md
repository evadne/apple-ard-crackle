# How a short read reaches the receiver

The immediate failure in the paired experiment is a shortage of source data at the sending Mac's audio tap. We can predict the affected packets and the sample positions of their defects. The reason different sessions begin with different effective margins remains open.

## Observations in order

The first symptom was a recurring click in music during High Performance remote desktop use. We replaced music with a known continuous tone so that the receiver could measure defects without estimating the score. The receiver's direct path inspected each decoded unit before downstream audio processing. A separate manual mix provided a cross-check. Both paths use Apple codec technology.

The initial 512-frame trials at 44.1 and 48 kHz found intermittent defects with both matched and mismatched media rates. At 48 kHz, 16 packets cover 7,680 frames, exactly 15 blocks of 512. Of 870 consecutive peak intervals, 773 were 160 ms, against zero of 535 in the earlier 44.1 kHz run. These historical counts provide context, not the primary endpoint of the packaged replay.

With 128-frame source callbacks at 44.1 kHz, four short starts were clean. The fifth had 3,483 peaks in 61,039 packets. In 2,655 of 3,482 intervals the next peak followed after nine units. Nine units advance 3,969 source frames, one beyond 31 blocks of 128. A 128-unit cycle returns to the same nominal phase. Over longer periods a slight difference in clock rates moves the vulnerable positions. From source timestamps we predicted a circuit in 188.64 s. Observed peak centres gave 187.53 s. The longest interval between peaks was 1.01 s. This run had no tap trace.

![Earlier ten-minute observation](../figures/timeline.png)

A phase-only explanation fails a useful check. The first 988 eligible positions in each of the five starts visited each nominal phase seven or eight times. Changing the origin alone cannot hide a fixed band of several frames over the whole ten seconds. We therefore measured the margin directly from the sender's completion events in new sessions.

## Paired experiment

A new start on 22 December produced a denser defect. The detector extended the session by 610 seconds after two distinct peaks, irrespective of spacing. The Apple sender recorded one startup window and two later windows, with untraced periods between them. We separately captured a clean control under the same source settings. The sender's in-process HAL reading and actual mixer calls were 128. An external HAL query could still report 512. The trace itself gives 139/140 converted frames per write, consistent with 128 × 48,000 / 44,100.

| Window | Logged margin, min / median / max | Eligible | Short | Hits | False positives / misses |
|---|---|---:|---:|---:|---:|
| Startup | −36 / 36 / 108 | 1,172 | 275 | 275 | 0 / 0 |
| Early hold | −37 / 36 / 108 | 2,136 | 511 | 511 | 0 / 0 |
| Late hold | −37 / 36 / 108 | 2,136 | 508 | 508 | 0 / 0 |
| Clean startup | 5 / 77 / 149 | 988 | 0 | 0 | 0 / 0 |

![Signed margin against direct tone error](../figures/margins.png)

Use exclusive ends. A request for [7624, 8104) has 480 frames. If the latest logged write ends at 8080, the difference is −24 frames, half a millisecond. The next Source work for this read began about 76.5 µs after read completion. Decoded packet 61115 peaked at sample 216, precisely 24 before the common return at 240. A zero margin means the request just fits. All 38 zero-margin cases were clean.

The direct detector computes the absolute residual of a sine's second-order recurrence in each channel. It keeps only the largest residual and its position per unit, normalised by stereo level. It uses complete blocks, adequate signal, high purity, a twelve-unit warm-up, a fixed 0.08 threshold and adjacent-hit suppression. See [the exact detector](../reproducer/Detector.swift). In the paired windows, every predicted hit was at least 0.522 and every predicted clean packet at most 0.0572. The separation is substantial.

## What the tests establish

- The affected mapping was frozen before individual receiver measurements were exported. The startup trigger was known. Unit = 61100 + (read start − 424) / 480. For the separate control the first unit is 13282 and first read starts at 218. Never compare these origins as though they were one clock.
- We measured the prior write at read completion. For 1,104 matched hits the next Source client work section had yet to start. The next write covered the full missing region. Event logging delays alone cannot plausibly explain the result. The exact internal commit instant remains unavailable.
- We fixed the edge model before export. The startup observations set one common offset, 240 samples. The two candidate edges are 240 and 240 minus the missing frame count. All 1,019 later hits were within one sample of one candidate. A fixed edge alone or reversing the direction matched only 501. Only one peak per packet is retained, so we do not observe both edges of an individual gap.
- Shifting predictions one packet either way yielded no matches. This is a limited control because adjacent hits are suppressed. Nine-packet shifts retain many matches through periodicity. The much stronger tests are the unchanged mapping over separated windows, source-work ordering, edge displacement and clean comparison.
- Across the full affected run 14,502 direct peaks occurred in 61,018 consecutive packets. Of 14,500 eligible for checking in the manual mix, 14,269 reappeared within two samples of the measured delay. Most consecutive intervals were 20 or 70 ms. There was another peak 90 ms later for 13,676 of 14,500 eligible peaks. Multiple exposed positions in one cycle can split that interval.

## Limits and next diagnostic

A 41-frame difference in median lead at 48 kHz is about 0.85 ms. With a comparable range of timing variation, the control never fell below five frames while the affected session fell as low as −37. The measurements identify an upstream failure in this reproduction. They do not identify the code that selected that lead. A missing tail left silent on successful read is consistent with the evidence. The trace carries no returned PCM or private availability snapshot. The original music incident, the 90 ms run and the denser paired run are distinct observations. The clean control lasted ten seconds. These cases cannot establish incidence or a permanent cure.

The most useful Apple-side measurement would record the requested interval, committed interval at the read, converted writer cursor, actual returned tail before encoding and the session's chosen safety offsets. Compare both startups while preserving the original time domain. Check whether looking back a slightly longer interval prevents the defect without changing the receiver.
