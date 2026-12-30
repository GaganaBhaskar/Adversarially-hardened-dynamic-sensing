# APSV-01D-01 / E05 — Startup-reference scope and qualification protocol

**Status:** Benchmark-scope reconciliation COMPLETE; trusted startup is BOUNDED TO THE SYNTHETIC A1–A3 ABLATION ONLY; physical-deployment qualification remains OPEN. Documentation-only change; no M5 source, controller, or frozen benchmark artifact was modified. A1–A3 remain locked pending A0/E03 gates.  
**Source branch head at review:** `1637fed937fb9440c966b07867fbf481c3223868`

## 1. Purpose and scope

This protocol separates two benchmark scopes that share the M5 S4 implementation but have different startup-noise settings:

1. The five-strategy fairness benchmark, governed by `docs/module5/five_strategy_fairness_contract.json`, specifies a no-noise S4 startup capture.
2. The multi-scenario robustness benchmark used by APSV-01D A0 obtains startup noise from `scenario_spec.noise_enabled`. All nine archived R17/R18/R20 × seed 42/123/2026 trial specifications set this field to `true`; the robustness harness passes `self.noise_enabled` into `capture_role`, including the `startup` role.

These are distinct benchmark configurations, not interchangeable startup conditions. The base fairness contract remains frozen and unchanged. This protocol defines the scope used by APSV-01D A0 and prevents the no-noise fairness setting from being incorrectly attributed to the noise-enabled robustness trials.

## 2. Inherited controller information boundary

The multi-scenario robustness harness inherits the same controller-view allowlist:

- `normalized_output`
- `saturated`
- `adc_clipped`

The applied `SensorConfig`, M4 disturbance assessment, tracker state, and controller-internal state remain permitted operating information. Clean/actual optical scenes, attack maps and labels, phase labels, reference/counterfactual captures, evaluation masks/metrics, `expected_electrons`, and `electrons` remain evaluation-only. The startup-noise policy changes the sensor simulation configuration; it does not add an information channel to the controller.

## 3. Startup-reference lifecycle in the robustness benchmark

1. The scenario harness constructs a known-clean synthetic base scene.
2. Before comparative frame zero, it creates a separate capture with role `startup`. The capture uses the scenario's `noise_enabled` value and the initial sensor configuration.
3. The result is projected through `FiveStrategyHarness.controller_view`; only the permitted sensor-result fields reach S4 initialization.
4. The startup capture is not counted as a comparative frame and is not the evaluation-reference object.
5. During a comparative frame, the controller receives the projected observed view, applied sensor configuration, M4 assessment, and tracker state. The reference and counterfactual evaluation captures are made after the controller command.

A0 parity must use the same scenario specification, startup-noise setting, and initial configuration as the archived M5 S4 trial being compared.

## 4. Trusted-startup precondition

The synthetic benchmark supplies a known-clean startup scene to the harness. The controller does not receive the clean scene itself, but the experiment environment uses that known-clean scene to produce the startup observation. This is a privileged benchmark precondition; it is not a self-authenticating property of the sensor observation.

The inspected S4 initialization checks clipping/censoring and usable observation coverage. It does not independently establish that the startup scene is benign, stationary, or free of flicker/motion. The following remain explicitly unimplemented:

- an independent scene-benignity or event-free qualification;
- a temporal stability qualification over a startup window;
- an authenticated provenance signal for the trusted startup;
- a validated safe fallback when trusted initialization is unavailable.

For physical deployment, a trusted startup must be supplied by an external, authenticated operating procedure (for example, an operator-confirmed controlled startup or a separately validated calibration procedure). The controller must not infer that its own first observation is benign merely because it is unsaturated. If trust cannot be established, memory initialization must be withheld; the safe fallback behavior still requires separate design and validation.

An eventual A-B-A active probe may provide evidence about sensor-response consistency, but it does not by itself authenticate the initial scene or replace the trusted-startup precondition. Do not claim otherwise until separately validated.

## 5. Gate and decision

- **Resolved:** the startup-noise difference is a benchmark-scope distinction. APSV-01D A0 uses the noise-enabled multi-scenario contract described here; the frozen five-strategy fairness contract remains unchanged.
- **Bounded for this research milestone:** accept the harness-known clean startup only as a controlled synthetic-benchmark precondition for A1–A3; this is not an algorithmic trust claim.
- **Open for physical deployment:** external trusted-startup provenance, temporal-stability qualification, and a validated untrusted-startup fallback are not implemented.
- **Still pending:** A0 parity, E03 full-archive characterization CI, and E04 static-boundary CI.
- **No unlock:** A1–A3 remain locked. Do not modify M5, integrate the APSV estimator, start the controlled ablation, train M6, access the independent test partition, or claim physical-camera validation until A0/E03 gates pass and startup trust is resolved or explicitly bounded as a synthetic-benchmark-only precondition.
