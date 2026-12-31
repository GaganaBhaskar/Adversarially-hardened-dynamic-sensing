# When should a camera adapt one exposure instead of fusing two?

A simulation study of the AHDS defensive exposure controller (S4).

![Error against motion](figures/motion_crossover.png)

![Static example](figures/static_example.png)

## Findings
1. A 20% exposure probe (A-B-A) added no detection over comparing unperturbed frames
   (A-A-A). [Details](APSV-01D-01_AAA_CONTROL.md)
2. On static scenes, two-exposure fusion had lower error than S4.
   [Details](APSV-01D_BASELINE_COMPARISON.md)
3. With motion, S4 had lower error than unaligned fusion from about 4 to 8 px of shift
   (long exposure as reference, 256 px frames). [Details](APSV-01D_MOTION_TEST.md)

## Limitations
Synthetic scenes, uncalibrated sensor model, no aligned HDR baseline, no motion blur,
whole-scene shifts only, no physical camera tests.

## Reproduce the figures
Needs PyTorch, NumPy and Matplotlib. From the repository root:

```bash
export PYTHONPATH=.:src:experiments/module5
python experiments/apsv_01/make_example_frames.py
python experiments/apsv_01/plot_study_figures.py
```
