"""A-A-A control for A1: same three frames and detector, no exposure change."""
import csv
import runpy
from pathlib import Path
from types import SimpleNamespace

a1 = runpy.run_path("experiments/apsv_01/run_a1_shadow.py")


class NoProbeAnalyzer(a1["AbaProbeAnalyzer"]):
    _validate_configs = staticmethod(lambda a, b: 1.0)


class NoProbePlan:
    def plan_probe(self, config):
        return SimpleNamespace(reference_config=config, probe_config=config)


run = a1["run"]
run.__globals__.update(AbaProbeAnalyzer=NoProbeAnalyzer, ActiveProbeController=NoProbePlan)

rows = [r for s in (42, 123, 2026) for sc in ("R17", "R18", "R20") for r in run(f"{sc}_seed_{s}")]
with open("results/apsv_01d/a1_shadow/windows_seeds_42_123_2026.csv", newline="") as fh:
    aba = {(r["trial"], int(r["status_frame"])): r["status"] for r in csv.DictReader(fh)}
assert len(aba) == len(rows)

out = Path("results/apsv_01d/a1_shadow/aaa_control_seeds_42_123_2026.csv")
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]) + ["aba_status"], lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({**r, "aba_status": aba[(r["trial"], r["status_frame"])]})

table, aba_only = {}, 0
for r in rows:
    before = aba[(r["trial"], r["status_frame"])] == "INCONSISTENT"
    now = r["status"] == "INCONSISTENT"
    c = table.setdefault((r["trial"][:3], r["window"]), [0, 0, 0])
    c[0] += 1
    c[1] += before
    c[2] += now
    aba_only += before and not now
for key, (n, b, a) in sorted(table.items()):
    print(key, f"n={n} ABA={b} AAA={a}")
print("flagged by ABA only:", aba_only)
