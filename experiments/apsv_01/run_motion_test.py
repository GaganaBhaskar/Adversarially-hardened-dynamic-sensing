"""Fusion vs S4 when the scene shifts between fusion's two captures (simulation).

The whole scene (source included) moves horizontally by `shift` pixels. No alignment,
deghosting or motion blur. Truth is the scene at the reference capture. S4 uses one
capture at the reference time, so it is unaffected. Wrapped border columns are cropped.
"""
import csv
import json
import runpy
from pathlib import Path
from types import SimpleNamespace

import torch

b = runpy.run_path("experiments/apsv_01/run_baseline_comparison.py")
H, capture = b["H"], b["capture"]
SHIFTS = (0, 1, 2, 4, 8, 16)
EDGE = max(SHIFTS)

rows, size = [], None
for seed in (42, 123, 2026):
    for sc in ("R17", "R20"):
        trial = f"{sc}_seed_{seed}"
        old = json.loads(Path(f"results/module5/multi_scenario_robustness/trials/{trial}.json").read_text())
        h = H(old["scenario_spec"], trial_seed=old["seed"])
        s4 = [f["applied_exposure_ms"] for f in h.run_a0()["frames"]]
        for f, exposure in enumerate(s4):
            d = h.scenario.frame(f)
            if not d.disturbance_active:
                continue
            truth = d.observed_scene.double()
            size = truth.shape[-1]
            err = lambda rec: (rec - truth).abs()[..., EDGE:-EDGE].mean().item()
            rows.append({"trial": trial, "frame": f, "method": "s4_defense", "shift_px": 0,
                         "mae_incident": err(capture(h, d, f, exposure, 8)[0])})
            for shift in SHIFTS:
                moved = SimpleNamespace(observed_scene=torch.roll(d.observed_scene, shift, -1))
                for order in ("long_is_reference", "short_is_reference"):
                    long_first = order == "long_is_reference"
                    long = capture(h, d if long_first else moved, f, 10.0, 8)
                    short = capture(h, moved if long_first else d, f, 2.5, 9)
                    rec = torch.where(long[1], short[0], long[0])
                    rows.append({"trial": trial, "frame": f, "method": order,
                                 "shift_px": shift, "mae_incident": err(rec)})

out = Path("results/apsv_01d/baselines/motion_test.csv")
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("frame width", size)
for sc in ("R17", "R20"):
    for method in ("s4_defense", "long_is_reference", "short_is_reference"):
        for shift in SHIFTS:
            g = [r["mae_incident"] for r in rows if r["trial"].startswith(sc)
                 and r["method"] == method and r["shift_px"] == shift]
            if g:
                print(sc, method, shift, len(g), f"{sum(g) / len(g):.5f}")
