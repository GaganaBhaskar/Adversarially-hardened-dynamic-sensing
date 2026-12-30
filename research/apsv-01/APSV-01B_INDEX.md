# APSV-01B — A-B-A temporal bracketing study

Research branch: `research/apsv-01a-active-physical-self-verification`.

- Synthetic protocol: `docs/research/apsv-01/APSV-01B_PROTOCOL.md`
- Real-RAW proxy protocol: `docs/research/apsv-01/APSV-01B_REALRAW_PROTOCOL.md`
- Results and interpretation: `docs/research/apsv-01/APSV-01B_REPORT.md`
- Decisions: `docs/research/apsv-01/APSV-01B_DECISIONS.md`
- Experiment register: `docs/research/apsv-01/APSV-01B_EXPERIMENT_REGISTER.csv`
- M4 A-B-A analyzer: `src/ahds/module4_anomaly_detection/aba_probe_analyzer.py`
- Synthetic reproduction runner: `experiments/apsv_01/run_aba_confounder_study.py`
- Real-RAW proxy runner: `experiments/apsv_01/run_real_raw_proxy_study.py`
- Synthetic tests: `tests/test_apsv_aba_analysis.py`
- Real-RAW proxy tests: `tests/test_apsv_real_raw_proxy.py`
- Synthetic results: `results/apsv_01b/APSV-01B_aba_seed_sweep_raw.csv.gz` and `results/apsv_01b/APSV-01B_aba_seed_sweep_summary.csv`
- Real-RAW proxy results: `results/apsv_01b/APSV-01B_realraw_proxy_raw.csv.gz`, `results/apsv_01b/APSV-01B_realraw_proxy_summary.csv` and `results/apsv_01b/APSV-01B_realraw_proxy_input_audit.json`
- Checkpoint: `docs/research/apsv-01/APSV-01B_CHECKPOINT.json`
- Checksums: `docs/research/apsv-01/APSV-01B_SHA256SUMS.txt`

The 100-seed study found that temporal bracketing compensated for the constructed linear global drift (100/100 bracketed CONSISTENT, while both pairwise comparisons were INCONSISTENT). Non-linear flicker, object/camera motion and transient pulses remained INCONSISTENT; low-SNR and fully saturated scenes were INDETERMINATE. This is model-mismatch evidence only, not attack attribution or physical camera validation.

The real-RAW proxy extension rechecked 80 accepted normalized Bayer crops from two calibration sequences (240 per-frame array-hash checks; 80 unique source identities). It used 4×4 phase-averaged 128×128 intensity proxies, not demosaiced RGB or radiance. No DNG payloads, image arrays, source hashes, validation scenes or independent-test data were published or accessed.
