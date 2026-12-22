# Can a receiver recognise this fault?

**For the controlled test, yes. For arbitrary remote audio, we cannot reliably attribute a click to this tap from the stream alone.** A useful receiver diagnostic may still be possible. Nothing here warrants automatically modifying sound or reconnecting.

## Three different observations

1. **On the sender** the most useful signal is a read whose requested end exceeds the committed range. The accessible trace approximates this using logged completions. In the paired trial it predicted every measured hit. The [source timing and edge checks](findings.md) give additional support. This requires host access. It is unavailable to an ordinary receiver.
2. **With known input** the 997 Hz quadrature stimulus makes an unexpected discontinuity measurable at direct decode. We can screen a test Connection without a host trace. A fresh test Connection may have a different margin. Passing that test cannot clear an earlier session.
3. **With unknown input** consecutive packet indices, intact timestamps and ample playout reserve can accompany damaged audio. Consider two sources that present the same samples to the encoder. One deliberately plays a short gated sound. The other plays a continuous sound that acquires the same gap in capture. Their encoded streams can be identical. No receiver analysis can distinguish those histories in every case.

## Receiver-only experiment

Run from the project root with Python 3.9 or later.

```sh
python3 tools/receiver.py
python3 tools/receiver.py --threshold 10
python3 tools/check-receiver.py
```

This exploratory retrospective analysis uses only the position of the largest second-order prediction error per packet, a minimum level and continuity checks. It excludes the first 13 packets per Connection and skips partial or quiet packets without compressing time. It never reads the sender events. The stored peak position itself comes from the 997 Hz predictor. We withheld the amplitude ratio, purity and hit labels from the score. We have no raw PCM from these CSVs to test a new general-purpose edge detector.

For each disjoint block of 1,000 consecutive packets, count pairs separated by 7, 9, 16 or 29 packets. Both peaks must be at samples 200–241 and at least one at 239–241. Use the largest single-lag count. These choices come from previously observed cadences and the 240-sample anchor in this decoder. They are not a protocol guarantee. The comparison label is at least one direct tone hit in the block. A label does not imply independent evidence of the cause.

| Recorded data | Full 10 s windows | Tone-positive | Flagged at 3 pairs | Flagged at 10 pairs |
|---|---:|---:|---:|---:|
| Earlier 90 ms hold | 61 | 61 | 61 | 61 |
| Paired affected hold | 61 | 61 | 61 | 61 |
| Five clean starts | 5 | 0 | 0 | 0 |

These are **seven sessions**, including just two sustained examples. Pair counts ranged from 25 to 40 on the first hold and 132 to 161 on the second. Moving the anchor to sample 120 flagged even the five clean starts. Clean decoded tones themselves show pronounced packet synchronisation.

The initial threshold of three also flagged **2,961 of 10,000** synthetic windows with independent uniformly distributed peak positions. Raising the threshold to ten after seeing that result gave zero flags on the same simulation. A constructed sequence with a deliberate peak at sample 240 every 160 ms and other peaks at 120 gives 62 returns, enough to pass either threshold. These are tests of positions only. Neither simulation estimates false alarms on real programme material.

## Recommendation and follow-up

Apple has received a macOS report with the recorded case and native traces. Keep any follow-up in the original case. A useful Apple-side result would compare actual available audio at read time, returned PCM and the startup offset across clean and affected starts. To test a proposed fix, repeat fresh starts with matched settings and record both the margins and independent decoder results. The two-Mac viewer path still needs verification.

For a passive receiver experiment, measure immediately after decode, before resampling or gain. Look for a **pair** of unusually sharp edges with a brief energy loss between them, a repeated end position relative to packets and a moving leading edge compatible with the source block cycle. A fixed 90 ms interval misses other observed cadences. Require several independent windows, reset on loss, concealment or format changes, and withhold judgement during silence or unsuitable content. Log aggregate counts only. A positive result would mean recurring upstream discontinuities are suspected.

Validate against simultaneous sender measurements on new Connections. Keep entire sessions and OS builds separate between calibration and testing. Include real clean music with percussion, speech, deliberately gated sounds, silence, unrelated loss and local underruns. Measure false alarms per listening hour, affected sessions missed, time to detection and time spent unable to decide. Until those results support an alert, keep the test diagnostic. Receiver buffering cannot restore missing source samples. A reconnect can change the margin but may also start another affected session.
