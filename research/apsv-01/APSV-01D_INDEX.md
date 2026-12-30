# APSV-01D — Observability-informed defensive reconfiguration

**Current state:** APSV-01D-PREFLIGHT-01 complete. The APSV-01D-01 online observation-only estimator is implemented and 12/12 targeted unit tests pass. The additive APSV harness and A0 parity remain pending; the controlled ablation has NOT started.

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

Implement additive `APSVRobustnessHarness` and A0 parity against archived M5 S4. Then audit the controller information boundary and freeze clean-only non-inferiority/recovery limits before any one-seed smoke test.
