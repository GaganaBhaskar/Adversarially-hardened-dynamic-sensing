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
