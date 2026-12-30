# APSV-01C — Per-pixel observability

**Status:** Exploratory software/simulation study complete.  
**Scope:** M2 analytical observability envelope over the M3 exposure/gain range, with synthetic controls and real-RAW-derived texture-proxy replay.

## Primary documents

- `docs/research/apsv-01/APSV-01C_PROTOCOL.md`
- `docs/research/apsv-01/APSV-01C_REPORT.md`
- `docs/research/apsv-01/APSV-01C_DECISIONS.md`
- `docs/research/apsv-01/APSV-01C_CHECKPOINT.json`
- `docs/research/apsv-01/APSV-01C_EXPERIMENT_REGISTER.csv`

## Implementation and tests

- `src/ahds/module4_anomaly_detection/observability_analyzer.py`
- `experiments/apsv_01/run_observability_sweep.py`
- `tests/test_apsv_observability.py`

## Results

- `results/apsv_01c/APSV-01C_synthetic_config_sweep.csv.gz`
- `results/apsv_01c/APSV-01C_synthetic_reachability.csv`
- `results/apsv_01c/APSV-01C_realraw_proxy_config_sweep.csv.gz`
- `results/apsv_01c/APSV-01C_realraw_proxy_reachability.csv`
- `results/apsv_01c/APSV-01C_realraw_proxy_input_audit.json`
- `results/apsv_01c/APSV-01C_monte_carlo_validation.csv`
- `results/apsv_01c/APSV-01C_RUN_SUMMARY.json`
- `results/apsv_01c/APSV-01C_REPEATABILITY_AUDIT.json`

The per-pixel reachability map is an oracle upper bound from known scene proxies, not a runtime estimate. Thresholds remain uncalibrated. No physical camera validation, M5/M6 integration or independent-test evaluation was performed.

## Private evidence preservation

The complete per-image numerical summaries and categorical pixel-class maps are preserved in the private Library evidence bundle at `/Embedded project/APSV-01C_EVIDENCE_v3.zip`. They are not committed to this public research branch; the runner writes them beneath an ignored `results/apsv_01c/private/` directory. The public repository retains aggregate tables, audit metadata, repeatability hashes and the reproducible runner.
