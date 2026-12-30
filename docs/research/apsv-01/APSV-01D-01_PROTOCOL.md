# APSV-01D-01 — Frozen-baseline M5 controlled ablation protocol

**Status:** Design draft; not executed. This protocol follows APSV-01D-PREFLIGHT-01 and does not alter the frozen M5 baselines.

## Research question

Does adding APSV active-probe consistency and pixel-level observability evidence to the existing M5 DADRC controller improve physical protection and disturbance response without causing an unacceptable loss of clean-scene radiometric fidelity or temporal recovery quality?

The preflight showed that observability is a measurement-quality signal, not a trust or attack label. Therefore this ablation keeps active-probe consistency, clipping risk, SNR/quantization quality and reconstruction fidelity as separate signals.

## Frozen comparison arms

| Arm | Controller | Additional APSV input | Purpose |
|---|---|---|---|
| A0 | Existing M5 S4 DADRC | None | Frozen baseline |
| A1 | DADRC wrapper | A-B-A probe-consistency status/residual only | Isolate active physical verification |
| A2 | DADRC wrapper | Pixel observability components only | Isolate observability information |
| A3 | DADRC wrapper | A-B-A probe plus observability components | Combined APSV arm |

All arms use the same M5 DADRC configuration, initial sensor configuration, scenario schedule, seed, M2 simulator, evaluation metrics and controller information boundary. The existing S0–S4 source and archived trial artifacts remain unchanged. New arms live in a separate APSV experiment harness.

## Scenario subset

Initial controlled subset: R17, R18 and R20, with seeds 42, 123 and 2026.

- R17: canonical illumination with a steady localized optical source.
- R18: canonical no-event negative control.
- R20: dusk illumination with a time-varying localized pulse.

These are the nine existing noise-enabled M5 trial configurations used in the preflight. Their prior traces are not reused as outcomes for the new arms; the new arms require fresh, paired simulation runs. APSV-01B's 13-scenario A-B-A confounder sweep remains separate supporting evidence and must not be represented as M5 closed-loop validation.

## Probe protocol

Use the APSV-01B bracketed sequence:

- A-before: 10 ms, gain 1.0.
- B-probe: 8 ms, gain 1.0 (20% exposure reduction).
- A-after: restore 10 ms, gain 1.0.

Use the existing A-B-A temporal interpolation implementation and its `CONSISTENT`, `INCONSISTENT` and `INDETERMINATE` semantics. `INCONSISTENT` is model mismatch, not an attack label. Preserve clipping, low-signal and minimum-valid-pixel exclusion rules. No latent M2 electron tensors or clean-scene ground truth may be exposed to the controller.

For the observability-only arm, implement a separate **online observability estimator** from permitted observed sensor output and the applied sensor configuration. It must estimate its radiance proxy from `normalized_output`, exposure and gain, then calculate clip-risk, SNR deficit and relative quantization uncertainty. The offline `PixelObservabilityAnalyzer` from APSV-01C is oracle-style because it accepts a supplied M1 scene proxy; it must remain evaluation-only and must not be called by the live controller. Compare the online estimates with the offline APSV-01C oracle maps as a separate diagnostic. The controller may use only the online component summaries, not `benign_scene`, counterfactual captures or evaluation-only ground truth. If the observation is clipped or below the valid-signal gate, the component must be marked indeterminate rather than imputed.

The initial controlled run may probe every frame to isolate the signal's effect. This is a simulation ablation, not a claim that the probe schedule is real-time or hardware-feasible. Probe triggering and profiling are later tasks.

## Controller information boundary

The controller may receive only:

- the same permitted sensor-view fields available to M5 S4;
- M3 probe configuration and capture metadata;
- M4 A-B-A residual/status summaries;
- APSV-01C observability component summaries computed from permitted observations.

The controller must not receive clean optical ground truth, M5 reference/counterfactual outputs, attack maps, scenario labels, or latent M2 expected-electron/noise tensors. These remain evaluation-only.

## Evaluation metrics

Report each metric independently; do not create an arbitrary weighted composite score.

1. **Physical protection:** full-well saturation ratio, ADC clipping ratio, censored ratio.
2. **Coverage:** valid observation coverage, common-valid coverage, valid pixel count.
3. **Information preservation:** configuration MAE, disturbance MAE, reference MAE, clean radiance-reconstruction MAE, observed radiance-reconstruction MAE, common-valid radiance distortion MAE, gradient MAE, contrast and radiance quantization step.
4. **Observability:** reliable, recoverable-only and unobservable fractions; predicted clipping risk; dark/midtone SNR distribution; relative quantization uncertainty.
5. **Probe behavior:** consistency/inconsistency/indeterminate rates, valid-pixel coverage, residual distribution, and response on the R18 negative control.
6. **Temporal behavior:** recovery delay, exposure total variation, maximum per-step exposure change, overshoot and return-to-reference stability.
7. **Cost:** probe capture count and simulated capture overhead. No embedded latency or energy claim is permitted.

## Statistical design

- Paired comparisons by scenario and seed; frame is a repeated measure, not an independent trial.
- Treat each scenario-seed run as a cluster.
- Report per-scenario results and trial-cluster bootstrap intervals; do not infer population-level generalization from the three scenario families.
- Freeze all thresholds and controller parameters before the disturbance outcomes are inspected.
- Calibrate clean-only non-inferiority limits from the existing clean-only noise calibration or a separate clean-only calibration run. Do not choose the limit from disturbance outcomes.
- Preserve all per-frame outputs, source hashes, configuration, seed, logs and summary tables.

## Acceptance gates before execution

1. Implement the APSV harness as additive files; do not modify S0–S4 or their contracts.
2. Verify A0 reproduces the archived M5 S4 trajectory and metrics under the same deterministic configuration before adding APSV signals.
3. Verify A1–A3 receive no privileged evaluation-only fields.
4. Implement and unit-test the online observability estimator separately from the APSV-01C oracle analyzer; unit-test the A-B-A probe, component summaries, indeterminate handling, and controller fallback behavior.
5. Freeze clean-only non-inferiority and recovery-smoothness limits before disturbance runs.
6. Treat the known-clean startup as a synthetic-benchmark-only precondition; do not claim that S4 self-verifies startup trust.
7. Run one-seed smoke tests, inspect outputs, then execute the paired three-seed subset only if the smoke tests pass.
8. Preserve the reserved independent test partition and do not train M6 in this milestone.

## Stop conditions

Stop and retain the evidence if A0 fails parity, if any APSV arm reads privileged fields, if clean-only quality exceeds its predeclared non-inferiority limit, if the R18 negative control produces unexplained persistent probe inconsistency, or if the new controller violates exposure bounds or fails to restore the A configuration after probing.

## Scope limits

This is a synthetic software ablation. For A1–A3, the harness-known clean startup is accepted only as an explicit synthetic-benchmark precondition; it is not an algorithmic trust claim. Physical deployment still requires externally authenticated startup provenance, temporal-stability qualification and a validated fallback, none of which is implemented here. This protocol does not establish physical-camera validity, calibrated sensor parameters, attack intent, semantic perception gains, edge latency, energy use or production readiness. M6 integration is a separate later gate.
