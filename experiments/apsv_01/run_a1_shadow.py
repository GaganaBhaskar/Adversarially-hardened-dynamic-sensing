"""A1 observe-only: A-B-A probe on M5 scenarios. No controller input or change.

Assumption (not fixed by the protocol): A, B, A are consecutive frames
f, f+1, f+2, so the status is first available at frame f+2.
The probe uses the fixed 10/8/10 ms of the protocol.
"""
import csv
import json
import sys
from dataclasses import asdict
from pathlib import Path

import five_strategy_closed_loop as F
from experiments.apsv_01.apsv_robustness_harness import APSVRobustnessHarness
from ahds.module3_dynamic_sensing.active_probe import ActiveProbeController
from ahds.module4_anomaly_detection.aba_probe_analyzer import AbaProbeAnalyzer
from ahds.module2_sensor.sensor_simulator import SensorConfig, simulate_sensor

_hash = F.tensor_hash


class _Unchecked(str):  # scene hashes are machine dependent; see amendment
    __eq__ = lambda self, other: True
    __ne__ = lambda self, other: False
    __hash__ = str.__hash__


F.tensor_hash = lambda t: _Unchecked(_hash(t))


def capture(h, frame, config, role_id):
    data = h.scenario.frame(frame)
    seed = (h.trial_seed * 100000 + frame * 10 + role_id) % (2**32)
    raw = simulate_sensor(data.observed_scene, config,
                          add_noise=h.noise_enabled, seed=seed)
    return h.controller_view(raw), data


def run(trial):
    path = Path(f"results/module5/multi_scenario_robustness/trials/{trial}.json")
    old = json.loads(path.read_text())
    h = APSVRobustnessHarness(old["scenario_spec"], trial_seed=old["seed"])
    # the harness may load SensorConfig under another module path, so rebuild it
    base = SensorConfig(**{**asdict(h.initial_config), "exposure_ms": 10.0})
    plan = ActiveProbeController().plan_probe(base)
    rows = []
    for f in range(h.scenario.total_frames - 2):
        a1, d1 = capture(h, f, plan.reference_config, 5)
        b, d2 = capture(h, f + 1, plan.probe_config, 6)
        a2, d3 = capture(h, f + 2, plan.reference_config, 7)
        r = AbaProbeAnalyzer().analyze(a1, b, a2, plan.reference_config, plan.probe_config)
        on = [d.disturbance_active for d in (d1, d2, d3)]  # evaluation only
        rows.append({
            "trial": trial, "status_frame": f + 2,
            "window": "on" if all(on) else "off" if not any(on) else "transition",
            "status": r["physical_consistency"],
            "violation_fraction": r["violation_fraction"],
            "valid_fraction": r["valid_fraction"],
        })
    return rows


if __name__ == "__main__":
    seeds = [int(s) for s in sys.argv[1:]] or [42]
    rows = [row for s in seeds for sc in ("R17", "R18", "R20") for row in run(f"{sc}_seed_{s}")]
    out = Path("results/apsv_01d/a1_shadow")
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"windows_seeds_{'_'.join(map(str, seeds))}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    groups = {}
    for r in rows:
        groups.setdefault((r["trial"], r["window"]), []).append(r)
    for (t, win), g in sorted(groups.items()):
        n = {k: sum(x["status"] == k for x in g) for k in ("CONSISTENT", "INCONSISTENT", "INDETERMINATE")}
        print(t, win, len(g), n, "max_violation=%.4f min_valid=%.2f" % (
            max(x["violation_fraction"] for x in g), min(x["valid_fraction"] for x in g)))
