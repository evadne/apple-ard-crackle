# Filing with Apple

Submitted on 22 December 2026. Use the existing case for follow-up. These instructions preserve the original filing process. The file here is a template. The submitted attachment paragraph names both archives and includes the native replay command.

Open [Feedback Assistant](https://feedbackassistant.apple.com/) or use the Feedback Assistant app. Choose a macOS bug report, then the closest available area for Screen Sharing or audio. Request routing to the Screen Sharing, AVConference and Core Audio HAL teams. The issue is intermittent across fresh starts and sustained in affected examples. No regression build is established.

1. Use the first line of [Feedback-Assistant.txt](Feedback-Assistant.txt) as the title. Paste the remaining text as the description. It is written for a standalone report.
2. Attach **ARD-Evidence.zip**. It is self-contained. The first check is `python3 replay.py` inside the extracted directory. If convenient, attach the brief separately for triage.
3. Add **ARD-Native-Traces.zip** only in Feedback Assistant under the [release policy](../docs/release.md). Apple can independently decode the original four trace files.
4. Apple's [filing guidance](https://developer.apple.com/feedback-assistant/) recommends the app for automatic diagnostics. A sysdiagnose taken later on the filing machine is distinct from the December traces. Identify the machine and collection time. No contemporaneous sysdiagnose was captured for this case.
5. Keep the Feedback ID and Apple's correspondence in private project notes. The public report can cite the ID when approved.
