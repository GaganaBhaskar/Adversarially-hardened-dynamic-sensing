# APSV-01D-PREFLIGHT-01 decisions

## APSV-01D-PF-D01 — Keep the M5 study read-only

The preflight uses existing noise-enabled M5 trial artifacts. It does not rerun M5, change controller code, alter previous results or replace frozen baselines.

## APSV-01D-PF-D02 — Clipping-risk agreement is not independent validation

The modelled clipping-risk fraction and M5 censoring ratio are derived from the same M2 assumptions and reconstructed scene. Their near-identity is an implementation-consistency check only.

## APSV-01D-PF-D03 — Observability is not trust or attack attribution

R20 provides a counterexample in which all sampled pixels are model-reliable and unclipped while the M5 radiance-reconstruction error is high under a pulsed optical disturbance. Keep active-probe consistency separate from observability.

## APSV-01D-PF-D04 — Do not integrate the APSV class map yet

The reliable fraction is not interchangeable with M5 valid-observation coverage, and the relationship between unobservable fraction and reconstruction MAE is weak/phase-dependent. M5/M6 integration remains gated on a controlled ablation with a clean-reference MAE guard and temporal smoothness objective.

## APSV-01D-PF-D05 — Keep the independent test sealed

This preflight uses only existing M5 development/simulation artifacts. It does not access the reserved independent test partition or initiate M6 training.

## APSV-01D-PF-D06 — Keep the APSV-01C oracle offline

The APSV-01C `PixelObservabilityAnalyzer` consumes a supplied M1 scene proxy and is an offline/oracle-style analysis tool. It must not be used directly as a live controller input. APSV-01D-01 requires a separately tested online estimator derived only from permitted sensor outputs and applied configuration; the APSV-01C map remains an evaluation-only upper-bound reference.
