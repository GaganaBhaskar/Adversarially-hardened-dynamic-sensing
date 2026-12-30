# APSV-01C — Results and interpretation

**Status:** `EXPLORATORY_OBSERVABILITY_ENVELOPE_COMPLETE`  
**Scope:** Synthetic M2 analysis plus real-RAW-derived texture-proxy replay.  
**Decision:** Accept as an observability-envelope study only; do not yet integrate its output into M5 or M6.  
**Execution environment:** Python 3.13.5, PyTorch 2.10.0+cpu, NumPy 2.3.5.

## Work completed

- Implemented a vectorized per-pixel observability analyzer without changing M2, M3, M4's existing probe detector, M5 or M6.
- Evaluated 40 exposure/gain settings across six synthetic scenes and five one-factor sensor-parameter sensitivity strata: 1,200 configuration rows and 30 reachability rows.
- Replayed the analysis across 80 previously accepted DNG-derived texture proxies, split into two separate 40-frame acquisition groups and four synthetic intensity-scale strata: 320 configuration rows and 8 reachability rows.
- Rechecked 240 per-frame array SHA256 values and verified 80 unique source-DNG identities and 80 unique camera counters in memory. No source hashes or image identifiers were published.
- Compared the analytic SNR/clipping approximations with 15 Monte Carlo cases from the unchanged M2 simulator, with 100,000 samples per channel per case.
- Ran the combined targeted APSV-01A, APSV-01B and APSV-01C tests: **40 passed**.
- Repeated the complete APSV-01C sweep independently. All 11 output artifacts were byte-identical across the two runs: seven aggregate/public files and four private per-image/tensor files. Per-file digests are preserved in `APSV-01C_REPEATABILITY_AUDIT.json`.

## Synthetic reachability — nominal M2 assumptions

Percentages below are pixel fractions in the best-class envelope across all 40 allowed configurations. They are not the performance of one deployable global setting.

| Synthetic scene | RELIABLE reachable | RECOVERABLE only | UNOBSERVABLE across grid |
|---|---:|---:|---:|
| Uniform dark | 0.00% | 0.00% | 100.00% |
| Dark gradient | 0.00% | 75.00% | 25.00% |
| Midtone texture | 96.39% | 3.61% | 0.00% |
| Mixed dynamic range | 37.50% | 12.50% | 50.00% |
| Highlight stress | 75.00% | 0.00% | 25.00% |
| Uniform bright | 100.00% | 0.00% | 0.00% |

The mixed dynamic-range result is the central control finding: under the assumed sensor model, half of the pixels cannot meet even the moderate criteria at any allowed global exposure/gain setting. A single global configuration cannot remove the dark-end and highlight-end limits simultaneously. The per-configuration table is retained so that the oracle reachability envelope is not mistaken for a realizable per-pixel controller.

## Real-RAW-derived proxy reachability

Each value is the mean per-image pixel fraction across 40 images in the named sequence. The sequences are not pooled because their source captures have different exposure metadata. Scale multipliers are synthetic stress factors, not physical brightness or radiance values.

| Sequence / proxy scale | RELIABLE reachable | RECOVERABLE only | UNOBSERVABLE across grid |
|---|---:|---:|---:|
| Sequence 1, 0.01× | 0.00% | 14.81% | 85.19% |
| Sequence 1, 0.1× | 89.79% | 9.98% | 0.22% |
| Sequence 1, 1× | 99.87% | 0.13% | 0.00% |
| Sequence 1, 300× bright stress | 3.17% | 0.29% | 96.55% |
| Sequence 2, 0.01× | 0.00% | 1.09% | 98.91% |
| Sequence 2, 0.1× | 64.52% | 35.48% | 0.00% |
| Sequence 2, 1× | 100.00% | 0.00% | 0.00% |
| Sequence 2, 300× bright stress | 29.51% | 0.31% | 70.19% |

These results show that the envelope responds to both low-signal and high-clipping stress on real-image-derived texture structure. They do not establish camera radiometry, a calibrated sensor response, or physical HDR performance. The proxies are normalized Bayer mosaics, not demosaiced RGB or calibrated radiance.

## Monte Carlo validation

- Maximum relative error between predicted and empirical ADC SNR: **0.4483%**.
- Maximum absolute error between predicted and empirical clipping probability: **0.003391** (0.3391 percentage points).
- The largest clipping-probability error occurred near the 50% clipping point at gain 2. The remaining cases were also close to their M2 empirical frequencies.

