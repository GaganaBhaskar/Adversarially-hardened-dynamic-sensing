# M6-DEV-DIAG-01 — post-hoc development error analysis

**29 December 2026 | Exploratory initial-state diagnostic, not trained-model, physical-attack or independent-test performance.**

This analysis reuses the 32 development target masks and 128 frozen prediction masks archived during M6-DEV-EVAL-01. No inference, training, raw source-image access or reserved independent test access was performed. The sealed evidence and archived prediction byte hashes were verified; the summed per-image confusion matrices match the accepted global confusion matrices exactly for R0–R3 (1,990,068 valid pixels each).

| Configuration | Foreground mIoU | Image-resampling 95% percentile interval | Predicted pedestrian pixel fraction | Pedestrian precision |
|---|---:|---:|---:|---:|
| R0 | 32.45% | 25.80–36.89% | 0.370% | 22.406% |
| R1 | 32.11% | 26.07–35.96% | 0.285% | 21.846% |
| R2 | 6.79% | 4.65–9.30% | 78.955% | 0.089% |
| R3 | 6.79% | 4.65–9.30% | 78.955% | 0.089% |

Target pedestrian prevalence is only 0.220% (4,374/1,990,068 pixels). R2/R3 are byte-identical and label 1,547,214 background pixels as pedestrians, explaining why low target-component miss counts alone are not reliable evidence of better detection. R0 has a pedestrian false-positive rate of 0.288%; R2/R3 have 79.059%. R0 misses 46/52 small target pedestrian components, R1 49/52 and R2/R3 30/52, but the latter's severe false positives invalidate a simplistic interpretation of this comparison.

Paired image-index resampling: 10,000 draws of 32 images with replacement, identical indices for all configurations, NumPy 2.3.5 seed 20261229. For each draw, sum 4×4 confusion matrices across sampled images, calculate class IoU excluding ignored pixels (255), then average present foreground classes. Report empirical 2.5th–97.5th percentiles, not pixel-level independence or confirmatory confidence intervals. R1−R0 global delta −0.34 percentage points (resampling interval −3.36 to +3.03 pp; 13 higher, 1 equal, 18 lower image-wise). R2/R3−R0 −25.65 pp (−30.11 to −19.13 pp; 1 higher, 31 lower). The image correlations and sampling representativeness are not established; these intervals describe sensitivity within the fixed exploratory development set, not generalization or causal architecture effects.

**Interpretation:** the R0/R1 starting points are close on this dataset, while the spatial variants exhibit a pronounced background-to-pedestrian collapse at initialization. No final architecture is promoted or rejected by this post-hoc check. Controlled training under the explicitly approved protocol, paired evaluation on the prespecified development data and later separately authorized independent testing remain needed. The seven-module architecture, frozen synthetic evidence, and historical release tags remain unchanged.
