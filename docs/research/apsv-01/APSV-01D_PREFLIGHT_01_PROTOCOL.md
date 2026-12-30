# APSV-01D-PREFLIGHT-01 — M5 observability alignment

**Purpose:** Determine whether the APSV-01C observability classes add useful information to the existing M5 closed-loop evidence, before any controlled M5 ablation is attempted.

**This is a preflight only.** It does not complete the planned APSV-01D controlled ablation, modify M5, or authorize M6 integration.

## Inputs

Use the existing M5 multi-scenario robustness trial JSONs that have `noise_enabled=true`:

- R17, seeds 42, 123, 2026: canonical illumination with a localized laser disturbance.
- R18, seeds 42, 123, 2026: canonical no-event negative control.
- R20, seeds 42, 123, 2026: dusk illumination with a pulsed localized disturbance.

The remaining 17 M5 trial files are noise-disabled and are excluded from this noise-model alignment preflight. No M5 trial is rerun.

## Method

1. Read the recorded M5 per-frame strategy outputs and the corresponding full-region metric row.
2. Reconstruct each benign and observed scene from the stored scenario specification using the existing M1 scene-generation rules.
3. Evaluate APSV-01C observability at the exposure and gain already selected by each M5 strategy. Use a fixed 128×128 sample grid from each 256×256 scene (stride 2).
4. Record reliable, recoverable-only and unobservable fractions for both the benign scene and the observed scene. Also record the fraction of pixels whose modelled clipping probability exceeds 1% and 5%.
5. Join these values to the existing M5 full-region censoring, valid-coverage and reconstruction-error metrics.
6. Report pooled, phase-stratified and scenario-stratified correlations. Use a deterministic 2,000-replicate trial-cluster bootstrap for pooled correlation intervals.

The observability thresholds are unchanged from APSV-01C: reliable requires SNR ≥10, clipping probability ≤1%, and relative quantization sigma ≤0.10; recoverable requires SNR ≥3, clipping probability ≤5%, and relative quantization sigma ≤0.25. These remain uncalibrated exploratory thresholds.

## Outputs

- `results/apsv_01d/APSV-01D_M5_frame_alignment.csv`
- `results/apsv_01d/APSV-01D_M5_strategy_scenario_summary.csv`
- `results/apsv_01d/APSV-01D_M5_phase_strategy_summary.csv`
- `results/apsv_01d/APSV-01D_M5_correlations.json`
- `results/apsv_01d/APSV-01D_RUN_SUMMARY.json`
- `results/apsv_01d/APSV-01D_INPUT_AUDIT.json`

## Acceptance and interpretation rules

- Preserve the M5 controller and all prior M5 artifacts unchanged.
- Treat a close match between predicted clipping risk and M5 censoring as an implementation-consistency check, not independent validation, because both use the same M2 model and reconstructed scene.
- Do not treat reliable/recoverable/unobservable as benign/malicious labels. They describe modelled measurement quality only.
- Do not integrate these classes into M5 or M6 based on this preflight. The controlled APSV-01D ablation must separately measure clipping, dark/midtone SNR, clean-reference MAE and temporal recovery smoothness, with frozen baselines.
- Keep the reserved independent test partition sealed.
