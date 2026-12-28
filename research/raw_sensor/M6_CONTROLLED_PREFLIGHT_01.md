# M6-CONTROLLED-PREFLIGHT-01 — Candidate GPU synthetic preflight

**PASS — bounded synthetic GPU compatibility only.** This is not scientific training, a completed controlled-training preflight, or post-training accuracy. The accepted M6-DEV-EVAL-01 development baseline remains unchanged.

## Runtime and method

Kaggle Tesla T4 (two visible, device 0 used), Python 3.13.16, PyTorch 2.11.0+cu130, torchvision 0.26.0+cu130, NumPy 2.1.3, CUDA 13.0. These differ from the original pinned versions; no package substitution was made in the frozen experiment. Eleven authenticated source/checkpoint identities were checked. Strict restore of all four initial model states. Deterministic FP32 batch-4 forward/backward on synthetic observations with historical loss and proposed Stage A/B trainability mapping; BatchNorm frozen; no scientific optimizer steps. R3 uses weighted CE alone. All initial state digests remained unchanged.

| Configuration | Stage A trainable parameters | Stage B trainable parameters | Stage A finite gradient tensors | Stage B finite gradient tensors | Peak allocated (MiB) |
|---|---:|---:|---:|---:|---:|
| R0 | 34820 | 880340 | 32 | 113 | 168.78 |
| R1 | 34820 | 880340 | 32 | 113 | 170.78 |
| R2 | 35460 | 880980 | 44 | 125 | 187.79 |
| R3 | 35460 | 880980 | 44 | 125 | 203.79 |

All eight forward/backward checks passed. Synthetic augmentation and ADC sensor replay were exact, and ADC reconstruction was lossless. A separate two-element disposable CUDA parameter and AdamW optimizer were checkpointed, including CPU/CUDA RNG. Resumed next update was bit-exact. No model weights were optimized. The peak allocated figure excludes non-PyTorch GPU overhead and does not establish total training memory, latency, or embedded deployment performance.

## Remaining gates

The original approved controlled-training protocol is unrecovered; the reconstructed protocol and changed runtime still require explicit approval. Actual authorized training-image augmentation replay and full scientific model/optimizer/RNG restore plus verified per-epoch durable storage must be validated. A small private synthetic checkpoint was downloaded and SHA-256 read back from a versioned archive; this does not yet establish sufficient long-run archive capacity or throughput. No paid external service was used. No independent test, development, or training sample contents were accessed. No scientific optimizer updates.

GPU session stopped after private archive readback. This evidence supports GPU feasibility, not a claim that the controlled training or physical sensor experiments are complete.
