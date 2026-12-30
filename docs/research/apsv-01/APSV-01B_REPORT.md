# APSV-01B — Results and interpretation

**Status:** Exploratory synthetic study complete; physical and generalization validation remain open.  
**Run:** 100 independent seed triplets × 13 scenarios = 1,300 records.  
**Environment:** Python 3.13.5, PyTorch 2.10.0+cpu, pytest 9.0.2; one CPU thread for the sweep.

## Main result

A-B-A temporal interpolation compensated for the deliberately linear global illumination ramp in all 100 seed triplets: both two-frame comparisons (A1-B and A2-B) were INCONSISTENT in 100/100 pairs, while the bracketed A-B-A analysis was CONSISTENT in 100/100. The mean A1/A2 drift fraction was 1.0, while the mean bracketed violation fraction was 0.000291.

This is evidence that temporal bracketing can reduce one specific confounder under the modeled linear-drift assumption. It does not establish general robustness.

## Scenario outcomes

`INCONSISTENT` counts refer to model mismatch, not attacks. Violation and drift fractions are means across 100 seeds.

| Scenario | A1-B inconsistent | A2-B inconsistent | A-B-A result | Mean A-B-A violation | Mean A1-A2 drift | Mean valid fraction |
|---|---:|---:|---|---:|---:|---:|
| Static clean | 0/100 | 0/100 | 100 consistent | 0.000291 | 0.000212 | 1.000 |
| Static texture | 0/100 | 0/100 | 100 consistent | 0.000278 | 0.000181 | 1.000 |
| Steady localized source | 0/100 | 0/100 | 100 consistent | 0.000273 | 0.000212 | 1.000 |
| Gradual global drift | 100/100 | 100/100 | 100 consistent | 0.000291 | 1.000000 | 1.000 |
| Gradual localized flicker | 0/100 | 0/100 | 100 consistent | 0.000234 | 0.010955 | 1.000 |
| Global flicker peak at B | 100/100 | 100/100 | 100 inconsistent | 1.000000 | 0.000200 | 1.000 |
| Localized flicker peak at B | 100/100 | 100/100 | 100 inconsistent | 0.041318 | 0.000203 | 1.000 |
| Object motion | 100/100 | 100/100 | 100 inconsistent | 0.105889 | 0.118577 | 1.000 |
| Camera motion | 100/100 | 100/100 | 100 inconsistent | 0.074048 | 0.082087 | 1.000 |
| Transient localized pulse | 100/100 | 100/100 | 100 inconsistent | 0.109163 | 0.000227 | 1.000 |
| Clipped highlight | 0/100 | 0/100 | 100 consistent on valid pixels | 0.000257 | 0.000186 | 0.750 |
| Low SNR | 0/100 | 0/100 | 100 indeterminate | 0.000000 | 0.000000 | 0.000 |
| Fully saturated | 0/100 | 0/100 | 100 indeterminate | 0.000000 | 0.000000 | 0.000 |

## Interpretation

1. **Linear temporal drift:** A-B-A interpolation recovered the midpoint response for the chosen linear global ramp, even though each two-frame comparison reported mismatch. This is the intended positive result for the bracketing hypothesis.
2. **Non-linear temporal changes:** Global and localized 50 Hz flicker and the transient pulse remained inconsistent when their temporal peak was aligned with B. A-B-A cannot infer whether such a change is natural or adversarial.
3. **Spatial motion:** Object and camera motion remained inconsistent. The current method performs no registration or optical-flow compensation; bracketing is not a motion solution.
4. **Observability:** The clipped highlight excluded 25% of pixels while the remaining 75% supported a consistent result. Low-SNR and fully saturated scenes were INDETERMINATE, not forced into a consistency decision.
5. **Identifiability:** A steady localized bright source was CONSISTENT in all 100 pairs. This remains a fundamental limitation of exposure-scaling verification alone.

## Real-RAW-derived texture-proxy extension (80 captures)

To check whether the synthetic findings persist across real image structure, the study was extended to all **80 previously accepted DNG-derived calibration observations** (two sequences, 40 each). All 80 normalized Bayer crops were loaded from the private archived outputs. The normalized, native-DN and Bayer-phase arrays were rechecked against their per-frame SHA256 manifests: 240 array-payload hash checks passed, with 80 unique source-DNG identities. Source hashes and image payloads were not published. No validation-scene captures or reserved independent test data were accessed.

