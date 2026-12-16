# Technical Pipeline

## Proposed inference graph

[![C-MET-PT proposed architecture with separate audio, lip and video paths](../docs/figures/pipeline-en.png)](../docs/figures/pipeline-en.svg)

**Figure 1.** A single speech waveform drives two parallel paths. The Audio path estimates expression changes. The Lip path predicts articulation. The Video path supplies the source geometry and appearance. Only training uses visual targets. The portraits, waveform, spectrogram and keypoint locations are schematic.

These interfaces follow the [inspected versions](../docs/baseline.md) and the default single-image PC-Talk configuration. Shapes omit the batch axis. The proposed Temporal C-MET branch and its compatibility with the renderer still require experiments.

## (a) Audio · time-varying emotion
1. Apply emotion2vec's exact expected audio preprocessing.
2. Extract frame-/chunk-level features `F_a`.
3. Record feature rate, receptive field, normalization, padding, and timestamps.
4. Align features to the PC-Talk motion/video timeline.
5. Freeze emotion2vec initially.

Do not treat embedding norm as calibrated intensity.

`N` is the number of encoder steps and `d_a` is the measured feature width. Map the resulting `[N, d_a]` sequence to the actual `T` timestamps produced by the Lip path. Record boundary padding and any lag. A centered window uses future context, so this proposal assumes offline inference.

### Temporal C-MET proposal
Training pairs:
`(audio_feature_window[t], visual_emotion_motion[t])`

Potential structure:
- `Z_a(t) = T_a(F_a[t-k:t+k])`
- `Z_v(t) = T_v(D_e[t-k:t+k])` (training supervision/representation)
- `D_hat_e(t) = G_theta(Z_a[context])`

At inference, prediction must work from audio alone; no visual reference tokens may be required.

## (b) Lip · speech articulation

Use the **same** waveform as in (a). The default PC-Talk front end resamples to mono 16 kHz. Its STFT hop is 200 samples, yielding 80 spectrogram steps per second. Each output timestamp selects 16 steps across 80 mel bands.

| Operation | Default shape or convention |
| --- | --- |
| Mel windows → audio encoder | `[T, 1, 80, 16] → [T, 512]` at 25 fps. Use the actual output length, including edge handling. |
| LAC | Autoregressive prediction with a style code and overlapping windows. Optional refinement uses the reference lip coordinates. |
| Postprocessing | Transpose `[T, 3, 6] → [T, 6, 3]`. Apply configured smoothing, lip scale and articulation edits to obtain `D_l`. |
| Lip indices | `J = {6, 12, 14, 17, 19, 20}` in the zero-based 21-point expression space. |

Source locations in PC-Talk: `pctalk/audio_features.py` and `LipAudioAlignmentControl.apply` in `pctalk/motion_controls.py`.

## (c) Video · geometry and appearance

The sole visual input is the source portrait. Crop and align it, then extract two kinds of information.

- **Motion.** Extend the single-frame template to `T` frames. It carries canonical points `K`, rotation `R`, translation `b`, scale `s` and initial expression `E_0`. The reference lip coordinates come from the undeformed template. The static template does not supply a changing head-pose trajectory.
- **Appearance.** Keep the source volume `F_s` and original transformed points `X_s` for rendering. The default 256 × 256 face crop yields a `[32, 16, 64, 64]` appearance volume. Preserve the original source points separately from the updated template's `x_s` field.

Source locations: `pctalk/pipeline.py` and `pctalk/liveportrait/live_portrait_pipeline.py`.

## (d) Fusion and rendering

The following pseudocode assumes the source portrait is also the motion reference. `D_l` and the proposed emotion residual must be in the same scaled displacement units as PC-Talk predictions. At each frame, copy the expression before overwriting its six lip rows.

```python
E_lip = E_0.copy()
E_lip[J, :] = D_l[t] / s
E = E_lip + alpha[t] * (M * D_e_hat[t]) / s
X_d = s * (K @ R + E) + b
```

Here `J` is an index list, `M` is a broadcastable region mask, and `alpha[t]` controls the residual gain. For full-face predictions use an all-ones mask. Translation has zero depth. Never add the lip residual again. If the predictor is trained on already normalized expression deltas, omit its second scale conversion.

After optional stitching, LivePortrait uses `warp_decode(F_s, X_s, X_d)` to estimate dense motion and occlusion, warp the source features and decode a face with SPADE. Optionally paste the crop back and mux the original speech track. The decoded face resolution and final video resolution can differ.

Source locations: `EmotionControl.apply` in `pctalk/motion_controls.py`, `pctalk/liveportrait/live_portrait_pipeline.py` and `pctalk/liveportrait/live_portrait_wrapper.py`.

## (e) Training only · visual targets and losses
Preferred target: a PC-Talk-compatible emotion deformation, not raw full keypoints.

A possible EMC counterfactual is:
`D_e_pseudo(t) = CPred(emotion, same_audio) - CPred(neutral, same_audio)`

Use this to inspect the control space or as pseudo-labels. It is not automatically ground truth: lip/pose leakage may remain, and training only on it risks teaching C-MET to imitate PC-Talk.

A stronger route is real-video supervision in a compatible motion space, with identity, pose, and lip articulation disentangled. Verify that the released code supports this.

### Candidate losses
- `L_recon`: deformation regression.
- `L_contrast`: temporally aligned audio-visual contrastive loss.
- `L_temp`: motion-increment consistency.
- `L_reg`: deformation magnitude/validity regularization.

Example:
`L_temp = sum_t ||(D_hat(t)-D_hat(t-1)) - (D_gt(t)-D_gt(t-1))||_1`

This supervises motion change, not directly ground-truth emotion intensity. Add only when targets are reliable. Do not automatically port C-MET direction loss; symmetry may not hold in the new space.

## Rendering checks
Verify exact tensor shape, dtype, device, normalization, coordinate frame, temporal rate, and whether LAC is already included before injecting emotion motion.
