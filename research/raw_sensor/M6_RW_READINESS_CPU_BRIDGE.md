# M6-RW-READINESS-01 / 02 — downstream perception runtime bridge

28 December 2026. Source authentication and synthetic inference passed on a candidate CPU runtime. This is not the full controlled-training preflight or a segmentation accuracy experiment. The [research evidence index](AHDS_RESEARCH_EVIDENCE_INDEX.md) and all frozen benchmarks remain unchanged.

## Source and split integrity

The existing authorized dataset bundle manifest and scoped dataset manifest matched their independently recorded SHA-256 identities. The scoped manifest contains exactly 512 training and 32 development RGB/mask pairs (1,088 file identities), no independent-test partition. The prior authentication verified all 1,088 file contents; this review rechecked metadata and 16 source/document payloads, including syntax of nine Python sources, without rereading any sample arrays. The four initial checkpoints and three historical source files were independently hash-verified before model loading.

## CPU synthetic inference and provisional compute cost

Single CPU thread, Linux, Python 3.13.18, PyTorch 2.11.0+cpu, torchvision 0.26.0+cpu, NumPy 2.1.3. The input was a deterministic float32 ramp of shape [1, 4, 256, 256]. All four architectures loaded their original checkpoint strictly, produced finite float32 logits of shape [1, 4, 256, 256], were bit-exact across two repeated forward passes, and retained the exact pre-inference state digest. No optimizer was created or stepped.

| Configuration | Parameters | Conv2d + Linear MACs / input | Initial checkpoint bytes | Strict restore / finite / repeat exact |
|---|---:|---:|---:|---|
| R0 | 961,364 | 128,577,536 | 3,985,195 | PASS |
| R1 | 961,364 | 128,577,536 | 3,985,195 | PASS |
| R2 | 962,004 | 136,179,712 | 3,991,187 | PASS |
| R3 | 962,004 | 136,179,712 | 3,991,187 | PASS |

The MAC definition counts multiply-accumulate pairs in Conv2d and Linear only, for batch one at 256 x 256; other operations are excluded. The historical MAC convention is unresolved, so numeric comparison with the proposed 147,864,166 threshold is provisional. Checkpoint size is serialized size, not measured peak RAM, flash consumption or energy. These counts are not embedded latency measurements. R2/R3 shared the same loaded tensor state and output digest on this fixture, consistent with their shared architecture/initial state; training objectives differ under the proposal.

## Remaining gates

All four scientific dependency versions differ from the historical baseline. This test does not authorize substituting them in the controlled protocol. The original controlled-training protocol is unrecovered and the reconstructed 20,480-update proposal remains unapproved. CUDA and integrated real-image sensor/augmentation and checkpoint-resume preflight remain unverified. A persistent private per-epoch archive destination is not configured; free session working storage alone does not establish durability or capacity for the raw observation fallback. A separately reviewed, bounded development-only evaluation of the frozen weights is the next proposed scientific step; no independent-test access without authorization.

The verified private incremental archive SHA-256 is 8ddaa11777e4b00a043f27f18e1cc9377f1cd6d6de6e5e77dcdf9f52a4ed840d (six manifest-covered payloads; exact readback). Source-review archive SHA-256: 5707ffb3c6d3b78860a4017bbfd4302c2a145402dcf3db5c3661a79893fc7fe1 (21 covered payloads). No weights, private sample contents or credentials are published. Scientific optimizer updates: zero. Independent test access: zero. No claim of real-world downstream accuracy or physical attack defense.