Each 512×512 normalized Bayer mosaic was 4×4 area-averaged to a 128×128 monochrome intensity/texture proxy, then repeated over three channels for the existing RGB M2 interface. This is not demosaiced RGB or calibrated radiance. The source captures are single-exposure DNGs, not an HDR bracket. Their two metadata exposure groups are 1/100 s and nominal 1/60 s (the latter stored as 8333333/500000000 s). The original RAW calibration remains inconclusive.

Six controlled synthetic conditions were applied to each of the 80 proxies, one deterministic seed per image/condition (480 records total):

| Real-RAW proxy condition | A1-B inconsistent | A2-B inconsistent | A-B-A outcome | Mean A-B-A violation | Mean valid fraction |
|---|---:|---:|---|---:|---:|
| Stationary real-RAW proxy | 0/80 | 0/80 | 80 consistent | 0.000241 | 1.000 |
| Linear global drift | 80/80 | 80/80 | 80 consistent | 0.000211 | 1.000 |
| Global flicker peak at B | 80/80 | 80/80 | 80 inconsistent | 0.999087 | 1.000 |
| Steady localized source | 0/80 | 0/80 | 80 consistent | 0.000245 | 1.000 |
| Transient localized pulse | 80/80 | 80/80 | 80 inconsistent | 0.041635 | 1.000 |
| Bright clipping stress | 0/80 | 0/80 | 80 consistent on valid pixels | 0.000212 | 0.413 |

For the bright-clipping condition, mean A-capture saturation was 55.32%, mean B-capture saturation was 3.03%, and approximately 41.28% of pixels remained valid across all three captures on average. The remaining pixels supported a consistent exposure-scaling result. This is a deliberately scaled synthetic clipping stress, not a measured camera exposure or a natural HDR result.

The extension supports a limited statement: across 80 distinct real-RAW-derived texture proxies, the A-B-A implementation preserved the synthetic study's linear-drift behavior, remained sensitive to probe-time global/localized changes, and correctly excluded much of the clipped region. It does not establish that the model is calibrated for the camera, that the camera performed an A-B-A probe, or that a physical optical attack was detected.

## Verification

- APSV-01B synthetic tests: 13 passed.
- APSV-01B real-RAW proxy tests: 6 passed.
- APSV-01A targeted tests rerun alongside them in the isolated scratch workspace: 12 passed.
- Combined targeted result: **31 passed**.
- `py_compile` completed without errors for the new analyzer, both runners and both new test modules.
- Two independent 100-seed runs produced byte-identical compressed raw data and summary CSVs.
- Raw artifact: 1,300 seed-level rows in `results/apsv_01b/APSV-01B_aba_seed_sweep_raw.csv.gz`.
- Summary: `results/apsv_01b/APSV-01B_aba_seed_sweep_summary.csv`.
- Real-RAW proxy raw results: 480 records in `results/apsv_01b/APSV-01B_realraw_proxy_raw.csv.gz`.
- Real-RAW proxy summary and integrity audit: `APSV-01B_realraw_proxy_summary.csv` and `APSV-01B_realraw_proxy_input_audit.json`.
- Two independent real-RAW proxy runs produced byte-identical raw, summary and audit outputs.

The targeted tests ran in an isolated scratch workspace with the M2 and APSV-01A components copied from the research branch. The real-RAW-derived proxy runner also re-read all 80 normalized crops and verified their three per-frame array hashes. The complete historical repository test suite was not rerun. No physical-camera validation, calibrated sensor characterization, independent test evaluation, embedded profiling, or M5 integration was performed.

## Decision and next gate

APSV-01B is accepted as an exploratory software/simulation study demonstrating linear-drift compensation and exposing non-linear and motion confounders. It is **not** accepted as an attack detector. Do not integrate this output into M5 yet.

Next gate: APSV-01C — quantify per-pixel observability across permitted exposure/gain settings, using the real-RAW proxies only as texture inputs and keeping clipping, low-SNR and model uncertainty explicit. The current thresholds must remain labeled uncalibrated. Independent evaluation remains sealed.
