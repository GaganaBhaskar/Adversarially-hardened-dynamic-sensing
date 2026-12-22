# PHY-VAL-01C-02R01 — Native sensor RAW normalization

**Accepted scope:** first real RAW capture normalization, not a sensor-noise fit, physical-radiance calibration, attack evaluation, hardware benchmark, or training result. This is a new Module 2 research milestone; the historical synthetic benchmark and release tags remain unchanged.

## Method

The public [SIDD](https://abdokamel.github.io/sidd/) dataset and [SIDD-CC-DNG](https://huggingface.co/datasets/MhdMohammadi/SIDD-CC-DNG) mirror provide native DNG imagery. The source revision was pinned to `6d0169e354f11ce3d98c1ffa214f9acf9d373155`. The first calibration capture of instance 0008 was selected by sorted camera counter (10516), without pixel-based selection. A bounded archive-member transfer was verified by ZIP CRC and local SHA-256; the complete source archive was not independently hashed. Data is not redistributed here; obtain the exact source under the dataset's applicable terms.

The top-left 512 × 512 active-area Bayer crop is retained in its original orientation, with separate green phases. Direct TIFF decoding and LibRaw's native integer crop must agree exactly. ISO and exposure are read from actual DNG tags, cross-checked using ExifRead; LibRaw ISO zero is recorded as unavailable. Four optional stage-2 gain maps were identified but deliberately not applied because this experiment concerns native digital numbers, not spatially corrected irradiance. The initial strict opcode guard blocked the sample; the revised guard accepts only Stage-2 GainMap records and verifies native decode agreement. No resizing, white balance, demosaicing, clipping or radiance claim.

For each Bayer phase, normalize in float64 as `(DN - black)/(white - black)` and convert to float32. Independent phasewise arithmetic, finite output and exact integer round-trip are required. The accepted run used black 0 and white 1023 on each phase.

## Measured results

| Measure | Result |
|---|---:|
| Camera | Samsung SM-G925I (Galaxy S6 Edge) |
| ISO / exposure | 100 / 1/100 s |
| CFA | GRBG |
| Validated crop pixels | 262,144 |
| Direct decoder agreement | exact |
| Integer round-trip | exact |
| Float32 maximum absolute rounding error | 2.965666101584219e-8 |
| Normalized minimum / maximum | 0.006842619739472866 / 0.8983381986618042 |
| Below-black / at-black / at-or-above-white pixels | 0 / 0 / 0 |

Detailed aggregate phase statistics are in [PHY_VAL_01C_02R01_results.json](PHY_VAL_01C_02R01_results.json). These values were measured in the accepted Kaggle CPU execution. The publication adapter retains that run's metadata, phase and normalization arithmetic, with only explicit-source CLI and output/provenance adaptations; the public CLI itself has not been rerun on Kaggle. No private notebook identifiers, credentials, raw images, arrays, checkpoints, or model weights are published.

## Reproduce

Use Python with the recorded packages (see PHY_VAL_01C_requirements.txt). Obtain the precise first capture from the pinned public mirror, `data/train/0008_DNG.zip`, member `0008_DNG/0008_DSC_10516.DNG`, and verify its SHA-256: `046fa3dce0bc8f7872abcb66739991c4bb4e249f2d4ab584f0a5b892449d6c8f`. Do not use Python -O.

```shell
python native_raw_normalization.py path/to/0008_DSC_10516.DNG
```

The script validates the known capture's identity, rejects unresolved metadata or data transformations, and emits aggregate JSON only. It performs no downloads. The earlier source and archive manifests remain in private evidence.

## Scope and next step

The approved ISO-100 pilot uses two calibration scenes, each with disjoint 20-frame observations and 20-frame reference groups, then freezes noise parameters before accessing two held-out scenes. At this checkpoint only one calibration capture has passed normalization. No validation scenes, AHDS reserved independent test or optimizer updates were accessed/performed. The embedded DNG NoiseProfile is recorded but not an AHDS fit. The 5 ms CPU latency target remains unmet, and complete physical noise, robustness and embedded evidence remain pending.

The milestone is aligned with physically grounded sensor modelling; it does not establish affiliation, endorsement, or complete novelty relative to the literature.
