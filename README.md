# When High Performance screen sharing crackles

A Mac sending a steady tone sometimes requested audio that the source had yet to produce. In three recorded windows the sender's timing predicted **every one of 1,294 defects** in the decoded sound. All 4,150 other eligible packets were clean. In a separate ten-second startup with about 0.85 ms more median headroom, all 988 eligible packets were clean.

[Explore the packets offline](index.html) · [Read the three-page brief](figures/Brief.pdf) · [See the findings and limits](docs/findings.md)

![Timing margin and measured error](figures/margins.png)

## Verify the result

With Python 3.9 or later, extract the evidence kit and run the following from its root.

```sh
python3 replay.py
```

The replay reads original events and per-packet measurements. It checks continuity, predictions, actual peak positions and controls. Expect zero false positives and zero misses across all four windows and `All checks passed.` No audio, network, credentials or third-party packages are needed. To inspect a single read, open the downloaded `index.html` in a browser. It starts on packet 61115, where the sender was 24 samples short.

- [Minimal reproducer](reproducer/README.md) covers an isolated Swift stimulus and a checker for new traces. The observed receiver was a diagnostic iPad. The proposed second-Mac viewer still needs end-to-end verification.
- [Evidence index](evidence/README.md) explains the fields, event meanings and optional verification against native traces.
- [Provenance](docs/provenance.md) connects the original experiments, builds and preserved inputs.

## Status and next steps

A macOS report was filed on 22 December 2026 with the measured evidence and native traces. The outstanding question is how the sender chooses its starting margin. [Can a receiver detect this?](docs/detection.md) describes the offline experiment, counterexamples and validation needed before an alert would be justified.

## Report materials

Use the [Feedback Assistant draft](feedback/Feedback-Assistant.txt) with the [filing notes](feedback/README.md). The [campaign copy](Campaign.md) explains why a 90 ms click can arise in a stream of 10 ms packets. The [release policy](docs/release.md) keeps native traces exclusive to Apple and lab logs private. This project records the evidence behind the report. Apple correspondence and filing identifiers are kept privately.

## Maintain the kit

```sh
./tools/check.sh
python3 tools/package.py
```

The checks verify the evidence hashes, reproduce the [expected output](evidence/expected.txt), write the joined tables to `.build/joined` and compare the regenerated explorer with the checked-in page. Packaging creates separate ZIPs in `dist`. Add `--native .archive/raw` to include a **separate** native trace archive from the original lab copies. Verify the resulting files in that directory with `shasum -a 256 -c SHA256SUMS`.

On a Mac, `./reproducer/build.sh` builds and self-tests the source without playback. To regenerate the explorer after an intentional change, use `python3 tools/story.py .build/joined > index.html`. With Google Chrome installed, `./tools/check-page.sh` tests the controls and `./tools/print.sh` regenerates the brief.
