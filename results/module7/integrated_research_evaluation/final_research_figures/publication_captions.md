**F01 — Canonical physical protection**. Single canonical controlled experiment; lower censoring is better. Source: `canonical_strategy_summary.csv`.

**F02 — Information trade-offs**. Metric names specify reduction or increase; positive magnitudes are not uniformly beneficial. Coverage gain in percentage points is excluded. Source: `canonical_information_tradeoffs.csv`.

**F03 — Multi-scenario robustness**. 20 disturbance trials per comparator; lower is favorable. Source: `physical_robustness_summary.csv`.

**F04 — Defensive recovery**. Delay excludes failures; S1 has no restored episodes, so delay is undefined. Source: `defensive_recovery_summary.csv`.

**F05 — Disturbance evidence**. Denominators differ: 410 active, 350 uncensored active, 60 benign-event frames. Benign positive is not malicious-intent classification. Source: `disturbance_evidence_summary.csv`.

**F06 — Semantic preservation**. Scenario means over four synthetic scenes; no significance inference. Source: `semantic_preservation_summary.csv`.

**F07 — Scene consistency**. Four scenes per scenario; repeated scenes are not independent samples. Source: `scene_consistency_summary.csv`.

**F08 — Physical versus semantic trade-off**. Paired scenario contrasts; no causal relationship inferred. Source: `efficiency_tradeoff_summary.csv`.

**F09 — Phase sensing efficiency**. Final profiling protocol; ideal sample counts, not hardware savings. Source: `phase_sensing_efficiency.csv`.

**F10 — Controlled optimization**. Matched replay; p99 increased in the original controlled benchmark and is not represented by these two statistics. Source: `controlled_optimization_summary.csv`.

**F11 — Computational feasibility**. 100 frames per system; target applies only to controller p95. Host timing variability limits causal interpretation. Source: `final_computational_summary.csv`.

**F12 — Integrated efficiency trade-off**. Observed final CPU profiling; not measured hardware bandwidth or energy. Source: `final_computational_summary.csv`.