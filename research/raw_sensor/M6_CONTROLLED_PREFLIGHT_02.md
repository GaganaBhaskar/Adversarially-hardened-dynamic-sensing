# M6-CONTROLLED-PREFLIGHT-02 — bounded observation and disposable checkpoint replay

**2026-12-29 | Runtime checks passed; integrated training preflight remains incomplete.**

This continuation extends the accepted synthetic GPU compatibility check without repeating it. The approved seven-module architecture, frozen benchmarks, model initialization and release history are unchanged. No scientific optimizer update, training epoch, independent-test access, new development evaluation or physical experiment occurred.

## Bounded verification

- Standard free Kaggle T4 x2 runtime, device 0 only: Python 3.13.16, PyTorch 2.11.0+cu130, torchvision 0.26.0+cu130, NumPy 2.1.3, CUDA 13.0, cuDNN 92700. This is a candidate runtime, not the unrecovered original lock.
- Four training pairs (8 authenticated source files) selected by the proposed deterministic epoch-one order. Historical geometric augmentation before noise-disabled sensor simulation: all four replayed exactly. Three little-endian uint16 ADC channels plus uint8 labels reconstructed the float32 four-channel observation and int64 labels byte-for-byte, including the exact all-ones fourth channel.
- Four strict initial-state restorations; both Stage A and Stage B validated for each of R0–R3 (8/8). Full model, optimizer parameter groups, manually populated disposable AdamW moment buffers, Python/NumPy/PyTorch CPU and CUDA RNG, config, finite gradients, predictions and unchanged scientific model state replayed exactly. BatchNorm running statistics remained frozen. The buffers were fabricated solely to exercise serialization; no optimizer step or trained checkpoint existed.
- Runtime archive: 30,212,775 bytes; 27/27 manifest payloads and ZIP CRC checked; independent packed-array reconstruction and prediction-array readback passed. Private Library archive readback matched the live Kaggle download byte-for-byte. Private Quick Save version 5 and exact executed notebook source/output were downloaded; 18 historical cell sources unchanged. Saved output inventory included the ZIP, but separate retrieval from the saved version timed out. No private samples, weights or sample identities are published.
- GPU session explicitly stopped. No credits purchased or paid storage configured.

## Remaining archival and scientific gates

Packed shared observations across 40 epochs require 8.75 GiB before overhead; checkpoint-size extrapolation from disposable states adds about 1.41 GiB, and 160 sets of 32 development predictions add 0.3125 GiB: 10.47 GiB per durable location, before logs, manifests, metadata, additional copies and margin. Raw fallback raises the estimate to 31.72 GiB per location. Actual free working disk was 19.50 GiB; working disk is ephemeral, not durable archive capacity. Sample compression and small successful transfers do not establish full retention capacity or guarantee future runtime quotas.

The original controlled protocol remains unrecovered, and the proposed 40 epochs/configuration, batch size 4, 20,480 optimizer updates and changed candidate runtime require explicit approval. The free per-epoch archive integration and cumulative durable capacity are unresolved. No training is authorized. The results demonstrate bounded replay/checkpoint compatibility, not segmentation accuracy, hardware calibration, independence, embedded timing or deployment.
