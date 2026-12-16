# Approved AHDS research roadmap

The seven modules and `v1.0.0-synthetic` remain frozen reference architecture/benchmark. Milestone approval is approval of research direction, not a record of successful execution. Existing R0–R3 scientific controls remain authoritative and unchanged.

| Milestone | Research scope | Evidence required to close | Current disposition |
|---|---|---|---|
| RW-03I | Downstream perception | Development acceptance under existing protocol, reproducible model selection | Historical improvement with unmet target; redesign numerical validation accepted, final candidate unestablished |
| RW-03J | Real-image defensive sensing | Matched acquisition/control comparisons and semantic/measurement trade-offs | Pending |
| PHY-VAL-01 | RAW sensor validation | Locked public-training split, metadata audit, measured noise comparisons and uncertainty | PHY-VAL-01A protocol/pilot prepared; real RAW run pending |
| PHY-VAL-02 | Noise-aware closed-loop validation | Separate calibrated variant, paired noise seeds, false-alarm/recovery/semantic outcomes | Pending PHY-VAL-01 evidence |
| EDGE-VAL-01 | Embedded feasibility | Stage timing, p50/p95/p99, memory, accuracy/resource budgets on specified target | Planning; 5 ms CPU target remains unmet |
| EDGE-VAL-02 | Physical edge deployment | Physical sensor control, capture-to-decision timing, energy and thermal measurements | Pending |
| THEORY-01 | Mathematical research foundations | Explicit assumptions, stability/observability analysis and falsifiable bounds | Pending; no theorem or comprehensive originality claim |
| RW-03K | Independent evaluation | Frozen model/protocol and separately authorized independent evaluation | Reserved; no access in this work |
| RW-03L | Scientific consolidation | Reconciled claims, limitations, reproducibility and literature comparison | Documentation reconciliation underway; no final validation claim |

PHY-VAL-01A and PUB-01A are parallel supporting work and do not change the R0–R3 sequence, optimizer, loss, seeds, acceptance criteria or partition access. Publication must distinguish accepted implementation evidence from successful perception or hardware validation. Future changes are versioned; the frozen sensor source is never silently recalibrated.
