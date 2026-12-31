"""Save one disturbed R17 frame (seed 42) reconstructed three ways."""
import json
import runpy
from pathlib import Path

import numpy as np
import torch

b = runpy.run_path("experiments/apsv_01/run_baseline_comparison.py")
H, capture = b["H"], b["capture"]
old = json.loads(Path("results/module5/multi_scenario_robustness/trials/R17_seed_42.json").read_text())
h = H(old["scenario_spec"], trial_seed=42)
s4 = [f["applied_exposure_ms"] for f in h.run_a0()["frames"]]
active = [f for f in range(len(s4)) if h.scenario.frame(f).disturbance_active]
f = active[len(active) // 2]
d = h.scenario.frame(f)
long, short = capture(h, d, f, 10.0, 8), capture(h, d, f, 2.5, 9)
np.savez("example_frames.npz", frame=f, truth=d.observed_scene.numpy(), fixed=long[0].numpy(),
         s4=capture(h, d, f, s4[f], 8)[0].numpy(),
         fusion=torch.where(long[1], short[0], long[0]).numpy())
