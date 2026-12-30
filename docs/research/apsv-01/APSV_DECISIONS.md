# APSV research decisions

## APSV-D01 — Keep the frozen baseline untouched

The existing main branch and v1.0.0-synthetic release remain reference artifacts. APSV implementation is additive on a dedicated research branch. No existing source, results, tags or historical artifacts are overwritten.

## APSV-D02 — Reuse, do not duplicate, the existing M2 noise implementation

The current M2 already implements Poisson shot noise, Gaussian read noise, full-well clipping, gain and ADC quantization. APSV-01A uses those mechanisms as currently implemented. Dark current, fixed-pattern/correlated noise, rolling shutter, CFA/spectral response and sensor calibration are deferred and remain explicit limitations.

## APSV-D03 — Separate active physical verification from M5 recovery probing

M5 probes whether a higher exposure can be safely restored. APSV's M3/M4 probe asks whether observed measurements follow a predicted sensor response after a deliberate exposure perturbation. These are distinct control objectives and should not share labels or be conflated in evaluation.

## APSV-D04 — Do not infer attack intent from physical inconsistency

Natural flicker, scene motion, camera motion, changing headlights and other temporal changes can violate the stationary-scene scaling model. The initial detector outputs CONSISTENT, `INCONSISTENT` or INDETERMINATE; it does not output `attack_detected`.

## APSV-D05 — Keep independent evaluation sealed

APSV development and threshold work must use the approved development material only. The reserved independent partition remains untouched until model/protocol freeze and separate authorization.

## APSV-D06 — A-B-A bracketing is a temporal-confounder study, not attack attribution

APSV-01B shows that the chosen A-B-A interpolation compensates the tested linear global drift, while nonlinear flicker, transient pulses and motion can remain inconsistent. `INCONSISTENT` is a model mismatch, not an attack label. The steady-source identifiability limitation remains.

## APSV-D07 — Keep DNG-derived proxies distinct from calibrated imaging

The 80 accepted DNG-derived normalized Bayer mosaics may be used as intensity/texture proxies, but they are not demosaiced RGB, calibrated radiance or HDR. Their two acquisition groups must remain separate in aggregate analyses.

## APSV-D08 — Define APSV-01C observability as an offline envelope

The per-pixel reachability analysis uses known M1 scene proxies and the M3 joint-controller exposure/gain bounds. It is an oracle upper bound, not a live estimate or an independently controllable per-pixel setting.

## APSV-D09 — Keep observability thresholds explicitly uncalibrated

The SNR, clipping-probability and relative-quantization cutoffs are exploratory engineering thresholds. Sensitivity strata and M2 Monte Carlo checks do not substitute for physical camera calibration.

## APSV-D10 — Defer M5/M6 integration until global control preserves clean information

APSV-01D must evaluate clipping, dark/midtone SNR, clean-reference MAE and recovery smoothness before the observability concept is allowed to affect M5 or M6. The reserved independent test partition remains sealed.

## APSV-D11 — Preserve per-image observability evidence outside the public repository

APSV-01C retains the full per-image scalar metric rows and categorical class-map tensors in the private Library evidence bundle. Public GitHub outputs remain aggregate-only. Private row keys use sequence plus anonymous within-sequence ordinal; no source-DNG identifiers, source hashes, camera counters or DNG payloads are included.

## APSV-D12 — Keep observability separate from trust and reconstruction fidelity

APSV-01D-PREFLIGHT-01 found that the clipping-risk component tracks existing M5 censoring under the shared M2 model, but this is not independent validation. The reliable class does not align with M5 valid-observation coverage, and a fully observable R20 pulse-disturbed frame still has high radiance-reconstruction error. Keep observability, active-probe consistency, censoring, SNR/quantization and reconstruction fidelity as separate signals. No M5/M6 integration until a controlled ablation demonstrates clean-reference MAE and recovery-smoothness preservation.

## APSV-D13 — Separate offline oracle observability from online controller evidence

