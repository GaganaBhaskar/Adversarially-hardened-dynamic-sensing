# APSV-01B — A-B-A temporal bracketing and confounder study

**Study status:** Completed exploratory synthetic study  
**Implementation:** `src/ahds/module4_anomaly_detection/aba_probe_analyzer.py`  
**Runner:** `experiments/apsv_01/run_aba_confounder_study.py`  
**Baseline:** APSV-01A research branch; frozen `main` and `v1.0.0-synthetic` unchanged

## Question

Does bracketing a reduced-exposure B probe with normal-exposure A captures reduce false model-mismatch reports caused by approximately linear temporal illumination drift, and which temporal or spatial confounders remain?

This is a controlled, exploratory simulation study. It was not preregistered before execution, and its engineering thresholds are not calibrated sensor parameters.

## Capture sequence

The sequence is A-before / B-probe / A-after:

| Capture | Exposure | Simulated interval | Temporal center |
|---|---:|---:|---:|
| A-before | 10 ms | [0, 10] ms | 5 ms |
| B-probe | 8 ms | [10, 18] ms | 14 ms |
| A-after | 10 ms | [18, 28] ms | 23 ms |

The centers are equally spaced. B therefore uses the midpoint interpolation of A-before and A-after (`alpha = 0.5`). The B capture reduces exposure by 20%; gain and all other sensor parameters are fixed. The A configuration is restored for the final capture.

For time-varying scenes, the runner averages 24 equally spaced midpoint samples within each exposure window and supplies the average radiance frame to the unchanged M2 simulator. This approximates integrated photon flux under a global-shutter, per-pixel irradiance model. It does not model rolling shutter, temporal correlations, exposure timing jitter, or detailed sensor response to high-frequency modulation.

## Sensor and detector settings

- M2: existing `SensorConfig` and `simulate_sensor`; no M2 source changes.
- Exposure: A = 10 ms; B = 8 ms.
- Gain: 1.0.
- Conversion factor: 100 electrons per input unit per millisecond.
- Full well: 10,000 electrons.
- Read noise: 3 electrons RMS.
- ADC: 12 bits.
- Frame size: 64 × 64 RGB.
- Noise: independent seeded shot/read noise for each of the three captures.
- Repetitions: 100 independent seed triplets per scenario; 13 scenarios; 1,300 raw records.

The analyzer uses only observed normalized ADC measurements and clipping masks. It does not read M2's latent `expected_electrons` or `electrons` tensors. The electron estimate is `n_hat = y * full_well / gain`.

The interpolated probe prediction is:

\[
\hat n_{B,\mathrm{pred}} = r[(1-\alpha)\hat n_{A1} + \alpha\hat n_{A2}],
\quad r = T_{B,\mathrm{exp}}/T_{A,\mathrm{exp}}.
\]

The residual is the observed B estimate minus this prediction. Its approximate variance combines B shot/read/quantization variance and the interpolated A1/A2 variances:

\[
V_B = V_{B,\mathrm{obs}} + r^2[(1-\alpha)^2V_{A1} + \alpha^2V_{A2}].
\]

The standardized residual is an engineering statistic, not a calibrated probability. Pixels clipped or full-scale in any capture, below the signal floor, or outside an optional ROI are excluded. Thresholds are inherited in spirit from APSV-01A: |z| ≥ 4, maximum violation fraction 2%, minimum valid fraction 5%, minimum 32 valid pixels, and signal floor at least 9 electrons and three read-noise standard deviations.

The analyzer separately reports A-before/A-after temporal drift fraction. This is a diagnostic, not an attack label. Pairwise A1-B and A2-B results are produced by the APSV-01A two-frame detector for comparison.

## Synthetic conditions

1. `static_clean`: stationary uniform scene.
2. `static_texture`: stationary deterministic textured scene.
3. `steady_localized_source`: stationary Gaussian localized bright source.
4. `gradual_global_drift`: global irradiance ramps linearly from 0.4× to 1.6× across the 28 ms sequence.
5. `gradual_localized_flicker`: localized Gaussian-source amplitude changes linearly over time.
6. `global_flicker_peak_at_probe`: 50 Hz global sinusoidal illumination with a peak centered on B.
7. `localized_flicker_peak_at_probe`: 50 Hz localized sinusoidal illumination with a peak centered on B.
8. `object_motion`: a bright square translates through the field during the three exposure windows.
9. `camera_motion`: a textured field undergoes circular horizontal translation during the three windows (a simplified motion stressor).
10. `transient_localized_pulse`: a Gaussian temporal pulse centered on B.
11. `clipped_highlight`: a central 25% region exceeds full-well/ADC limits; the rest remains observable.
12. `low_snr`: irradiance is below the configured signal floor.
13. `fully_saturated`: the complete frame exceeds the sensor full-well limit.

These are constructed controls, not measured environmental or attack distributions. In particular, the global and localized flicker phase is deliberately aligned with B to test a non-linear temporal confounder.

## Reproduction

From the repository root:

```bash
PYTHONPATH=src python experiments/apsv_01/run_aba_confounder_study.py \
  --seeds 100 --size 64 --temporal-samples 24 --torch-threads 1

PYTHONPATH=src pytest -q tests/test_apsv_active_probe.py tests/test_apsv_aba_analysis.py tests/test_apsv_real_raw_proxy.py
```

The runner writes a deterministic gzip CSV of raw seed-level records and a scenario summary under `results/apsv_01b/`. Two independent 100-seed runs in the validation environment produced byte-identical raw and summary files.

## Scope limits

- Synthetic M2 only; no physical camera or calibrated sensor parameters.
- One sensor configuration, one frame size, one exposure ratio, one interpolation position, and one set of thresholds.
- The temporal model is a simplified exposure-averaged irradiance input; no rolling shutter, motion blur optics, CFA, temperature, fixed-pattern noise, or temporal readout effects.
- A-B-A interpolation assumes that per-pixel irradiance evolves approximately linearly between the A capture centers. Non-linear flicker and transient changes violate this assumption.
- Spatial object/camera motion is not compensated by registration or optical flow.
- A steady localized optical source follows the same exposure-scaling law as a steady natural source and remains non-identifiable from this probe alone.
- `INCONSISTENT` is model mismatch, not attack detection or malicious-intent attribution.
- The results do not authorize M5 integration or trust-map use.
