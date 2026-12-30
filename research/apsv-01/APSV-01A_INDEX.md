# APSV-01A — Active physical self-verification

This branch contains the first additive APSV implementation and synthetic evidence set.

- Baseline: main at f4cb7d470e07cdb199f66bde175b78b06bcfd398.
- M3: src/ahds/module3_dynamic_sensing/active_probe.py.
- M4: src/ahds/module4_anomaly_detection/probe_consistency_detector.py.
- Tests: tests/test_apsv_active_probe.py (12 targeted tests).
- Reproduction: experiments/apsv_01/run_seeded_probe_sweep.py.
- Results: results/apsv_01/APSV-01A_seed_sweep_raw.csv.gz and APSV-01A_seed_sweep_summary.csv.
- Research record: docs/research/apsv-01/ contains the specification, experiment register, decisions and SHA-256 manifest.

The initial 100-seed sweep produced 400 records. Static and steady localized illumination were consistent in 100/100 pairs; modulated localized illumination and global illumination flicker were inconsistent in 100/100 pairs. The flicker result is a known confounder: inconsistency is model mismatch, not attack attribution.

M2 was reused unchanged. The new implementation is a simulation-stage research prototype; it is not physical camera validation or calibrated sensor evidence. No existing source, result, tag or main-branch file was modified.