The APSV-01C `PixelObservabilityAnalyzer` uses a supplied M1 scene proxy and is not a deployable live sensor estimator. Any M5 integration must use a separately tested online estimator derived only from permitted observed sensor fields and the applied `SensorConfig`. The offline APSV-01C map is evaluation-only. Do not expose clean optical ground truth, counterfactual captures or latent M2 tensors to the controller.

## APSV-D14 — Keep online observability observation-only and censoring explicit

The APSV-01D-01 online estimator consumes only `normalized_output`, `saturated` and `adc_clipped` from the permitted M5 sensor view plus the applied `SensorConfig`. It derives a radiance-like proxy, model-based clipping risk, SNR deficit and relative quantization uncertainty without reading latent M2 electron tensors or M1 ground truth. Clipped, top-code and below-signal-floor pixels are `INDETERMINATE` rather than imputed. Its cutoffs remain uncalibrated; it must not affect M5 until additive-harness A0 parity and clean-only non-inferiority/recovery gates pass.



## APSV-D15 — A0 is a transparent delegation to frozen M5 S4

The APSVRobustnessHarness A0 path calls the existing RobustnessHarness S4 runner directly and returns its result unchanged. No APSV signal or controller branch may enter A0. A1-A3 remain locked until the saved frame and regional-metric trajectories pass the archived S4 parity replay and clean-only non-inferiority/recovery limits are frozen. The parity comparator does not claim observation-tensor parity because those tensors are not present in the archived M5 trial JSON.



## APSV-D16 — Calibrated clean-reference MAE and recovery limits remain provisional until A0 parity

Use regional `reference_mae` on `phase == clean` as the primary calibrated clean-only gate. The committed noise-recovery calibration provides ceilings of 0.0025417751399800185 for canonical illumination and 0.002 for dusk, using 60 clean-only samples per mode and no disturbance outcomes. Do not apply these ceilings to `clean_radiance_reconstruction_mae`, which is a separate diagnostic. Archived S4 R17/R20 recovery trajectories provide scenario-specific candidate limits for delay, exposure total variation, maximum recovery step, overshoot and stable hold. Keep all candidate limits provisional until the independent A0 replay parity gate passes. Probe-capture exposure changes must be logged separately from the M5 controller exposure trajectory.


## APSV-D17 — Preserve the controller information boundary; keep startup assumptions open

A preliminary read-only audit of the A0/M5 S4 call path found no direct ground-truth feedback: the controller view is restricted to `normalized_output`, `saturated` and `adc_clipped`; S4 receives that view, `SensorConfig`, M4 assessment and tracker state; evaluation-only scene/attack/reference/counterfactual data are used after the command. A0 remains a direct S4 delegation and the APSV online estimator is not integrated into M5. Do not interpret this static review as runtime or physical validation. Two issues remain open: (1) S4 relies on a trusted clean startup observation generated from the known clean synthetic scene, while controller-side checks do not independently establish scene benignity/stability; (2) the five-strategy fairness contract specifies no startup noise, whereas the noise-enabled multi-scenario robustness trials use `spec["noise_enabled"]` for startup capture. Keep A1–A3 locked until A0 parity/E03 CI pass and these startup assumptions are reconciled.


## APSV-D18 — Separate fairness and robustness startup-noise scopes; retain trusted-startup gate

All nine archived R17/R18/R20 × seed 42/123/2026 multi-scenario robustness trials specify `noise_enabled = true`, and the robustness harness applies that setting to the separate pre-frame-zero startup capture. The frozen five-strategy fairness contract specifies a no-noise startup for its own benchmark scope. Record the distinction in `APSV-01D-01_STARTUP_REFERENCE_CONTRACT.json` and `APSV-01D-01_E05_STARTUP_REFERENCE_PROTOCOL.md`; do not modify the base fairness contract or claim cross-benchmark identical startup conditions. This resolves the documentation-scope mismatch, not the trusted-startup problem: the synthetic harness supplies a known-clean scene, while M5 does not independently qualify benignity or temporal stability. Keep A1–A3 locked until A0/E03 gates pass and trusted-startup qualification is resolved or explicitly bounded to the synthetic benchmark.
