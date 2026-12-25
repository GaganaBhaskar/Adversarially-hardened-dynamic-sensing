# Real RAW reference burst acquisition — PHY-VAL-01C-03C

**Status: acquisition and native normalization verified; noise-model fit pending.**

Module 2 of AHDS continues the previously documented ISO-100 SIDD native RAW
experiment on Samsung Galaxy S6 Edge captures. The first calibration scene now
has all 40 distinct captures: 20 observations (ordinals 1–20) and 20 disjoint
references (ordinals 21–40). The second calibration scene is pending.

| Quantity | Result |
|---|---:|
| New calibration reference captures | 20/20 |
| First scene observations | 20/20 |
| First scene independent reference captures | 20/20 |
| Overall calibration acquisition | 40/80 |
| Native crop | 512 × 512 |
| Native CFA phases | 4 (GRBG) |
| Native normalization admission checks, new frames | 20/20 |
| New manifest payloads verified | 127/127 |
| Held-out validation captures accessed | 0 |
| Independent test samples accessed | 0 |
| Scientific optimizer updates | 0 |

The original frozen source revision and approved split were retained.
Each new capture was admitted using the native DNG metadata and decoder
agreement checks, with independent SHA-256 and pixel-exact normalized-array
readback. Existing observations were not reacquired. The disjoint reference
captures are intended for subsequent estimation of scene signal independently
of the noise observations.

## Scientific limits

Acquisition and representation fidelity do not establish stationarity, adequate
Poisson-Gaussian calibration, radiation traceability, robustness against real
optical attacks, downstream perception performance, or embedded timing. No
sensor-noise coefficients have been fitted. The next step completes the second
distinct calibration scene, followed by alignment/stationarity review and the
approved calibration and held-out validation methodology. The frozen synthetic
benchmark and release tags are unchanged.

Source: [SIDD](https://abdokamel.github.io/sidd/) and
[SIDD-CC-DNG](https://huggingface.co/datasets/MhdMohammadi/SIDD-CC-DNG).
Private raw captures and archive paths are not published.
