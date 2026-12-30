# AHDS Active Physical Self-Verification (APSV)

**Phase:** APSV-01 | **Task:** APSV-01A — Exposure-probe consistency foundation  
**Status:** Initial implementation and bounded synthetic sanity sweep complete; research validation remains open.  
**Baseline:** `main` at `f4cb7d470e07cdb199f66bde175b78b06bcfd398`  
**Working branch:** `research/apsv-01-active-physical-self-verification`

## Research intent

APSV tests whether an imaging sensor can deliberately perturb an acquisition parameter and check whether the resulting measurements agree with a stated sensor-physics model. This is a measurement-consistency test in the M3/M4 loop, not a brightness threshold or an attack-intent classifier. Its scientific novelty remains a hypothesis; a literature comparison against active perception, exposure bracketing, camera response calibration and optical disturbance detection is still required.

The first probe changes exposure time while holding gain, ADC bit depth, full-well capacity, read-noise parameter and electron conversion factor fixed.

## Existing M2/M5 audit

The frozen M2 simulator already implements exposure-dependent expected photoelectrons, Poisson shot noise, Gaussian read noise, full-well clipping, gain, ADC quantization and seeded noise. APSV-01A reuses M2 unchanged; it does not duplicate those mechanisms.

The existing M5 probed-exposure controller tests exposure recovery/safety. APSV instead compares an ordinary reference capture with a deliberately exposure-perturbed capture and calculates a physics-normalized response residual. These are separate control objectives.

M2 remains a simplified, uncalibrated linear-RGB model. Device-calibrated conversion gain, dark current, CFA/spectral response, fixed-pattern/correlated noise, rolling shutter, temperature effects and physical camera response are not established. The prior 80-DNG calibration assessment was inconclusive; model parameters must not be described as measured sensor characteristics.

## Falsifiable hypotheses

- **H1 — Stationary response:** With a static optical field, fixed gain and two unsaturated captures, estimated photoelectron response scales approximately with the exposure ratio within modeled shot/read/quantization uncertainty.
- **H2 — Temporal mismatch:** A sufficiently strong time-varying optical field can violate that prediction and produce a high standardized residual.
- **H3 — Observability gate:** Clipped or read-noise-dominated measurements return INDETERMINATE, not a forced consistency decision.
- **H4 — Non-specificity:** Scene motion, natural flicker and other temporal changes can also violate the model. INCONSISTENT means model mismatch, not attack or malicious intent.
- **H5 — Steady-source non-identifiability:** A steady localized optical source can obey the same exposure-scaling law as natural illumination; this probe alone cannot distinguish them.

## Probe model

M3 proposes a bounded 20% exposure reduction by default (10 ms to 8 ms in the initial sweep), preserving all other SensorConfig parameters. The prior frame is the reference; the next capture uses the probe configuration. The plan retains the exact reference configuration for restoration.

Let r = t_probe / t_reference. The current simulator's normalized ADC value y is inverted to an estimated electron count:

\\[
\\hat n = y\\,\\frac{F}{g}
\\]

where F is full-well capacity and g is fixed gain. The predicted probe response is r times the reference estimate. The residual is:

\\[
\\epsilon = \\hat n_p-r\\hat n_r.
\\]

For independent captures under a stationary photon field, the initial approximate residual variance is:

\\[
V=(r+r^2)\\hat n_r+(1+r^2)(\\sigma_r^2+\\Delta_e^2/12),\\quad z=\\epsilon/\\sqrt{\\max(V,\\varepsilon)}
\\]

where sigma_r is configured read-noise standard deviation and Delta_e = F/(g(2^b-1)) is the ADC step in electron units. This is an approximate standardized residual, not a calibrated probability. The detector uses observed ADC output and clipping masks; it does not read M2's latent expected_electrons or electrons tensors.

Pixels are excluded if saturated/full-scale in either capture, below the signal floor, or outside an optional ROI. Initial engineering thresholds (not calibrated): z threshold 4.0; maximum violation fraction 0.02; minimum valid fraction 0.05; minimum 32 valid pixels; signal floor at least 9 electrons and three read-noise standard deviations.

- **CONSISTENT:** sufficient valid pixels and violation fraction at or below 2%.
- **INCONSISTENT:** sufficient valid pixels and violation fraction above 2%.
- **INDETERMINATE:** insufficient valid, unsaturated, above-noise pixels.

No status means attack detected.

## APSV-01A implementation and evidence

New implementation paths:

- `src/ahds/module3_dynamic_sensing/active_probe.py`
- `src/ahds/module4_anomaly_detection/probe_consistency_detector.py`
- `tests/test_apsv_active_probe.py`
- `experiments/apsv_01/run_seeded_probe_sweep.py`
- `results/apsv_01/APSV-01A_seed_sweep_raw.csv.gz`
- `results/apsv_01/APSV-01A_seed_sweep_summary.csv`
- `docs/research/apsv-01/` specification, register, decisions and checksum manifest

Targeted test command: `PYTHONPATH=src pytest -q tests/test_apsv_active_probe.py` — **12 passed** on Python 3.13.5, PyTorch 2.10.0+cpu and pytest 9.0.2. This used a scratch workspace with an exact copy of the current M2 simulator. It is not a run of the full historical repository suite; the previous 208-test result was not rerun.

Seed sweep command:

```bash
PYTHONPATH=src python experiments/apsv_01/run_seeded_probe_sweep.py --seeds 100 --size 64
```

The sweep uses 64×64 RGB, 10 ms reference / 8 ms probe, gain 1, 12-bit ADC, full-well 10,000 electrons, read noise 3 electrons and 100 paired noise-seed draws per scenario (400 raw records).

| Scenario | CONSISTENT | INCONSISTENT | INDETERMINATE | Mean violation fraction |
|---|---:|---:|---:|---:|
| Static clean | 100/100 | 0/100 | 0/100 | 0.000369 |
| Steady localized illumination | 100/100 | 0/100 | 0/100 | 0.000398 |
| Modulated localized illumination | 0/100 | 100/100 | 0/100 | 0.142751 |
| Global illumination-flicker confounder | 0/100 | 100/100 | 0/100 | 0.995317 |

The probe preserved consistency for static and steady localized illumination, and flagged the deliberately modulated source. It also flagged global flicker in every pair. That is a known confounder, not a detector success. A steady laser-like source following the same photon/exposure law is not identifiable from this probe alone.

This is a bounded synthetic sanity check, not a comprehensive benchmark. It uses constructed scenes, no motion, one sensor configuration and uncalibrated thresholds. It does not establish physical camera validation, calibrated noise behavior, arbitrary-scene robustness, attack attribution or generalization.

## Acceptance and next gates

APSV-01A is accepted only as an initial software implementation and bounded synthetic sanity check. The implementation schedules a bounded exposure-only probe, preserves restore settings, calculates an approximate residual from observed quantized measurements, excludes unobservable pixels, and returns consistency/inconsistency/indeterminacy without an attack label.

Next:

1. **APSV-01B:** A-B-A bracketing and confounder/identifiability tests for static sources, natural/local flicker, global illumination change, object/camera motion, texture, clipping and low SNR.
2. **APSV-01C:** per-pixel observability thresholds across permitted exposure/gain configurations.
3. **APSV-01D:** integrate evidence into M5 only after confounder handling; test clipping/SNR/MAE/recovery trade-offs.
4. **APSV-01E:** trust-aware M6 ablations, multiple seeds, development partition only; keep reserved independent data sealed.
5. Physical camera calibration and edge profiling remain separate follow-up milestones.

The frozen `v1.0.0-synthetic` release and `main` remain unchanged. APSV work is additive on its research branch.
