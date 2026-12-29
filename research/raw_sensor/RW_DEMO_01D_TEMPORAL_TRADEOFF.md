# RW-DEMO-01D — temporal trade-off in defensive sensing

**29 December 2026 | Post-hoc diagnostic of the accepted RW-DEMO-01C traces. Two real RAW captures of the same scene, modeled optical disturbance, noise disabled; not physical optical attack or hardware validation.**

## Question
Does reducing clipping during a disturbance necessarily improve information preservation over the complete closed-loop sequence? The 240 archived frame records (2 captures × 2 matched arms × 60 frames) were admitted by exact archive/manifest verification; JSON and CSV records matched. No new replay, source-image array interpretation, inference, training, threshold changes or independent-test access. The next-frame command relationship and archived phase summaries were checked before computing new descriptive phase statistics. Fixed exposure/gain and adaptive DADRC were compared within each capture, starting at 30 ms; means average both captures equally.

| Metric | Fixed | DADRC |
|---|---:|---:|
| Disturbance mean clipped fraction (frames 10–29) | 29.16% | 3.68% |
| Disturbance mean uncensored observation coverage | 70.84% | 96.32% |
| Disturbance clean-reference MAE | 0.26099 | 0.23627 |
| Recovery clean-reference MAE (frames 30–59) | 0.00000 | 0.14440 |
| Whole-sequence clean-reference MAE (frames 0–59) | 0.08700 | 0.15096 |
| Disturbance mean relative quantization-step multiplier | 1.00× | 24.00× |

The adaptive controller reduced average disturbance clipping by 87.39% relative (25.48 percentage points absolute) and lowered disturbance clean-reference MAE by 9.47%. In both captures, the first disturbed frame had identical clipping under both arms; after a one-frame command delay and successive protection steps, clipping reached zero at frame 15 and stayed zero through the disturbance. Recovery restored nominal exposure at frame 51, 21 frames after the modeled event ended. No physical time in seconds is inferred. Over the **complete** 60-frame sequence, DADRC increased clean-reference MAE by 73.52%, despite lower clipping, because recovering from conservative exposure took additional frames.

The clean-reference MAE is a sensor-output deviation from the nominal clean reference, not perception quality or calibrated radiance accuracy. The quantization-step multiplier describes modeled exposure/gain normalization; conditional radiance-proxy reconstruction errors on differing uncensored supports must not be equated to like-for-like fidelity. Both captures are from the same scene, so this is not independent statistical generalization.

## Engineering implication
A clipping-only objective can reward a defense that sacrifices temporal image fidelity. For future approved experiments, evaluate event and recovery jointly, using complementary saturation burden, reference deviation, quantization cost, and downstream task performance; design an exposure-recovery policy that makes this trade-off explicit. No recovery-policy change or threshold tuning was executed. The frozen synthetic benchmark, seven-module architecture and previous RW-DEMO-01C conclusions are unchanged.
