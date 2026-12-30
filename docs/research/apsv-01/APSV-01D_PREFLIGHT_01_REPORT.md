# APSV-01D-PREFLIGHT-01 — M5 observability alignment report

**Status:** PREFLIGHT COMPLETE — controlled M5 ablation remains pending.  
**Scope:** Retrospective diagnostic only; no M5 rerun or controller modification.

## Dataset and execution

The preflight selected the nine existing noise-enabled M5 trials: scenario families R17, R18 and R20, each with seeds 42, 123 and 2026. These contain five strategies and 60 frames per strategy, giving **2,700 frame rows**. Each frame's observability was evaluated on a 128×128 sample grid (16,384 pixels) and joined to its existing M5 full-region metrics.

The 17 noise-disabled M5 trials were excluded because they do not match the shot/read-noise assumptions used by APSV-01C. M5 was not rerun. No M5 code or controller settings were changed.

The full per-frame result table was generated using a deterministic implementation of the M1 scene-generation rules and APSV-01C M2 observability equations. Two representative frames were independently checked with the Python `PixelObservabilityAnalyzer`:

- R17 / seed 42 / S0 / frame 10: reliable 0.9574585, recoverable-only 0.0007935, unobservable 0.0417480, predicted clipping-risk fraction 0.0425415.
- R20 / seed 42 / S0 / frame 10: reliable 1.0, recoverable-only 0, unobservable 0, predicted clipping-risk fraction 0.

The checked-in Python reproduction runner and its helper tests are provided. The full 2,700-row Python rerun was not executed in this environment; the current result table is the deterministic parity implementation, with the two frame-level Python checks above.

## Main results

| Comparison | Result | Interpretation |
|---|---:|---|
| Predicted 1% clipping-risk fraction vs M5 censored ratio | Pearson r = **0.99928**, 95% trial-cluster bootstrap CI [0.99892, 0.99937] | Near identity; model-consistency check, not independent validation |
| Clipping-risk fraction vs M5 censoring absolute error | MAE **0.000164**, RMSE 0.000634; all 2,700 frames within 1 percentage point | Very close numerical agreement under the shared M2 model |
| Observed unobservable fraction vs M5 censored ratio | r = **0.99767**, CI [0.99037, 0.99901] | Unobservable class is strongly dominated by clipping in these trials |
| Clean unobservable fraction vs M5 clean radiance-reconstruction MAE | r = **0.19612**, CI [0.15886, 0.33033] | Weak association |
| Observed unobservable fraction vs M5 radiance-reconstruction MAE | r = **0.29041**, CI [0.25988, 0.31987] | Weak pooled association; phase-confounded |
| APSV reliable fraction vs M5 valid-observation coverage | r = **−0.02680**, CI [−0.08359, 0.03729] | No evidence that the two metrics are interchangeable |

The pooled observed-unobservable/radiance-MAE association does not hold consistently within phases: in the disturbance phase it is **r = −0.13175**; in recovery it is **r = 0.20746**. The clean phase has no useful correlation because the relevant values have no variation. This is a warning against interpreting pooled correlations as a stable per-frame quality predictor.

## Important counterexample

In R20 / seed 42 / S0 / frame 10, the pulse-disturbed scene is fully classified as reliable by the APSV-01C observability model: unobservable fraction 0, predicted clipping risk 0, and M5 censored ratio 0. Yet the M5 full-region radiance-reconstruction MAE is approximately **0.6775**. The pixels are measurable under the model, but the measured scene is still strongly distorted by the optical disturbance.

This demonstrates that **physical observability is not semantic trust and is not attack detection**. It also explains why APSV active-probe consistency (M3/M4) must remain separate from the per-pixel observability classes.

## Decisions and implications

1. Keep clipping risk, SNR/quantization quality, active-probe consistency and reconstruction error as separate signals. Do not collapse them into one trust score.
2. Do not equate APSV reliable pixels with M5 valid-observation coverage.
3. Do not feed the APSV-01C class map into M5 or M6 yet.
4. The next controlled APSV-01D ablation should preserve frozen M5 baselines and include an explicit clean-reference MAE guard and temporal recovery-smoothness term. Evaluate clipping, dark/midtone SNR, clean-reference MAE and recovery smoothness separately.

## Limitations

- Only three noise-enabled scenario families and nine trial/seed clusters were analyzed.
- Observability was sampled at stride 2, not evaluated over every pixel of the full 256×256 frames.
- The M5 and APSV calculations share M2 assumptions and reconstructed scenes; the near-perfect clipping agreement is not independent evidence.
- The thresholds remain uncalibrated and no physical camera data were used in this preflight.
- The full Python reproduction runner has not yet been executed over all nine trial files in this environment; two representative frame checks and three unit tests passed.
- No M6 training, independent-test access or physical camera validation occurred.

## Artifacts

See `APSV-01D_INDEX.md` and the files under `results/apsv_01d/`. The 2,700-row frame table is committed to the research branch; the evidence bundle contains the protocol, report, code, tests and compact summaries.
