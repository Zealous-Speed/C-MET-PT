# Technical Pipeline

## Research priority

First test whether time-aligned speech and facial motion supervision improves emotion transfer under **fixed fusion**. Study adaptive regional weights separately if emotion injection disrupts articulation.

[![Proposed inference graph, Temporal C-MET training and optional adaptive fusion](../docs/figures/pipeline-en.png?v=temporal-v3)](../docs/figures/pipeline-en.pdf)

**Figure 1.** (a) One waveform drives both expression and articulation. One portrait supplies geometry and appearance. (b) Training aligns audio tokens with motion tokens from paired time windows. Only the audio path predicts emotion at inference. (c) The optional experiment replaces fixed regional weights with time-varying ones. Darker cells denote higher weights. The portraits and output frames are AI-generated illustrations. The waveform, point locations and weights are schematic.

These interfaces follow the [inspected versions](../docs/baseline.md) and the default single-image PC-Talk configuration. Shapes omit the batch axis. The proposed Temporal C-MET branch and its compatibility with the renderer still require experiments.

## (a) Inference with fixed fusion

### Audio · time-varying emotion
1. Apply emotion2vec's exact expected audio preprocessing.
2. Extract frame-/chunk-level features `F_a`.
3. Record feature rate, receptive field, normalization, padding, and timestamps.
4. Align features to the PC-Talk motion/video timeline.
5. Freeze emotion2vec initially.

Do not treat embedding norm as calibrated intensity.

`N` is the number of encoder steps and `d_a` is the measured feature width. Map the resulting `[N, d_a]` sequence to the actual `T` timestamps produced by the Lip path. Record boundary padding and any lag. A centered window uses future context, so this proposal assumes offline inference.

The temporal predictor in panel (b) maps the aligned audio features to `D_e_hat[T, 21, 3]`. This replaces the emotion residual predicted by the original EMC. Keep the original PC-Talk audio encoder for articulation.

### Lip · speech articulation

Use the **same** waveform as the emotion path. The default PC-Talk front end resamples to mono 16 kHz. Its STFT hop is 200 samples, yielding 80 spectrogram steps per second. Each output timestamp selects 16 steps across 80 mel bands.

| Operation | Default shape or convention |
| --- | --- |
| Mel windows → audio encoder | `[T, 1, 80, 16] → [T, 512]` at 25 fps. Use the actual output length, including edge handling. |
| LAC | Autoregressive prediction with a style code and overlapping windows. Optional refinement uses the reference lip coordinates. |
| Postprocessing | Transpose `[T, 3, 6] → [T, 6, 3]`. Apply configured smoothing, lip scale and articulation edits to obtain `D_l`. |
| Lip indices | `J = {6, 12, 14, 17, 19, 20}` in the zero-based 21-point expression space. |

Source locations in PC-Talk: `pctalk/audio_features.py` and `LipAudioAlignmentControl.apply` in `pctalk/motion_controls.py`.

### Video · geometry and appearance

The sole visual input is the source portrait. Crop and align it, then extract two kinds of information.

- **Motion.** Extend the single-frame template to `T` frames. It carries canonical points `K`, rotation `R`, translation `b`, scale `s` and initial expression `E_0`. The reference lip coordinates come from the undeformed template. The static template does not supply a changing head-pose trajectory.
- **Appearance.** Keep the source volume `F_s` and original transformed points `X_s` for rendering. The default 256 × 256 face crop yields a `[32, 16, 64, 64]` appearance volume. Preserve the original source points separately from the updated template's `x_s` field.

Source locations: `pctalk/pipeline.py` and `pctalk/liveportrait/live_portrait_pipeline.py`.

### Fusion and rendering

The following pseudocode assumes the source portrait is also the motion reference. `D_l` and the proposed emotion residual must be in the same scaled displacement units as PC-Talk predictions. At each frame, copy the expression before overwriting its six lip rows.

```python
E_lip = E_0.copy()
E_lip[J, :] = D_l[t] / s
E = E_lip + (M * D_e_hat[t]) / s
X_d = s * (K @ R + E) + b
```

Here `J` indexes the six lip points. The fixed weights `M[21, 1]` include any constant gain and broadcast across the three coordinates. A full-face mask with unit gain uses all ones. Select the mask on validation data and keep it fixed across methods and frames. Emotion can still vary frame by frame through `D_e_hat[t]`. Translation has zero depth. Never add the lip residual again. If the predictor is trained on normalized expression deltas, omit its second scale conversion.

After optional stitching, LivePortrait uses `warp_decode(F_s, X_s, X_d)` to estimate dense motion and occlusion, warp the source features and decode a face with SPADE. Optionally paste the crop back and mux the original speech track. The decoded face resolution and final video resolution can differ.

Source locations: `EmotionControl.apply` in `pctalk/motion_controls.py`, `pctalk/liveportrait/live_portrait_pipeline.py` and `pctalk/liveportrait/live_portrait_wrapper.py`.

## (b) Main method · temporal cross-modal emotion transfer

Pair aligned speech windows with audited emotion deformations in PC-Talk coordinates. A proposed training step uses three operations.

1. Project speech features to audio tokens `Z_a(t) = T_a(F_a[t-k:t+k])`.
2. During training, project the matching motion window to `Z_v(t) = T_v(D_target[t-k:t+k])`. Align the paired tokens with a contrastive loss.
3. Predict `D_e_hat(t) = G_theta(Z_a[context])` with a temporal Transformer and motion head. Supervise displacement and frame-to-frame change. Exclude visual tokens from the predictor so the emotion path works from speech alone.

### Visual targets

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

### Isolating the contribution of alignment

Compare dynamic EMC, direct temporal regression and Temporal C-MET on the same speaker-disjoint split with shared lip motion, fixed fusion and renderer. Retrain Temporal C-MET without the contrastive objective using the same audio predictor and training budget. This ablation isolates the value of alignment. Evaluate emotion tracking alongside lip sync, identity and temporal stability. Keep teacher imitation and real-video conclusions separate.

## (c) Candidate · adaptive regional fusion

Only test this extension if fixed fusion reproducibly degrades lip sync relative to the same LAC motion without emotion. Freeze the predictor, cache its residuals and replace only `M` with `W(t)[21, 1]`. One option estimates brow, eye and lip weights from the audio context and articulation state, then broadcasts each weight to the corresponding points. Keep other points at their fixed values. The three rows in panel (c) illustrate the groups.

Compare against fixed full-face, upper-face and tuned regional weights. Match overall expression strength and check whether sync improves without suppressing emotion. The main experiment can be completed independently of this extension.

## Rendering checks
Verify exact tensor shape, dtype, device, normalization, coordinate frame, temporal rate, and whether LAC is already included before injecting emotion motion.
