# Filing with Apple

Open [Feedback Assistant](https://feedbackassistant.apple.com/) or use the Feedback Assistant app. Choose a macOS bug report, then the closest available area for Screen Sharing or audio. Request routing to the Screen Sharing, AVConference and Core Audio HAL teams. The issue is intermittent across fresh starts and sustained in affected examples. No regression build is established.

1. Use the first line of [Feedback-Assistant.txt](Feedback-Assistant.txt) as the title. Paste the remaining text as the description. It is written for a standalone report.
2. Attach **ARD-Evidence.zip**. It is self-contained. The first check is `python3 replay.py` inside the extracted directory. If convenient, attach the brief separately for triage.
3. Review the [release inventory](../docs/release.md) before adding **ARD-Native-Traces.zip**. Apple can independently decode the original four trace files. If withholding them, offer them to the assigned engineer on request.
4. Apple's [filing guidance](https://developer.apple.com/feedback-assistant/) recommends the app for automatic diagnostics. A sysdiagnose taken later on the filing machine is distinct from the December traces. Identify the machine and collection time. No contemporaneous sysdiagnose was captured for this case.
5. Keep the Feedback ID and Apple's correspondence in private project notes. The public report can cite the ID when approved. No submission was sent by this repository.
