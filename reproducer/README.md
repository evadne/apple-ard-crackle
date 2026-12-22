# Reproduce the boundary failure

## No hardware needed

From the root of the full evidence kit, run `python3 replay.py` with Python 3.9 or later. No dependencies, network, playback, special privileges or private frameworks. The replay reconstructs the failing reads from real events and compares them with independently recorded decoder measurements. It does not execute Core Audio or invent a sample stream. See [the measurement notes](../docs/findings.md).

## Try a new live session

This is a reduced sender stimulus and a proposed Apple-only reproduction path. The measured sessions used Apple's macOS High Performance screen-sharing sender with a diagnostic iPad client. We verified this reduced stimulus on that Mac and the trace checker on all four original captures. The two-Mac path has not been qualified end to end. The sender program does not establish a session or create its own tap. The system screen-sharing service must do that.

1. Use two authorised Apple silicon test Macs with [High Performance screen sharing](https://support.apple.com/en-ie/guide/mac-help/mchl1883115d/27/mac/27) available and a trusted network. Use a dedicated desktop with screen sharing already configured. The remote Mac is the **sender**. The Mac running Screen Sharing is the **viewer**. Use a recent Swift toolchain supporting the AVFAudio APIs in the sample. We built with Swift 6.4.4 and the macOS 27 SDK. You can build on a separate compatible Mac.
2. On the sender, note the current output format. Select the built-in speakers in Audio MIDI Setup and set the format to **44,100 Hz stereo**. Stop other playback. Keep the listening volume modest. The test is audible. Avoid feedback paths.
3. From the extracted project's root run the commands below. The first builds and tests the waveform without opening an audio device. The second plays a 997 Hz quadrature sine at amplitude 0.005 per channel for up to 15 minutes. Start it **before** the Connection. Wait for evidence of 128-frame calls. A separate process can see 512 for the same device.

```sh
./reproducer/build.sh
.build/Source --play 900
```

4. From the viewer, open Screen Sharing and start a fresh **High Performance** Connection to the logged-in test account. Confirm stereo sound is arriving. Do not request microphone input. Listen for discontinuities in the steady tone. For a clean start, disconnect after ten seconds and repeat without restarting the tone. Record the start time and connection number of each attempt. The defect is intermittent across starts. A single clean attempt is inconclusive.
5. Preserve an affected Connection. Keep it running for at least ten minutes if possible. Measure early and late intervals without changing the route. Collect a matching clean startup. A common spacing is 90 ms. Another observed pattern includes 20 and 70 ms spacings with a strong 90 ms return. The expected output is uninterrupted tone at either alignment.
6. Disconnect. Stop the source with Control-C or allow it to end. Check its restore line. Restore the original sample rate manually in Audio MIDI Setup. The source saves the in-process buffer request and restores it on normal stop. Do not force-kill it. It refuses a busy or unsuitable output and makes no volume, routing or persistent rate changes.

## Optional sender measurement for Apple engineering

On a dedicated test machine authorised for system tracing, inspect `sudo /usr/bin/ktrace config` first. Do not disrupt an active trace. The lab had kdebug off with the normal background tailspind owner. Keep the raw file private pending review. It can contain machine-wide process and hardware metadata. Use a new path for each capture. With the tone already running, begin tracing immediately before connection or during a known affected session.

```sh
dir=$(mktemp -d)
sudo /usr/bin/ktrace dump -f S0x2104 -T 20s "$dir/audio.ktrace"
sudo /bin/cat "$dir/audio.ktrace" > "$dir/review.ktrace"
python3 reproducer/check_trace.py "$dir/review.ktrace"
```

On systems without these events or corresponding privileges, preserve the reproduction time and the normal Apple diagnostics. No security changes are required by this project. The checker assumes a single writer and reader with the observed sample counts and continuous positions. Unsupported layouts are inconclusive. The checker uses the last logged completion, which can lag actual publication. A negative margin is a lead to investigate. The original proof also uses source work timing and independent decoder measurements.

`Detector.swift` is the measurement component from the original receiver for use with decoded 480-frame, 48 kHz stereo non-interleaved Float32 PCM. Feed it the consecutive extended audio packet index and RTP timestamp. It is not linked into the source. Its historical nine-unit trigger is separate from the detector threshold. No Looking Glass account or source tree is required for the supplied replay.
