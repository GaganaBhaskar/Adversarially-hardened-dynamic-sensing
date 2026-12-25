# Real RAW sensor acquisition milestone — PHY-VAL-01C-03B

**Status: acquired and verified; physical noise model not yet fitted.**

AHDS Module 2 is being evaluated against actual native RAW Bayer captures from
SIDD (Samsung Galaxy S6 Edge, ISO 100). The approved calibration protocol
separates observation captures (ordinals 1–20) from reference captures
(ordinals 21–40) and reserves two distinct validation scenes until the
calibration model has been frozen.

## Verified progress

| Quantity | Result |
|---|---:|
| New calibration observations | 15 (ordinals 6–20) |
| Cumulative acquired observations, first scene | 20/20 |
| Overall approved calibration captures | 20/80 |
| Native crop | 512 × 512 |
| Separate Bayer phases | 4 (GRBG) |
| New normalization admission checks | 15/15 |
| Saved batch manifest payloads verified | 97/97 |
| Held-out validation samples accessed | 0 |
| Independent test samples accessed | 0 |
| Scientific optimizer updates | 0 |

Each new DNG was acquired from the immutable source revision and independently
checked against its recorded source SHA-256. The native digital-number crop,
CFA phase map, and normalized float32 crop were verified by archive readback.
The existing five captures were not reacquired. No held-out data were used.

## Limitations and next action

This milestone establishes data acquisition, provenance and normalization
integrity, not the adequacy of the sensor-noise model, physical radiance
calibration, attack robustness, embedded deployment or hardware timing.
The second observation scene and independent reference bursts are pending.
No training or frozen benchmark was altered. The next stage acquires the first
scene's disjoint reference frames 21–40, then completes the second calibration
scene before fitting and freezing noise-model parameters.

Dataset provenance: [SIDD](https://abdokamel.github.io/sidd/) and
[SIDD-CC-DNG](https://huggingface.co/datasets/MhdMohammadi/SIDD-CC-DNG).
Raw captures and private archive paths are not distributed in this repository.
