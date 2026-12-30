# APSV-01D — Observability-informed defensive reconfiguration

**Current state:** APSV-01D-PREFLIGHT-01 complete. The APSV-01D-01 online observation-only estimator is implemented and 12 estimator, 5 A0 wrapper/comparator, and 3 clean-limit characterization unit tests pass. The A0 full-replay parity workflow is queued; parity is not yet verified. Clean-reference and recovery limits have been characterized provisionally from archived M5 S4 evidence. A preliminary static information-boundary audit found no direct ground-truth feedback path, but trusted-startup qualification remains open; startup-noise scope is clarified by E05. A1–A3 remain locked and the controlled ablation has NOT started.

## Preflight and implementation artifacts

- `docs/research/apsv-01/APSV-01D_PREFLIGHT_01_PROTOCOL.md`
- `docs/research/apsv-01/APSV-01D_PREFLIGHT_01_REPORT.md`
- `docs/research/apsv-01/APSV-01D_PREFLIGHT_01_DECISIONS.md`
- `docs/research/apsv-01/APSV-01D_CHECKPOINT.json`
- `docs/research/apsv-01/APSV-01D_EXPERIMENT_REGISTER.csv`
- `docs/research/apsv-01/APSV-01D-01_PROTOCOL.md` — four-arm frozen-baseline ablation design; not executed.
- `docs/research/apsv-01/APSV-01D-01_REGISTER.csv` — current implementation status and acceptance gates.
- `docs/research/apsv-01/APSV-01D-01_E01_REPORT.md` — online estimator implementation and unit-test evidence.
- `src/ahds/module4_anomaly_detection/online_observability_estimator.py` — online observation-only estimator; no offline oracle dependency.
- `experiments/apsv_01/apsv_robustness_harness.py` — additive A0 wrapper; direct M5 S4 delegation.
- `tests/test_apsv_a0_parity.py` — A0 unit tests and opt-in R17/R18/R20 seed-42 replay parity gate.
- `docs/research/apsv-01/APSV-01D-01_E02_A0_HARNESS_REPORT.md` — A0 wrapper and parity comparator evidence.
- `experiments/apsv_01/characterize_m5_clean_recovery_limits.py` — deterministic characterization of clean-reference and archived S4 recovery limits.
- `tests/test_apsv_clean_limit_characterization.py` — clean negative-control, recovery trajectory and missing-metric unit tests.
- `docs/research/apsv-01/APSV-01D-01_E03_CLEAN_LIMIT_CHARACTERIZATION.md` — provisional calibration and recovery-limit report.
- `docs/research/apsv-01/APSV-01D-01_E04_CONTROLLER_INFORMATION_BOUNDARY_AUDIT.md` — preliminary static call-path audit; startup assumptions remain open.
- `tests/test_apsv_controller_information_boundary.py` — static regression tests for permitted fields, S4 delegation, evaluation-only separation and startup scope.
- `docs/research/apsv-01/APSV-01D-01_STARTUP_REFERENCE_CONTRACT.json` — explicit noise-enabled multi-scenario startup scope; trusted-startup precondition remains open.
- `docs/research/apsv-01/APSV-01D-01_E05_STARTUP_REFERENCE_PROTOCOL.md` — startup-reference lifecycle, trust precondition and benchmark-scope protocol.
- `.github/workflows/apsv-a0-parity.yml` — branch-scoped CPU A0 parity and clean-limit characterization workflow.
- `tests/test_apsv_online_observability.py` — 12 targeted tests.
- `experiments/apsv_01/run_m5_observability_alignment.py`
- `tests/test_apsv_m5_alignment.py`

## Results

- `results/apsv_01d/APSV-01D_M5_frame_alignment.csv`
- `results/apsv_01d/APSV-01D_M5_strategy_scenario_summary.csv`
- `results/apsv_01d/APSV-01D_M5_phase_strategy_summary.csv`
- `results/apsv_01d/APSV-01D_M5_correlations.json`
- `results/apsv_01d/APSV-01D_RUN_SUMMARY.json`
- `results/apsv_01d/APSV-01D_INPUT_AUDIT.json`

The preflight and unit tests are diagnostic/software evidence only. Observability does not imply trust or attack detection. Do not integrate the estimator into M5/M6 until A0 parity, controller information-boundary, clean-reference MAE and recovery-smoothness gates pass.

## Next action

Monitor A0 parity, E03 characterization and E04 static-boundary CI. Validate the trusted-startup qualification; preserve the distinct E05 noise scopes. Freeze provisional limits only after all three A0 scenario replays and characterization pass. Keep A1–A3 locked until those gates are accepted.
