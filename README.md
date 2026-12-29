# When the bowl leaves the frame
### A paired camera-view study of OpenVLA-OFT on LIBERO-Spatial

[Xiaotian Li](https://vxtl.github.io/) · [GitHub](https://github.com/vxtL) · Simulation study

Does a camera shift hurt a frozen robot policy even when the target stays in view? This study compares two camera motions across ten layouts of the same bowl-to-plate task. The largest aggregate drop depended heavily on one layout.

**Try it.** Download [report.html](https://github.com/vxtL/libero-viewpoint-study/raw/refs/heads/main/report.html) and open it in a browser. Choose **Exclude → T1** and watch the +10° yaw difference change sign. Then select **Bowl and plate clear in both** to see which comparisons lose support. The report embeds the plotted data.

## From pilot to paired evaluation

In the pilot, turning the external camera +10° reduced success from 30/30 to 23/30. All seven losses came from T1, where the target bowl starts beside a white bowl. This raised two questions. Would the result persist across layouts? Would it persist if the camera moved around the workspace while still pointing at it?

The expanded study covered 200 initial states, 1,800 scored episodes and 1,600 comparisons to matched controls. It repeated all 120 pilot conditions. Seed, success, step count and query count agree on every repeat. Pooling the two rounds would double-count those conditions.

| Camera change | Matched 0° | Changed view | Difference | Excluding T1 |
| --- | ---: | ---: | ---: | ---: |
| Yaw +10° | 196/200 | 183/200 | −6.5 pp | +1.1 pp |
| Orbit −20° | 98/100 | 93/100 | −5.0 pp | 0.0 pp |

- **Yaw.** At +10°, 17 initial states went from success to failure and four went the other way. In 16 of the 17 losses the target was outside the first processed external image. The wrist camera was still available.
- **Orbit.** At −20°, the bowl and plate were fully in frame at the first observation in all seven lost pairs. Five losses came from T1. An object can be fully in frame and still be partially occluded.
- **Uncertainty.** For +10° yaw the two-sided exact McNemar p-value was 0.0072 before correction and 0.2159 after Holm correction. None of the 30 planned comparisons passed the family-wide 5% threshold. This does not establish camera invariance. Excluding T1 tests how sensitive the full-sample estimate is to a single layout.

The study describes one policy and one manipulation skill in simulation. Neither camera motion isolates the causal effect of visibility. There is no test here of a new policy or of real-world transfer.

## Recompute the analysis

Use Python 3.9+ with the standard library. No checkpoint, GPU or network connection is needed.

```sh
python3 -B geometry.py
python3 -B analyze.py
python3 -B -m unittest -v
```

[geometry.py](geometry.py) reconstructs the 11 camera poses from the native view and checks the recorded camera centers and rotation matrices. This checks pose conventions. It does not verify per-frame rendering.

[analyze.py](analyze.py) validates the two grids and their overlap, then rebuilds [contrasts.csv](contrasts.csv) and the self-contained report from [pilot](data/round1.csv) and [expanded](data/round2.csv) scores. The [protocol](PROTOCOL.md) defines the columns, camera transforms and tests. This package reproduces the analysis from recorded outcomes. Replaying the simulator would also require the evaluation environment, reset handling and camera audit code.

## Credits

The study uses [OpenVLA-OFT](https://github.com/moojink/openvla-oft), its [LIBERO-Spatial checkpoint](https://huggingface.co/moojink/openvla-7b-oft-finetuned-libero-spatial) and [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO). These are custom camera perturbations. The numbers are not official LIBERO-Plus scores.

AI agents assisted with experiment design, implementation, execution, analysis and writing. The package contains derived measurements and analysis code. It does not distribute model weights, simulator assets or videos.
