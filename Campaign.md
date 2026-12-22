# Why does a smooth tone crackle every 90 milliseconds?

High Performance screen sharing sends audio in 10 ms packets. Yet on some connections, a steady tone can click roughly every ninth packet for minutes. Reconnecting can produce clean sound with the very same settings.

At 44,100 Hz, nine packets span 3,969 source frames. That is just one frame beyond 31 blocks of 128. Every ninth request comes back to almost the same position relative to the source. If the reader is close to the edge of the available sound, that timing matters.

We caught a second, denser pattern with simultaneous measurements at both ends. In one example the Mac requested sound up to the boundary at frame 8,104 when the latest write ended at 8,080. The next source work had yet to start. At the receiver, the largest error appeared exactly 24 samples before the common boundary.

Across three windows the timing predicted **1,294 out of 1,294** defects with **zero false alarms**. The other 4,150 packets were clean. A separate clean startup had only 0.85 ms more median headroom. The measurements point to the sending Mac's audio tap. Apple can resolve the remaining question by inspecting how the initial read position is chosen and what samples the tap returns when the source falls short.

[Explore packet 61115](index.html) · [Read the illustrated brief](figures/Brief.pdf) · [Compare clean and affected sessions](figures/margins.png) · [See the earlier 90 ms pattern](figures/timeline.png)

## Short post

We traced intermittent Mac High Performance screen-sharing crackle to the sender's audio timing. In three windows, a shortfall predicted all 1,294 defects with zero false alarms. A clean startup had just 0.85 ms more median headroom. Can Apple check the tap's starting position?
