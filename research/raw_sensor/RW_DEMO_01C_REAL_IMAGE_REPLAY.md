# RW-DEMO-01C — Real RAW image closed-loop replay

**Status: execution passed; illustrative only (28 December 2026).**

This engineering demonstration connects previously admitted real ISO-100 DNG-derived data to the AHDS sensing and defense loop. Two captures (reference frames 21 and 40) from the same calibration scene are not independent scenes. A native GRBG 2×2 mosaic was converted to a 256×256 relative RGB proxy; physical radiance calibration was not established. No new RAW data, held-out scenes, or independent perception test samples were accessed.

## Method

Four matched 60-frame replays (240 frame records): two captures × fixed-exposure and DADRC arms. Module 3 supplied a common ten-frame nominal warm-up; Module 1 introduced a **simulated** optical disturbance at frames 10–29; Module 2 simulated sensing with noise disabled; Module 4 assessed the disturbance; Module 5 applied exposure commands on the following frame; Module 7 recorded metrics. Full readout and fixed gain, no ROI reconfiguration. Module 6 was not executed: this is not a full seven-module end-to-end perception validation. All four replays and one-frame command-chain checks passed.

## Measured results during the simulated disturbance

| Capture | Arm | Mean ADC clipping (%) | Unclipped coverage (%) | Reference-output MAE | Conditional radiance-proxy MAE | Quantization-step multiplier | Detector flags / 20 |
|---|---|---:|---:|---:|---:|---:|---:|
| 21 | Fixed | 29.153 | 70.847 | 0.261032 | 0.101108 | 1.00 | 20 |
| 21 | DADRC | 3.677 | 96.323 | 0.236166 | 1.504565 | 24.00 | 5 |
| 40 | Fixed | 29.172 | 70.828 | 0.260940 | 0.100916 | 1.00 | 20 |
| 40 | DADRC | 3.679 | 96.321 | 0.236369 | 1.504499 | 24.00 | 5 |

DADRC reduced mean clipping by approximately 87.4% relative and increased unclipped coverage by approximately 25.5 percentage points. Reference-output MAE decreased by approximately 9.5%. However, conditional reconstruction MAE increased approximately 14.9-fold, with different unclipped support, and the effective quantization step increased about 24-fold. Detector flags are affected by feedback and are not directly comparable as independent detector accuracy. No clean-frame flags occurred. Minimum applied exposure was 0.9375 ms; nominal 30 ms was restored at frame 51 in both defensive replays. Exposure recovery does not imply perception recovery.

Single-thread Kaggle CPU (Intel Xeon at 2.20 GHz, Python 3.13.18, PyTorch 2.11.0+cpu, NumPy 2.1.3): illustrative detector/tracker/controller p95 was 11.49/11.57 ms (fixed) and 40.31/40.00 ms (DADRC). These timings include no dedicated timing warm-up and are not directly comparable with the frozen 5 ms benchmark. They motivate embedded optimization, not a real-time performance claim.

## Scientific boundaries

The result demonstrates a software feedback path on real-image-derived input under simulated disturbances. It does not establish physical attack resilience, calibrated noise, independent scene generalization, improved downstream perception, or measured hardware bandwidth/energy. Clipping reduction alone is not evidence of overall superiority. The existing frozen benchmark and calibration protocol remain unchanged. No optimizer updates, withheld sample access, or new physical calibration fitting occurred.

## Provenance

- Source commit: 496bedb7cd199b6cb7fb5a5959608316253d8179
- Source manifest SHA-256: 311627b1f86802f9b0fdfd3f6b5370cc1b530104090fd6a52670a8ae7d42efd6
- Replay protocol SHA-256: 3845a494743ab333fe20bbbc89fe33878f637cc7562dc8c64dcb36704abd81b2
- Private evidence manifest SHA-256: f6a5aae5e940a5b8c9962920935663c71516d820efdc3eefda0a499a3d150e8a
- Private archive SHA-256: c4767fdb9a800a2e43429a41ee8fdb9e32b8642b640520502db01efb82106578
- 48/48 payloads verified, including source snapshot, execution source, protocol, frame metrics and private illustrations; archive independently read back.

Only aggregate results are published here; source imagery and per-frame evidence remain private.
