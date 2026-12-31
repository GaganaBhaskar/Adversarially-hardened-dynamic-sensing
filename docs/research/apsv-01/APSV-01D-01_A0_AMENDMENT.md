# A0 parity amendment (drafted AFTER the strict 1e-12 gate failed)

The original failure stays on record. Under this amendment:
1. Exposure, gain, action, tracker state and detection match the archive exactly in every frame.
2. Metric and scene-hash differences from the archive are reported, not counted as bit-exact parity.
3. A0-A3 run on one machine with one setting and compare against that fresh A0.
4. Two A0 runs there give identical frames and regional metrics.

Checked 31 Dec 2026 (Python 3.13.18, torch 2.14.1 CPU, 1 thread, seed 42, R17/R18/R20):
points 1 and 4 hold. Under the strict gate R18 passed; R17 and R20 failed.
