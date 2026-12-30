# APSV-01D-01 / E02 — Frozen-baseline A0 harness wrapper

**Status:** A0 wrapper and parity comparator implemented and unit-tested; full A0 replay NOT executed.  
**Research branch:** `research/apsv-01a-active-physical-self-verification`  
**A0 wrapper implementation commit:** `c4a01587a20bc459ae193618363486eb6ff1d2fb`  
**A0 wrapper hardening commit:** `c811859f1047ce549eb5a11555aa74bedd8630f0`  
**A0 test commit:** `dc6de22e884e1ed2fc5248b37e6aced50471b667`

## Scope

This substage adds an APSV-specific harness wrapper without modifying the existing M5 S0–S4 implementation. It deliberately implements only A0. A1–A3 remain locked until A0 parity is accepted and clean-only non-inferiority/recovery limits are frozen.

## Implementation

Added:

- `experiments/apsv_01/apsv_robustness_harness.py`
- `tests/test_apsv_a0_parity.py`

`APSVRobustnessHarness.run_arm("A0")` delegates directly to the parent `RobustnessHarness.run_robust_strategy("S4")` and returns that result unchanged. No APSV signal, diagnostic, sensor-view field, controller branch, or state mutation is inserted into A0.

The parity comparator filters archived M5 trial records to S4 and compares every saved frame-record field and every saved regional-metric field. It reports numeric tolerances, maximum absolute/relative errors, record counts, mismatch count, and a bounded mismatch sample. The archived M5 JSON does not contain observation tensors, so tensor-level parity is explicitly not claimed.

Three opt-in integration tests are prepared for R17, R18 and R20 at seed 42. Each test writes a compact JSON parity report to `results/apsv_01d/a0_parity/` before asserting the result. Set `AHDS_RUN_APSV_A0_PARITY=1` to run the full deterministic S4 replays against the archived trials. They are skipped by default so a normal unit-test run cannot accidentally launch the full baseline replay.

## Verification

- **17 unit tests passed** across E01 online observability and E02 A0 wrapper/comparator.
- **3 full-replay integration tests skipped by design** because `AHDS_RUN_APSV_A0_PARITY` was not enabled.
- Python compile check passed.
- The isolated local test used a temporary stub for the M5 `RobustnessHarness` base class to test the wrapper's direct-delegation contract. The stub is not part of the repository or evidence bundle. The three opt-in integration tests import the real repository base class and archived trial files when run in the complete AHDS checkout.

## Evidence boundary

A0 delegation and comparison logic are unit-tested; actual A0 parity is NOT yet verified. No full M5 S4 replay, disturbance smoke test, A1–A3 execution, controlled ablation, M5 modification, M6 training, independent-test access, or physical-camera validation occurred in this substage.

## Next substage

Run the opt-in A0 parity tests in the complete AHDS environment:

```bash
AHDS_RUN_APSV_A0_PARITY=1 pytest -q tests/test_apsv_a0_parity.py
```

Do not unlock A1–A3 until all three scenario replays pass and clean-only non-inferiority/recovery limits are frozen.
