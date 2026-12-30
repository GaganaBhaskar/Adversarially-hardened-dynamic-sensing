# APSV-01D-01 / E03 — Clean-reference and recovery-limit characterization

**Status:** Baseline characterization computed from archived M5 evidence; candidate limits remain PROVISIONAL pending A0 parity. All five observed branch-scoped workflow runs remain queued.  
**A0 parity / E03 / E04 / E05 workflow runs:** `52804860056`, `52806722915`, `52810101840`, `52810309396`, `52810980953`, `52812563617`, and `52812945913` (all queued at last check; `52812563617` predates the E05 scope-contract commit, while latest run `52812945913` includes the E05 contract/protocol and static checks).

## Evidence and method

This analysis uses only the committed `noise_recovery_calibration.json` and the nine archived M5 S4 trials (R17/R18/R20 × seeds 42/123/2026). It does not rerun M5, use new disturbance outcomes, inspect latent sensor tensors, or modify any controller.

- Clean MAE calibration uses 60 samples per illumination mode and seeds 91001/91002/91003. The calibration explicitly records `disturbance_results_used: false`.
- The calibrated field is cross-checked against archived S4 regional `reference_mae` rows in `phase == clean`. The R18 three-seed mean is within approximately `9.09e-7` of the canonical calibration mean.
- `clean_radiance_reconstruction_mae` is retained as a separate diagnostic. It is not the metric to which the `reference_mae` calibration threshold is applied.
- Recovery metrics use the M5 controller's `applied_exposure_ms` trajectory. Future A-B-A probe-capture exposures must be logged and reported separately; they must not be mixed into controller recovery smoothness.

## Clean-reference calibration

| Illumination | Calibration samples | Mean clean MAE | Maximum clean MAE | Candidate per-clean-row `reference_mae` ceiling |
|---|---:|---:|---:|---:|
| Canonical | 60 | 0.0023042862 | 0.0023107047 | **0.0025417751** |
| Dusk | 60 | 0.0016094625 | 0.0016142890 | **0.0020000000** |

The source rule is `max(0.002, 1.10 × maximum clean-only nominal MAE)`. These are clean-only thresholds; no disturbance result was used to choose them.

## Archived S4 baseline characterization

| Scenario | Illumination | Mean clean `reference_mae` | Maximum clean `reference_mae` | Controller exposure TV | Maximum controller step |
|---|---|---:|---:|---:|---:|
| R17 | Canonical | 0.0022734682 | 0.0023782253 | 10.0 ms | 5.0 ms |
| R18 | Canonical | 0.0023033770 | 0.0023123816 | 0.0 ms | 0.0 ms |
| R20 | Dusk | 0.0015903688 | 0.0016563018 | 10.0 ms | 5.0 ms |

All three seeds in each scenario remain below the corresponding clean-only `reference_mae` ceiling. R18 is the no-event negative control: all 60 frames remain `HOLD`/`NORMAL`, with zero controller exposure variation and zero exposure changes.

### Recovery trajectory limits observed in the archived S4 baseline

| Scenario | Event end | Restored frame | Recovery delay | Recovery exposure TV | Maximum recovery step | Overshoot | Stable hold after restore |
|---|---:|---:|---:|---:|---:|---:|---:|
| R17 (all 3 seeds) | 29 | 36 | 7 frames | 3.92246875 ms | 1.60446825 ms | 0 ms | 23 frames |
| R20 (all 3 seeds) | 29 | 36 | 7 frames | 4.21187500 ms | 1.60446825 ms | 0 ms | 23 frames |

The per-seed trajectories match for each scenario. These are baseline-derived candidate limits, not evidence that an APSV arm has met them.

## Provisional acceptance limits

1. On every clean-phase regional row, `reference_mae` must remain at or below the calibration ceiling for that row's illumination mode: 0.0025417751 canonical or 0.002 dusk.
2. R18 must remain a true no-event negative control: controller exposure TV = 0 ms, maximum step = 0 ms, zero exposure changes, actions limited to `HOLD`, and tracker state limited to `NORMAL`.
3. R17 recovery must be no slower or less smooth than its archived S4 baseline: delay ≤ 7 frames, recovery TV ≤ 3.92246875 ms, maximum recovery step ≤ 1.60446825 ms, overshoot ≤ 0 ms, and at least 23 stable post-restore frames.
4. R20 recovery uses the corresponding R20 baseline: delay ≤ 7 frames, recovery TV ≤ 4.211875 ms, maximum recovery step ≤ 1.60446825 ms, overshoot ≤ 0 ms, and at least 23 stable post-restore frames.
5. Across disturbance trials, the M5 controller exposure trajectory must not exceed the archived S4 total TV of 10 ms or maximum step of 5 ms. Probe-capture exposure changes are a separate cost/diagnostic series.

These candidate limits remain **provisional** until the independent A0 replay parity workflow passes. Only then should they be frozen in the protocol and used to unlock A1–A3.

## Reproducibility code

- `experiments/apsv_01/characterize_m5_clean_recovery_limits.py` reads the nine committed trial JSON files and clean-only calibration, verifies the archived S4 summary values, and writes `results/apsv_01d/APSV-01D-01_CLEAN_LIMIT_CHARACTERIZATION.json`.
- `tests/test_apsv_clean_limit_characterization.py` covers clean negative-control handling, recovery-trajectory calculation, and missing-metric rejection.
- The local targeted suite reports **20 passed, 3 skipped**. The three skipped tests are the full A0 S4 replay integration gate. The complete nine-trial characterization script is scheduled in the branch-scoped CI workflow; it has not yet been executed in the complete checkout.

## Evidence boundary and next step

No A1–A3 arm, controlled ablation, M5 modification, M6 training, independent-test access, or physical-camera validation has occurred. Monitor A0 parity, E03 characterization and E04 static-boundary CI. Validate the trusted-startup qualification; keep the E05 startup-noise scopes distinct. After all A0 replays and characterization pass, freeze the limits and close the boundary audit before implementing the first APSV arm.