This validates the approximation against the current M2 simulator under the sampled conditions. It does not validate the simulator's assumptions against the physical camera. The Gaussian approximation to Poisson-plus-read noise remains an approximation.

## Private raw numerical and tensor preservation

The public repository contains only aggregate tables and audit metadata. The runner writes private files under `results/apsv_01c/private/`, which is protected by a `.gitignore` rule to prevent accidental publication. The complete per-image numerical outputs and derived categorical maps are retained in the private Library evidence bundle at `/Embedded project/APSV-01C_EVIDENCE_v3.zip`:

- 12,800 per-image/per-scale/per-configuration metric rows (80 proxies × 4 scale strata × 40 configurations).
- 320 per-image/per-scale reachability rows (80 proxies × 4 scale strata).
- 320 real-proxy pixel-map bundles; each contains the 40 per-configuration class maps and one reachable-class map (640 arrays total).
- 30 synthetic pixel-map bundles; each contains the 40 per-configuration class maps and one reachable-class map (60 arrays total).
- Monte Carlo seed values are now recorded in the public case-level CSV.

The private rows use only sequence name and within-sequence anonymous frame ordinal. They do not include source-DNG IDs, source hashes, camera counters, raw DNG payloads or the original image arrays. Continuous per-pixel SNR/clipping maps are not archived; the class maps and per-image scalar summaries are retained, and the analyzer can regenerate continuous maps from the preserved inputs and assumptions.

## Interpretation and limits

1. **Observability is scene- and setting-dependent.** Dark regions may remain below the SNR floor; bright regions may exceed the ADC/full-well range. Mixed scenes can contain both at once.
2. **Gain is a trade-off in the current M2 model.** Increasing gain reduces the electron-domain quantization step but lowers the ADC clipping threshold. With the current 12-bit ADC assumptions, shot/read noise and clipping dominate the tested observability bands; the quantization term remains included in the calculation.
3. **The reachability map is an oracle upper bound.** It uses the supplied M1 scene proxy. It is not yet an estimate obtainable from a live sensor capture, and per-pixel optimal settings cannot be applied independently when the sensor uses a global exposure/gain setting.
4. **Thresholds are not calibrated.** The SNR and clipping cutoffs are exploratory engineering choices. No device-specific noise coefficients were fitted.
5. **The real-RAW extension is a proxy replay.** It uses prior single-exposure DNG-derived intensity/texture proxies. It is not a physical A-B-A capture, HDR bracket, optical attack, or radiance calibration.
6. **No attack attribution is made.** These classes describe modeled measurement observability only.
7. **No M5/M6 integration was performed.** The previous clean-reference MAE trade-off remains unresolved. Independent evaluation remains sealed.

## Decision and next gate

APSV-01C is accepted as an exploratory, reproducible observability-envelope study under the stated uncalibrated M2 assumptions. It establishes a useful simulation interface and exposes dark-signal and highlight-clipping limits, but it is not a deployable trust estimator.

Next gate: **APSV-01D — information-preserving global control study.** Evaluate global exposure/gain choices against clipping, dark/midtone SNR, clean-reference MAE and recovery smoothness on the development partition. Do not integrate the oracle reachability map into M5/M6 as if it were a live estimate. Keep the independent test partition sealed.

## Evidence files

The two configuration-level tables are stored as deterministic gzip-compressed CSVs in the repository; decompress them to inspect the full 1,200- and 320-row tables.

- `results/apsv_01c/APSV-01C_synthetic_config_sweep.csv.gz`
- `results/apsv_01c/APSV-01C_synthetic_reachability.csv`
- `results/apsv_01c/APSV-01C_realraw_proxy_config_sweep.csv.gz`
- `results/apsv_01c/APSV-01C_realraw_proxy_reachability.csv`
- `results/apsv_01c/APSV-01C_realraw_proxy_input_audit.json`
- `results/apsv_01c/APSV-01C_monte_carlo_validation.csv`
- `results/apsv_01c/APSV-01C_RUN_SUMMARY.json`
- `results/apsv_01c/APSV-01C_REPEATABILITY_AUDIT.json`

Private per-image metrics and class-map arrays are stored only in the private Library evidence bundle; they are intentionally not committed to the public repository.
