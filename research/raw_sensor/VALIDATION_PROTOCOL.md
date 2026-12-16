# PHY-VAL-01A — normalized RAW noise validation, v1

Status (2026-12-16): protocol and lightweight pilot prepared; no SIDD RAW acquisition, parameter fit or physical validation completed. This extension preserves the seven-module architecture, frozen synthetic benchmark and existing R0–R3 protocol. It does not authorize independent-test access.

## Source review and suitability

[Official SIDD](https://abdokamel.github.io/sidd/index.html) states MIT licensing, black-subtracted normalized [0,1] MAT RAW and accompanying DNG-derived metadata including black/saturation levels and NLF. Small supplies one pair per instance; Medium two; Full training instances offer repeated captures. Preserve the actual downloaded license/notice when acquiring data. Dataset licensing does not supply an AHDS software license.

The [CVPR 2018 paper](https://abdokamel.github.io/sidd/files/SIDD_CVPR_2018.pdf), §§3–4, describes single-channel mosaics, 150 successive captures with fixed camera settings, and an affine signal-dependent variance model. Its estimated ground truth is not an independently measured noiseless radiometric reference. Static indoor capture supports bounded noise characterization, not disturbance-control or moving-scene validation.

## Audit of frozen Module 2

`src/ahds/module2_sensor/sensor_simulator.py` accepts a nonnegative three-channel radiance-like tensor. It draws Poisson charge, adds Gaussian read noise, clips charge before gain, applies gain, clips normalized output, and rounds to ADC codes. Defaults are exposure 10 ms, scale 100 electrons/unit/ms, full well 10000 electrons, read SD 3 electrons, gain 1 and 12-bit quantization. These are simulator assumptions, not measured phone properties.

The source has no dark-current term, Bayer mosaic, spectral sensitivity, row/column correlated noise, PRNU/DSNU, temperature model, rolling shutter or optical PSF. Uniform exposure and independent samples limit its physical realism. The public dark-current capability claim is corrected without changing code. Primary integrated historical evaluation disabled noise; its results cannot validate this stochastic model.

## Locked bounded split

Only public training entries from the [official instance table](https://abdokamel.github.io/sidd/dataset.html) are eligible. The following split is fixed before any fitting. Validation here means held-out public training scenes for this pilot, never the SIDD benchmark or AHDS independent test.

| Role | Exact instance | ISO | Scene |
|---|---|---:|---|
| Calibration | 0008_001_S6_00100_00100_5500_N | 100 | 001 |
| Calibration | 0014_001_S6_03200_01250_3200_N | 3200 | 001 |
| Calibration | 0051_002_S6_00100_00060_5500_N | 100 | 002 |
| Validation | 0060_003_S6_00100_00100_4400_L | 100 | 003 |
| Validation | 0062_003_S6_03200_02500_4400_L | 3200 | 003 |

One camera and two ISO strata deliberately limit scope. Different exposure and illumination remain nuisance/domain-shift factors, recorded rather than absorbed into an electron-calibration claim. There are only two calibration scenes and one validation scene; no population generalization or cross-camera conclusion is possible. No silent replacement of unavailable instances: issue a new protocol version and split hash before acquiring substitutes. Use capture indices 1–20 and a top-left 512×512 mosaic crop at origin (0,0), fixed in advance. Too little intensity support means inconclusive, not permission to select better validation patches.

## Acquisition and metadata gate

Acquire only the listed instance metadata and necessary noisy/GT RAW archives, one instance at a time. Do not acquire sRGB or full-dataset bundles. URLs are recorded in `sidd_training_instances.json`. The initial metadata HEAD checks timed out or failed TLS verification; these are access failures from this environment, not proof that the dataset is permanently unavailable. No TLS bypass is permitted by this protocol.

Before each transfer require a valid TLS/source provenance route, published or HEAD-reported size and available space at least compressed bytes + estimated extraction bytes + 2 GiB reserve. Unknown size blocks acquisition. Local transfer budget is 2 GiB total, peak selected extraction 4 GiB; free space observed at preparation was approximately 12.26 GiB, not a future capacity guarantee. A single oversized archive goes to a free Kaggle CPU session only after its capacity is checked; no paid resources. Retain one selected MAT at a time where possible and crop before storing repeat stacks. Twenty float32 512² crops plus GT require approximately 21 MiB per instance; five instances about 105 MiB, excluding source archives and overhead. Limit analysis process memory to a 1 GiB operating budget; stop on allocation failure. No local PyTorch or training is needed.

For every source record SHA256, actual byte count, origin URL, license notice and capture identifier. Inspect MAT keys, dimensions, type and MATLAB/HDF5 axis ordering. Read CFA pattern, repeat dimensions, active area/crop, orientation, ISO, exposure time in seconds, black and white/saturation levels, and NLF per channel. Do not interpret exposure filename digits as seconds. Missing or ambiguous CFA/exposure/levels blocks physical interpretation and prepared-input admission. Record unavailable NLF explicitly as null; its comparator is then unavailable, not zero.

Accept a 2D undemosaiced normalized mosaic only. SIDD normalized MAT values must NOT have black level subtracted or white scaling applied again. For a future integer DNG adapter, normalization would be (DN−B)/(W−B) with phase-specific levels and documented clipping; that adapter is out of v1 scope. Distinguish clipping/white level from an ADC bit-depth claim. Read Bayer order from metadata, never assume RGGB for all devices. Preserve four phase planes (including separate greens), even crop origins and actual orientation. Do not white-balance, demosaic, gamma-correct or interpolate RAW noise samples. A manual metadata-review flag records a required human/scientific check, not automated verification of the camera metadata.

## Comparison and identifiability

Define normalized signal x, gain g, assumed full well F and read SD r. Away from clipping, frozen AHDS predicts approximately Var(Y|x)=(g/F)x+(gr/F)²+q²/12, q=1/(2^bits−1). The quantization approximation requires sufficiently distributed code phases and is unreliable at low signal. At defaults this is 10⁻⁴x+9×10⁻⁸+1/(12·4095²). Match expected output, not scene brightness: feed radiance-like input xF/(g·exposure·scale) in a future direct simulator check. Do not set g=ISO/100 without measured gain evidence.

The executable compares this frozen moment curve on native CFA phases as a scalar marginal proxy. It does not claim a Bayer implementation or bytewise equivalence to Torch RNG. A separately versioned NumPy stochastic audit may draw Poisson(xF/g), add N(0,r²), clip charge, multiply by g, clip and quantize; comparison against the original Torch source is deferred to an approved suitable environment. No calibrated coefficients replace frozen source.

Baselines: (1) untouched default AHDS moment prediction; (2) calibration-only constant-variance Gaussian; (3) calibration-only nonnegative affine variance ax+b, independently by ISO and CFA phase; (4) device NLF where units/channel mapping are verified. Variant name is `normalized-affine-v1`; its parameters are signal-domain coefficients, not estimates of F, electron conversion gain or ADC bits. Report NLF provenance; manufacturer metadata is a reference comparator, not ground truth. Baselines share signal support and metrics.

## Estimation and diagnostics

Primary observation is per-pixel temporal sample variance across 20 captures (ddof=1), then aggregation into fixed 32×32 phase-plane tiles and nine reference-intensity bins [0.05,0.15), …, [0.85,0.95). Require 64 pixels per tile/bin and at least five occupied bins per ISO/phase. Use reference-only masks; masking by noisy values would truncate tails. Check clipping among included samples separately. The primary mask cannot guarantee absence of high-noise clipping.

Use disjoint-scene calibration to fit a nonnegative affine law to equally weighted occupied bin means; the constant baseline is the mean of those means. Lock the model, source and calibration-summary hashes before opening validation arrays. Repeated captures estimate temporal noise without interpreting texture as noise. Pair differences (Y[t+1]−Y[t])/sqrt(2) provide a cross-check only under fixed alignment, stable illumination and independent noise. They do not estimate fixed-pattern noise. Ground-truth residual variance includes reference error and covariance; do not blindly subtract variance/150 because SIDD reference construction and capture dependence matter.

Report signal-bin variance ratios; absolute and signed residual bias; mean absolute log variance ratio (MALVR); pair/temporal variance ratio; clipping fractions; spatial same-phase neighbor and temporal lag correlations; residual skew, fourth moment and tail fraction. Mean GT bias and temporal SD are executable; full bias confidence intervals, stationarity plots, spectral/row-band diagnostics and distributional comparison are review extensions before any final acceptance. Correlations in v1 include boundary samples and are diagnostic rather than acceptance statistics. Residuals centered by their own 20-frame mean have finite-sample dependence; lag-one correlation has a negative centering bias and standardized moments are not calibrated Gaussian goodness-of-fit tests.

Primary MALVR gives each tile equal weight within an instance/phase. Report every ISO/phase separately; never weight significance by millions of pixels. Use 1000 seeded whole-tile bootstrap resamples for conditional spatial uncertainty. Add a temporal block bootstrap (blocks of 5 captures), 16/32/64-pixel tile sensitivity, and paired model-difference intervals before adjudication. These additional checks are specified but not implemented in v1. With one validation scene, a scene bootstrap cannot justify a population CI; report the scene limitation explicitly. Uncertainty in a per-pixel variance with 20 independent Gaussian frames is substantial (relative SD approximately sqrt(2/19)); spatial correlation further limits precision.

## Preregistered provisional decision rules

These are engineering pilot margins, not universal sensor laws, and have not been tuned to SIDD observations. Metadata, alignment, support, provenance and stationarity gates must all pass. Primary-bin clipping must be <0.1%; adjacent-pair/temporal variance ratio must be 0.8–1.2. Review fixed-pattern/misalignment and drift before fitting; a temporal frame-mean range above 0.25 times median temporal SD triggers an inconclusive stationarity review rather than ad hoc correction.

For approximate marginal-noise adequacy require, in EACH held-out ISO/phase: median predicted/measured variance in [0.8,1.25], at least 80% of eligible cells in that interval, and upper conditional 95% MALVR bound ≤log(1.25). For advancement of the empirical variant also require ≥20% MALVR reduction against both frozen AHDS and constant baseline with a paired upper 95% interval on the difference below zero. Zero comparator error precludes a relative-improvement claim. Missing diagnostics or paired/temporal uncertainty means inconclusive. Device NLF is contextual, not a mandatory improvement target. Failure is reportable evidence; no retuning on validation. The executable intentionally does not emit scientific PASS.

Even a pass establishes only this bounded normalized marginal-noise approximation. It cannot establish absolute radiometric calibration, full-well capacity, conversion gain, actual ADC resolution, hardware defense, noise-aware closed-loop benefit, or independent perception accuracy. Absolute calibration requires controlled illumination/flat fields, dark frames, exposure/gain sweeps, sensor linearity/temperature characterization and a separately justified photon-transfer/radiometric measurement procedure.

## Execution boundary

See `PILOT_INSTRUCTIONS.md`. Calibration and validation execution is proposed, not performed. Current executed checks use generated data only. No AHDS reserved samples, R0–R3 training, model selection or checkpoint modification occurs. New sources, protocol, results and hashes use a new immutable-by-policy version directory. SHA256 plus verified archive readback detects later changes; read-only filesystem attributes are not hardware immutability.
