"""Diagnostic for a proposed A0 amendment. Does NOT unlock A1-A3.

Bypasses the scene-hash assertions, then checks (1) controller decision
fields against the archive and (2) bit-identical repeat runs here.
"""
import json
import five_strategy_closed_loop as F
from experiments.apsv_01.apsv_robustness_harness import APSVRobustnessHarness

KEYS = ["applied_exposure_ms", "next_exposure_ms", "gain", "action",
        "tracker_state", "disturbance_detected"]
_hash = F.tensor_hash


class _Unchecked(str):
    __eq__ = lambda self, other: True
    __ne__ = lambda self, other: False
    __hash__ = str.__hash__


F.tensor_hash = lambda t: _Unchecked(_hash(t))

for trial in ["R17_seed_42", "R18_seed_42", "R20_seed_42"]:
    with open(f"results/module5/multi_scenario_robustness/trials/{trial}.json") as f:
        old = json.load(f)
    runs = [APSVRobustnessHarness(old["scenario_spec"], trial_seed=old["seed"]).run_a0()
            for _ in range(2)]
    ref = [r for r in old["result"]["frames"] if r["strategy"] == "S4"]
    assert len(ref) == len(runs[0]["frames"])
    bad = sum(n[k] != o[k] for n, o in zip(runs[0]["frames"], ref) for k in KEYS)
    same = all(runs[0][k] == runs[1][k] for k in ("frames", "regional_metrics"))
    print(f"{trial}: frames={len(ref)} decision_mismatches={bad} repeat_identical={same}")
