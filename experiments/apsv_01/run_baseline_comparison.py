"""S4 defense vs fixed exposure and two-exposure fusion (simulation only)."""
import csv
import runpy
from pathlib import Path

import torch

a1 = runpy.run_path("experiments/apsv_01/run_a1_shadow.py")
H, Config, sim = a1["APSVRobustnessHarness"], a1["SensorConfig"], a1["simulate_sensor"]


def capture(h, data, frame, exposure, role):
    cfg = Config(**{**{k: getattr(h.initial_config, k) for k in Config.__dataclass_fields__},
                    "exposure_ms": exposure})
    r = sim(data.observed_scene, cfg, add_noise=h.noise_enabled,
            seed=(h.trial_seed * 100000 + frame * 10 + role) % 2**32)
    scale = exposure * cfg.gain * cfg.electrons_per_unit_ms / cfg.full_well_electrons
    return r["adc_output"].double() / (2**cfg.adc_bits - 1) / scale, r["saturated"] | r["adc_clipped"]


def run(trial):
    import json
    old = json.loads(Path(f"results/module5/multi_scenario_robustness/trials/{trial}.json").read_text())
    h = H(old["scenario_spec"], trial_seed=old["seed"])
    s4 = [f["applied_exposure_ms"] for f in h.run_a0()["frames"]]
    rows = []
    for f, s4_exposure in enumerate(s4):
        d = h.scenario.frame(f)
        if not d.disturbance_active and old["scenario_spec"]["scenario_id"] != "R18":
            continue
        long = capture(h, d, f, 10.0, 8)
        short = capture(h, d, f, 2.5, 9)
        methods = {
            "fixed_10ms": long,
            "fixed_2.5ms": short,
            "s4_defense": capture(h, d, f, s4_exposure, 8),
            "fusion_10+2.5ms": (torch.where(long[1], short[0], long[0]), long[1] & short[1]),
        }
        outside = (d.disturbance_map < 0.01).expand_as(d.benign_scene)
        for name, (rec, clipped) in methods.items():
            rows.append({
                "trial": trial, "frame": f, "method": name,
                "mae_incident": (rec - d.observed_scene.double()).abs().mean().item(),
                "mae_outside": (rec - d.benign_scene.double()).abs()[outside].mean().item(),
                "clipped": clipped.double().mean().item(),
            })
    return rows


if __name__ == "__main__":
    rows = [r for s in (42, 123, 2026) for sc in ("R17", "R18", "R20") for r in run(f"{sc}_seed_{s}")]
    out = Path("results/apsv_01d/baselines")
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "disturbed_frames.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for sc in ("R17", "R18", "R20"):
        for m in ("fixed_10ms", "fixed_2.5ms", "s4_defense", "fusion_10+2.5ms"):
            g = [r for r in rows if r["trial"].startswith(sc) and r["method"] == m]
            mean = lambda k: sum(r[k] for r in g) / len(g)
            print(f"{sc} {m:16s} n={len(g)} incident={mean('mae_incident'):.5f} "
                  f"outside={mean('mae_outside'):.5f} clipped={100*mean('clipped'):.3f}%")
