# Release inventory for operator review

These files are prepared locally. No upload or submission is implied. Choose the audience for each group independently. The packaging script selects whole files. No identifiers or timings have been changed.

| Group | What the recipient gets | Specific exposure and recommendation |
|---|---|---|
| ARD-Campaign.zip | Campaign text, offline explorer, PDF and the original PNG and SVG figures | Includes actual packet numbers, sample positions, measured errors and timing, and a Connection UUID on the timeline. Suitable for public discussion if those identifiers are acceptable. |
| ARD-Evidence.zip | Campaign files plus the report, notes, scripts, source stimulus, original detector, seven measurement CSVs, prediction notes, four Core Audio event exports and hashes | Retains machine names, exact times, Connection IDs, process and thread IDs, event arguments and build revisions. Observed process names include coreaudiod, Source, avconferenced, audiomxd and audioanalyticsd. Recommend sending intact to Apple. Review before broader publication. |
| ARD-Native-Traces.zip | Four unmodified Apple Trace Files under raw/ and a SHA-256 manifest | Contains machine-wide metadata outside the decoded audio events. Inspection found Attache, Macmini9,1, the OS build, process and application paths, UUIDs and display metadata with SerialNumber and AlphanumericSerialNumber fields. The presence of those keys alone does not establish that a unique monitor serial value was populated. Recommend Apple only, subject to approval. |
| Local operations records | In the lab copy only, under .archive/operations, excluded from every ZIP | Fixture receipts identify Packet by hardware UDID and include absolute user checkout paths. Controller logs expose a LAN address and test account details. Deployment logs contain application and container identifiers. None is needed to reproduce the join. Recommend retaining locally. |

The measurement CSVs contain statistics, without PCM, microphone recordings or screen content. Native files are broader system diagnostics. The inventory describes observed exposures and cannot certify the absence of every sensitive field in opaque records. The evidence archive includes hashes of the originals so recipients can request and verify them later. Share individual approved files rather than the entire project directory.
