# APSV-01D-01: A-A-A control (negative result)

Simulation only. R17, R18, R20; seeds 42, 123, 2026; consecutive frames f, f+1, f+2;
same detector and thresholds as A-B-A. Run with `experiments/apsv_01/run_aaa_control.py`.

| Windows | A-B-A flagged | A-A-A flagged |
|---|---|---|
| R17 and R20 source on/off transitions | 24 of 24 | 24 of 24 |
| R20 pulse fully on | 18 of 54 | 25 of 54 |
| R17 steady source fully on | 0 of 54 | 0 of 54 |
| Source off (all scenarios) | 0 | 0 |

No window was flagged by A-B-A alone. In these tests the exposure probe added no
detection over comparing unperturbed frames. This does not cover physical cameras,
other probe sizes or timings, or motion.
