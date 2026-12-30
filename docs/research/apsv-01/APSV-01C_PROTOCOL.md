# APSV-01C — Per-pixel observability envelope

**Status:** Exploratory simulation and real-RAW-derived texture-proxy replay complete.  
**Implementation:** `src/ahds/module4_anomaly_detection/observability_analyzer.py`  
**Runner:** `experiments/apsv_01/run_observability_sweep.py`

## Research question

For a known scene-intensity proxy under the current M2 model, which pixels can be measured reliably, measured only with moderate quality, or not observed within the existing M3 global exposure/gain operating range?

This is an **offline oracle-style observability analysis**. The experiment is given the M1 scene proxy and predicts expected sensor response. It does not estimate scene intensity from a live camera capture, does not provide a runtime trust map, and does not establish attack intent.

## M3 configuration envelope

The sweep uses the M3 `JointControllerConfig` operating bounds:

- Exposure: 1–30 ms.
- Gain: 1–3.
- Exposure grid: 1, 2, 4, 8, 10, 15, 20, 30 ms.
- Gain grid: 1, 1.5, 2, 2.5, 3.
- Total: 40 global configurations.

The APSV-01A active-probe helper has a separate minimum-exposure guard. This study deliberately uses the M3 joint-controller range rather than assuming every controller helper has identical bounds. Any future runtime integration must reconcile these module-specific constraints.

## Sensor model and uncertainty strata

The analyzer reuses the existing M2 model parameters and formulas; M2 was not modified. Nominal assumptions are:

- Conversion: 100 electrons per input unit per millisecond.
- Full well: 10,000 electrons.
- Read noise: 3 electrons RMS.
- ADC: 12 bit.
- Shot noise: Poisson; read noise: Gaussian.

Synthetic-scene sensitivity strata vary one assumption at a time:

| Stratum | Conversion | Read noise |
|---|---:|---:|
| Nominal | 100 | 3 e⁻ |
| Conversion low | 50 | 3 e⁻ |
| Conversion high | 150 | 3 e⁻ |
| Read noise low | 100 | 1 e⁻ |
| Read noise high | 100 | 5 e⁻ |

These are sensitivity assumptions, not fitted or calibrated sensor parameters.

## Per-pixel metrics

For expected photoelectrons \(\mu\), gain \(g\), full well \(F\), ADC maximum code \(Q=2^b-1\), and read-noise standard deviation \(\sigma_r\):

- Quantization step in electron units: \(\Delta_e=F/(gQ)\).
- Approximate SNR: \(\mu/\sqrt{\mu+\sigma_r^2+\Delta_e^2/12}\).
- ADC/full-well clipping risk: a moment-matched Gaussian tail approximation to Poisson shot plus Gaussian read noise. The threshold accounts for the top ADC code being reached at approximately half an ADC LSB below analog full scale.
- Relative quantization-noise standard deviation: \((\Delta_e/\sqrt{12})/\mu\).

The clipping probability is an approximation, not an exact Poisson-Gaussian tail calculation. It was checked against the unchanged M2 simulator in the Monte Carlo validation described below. The case-level CSV records each fixed seed.

## Exploratory class thresholds

The thresholds are deliberately explicit and **uncalibrated**:

| Class | SNR | Clipping probability | Relative quantization-noise SD |
|---|---:|---:|---:|
| RELIABLE | ≥ 10 | ≤ 1% | ≤ 10% |
| RECOVERABLE | ≥ 3 | ≤ 5% | ≤ 25% |
| UNOBSERVABLE | Fails the recoverable criteria | — | — |

A pixel receives a class only when all three modeled channels satisfy that class; the worst channel controls the pixel. `RECOVERABLE` means it falls within the moderate observability band. It does **not** guarantee that lost detail can be reconstructed. These labels are measurement-quality bands, not semantic trust levels or attack labels.

The per-pixel reachability envelope takes the best class a pixel attains across the 40 configurations. This is an oracle upper bound: different pixels may require different exposure/gain settings, while a physical sensor normally applies one global setting to the frame. The separate per-configuration tables expose the global-setting trade-offs.

## Experiment inputs

### Synthetic controls

Six deterministic 64×64 scene-intensity patterns cover very dark, dark-gradient, midtone-textured, mixed dynamic-range, highlight-stress and uniform-bright conditions. They are evaluated under all five model-parameter strata and all 40 configurations.

### Real-RAW-derived texture proxies

The six previously accepted private calibration archives are read-only inputs. The existing APSV-01B loader rechecks the accepted split and per-frame SHA256 manifests for:

- 80 normalized Bayer crops;
- 80 native-DN crops;
- 80 Bayer-phase crops.

That is 240 array-payload hash checks, with 80 unique source-DNG identities and 80 unique camera counters verified in memory. The experiment uses only the normalized 512×512 mosaics, reduced by a 4×4 area mean to 128×128 single-channel intensity/texture proxies and repeated over three channels for the M2 RGB interface. No DNG payload bytes are read or republished.

The two capture groups remain separate throughout aggregation: sequence 1 (1/100 s; 40 frames) and sequence 2 (nominal 1/60 s; 40 frames). Four synthetic multipliers are applied to each normalized proxy: 0.01, 0.1, 1.0 and 300. These multipliers are stress strata only; they are not physical exposure changes, radiance estimates, or calibrated scene brightness.

No validation-scene captures or reserved independent perception-test data are accessed. Per-image identifiers, source hashes and pixel maps are not published.

## Monte Carlo model check

Fifteen checks use 100,000 samples per channel per case:

- Six SNR checks at expected-electron levels 100, 1,000 and 2,500 for gains 1 and 3.
- Nine clipping checks around target clipping probabilities 1%, 50% and 99% for gains 1, 2 and 3.

The comparison uses the existing M2 `simulate_sensor` implementation, including its Poisson shot noise, Gaussian read noise, gain, ADC quantization and clipping behavior. The check validates the approximation against this simulator only; it does not validate M2 against a physical camera.

## Reproduction

```bash
PYTHONPATH=src:. python experiments/apsv_01/run_observability_sweep.py \
  --archive-dir /path/to/the/six/private_calibration_archives \
  --output-dir results/apsv_01c \
  --torch-threads 1 \
  --mc-samples 100000

PYTHONPATH=src:. pytest -q \
  tests/test_apsv_active_probe.py \
  tests/test_apsv_aba_analysis.py \
  tests/test_apsv_real_raw_proxy.py \
  tests/test_apsv_observability.py
```

The runner writes aggregate tables and an input audit for the public research branch. It also creates four private artifacts under the ignored `output/private/` directory: per-image config metrics (12,800 rows), per-image reachability metrics (320 rows), synthetic categorical class maps (30 bundles), and real-proxy categorical class maps (320 bundles). Keep those `private_` files in the private evidence bundle; do not publish them to the public repository. The private rows use only sequence plus anonymous within-sequence frame ordinal and contain no source-DNG IDs, source hashes or camera counters. No DNG payload or original image array is written by this study.
