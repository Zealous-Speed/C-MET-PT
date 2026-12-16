# Technical Pipeline

## Target inference graph

```text
target image ----------------------> PC-Talk image path ---> base motion
                                                                  |
driving audio ---> PC-Talk LAC ---> lip motion -------------------+
      |
      +--> emotion2vec ---> temporal alignment ---> Audio Tokenizer
                                                    |
                                              Temporal C-MET
                                                    |
                                      predicted emotion motion D_e(t)
                                                    |
                                  representation/scale validation
                                                    |
base motion + lip motion + emotion motion ----------+
                                                    |
                                      PC-Talk warping + decoder
                                                    |
                                                output video
```

Conceptual fusion:
`K_drive(t) = K_base(t) + D_l(t) + alpha * D_e(t)`

This is valid only if all terms use compatible definitions, coordinate systems, scales, and temporal rates. Inspect the implementation first. The base motion may already include lip motion; avoid double-counting.

## Audio branch
1. Apply emotion2vec's exact expected audio preprocessing.
2. Extract frame-/chunk-level features `F_a`.
3. Record feature rate, receptive field, normalization, padding, and timestamps.
4. Align features to the PC-Talk motion/video timeline.
5. Freeze emotion2vec initially.

Do not treat embedding norm as calibrated intensity.

## Temporal C-MET proposal
Training pairs:
`(audio_feature_window[t], visual_emotion_motion[t])`

Potential structure:
- `Z_a(t) = T_a(F_a[t-k:t+k])`
- `Z_v(t) = T_v(D_e[t-k:t+k])` (training supervision/representation)
- `D_hat_e(t) = G_theta(Z_a[context])`

At inference, prediction must work from audio alone; no visual reference tokens may be required.

## Visual target
Preferred target: a PC-Talk-compatible emotion deformation, not raw full keypoints.

A possible EMC counterfactual is:
`D_e_pseudo(t) = CPred(emotion, same_audio) - CPred(neutral, same_audio)`

Use this to inspect the control space or as pseudo-labels. It is not automatically ground truth: lip/pose leakage may remain, and training only on it risks teaching C-MET to imitate PC-Talk.

A stronger route is real-video supervision in a compatible motion space, with identity, pose, and lip articulation disentangled. Verify that the released code supports this.

## Candidate losses
- `L_recon`: deformation regression.
- `L_contrast`: temporally aligned audio-visual contrastive loss.
- `L_temp`: motion-increment consistency.
- `L_reg`: deformation magnitude/validity regularization.

Example:
`L_temp = sum_t ||(D_hat(t)-D_hat(t-1)) - (D_gt(t)-D_gt(t-1))||_1`

This supervises motion change, not directly ground-truth emotion intensity. Add only when targets are reliable. Do not automatically port C-MET direction loss; symmetry may not hold in the new space.

## Rendering checks
Verify exact tensor shape, dtype, device, normalization, coordinate frame, temporal rate, and whether LAC is already included before injecting emotion motion.
