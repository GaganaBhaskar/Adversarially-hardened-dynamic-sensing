# M5-RECOVERY-01A — quantization-aware exposure-recovery candidate

**29 December 2026 | Engineering prototype; not integrated or scientifically validated.** Motivated by RW-DEMO-01D's observed clipping/recovery-fidelity trade-off, this isolated candidate replaces only the proposed confirmed-clear upward step, not disturbance detection, protection, rollback, cooldown, reference initialization or the frozen DADRC implementation.

## Physics-informed command

For a fixed-gain, uncensored linear sensor, let current exposure be E, gain g, maximum observed ADC code k and ADC maximum A. The quantization-inclusive upper normalized response is U = (k + 0.5)/A. The applicable saturation ceiling is C = min(1, g), accounting for full-well saturation before gain and ADC saturation after gain. Require the next-frame optical rate at every sample to rise by no more than a specified factor B >= 1. With a headroom fraction 0 < h < 1 and maximum multiplicative step S > 1, propose:

**E_next = min(E_ref, S E, E h C / (B U)).**

If the cap admits no increase, hold. This is a conditional bound, not an unconditional defense guarantee. Any censored sample, top ADC code, ambiguous full-well headroom, missing clear confirmation, ACTIVE tracker, UNKNOWN/PRESENT evidence, failed probe, cooldown, unsupported linear/noise-free response or changing gain excludes an upward proposal. The maximum must cover all RGB samples, including low-signal samples. The proposal is provisional until the next observation; the existing safety and rollback branches must retain priority. The prototype computes limits with exact rational arithmetic and rounds a float command downward if required.

## Deterministic engineering fixtures

| Check | Result |
|---|---:|
| Unit tests | 13/13 |
| Enumerated 8-bit code / gain / growth / margin cases | 11,520/11,520 |
| Upward decisions satisfying the exact conditional bound | 5,502 |
| Hold decisions | 6,018 |
| Unbounded next-frame recurrence counterexample | Explicitly demonstrated |

A fixed, ideal linear scalar fixture starts at 1 ms after clear confirmation, has nominal 16 ms exposure and normalized peak response 0.04 per ms. With illustrative h=0.9, B=1.1, S=2, the candidate commands 1 → 2 → 4 → 8 → 16 ms (4 upward commands); the historical 1.10 initial and 1.20 subsequent geometric *step formula* needs 16 commands. This is a constructed arithmetic fixture only, not full DADRC, an empirical speedup, a calibrated parameter choice or a prediction of camera performance. No real-image trace was rerun or used for parameter fitting; no scientific optimizer update, independent-test access or changed frozen benchmark.

## Next verification

Before any scientific comparison, approve the candidate protocol, integrate only at the original confirmed-clear upward-command site, and verify exact baseline behavior for all other paths, full-readout summaries, one-frame command application, probe rollback and recurrence. Evaluate on authorized development data, with clipping, reference deviation, quantization, recovery and downstream utility measured jointly. Noise, temporal rate-bound violations, actual camera gain/exposure behaviour and embedded complexity need separate validation. Exact rational arithmetic is a scalar reference implementation, not an embedded implementation or timing claim.
