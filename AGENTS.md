# Apple ARD crackle

This repository documents the audio shortfall observed during macOS High Performance screen sharing. Start with README.md, docs/findings.md and docs/provenance.md. Keep observations, inferences and untested proposals separate. Use British English.

- Never change event identities, clocks, times, units, offsets or addresses to make traces fit. Retain original inputs and their hashes. New runs get new directories, mappings and independent controls.
- Treat .archive and dist as local. Native traces go only to Apple. Fixture and deployment records stay private. See docs/release.md. Keep unrelated machine diagnostics, credentials, proprietary application code and Apple disassembly out of commits and public bundles. Inspect the exact files before sharing. Do not post, file or upload on the operator's behalf without explicit approval.
- Use only authorised test accounts on the lab machines. For Attache and Packet, use Looking Glass's shared scripts/fixture.py lease, development operations, device build registry and verified cleanup. Do not run the stimulus on the operator's Mac. Offline checks require no audio I/O.
- Keep build products under .build. Run the offline checks before committing. Commit tested work in logical groups. Append material progress to the Europe/London workspace memory and commit that append immediately.
