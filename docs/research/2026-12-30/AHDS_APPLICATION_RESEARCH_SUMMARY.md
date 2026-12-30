# AHDS — application-facing research summary

**Adversarially-Hardened Dynamic Sensing (AHDS): Closed-Loop Physical-Layer Self-Defense for Adaptive Smart Sensors**

## Research question
Can an imaging sensor detect modeled optical disturbances, adapt acquisition settings, and preserve usable information for downstream perception while accounting for computational cost?

## What was built
A seven-module software prototype integrating scene/optical modeling, a physics-informed sensor simulator, dynamic sensing, disturbance detection, defensive reconfiguration, downstream segmentation, and evaluation/profiling. The central contribution is the closed-loop physical-layer sensing response, not segmentation alone.

## Evidence produced
- 80 real DNG captures processed through native digital-number normalization and exact reconstruction; calibration remained inconclusive, so no calibrated noise model is claimed.
- A controlled real-image-derived perception pilot: four arms, three Stage A epochs each, 12 accepted epochs and 1,536 optimizer updates. R1 achieved 37.70% development foreground mIoU versus 32.78% for R0; paired 32-image bootstrap difference +4.92 percentage points (95% interval +1.10 to +7.43 pp).
- A frozen-model closed-loop development comparison on 32 images and 3,840 frame records. Defensive reconfiguration reduced modeled ADC clipping from 9.75% to 1.21% (87.54% relative reduction). Whole-sequence clean-reference MAE rose from 0.0919 to 0.1450, while the foreground mIoU difference (+1.17 pp) had a 95% image-cluster bootstrap interval of −0.89 to +2.57 pp. This is a documented sensing/perception trade-off, not proof of net perception improvement.
- Accepted CPU profiling p95 of 22.74 ms on a host CPU; the 5 ms target was not met. No embedded-board performance is claimed.

## Honest scope
The optical event in the closed-loop evaluation was modeled and noise was disabled. Inputs were ADC-derived quantized radiance proxies, not RAW or calibrated radiance. The real-image replay used two captures of one scene. The reserved independent-test partition was not accessed. No physical optical attack, physical camera validation, calibrated noise fit, independent generalization, or embedded power/latency measurement has been completed.

## Current status
AHDS is an integrated independent software research prototype with controlled development evidence and reproducible archives. It is not a physically validated or production-ready sensor defense. The results identify a clear next research question: how to preserve the clipping benefit while reducing recovery-time clean-reference error and demonstrating perception benefit on genuinely independent data.
