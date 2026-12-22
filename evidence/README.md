# Evidence index

These are measured inputs from 22 December 2026. Times in GMT. Each gzip member expands byte-for-byte to the original CSV or Core Audio subclass decode. There are no recorded screens, microphone input, recovered keys, compressed media payloads or raw PCM in this dataset. The JSON includes the original wall times, event arguments and process/thread particulars. Do not assume a stable event layout across OS builds.

| File or prefix | Contents |
|---|---|
| traces/start, early, late | Three separate sender windows from the same affected Connection, in order. Each event list has its own time origin. |
| traces/clean-start | Separate control startup. Its sample numbers have a different origin. |
| receiver/A6F504BC | Affected 610-second hold with simultaneous sender traces for parts of it. |
| receiver/E9A8BA2E | Clean startup, 10 seconds. |
| receiver/F33A549B, 2FE5E676, 9BDC6F3A, 6CD8A106, EA1A231F | Earlier untraced run, four clean starts followed by a sustained 90 ms pattern. |
| predictions | Original prospective notes. The clock prefix and clock prediction are for EA1A231F. The packet and edge predictions apply to A6F504BC. The control prediction preceded E9A8BA2E. |
| raw.sha256 | Hashes of the four original Apple Trace Files, distributed separately. |
| SHA256SUMS | Hashes of the exact packaged evidence. |

## Receiver CSV

Each row was recorded when processing a 10 ms audio unit. The first packet starts at index zero in each file. `tick` is Packet uptime in nanoseconds, `unit` is the extended packet index, `rtp` the 32-bit RTP timestamp and `bytes` the packet size. Do not subtract receiver ticks from sender times. Pair the records by sample position using the documented Connection-specific mapping.

`n` counts decoded frames. `level` is the square root of the mean sum of squared channel amplitudes. `ratio` is the maximum absolute second-order sine prediction residual in either channel divided by that level. `offset` is the zero-based frame of that maximum. `purity` measures the fraction explained by the 997 Hz quadrature stimulus. The mixed columns repeat these measurements after a separate manual render. Only the direct columns define the primary endpoint. [Detector.swift](../reproducer/Detector.swift) contains the original measurement code. The original automatic nine-packet extension flag differs from the later two-hit trigger in the trial controller.

## Sender JSON

The original filtered export used `ktrace trace -R audio.ktrace -f S0x2104 -N --json-64`. Compare events within each file by `timestampns`. The reader and writer IDs are 0x21040118 and 0x2104011c. Their first three numeric arguments give context, start and frame count. The source callback ordering check uses 0x21040009 on the writer thread and Source stages 0x2104002d, 0x21040031, 0x21040032 and 0x2104002e. These event interpretations are empirical. A pre-read reset occurs in both startups. The replay checks continuity once reading starts.

To verify originals on macOS, unpack the optional trace bundle and run `python3 replay.py --raw /path/to/raw` from the project root. To export joins, supply `--out /path/to/empty-directory`. Each row preserves the packet index, RTP timestamp, read wall time, relative trace ticks, exclusive ends, margin, hit and peak location. The source section time is for the **next** write.
