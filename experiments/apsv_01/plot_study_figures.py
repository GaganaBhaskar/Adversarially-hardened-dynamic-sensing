"""Draw the study figures. Run make_example_frames.py first."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path("docs/research/apsv-01/figures")
OUT.mkdir(parents=True, exist_ok=True)

rows = list(csv.DictReader(open("results/apsv_01d/baselines/motion_test.csv")))
shifts = [0, 1, 2, 4, 8, 16]
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for ax, sc, title in zip(axes, ("R17", "R20"), ("R17: steady source", "R20: pulsing source")):
    def mean(method, shift):
        v = [float(r["mae_incident"]) for r in rows if r["trial"].startswith(sc)
             and r["method"] == method and int(r["shift_px"]) == shift]
        return sum(v) / len(v)
    x = range(len(shifts))
    ax.plot(x, [mean("s4_defense", 0)] * len(shifts), "k--", label="S4 (one capture)")
    ax.plot(x, [mean("long_is_reference", s) for s in shifts], "o-", label="Fusion, long reference")
    ax.plot(x, [mean("short_is_reference", s) for s in shifts], "s-", label="Fusion, short reference")
    ax.set_xticks(list(x), shifts)
    ax.set_yscale("log")
    ax.set_title(title)
    ax.set_xlabel("Shift between captures (px)")
axes[0].set_ylabel("MAE vs incident light (log scale)")
axes[0].legend(fontsize=8)
fig.suptitle("One adapted exposure vs unaligned two-exposure fusion (simulation)")
fig.tight_layout()
fig.savefig(OUT / "motion_crossover.png", dpi=160)

z = np.load("example_frames.npz")
truth = z["truth"]
vmax = float(np.quantile(truth, 0.995))
names = [("truth", "Incident light"), ("fixed", "Fixed 10 ms"), ("s4", "S4 defense"),
         ("fusion", "Fusion 10 + 2.5 ms")]
errors = {k: np.abs(z[k] - truth).mean(0) for k, _ in names[1:]}
emax = float(max(np.quantile(e, 0.99) for e in errors.values()))
fig, axes = plt.subplots(2, 4, figsize=(12, 6.2))
for i, (key, title) in enumerate(names):
    axes[0, i].imshow(np.clip(z[key].transpose(1, 2, 0) / vmax, 0, 1) ** (1 / 2.2))
    axes[0, i].set_title(title)
    if key == "truth":
        axes[1, i].axis("off")
    else:
        im = axes[1, i].imshow(errors[key], cmap="magma", vmin=0, vmax=emax)
        axes[1, i].set_title(f"Error, mean {errors[key].mean():.3f}", fontsize=10)
for ax in axes.flat:
    ax.set_xticks([])
    ax.set_yticks([])
fig.colorbar(im, ax=axes[1, :].tolist(), shrink=0.8)
fig.suptitle(f"R17, seed 42, frame {int(z['frame'])}, static scene (simulation)")
fig.savefig(OUT / "static_example.png", dpi=140, bbox_inches="tight")
