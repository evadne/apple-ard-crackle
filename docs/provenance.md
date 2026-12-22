# Record of the experiments

All dates below are 22 December 2026, GMT. **Attache** was the macOS sender (Macmini9,1, 27.3 build 26C62). **Packet** was the diagnostic iPad receiver. The lab lists iPadOS 27.3. The CSVs do not report an exact receiver OS build. These were controlled experiments with a generated tone. No diagnostic trace here comes from the original music incident on Centurion.

| Trial | Receiver build | Looking Glass source revision | Recorded observation |
|---|---:|---|---|
| soak-06 | 4356 | `a546895793b7af77158239b9ec255c1aa9167360` | Five starts. Sustained 90 ms pattern on EA1A231F, trigger at 21:16:41. No sender trace. |
| soak-08 | 4357 | `22b8b24199a5893da2f3ebaef50c8169391cd04f` | A6F504BC, first read at 21:38:10. Three sender windows named start, early and late. |
| soak-09 | 4358 | `22b8b24199a5893da2f3ebaef50c8169391cd04f` | E9A8BA2E, clean startup at 21:50:02. Sender window clean-start. |

The full Connection identifiers are the CSV filenames. The paired experiment used three short windows within **one** affected session. The later two windows test the prediction on previously unseen data from that session. The [prediction notes](../evidence/predictions) preserve the timing and choices, including what was known at the time. The retrospective replay independently checks those decisions. The trigger was known before export. The startup calibration and the held-out measurements are described in [findings](findings.md).

## Evidence chain

The receiver recorded direct decode statistics and a second manual render. The original detector is included. The standalone sender is a reduced stimulus for further investigation. The four original trace files have [individual SHA-256 digests](../evidence/raw.sha256). Each filtered JSON came from its own file using the following command on macOS.

```sh
/usr/bin/ktrace trace -R audio.ktrace -f S0x2104 -N --json-64
```

The CSVs and decoded exports retain their original bytes inside gzip. Package hashes are in [SHA256SUMS](../evidence/SHA256SUMS). Use `python3 replay.py --raw ../raw` with the optional native archive extracted alongside ARD-Evidence. Keep the original timestamps, device particulars, context IDs and packet numbers. Each trace has its own time base. Neither wall-clock coincidence across machines nor a fitted packet shift is needed.

## Returning to the lab

The originating Looking Glass investigation is preserved at revision `847e484abff22d9e3e113b08beae9703b8b8df8a` on `feature/ard-soak-analysis`. Its plan is `docs/plans/current/2026-12-22-investigate-ard-crackle.md`, with the controller in `trials/tools/ard-crackle/soak` and the primary archive in `.archive/plans/2026-12-22-investigate-ard-crackle`. The independent join is under `soak-08/mystery`. These locations are for maintainers. The packaged replay stands alone.

The standalone five-second source check on Attache produced 1,740 consecutive 128-frame renders at 44,100 Hz. The requested buffer returned to 512 and the idle output to 48,000 Hz. No screen-sharing session was opened in that check. For a new experiment use a fresh directory and an independent control. Preserve a clean startup as carefully as an affected one.
