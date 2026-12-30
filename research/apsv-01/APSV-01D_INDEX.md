# APSV-01D — Observability-informed defensive reconfiguration

**Current state:** APSV-01D-PREFLIGHT-01 complete; APSV-01D-01 is specified but not executed. The controlled M5 ablation remains pending.

## Preflight artifacts

- `docs/research/apsv-01/APSV-01D_PREFLIGHT_01_PROTOCOL.md`
- `docs/research/apsv-01/APSV-01D_PREFLIGHT_01_REPORT.md`
- `docs/research/apsv-01/APSV-01D_PREFLIGHT_01_DECISIONS.md`
- `docs/research/apsv-01/APSV-01D_CHECKPOINT.json`
- `docs/research/apsv-01/APSV-01D_EXPERIMENT_REGISTER.csv`
- `docs/research/apsv-01/APSV-01D-01_PROTOCOL.md` — four-arm frozen-baseline ablation design; not executed.
- `docs/research/apsv-01/APSV-01D-01_REGISTER.csv` — design status and acceptance gates.
- `experiments/apsv_01/run_m5_observability_alignment.py`
- `tests/test_apsv_m5_alignment.py`

## Results

- `results/apsv_01d/APSV-01D_M5_frame_alignment.csv`
- `results/apsv_01d/APSV-01D_M5_strategy_scenario_summary.csv`
- `results/apsv_01d/APSV-01D_M5_phase_strategy_summary.csv`
- `results/apsv_01d/APSV-01D_M5_correlations.json`
- `results/apsv_01d/APSV-01D_RUN_SUMMARY.json`
- `results/apsv_01d/APSV-01D_INPUT_AUDIT.json`

The preflight is diagnostic only. Observability does not imply trust or attack detection. Do not integrate the class map into M5/M6 until APSV-01D-01 passes its controlled clean-information and recovery-smoothness gates.
