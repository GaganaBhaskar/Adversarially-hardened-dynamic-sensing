# AHDS — Integrated Scientific Findings

## Experimental scope

The integrated comparative evaluation contains 4,320 system-frame
observations, 1,440 matched frame groups, six scenarios and four
unique synthetic scenes. The frozen perception model is epoch 38.

## Physical protection

In the canonical controlled scenario, S4 reduces physical censoring
relative to S0 by
95.00%.

Across 20 disturbance trials, S4 achieves lower censoring than S0
in 17 trials, equals S0 in three trials, and is worse in none.
S4 does not achieve lower censoring than S2.

## Persistent disturbance awareness

Active disturbance recall, including unknown active frames, is
94.15%. Detection on uncensored active frames is
93.43%.

Benign events can also produce positive disturbance evidence.
These results do not establish malicious-intent classification.

## Defensive recovery

S4 restores 18 of 21 episodes, compared with three for S2.
S3 and S4 restore the same number of episodes.

Among restored episodes, S4 has a mean delay of
4.6111 frames, compared with
6.1667 for S3.

## Semantic preservation

Relative to unprotected dynamic sensing, AHDS improves event-active
foreground mIoU in 4 of five scenarios, ties in 1,
and degrades in 0.

AHDS does not universally outperform static full-frame sensing.
Reduced physical censoring does not guarantee semantic restoration.

## Sensing efficiency

AHDS retains 25.2003% ideal sample
reduction in final computational profiling, compared with
59.4006% for unprotected dynamic sensing.

Defensive expansion of observation coverage trades sampling efficiency
for physical protection and semantic preservation.

## Computational optimization

The matched P0/P1 experiment establishes a
20.2773% median controller latency reduction
and 29.1853% p95 reduction.

Final AHDS controller p95 is 26.6880 ms.
The controller target is 5.00 ms.

Target met: False.

Final end-to-end timing is execution-condition dependent and should
not be interpreted as a causal estimate of pooling optimization.

## Overall conclusion

The synthetic AHDS prototype demonstrates closed-loop physical-layer
defensive adaptation with measurable protection, semantic preservation
and sensing-efficiency trade-offs.

The evidence supports the architecture within the tested conditions,
not universal superiority, physical hardware deployment readiness
or real-world generalization.

Real-world image-based evaluation and physical embedded validation
remain distinct subsequent research milestones.


## Multi-scenario physical robustness

| strategy | comparator | disturbance_trials | lower_censoring | equal_censoring | higher_censoring |
| --- | --- | --- | --- | --- | --- |
| S4 | S0 | 20 | 17 | 3 | 0 |
| S4 | S1 | 20 | 19 | 0 | 1 |
| S4 | S2 | 20 | 0 | 19 | 1 |
| S4 | S3 | 20 | 17 | 3 | 0 |

## Defensive recovery

| strategy | episodes | restored_episodes | mean_delay_among_restored |
| --- | --- | --- | --- |
| S0 | 21 | 18 | 0.0 |
| S1 | 21 | 0 |  |
| S2 | 21 | 3 | 0.0 |
| S3 | 21 | 18 | 6.166666666666667 |
| S4 | 21 | 18 | 4.611111111111111 |

Undefined recovery delays remain undefined when no episodes
satisfy the restoration criterion.

## Event-active semantic preservation

| scenario | A_pct | B_pct | C_pct | C_minus_B_pp | C_minus_A_pp |
| --- | --- | --- | --- | --- | --- |
| P02 | 39.02843746 | 32.32333405 | 40.39862589 | 8.075291839999998 | 1.3701884300000022 |
| P03 | 39.02843746 | 32.13754633 | 40.43657292 | 8.299026590000002 | 1.408135460000004 |
| P04 | 97.48109124999999 | 73.56951276 | 92.23210687 | 18.662594109999997 | -5.24898438 |
| P05 | 97.51917814 | 93.04318181 | 93.04318181 | 0.0 | -4.475996329999998 |
| P06 | 64.7170555 | 56.377723 | 61.80535705 | 5.427634049999996 | -2.91169845 |

## Final computational profiling

| system | pipeline_mean_ms | pipeline_p95_ms | controller_p95_ms | ideal_sample_reduction_pct |
| --- | --- | --- | --- | --- |
| A | 126.00513221 | 242.61212345 | 13.7100825 | 0.0 |
| B | 134.89040401 | 336.94986435 | 21.90373255 | 59.400604248 |
| C | 59.6808084 | 72.270489 | 26.6880445 | 25.2002563477 |

## Research claim matrix

| claim_id | claim | classification | numerical_evidence |
| --- | --- | --- | --- |
| RC01 | Defensive exposure reduces physical censoring. | conditionally_supported | S4 versus S0: 95.00% canonical reduction; lower in 17/20 disturbance trials. |
| RC02 | Disturbance awareness can persist after censoring disappears. | conditionally_supported | 327/350 uncensored active frames; 93.43%. |
| RC03 | DADRC improves recovery relative to probed exposure. | conditionally_supported | S4: 18/21 restored episodes; S2: 3/21. |
| RC04 | DADRC recovers faster than S3 among restored episodes. | conditionally_supported | S4: 4.6111 frames; S3: 6.1667 frames; 25.23% reduction. |
| RC05 | AHDS improves event-active semantic preservation over B. | conditionally_supported | 4/5 improved, 1/5 equal, 0/5 degraded scenario means. |
| RC06 | AHDS balances sensing coverage and disturbance protection. | conditionally_supported | Final profiling ideal sample reduction: C=25.2003%, B=59.4006%. |
| RC07 | Separable pooling reduces matched controller latency. | supported | Median reduction 20.2773%; p95 reduction 29.1853%. |
| RC08 | AHDS meets the 5 ms controller latency target. | not_supported | Measured p95=26.6880 ms; target=5.00 ms. |
| RC09 | AHDS universally outperforms all comparison systems. | not_supported | S4 does not outperform S2 on censoring; C trails A in some scenarios. |
| RC10 | AHDS perfectly distinguishes malicious and benign events. | not_supported | 20/60 benign-event frames produce positive evidence. |
| RC11 | AHDS generalizes to real-world image data. | pending_validation | No completed real-world image benchmark in this evidence. |
| RC12 | AHDS achieves actual embedded energy and bandwidth savings. | pending_validation | No physical hardware measurements. |
| RC13 | Lower censoring guarantees improved information quality. | not_supported | Canonical conditional radiance MAE increases 46.99%. |
| RC14 | AHDS guarantees superior downstream recovery. | not_supported | All A/B/C systems recover 12/12 optical-disturbance episodes. |

## Publication figures

Twelve research figures are archived in both PNG and vector PDF
formats under final_research_figures.

Refer to figure_catalogue.csv and publication_captions.md for
source-data identities and scientific interpretation.
