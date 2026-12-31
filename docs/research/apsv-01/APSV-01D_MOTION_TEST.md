# Motion test: S4 vs two-exposure fusion (simulation only)

Disturbed frames of R17 and R20, seeds 42, 123, 2026; frame width 256 px. The whole scene
shifts horizontally between fusion's captures. No alignment or deghosting, so this is a
plain fusion baseline. Script: `experiments/apsv_01/run_motion_test.py`.

MAE vs incident light (scene radiance units, borders cropped):

| Shift (px) | R17 long ref | R17 short ref | R20 long ref | R20 short ref |
|---|---|---|---|---|
| 0 | 0.0334 | 0.0334 | 0.0221 | 0.0221 |
| 1 | 0.0362 | 0.0588 | 0.0227 | 0.0362 |
| 2 | 0.0419 | 0.0942 | 0.0242 | 0.0574 |
| 4 | 0.0557 | 0.1644 | 0.0279 | 0.1018 |
| 8 | 0.0826 | 0.2931 | 0.0356 | 0.1843 |
| 16 | 0.1375 | 0.5493 | 0.0520 | 0.3475 |
| S4 (one capture) | 0.0446 | 0.0446 | 0.0279 | 0.0279 |

With the long capture as reference, fusion stayed ahead up to 2 px; S4 was better at
4 px in R17, level at 4 px in R20, and better from 8 px. With the short capture as
reference, S4 was better from 1 px. S4 is modelled without motion blur. Aligned fusion,
local motion and physical cameras were not tested.
