# APSV-01D-01 / E04 — Controller information-boundary audit

**Status:** PRELIMINARY STATIC AUDIT COMPLETE; A0 parity, E03 archive characterization, and E04 static-boundary CI remain queued. No M5 source or controller was modified. A1–A3 remain locked.  
**Audited branch head:** `23de0d9ad09e1a29d6808b2da14a3aba8938e5b9`  
**Method:** Read-only source/call-path inspection plus static regression tests. This is not a runtime trace, physical-camera validation, or proof against every possible future integration path.

## Executive finding

The inspected A0/M5 S4 call path has an explicit sensor-information boundary. The controller view is projected from exactly three sensor-result fields—`normalized_output`, `saturated`, and `adc_clipped`—and the S4 command receives that view, the applied `SensorConfig`, the M4 disturbance assessment, and the tracker state. The inspected path does not pass optical scenes, attack maps, attack/event labels, counterfactual captures, clean-reference metrics, or latent M2 electron tensors into the controller. A0 delegates directly to the frozen M5 S4 runner; the new APSV online estimator is not imported by M5 and is not integrated into A0.

One startup qualification issue remains open before claiming deployment-ready information-boundary assurance. The startup-noise difference is now explicitly scoped by E05; it must not be conflated across benchmarks:

1. M5 S4 requires a trusted clean startup observation. The benchmark constructs it from the known clean synthetic scene. The controller checks clipping/censoring and reference coverage, but does not itself establish scene authenticity or temporal stability. This is an explicit privileged precondition, not an observed direct ground-truth feedback path.
2. **Scope clarification (E05):** the frozen five-strategy fairness contract records `S4_initialization.sensor_noise_enabled = false`; the distinct multi-scenario M5 robustness benchmark uses `spec["noise_enabled"]`, and all nine archived trials set it to `true`. The E05 contract now records this scope distinction without changing the base contract. Do not claim identical startup-noise conditions across benchmarks.

## Audited sources

The hashes below are Git blob SHA-1 identifiers returned by the repository for the audited files; line references refer to the audited branch head above.

| Source | Git blob SHA-1 | Relevant code |
|---|---|---|
| `docs/module5/five_strategy_fairness_contract.json` | `934e1539498ca08c142010f1a4c33691d3ac7fdd` | `controller_information_boundary` and `S4_initialization` |
| `experiments/module5/five_strategy_closed_loop.py` | `ed4b8984a3cedbb09996ba95a96f13d01d2e6069` | permitted fields 171–174; controller view 323–332; S4 startup 397–418; command 431–473 |
| `experiments/module5/robustness_harness.py` | `5ee416736a0dfb03447ce5e33bf81ae7e27f69ed` | startup capture/noise 25–103; observed/controller/evaluation sequence 155–253 |
| `experiments/apsv_01/apsv_robustness_harness.py` | `0ece6b96825cabce8a0dd2ebf93144f1409b2b8d` | A0-only delegation 25–51; parity comparator 149–249 |
| `src/ahds/module2_sensor/sensor_simulator.py` | `b7eba03dfc74d1afd1a35a3345f16513bde43203` | sensor outputs 45–157 |
| `src/ahds/module4_anomaly_detection/disturbance_assessor.py` | `e5b4fd9db2068fcdc816d7961510e51a9f0fadda` | sensor-derived assessment 53–119 |
| `src/ahds/module4_anomaly_detection/disturbance_state_tracker.py` | `6c736b3aeb43c4ee5959fa231906c092868368a3` | assessment-only state update 37–81 |
| `src/ahds/module4_anomaly_detection/saturation_detector.py` | `86e29f33223a2dbf6290bc15a0ee6001ced0c20e` | saturated-mask input 59–90 |
| `src/ahds/module4_anomaly_detection/robust_temporal_detector.py` | `aa41d09dbd89911191b893ae7b5674a76c0a91e8` | normalized-output temporal input 43–110 |
| `src/ahds/module4_anomaly_detection/online_observability_estimator.py` | `0e7c597170edbba6cfeeeff1882cfb193bd86526` | permitted input extraction and estimate 77–305 |
| `src/ahds/module5_defense/disturbance_aware_defense.py` | `663642f167be51c7d65f5507c08b76b1969a40c0` | trusted startup initialization 202–231; update inputs 343–427; control logic 519–709 |
| `src/ahds/module5_defense/exposure_aware_observation.py` | `8458d3f600a3201ce4c65dc3423f923ed6762976` | observed-field extraction 61–205 |
| `src/ahds/module5_defense/disturbance_memory.py` | `2a9f2d41e9cff04ad1213eb04ab4c348bcc9dee6` | reference initialization and comparison 159–354 |
| `results/module5/multi_scenario_robustness/trials/R17_seed_42.json` | `ccc32d9b90246ce133bfe80140d7c799d744e358` | archived `scenario_spec.noise_enabled = true` |

## Findings

### F1 — The sensor-result boundary is explicit and enforced

The fairness contract allows exactly `normalized_output`, `saturated`, and `adc_clipped` as sensor-result fields. It separately lists clean/actual optical scenes, attack maps and labels, reference/counterfactual results, evaluation masks/metrics, `expected_electrons`, and `electrons` as evaluation-only information. `FiveStrategyHarness.controller_view` copies only the contract's `permitted_fields` and asserts that the resulting key set is exact. The M2 simulator does emit additional diagnostic/latent fields, but this projection excludes them before the controller path.

