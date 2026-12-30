# APSV-01D-01 / E01 — Online observability estimator

**Status:** IMPLEMENTED AND UNIT-TESTED; controlled ablation NOT started.  
**Research branch:** `research/apsv-01a-active-physical-self-verification`  
**Implementation commit:** `82fe725b5e28dc64e07e7bcf1585c3823876ae98`  
**Test commit:** `52102ec7aecfbe04d04e8ef5624ebce3ee569daa`

## Scope

This substage implements only the online, observation-only observability estimator required by APSV-01D-01. It does not implement the four-arm harness, change M5 S0–S4, rerun the M5 baseline, run the R17/R18/R20 ablation, train M6, or access the reserved independent partition.

## Implementation

Added `src/ahds/module4_anomaly_detection/online_observability_estimator.py` and `tests/test_apsv_online_observability.py`.

The estimator consumes only the permitted M5 sensor-view fields:

- `normalized_output`
- `saturated`
- `adc_clipped`

It also consumes the applied `SensorConfig`. It does not read latent `expected_electrons` / `electrons` tensors, clean-scene ground truth, counterfactual captures, scenario labels, or the APSV-01C `PixelObservabilityAnalyzer`.

The radiance-like proxy is inverted from the observed quantized output:

\[
\hat L = \frac{Y F}{g t k}, \qquad \hat\mu = \hat L t k
\]

where `Y` is normalized output, `F` is full-well capacity, `g` is gain, `t` is exposure, and `k` is the M2 conversion factor. This is explicitly a proxy, not calibrated radiance.

The estimator computes model-based SNR, Gaussian-tail clipping-risk approximation, relative quantization uncertainty, SNR deficit, valid coverage, and reliable / recoverable / unobservable fractions. Worst-channel quality is used per pixel so a weak RGB channel is not hidden by the other channels.

Pixels with full-well saturation, ADC clipping, top-code observations, or signal below `max(9 electrons, 3 × read noise)` are marked `INDETERMINATE`; their latent signal is not imputed. The exploratory cutoffs remain uncalibrated and are not an attack or trust score.

## Verification

- **12/12 targeted unit tests passed.**
- Python compile check passed.
- Tests exercised the exact committed online-estimator source and exact current-branch M2 sensor-simulator source; local Git blob hashes matched the GitHub blob hashes.
- The test suite includes a full-well saturation case where gain is below one and normalized output remains below the ADC top code, ensuring the explicit saturation flag is respected.
- A guarded mapping test confirms the estimator does not access latent simulator fields or evaluation-only scene fields.

## Evidence boundary

The tests use small synthetic sensor fixtures only. They are software unit tests, not an APSV/M5 scientific trial. No clean-only non-inferiority or recovery limit has been frozen, no A0 parity run has been performed, and no one-seed smoke test or paired three-seed ablation has been executed.

## Next substage

Implement the additive `APSVRobustnessHarness` and A0 parity test against archived M5 S4. Keep the offline APSV-01C analyzer evaluation-only. Then audit the controller information boundary and freeze clean-only non-inferiority / recovery-smoothness limits before any disturbance smoke test.
