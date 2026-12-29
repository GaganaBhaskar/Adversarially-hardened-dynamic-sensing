# M6-CONTROLLED-PREFLIGHT-02C — bounded shared observation volume
Date: 2026-12-29. Status: bounded observation-volume check passed; full controlled preflight, protocol approval and scientific training remain locked.

An isolated free Kaggle T4 x2 notebook (CPU observation preparation, one CPU thread, deterministic settings) matched the candidate Python 3.13.16, PyTorch 2.11.0+cu130, torchvision 0.26.0+cu130, NumPy 2.1.3, CUDA 13.0 and cuDNN 92700 environment. Internet was disabled. The same authenticated authorized training namespace and sensor/augmentation sources were used. No changes to the seven-module architecture, synthetic benchmark, protocol proposal or production code were made.

| Bounded check | Result |
|---|---:|
| Previously validated first four epoch-order observations reused, not recomputed | 4 |
| Additional authorized training pairs processed | 508 |
| Authorized training source files read | 1,016 |
| Losslessly reconstructed observations and integer masks | 512/512 |
| Sealed 64-pair shards, internal ZIP and SHA-256 readback | 8/8 |
| Independent NumPy 2.3.5 verification of packed and reconstructed byte hashes | 512/512 |
| Packed shard archive bytes (including record/manifest overhead) | 78,569,913 |
| Uncompressed uint16 ADC + uint8 label payload bytes | 234,881,024 |
| Kaggle worker elapsed time (initialization, computation, compression, readback; excludes startup and external transfer) | 139.259 s |
| Scientific optimizer updates / development sample reads / reserved independent test reads | 0 / 0 / 0 |

All nine original files (eight shards and one source/report index) were transferred from the live session and checked against logged SHA-256. The exact worker code was preserved, and the private Kaggle notebook quick-save did not rerun the computation. GPU session was stopped. No charges or purchased credits. This check establishes representative epoch-one observation volume, not model training, scientific performance, per-epoch optimizer/RNG durability, end-to-end resume integration, independent physical camera data, or future compressed size guarantees. The conservative retention envelope remains unchanged pending verified durable storage capacity. No Google Drive; local Windows destination is unavailable in the current temporary Linux workspace. Do not unlock training until all gates and explicit protocol/runtime approval are satisfied.