### F2 — The S4 command path receives no scene or event labels

The S4 command calls `controller.update(view, replace(config), assessment, tracker_state)`. The controller receives the applied sensor configuration, sensor-derived view, M4 assessment, tracker state, and its own internal memory/state. The inspected function does not receive the frame-data object, scene tensors, attack map, event-active flag, phase label, or counterfactual/reference captures.

### F3 — M4 and M5 evidence is sensor-derived

The M4 physical assessor derives temporal evidence from `normalized_output` and spatial clipping evidence from `saturated`; the state tracker consumes the resulting assessment. M5's exposure-aware observation estimator reads `normalized_output`, `saturated`, and `adc_clipped` plus the applied `SensorConfig`. Its disturbance memory compares the resulting observation with an explicitly initialized observation reference. The M5 controller update uses the M4 saturation fraction, M5 observation/memory evidence, and tracker state. No direct `expected_electrons`, `electrons`, optical ground-truth tensor, attack map, or event label is read in the inspected controller update path.

### F4 — Evaluation-only ground truth is sequenced after the command

In the M5 robustness harness, the observed capture is projected to the controller view, assessed, tracked, and passed to `self.command`. Only after the command is produced does the harness create the reference and counterfactual evaluation captures and calculate regional metrics. Event/attack labels and disturbance maps are recorded as experiment metadata; they are not arguments to `self.command`. The parity comparator compares saved frame and regional records and explicitly does not claim observation-tensor parity because those tensors are absent from the archived M5 JSON.

### F5 — A0 is a transparent S4 delegation; APSV is not integrated

`APSVRobustnessHarness.ARM_TO_M5_STRATEGY` contains only `A0: S4`; A1–A3 are explicitly pending and `run_arm` calls the parent M5 S4 runner directly. The M5 S4 controller does not import `OnlineObservabilityEstimator`. The APSV online estimator remains a separate observation-only component and is not part of A0 or the current M5 control loop.

### F6 — Trusted startup is a privileged precondition, not a verified property

The M5 S4 setup creates a separate startup capture from `self.clean_scene` before frame zero, projects it through the permitted sensor view, and calls `initialize_reference`. The contract explicitly marks this as `trusted_clean_startup`. The controller checks clipping and its observation memory checks usable coverage/censoring, but the inspected initialization does not independently prove that the scene is benign, stationary, or free of flicker/motion. A deployment must therefore supply a trusted startup acquisition procedure or treat the trusted-startup condition as an explicit operating precondition. Do not describe this as a self-authenticating reference.

### F7 — Startup noise policy differs between benchmark scopes

The fairness contract's `S4_initialization` records `sensor_noise_enabled = false`. The multi-scenario `RobustnessHarness` instead sets `self.noise_enabled = bool(spec["noise_enabled"])` and uses that value in `capture_role`, including the `startup` role. The archived R17 seed-42 trial has `scenario_spec.noise_enabled = true`. This does not introduce a new sensor-result field or direct ground-truth feedback. E05 now formalizes the two benchmark scopes: the base fairness contract remains unchanged, and APSV-01D A0 uses the scenario-level noise policy. Do not claim identical startup-noise conditions across benchmarks.

### F8 — Physics and calibration limits remain

The M2 simulator is a simplified linear RGB model: no Bayer CFA, spectral response, rolling shutter, or optics/PSF model; exposure is uniform and gain is applied after charge saturation. The APSV online estimator uses this model to derive radiance-like proxies and a model-based clipping probability. Its thresholds remain explicitly uncalibrated, and no physical-camera validation has occurred. This is a model-validity/calibration limitation, not an observed information leak.

## Static regression tests added

`tests/test_apsv_controller_information_boundary.py` adds five static regression tests for the contract field set, controller-view projection, S4 command arguments, M4/M5 sensor-derived inputs, post-command evaluation captures, A0 delegation/A1–A3 lock, startup scope, and all nine archived noise-enabled trial specifications. The tests do not instantiate or modify M5. The current local evidence bundle does not contain the complete M5 source tree, so this new test module was syntax-compiled locally but is scheduled for execution in the full-checkout GitHub Actions workflow.

## Gate decision and next steps

- **Preliminary static boundary result:** no direct ground-truth feedback path was found in the inspected A0/M5 S4 call graph.
- **Open issue 1:** specify how a trusted clean startup is established and how scene stability/benignity is qualified.
- **Scope note (resolved by E05):** the base fairness and multi-scenario robustness startup-noise settings are distinct; preserve both contracts and do not conflate their conditions.
- **Still pending:** A0 parity, E03 full-archive characterization, and E04 static-boundary CI. Seven workflow runs (`52804860056`, `52806722915`, `52810101840`, `52810309396`, `52810980953`, `52812563617`, `52812945913`) were queued at last check; run `52812563617` predates the E05 scope-contract commit, while latest run `52812945913` includes the E05 contract/protocol and static checks.
- **No unlock:** A1–A3 remain locked. Do not modify M5, integrate the APSV estimator, start the controlled ablation, train M6, access the independent test partition, or claim physical-camera validation until the existing gates and these startup assumptions are resolved.
