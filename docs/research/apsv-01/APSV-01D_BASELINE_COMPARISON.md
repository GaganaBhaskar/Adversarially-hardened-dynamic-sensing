# Defense vs baselines (simulation only)

R17 and R20 disturbed frames, seeds 42, 123, 2026 (60 frames per scenario).
Script: `experiments/apsv_01/run_baseline_comparison.py`. MAE is in scene radiance units.

| Scenario / method | MAE vs incident light | MAE outside disturbance | Clipped |
|---|---|---|---|
| R17 fixed 10 ms | 0.121 | 0.0172 | 3.98% |
| R17 fixed 2.5 ms | 0.056 | 0.0351 | 0.00% |
| R17 S4 defense | 0.042 | 0.0230 | 0.20% |
| R17 fusion 10+2.5 ms | 0.031 | 0.0172 | 0.00% |
| R20 fixed 10 ms | 0.043 | 0.0121 | 1.29% |
| R20 fixed 2.5 ms | 0.040 | 0.0252 | 0.00% |
| R20 S4 defense | 0.026 | 0.0161 | 0.03% |
| R20 fusion 10+2.5 ms | 0.021 | 0.0121 | 0.00% |

Fusion was better than S4 on all three measures in R17 and R20. It uses two captures
per frame, and the simulation has no motion between them, which favours fusion.
2.5 ms was not tuned. Perception (mIoU) and physical cameras were not tested.
