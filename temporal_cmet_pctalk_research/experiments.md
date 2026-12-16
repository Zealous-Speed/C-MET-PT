# Experiments

## E0 — Image-driven baseline
Reproduce one-image + one-audio PC-Talk inference. Save command, config, checkpoint versions, logs, output, FPS, resolution, runtime, and failures.

## E1 — Fixed emotion controls
Run the same image/audio with neutral and several fixed emotions/strengths. Capture motion tensors before rendering.

## E2 — Manual dynamic EMC
Use manually designed curves to isolate generator capability from emotion-recognition errors. Test gradual rise/fall, category transition, brief event, and neutral-to-emotion-to-neutral. Prefer one temporally coherent inference path over concatenating separately generated clips.

## E3 — emotion2vec baseline
Extract features and evaluate a lightweight temporal predictor. Treat clip labels as clip-level supervision, not frame-level truth.

## E4 — Deformation audit
- Identify exact EMC output tensors.
- Compare emotion vs neutral under identical audio.
- Measure residual lip/pose leakage.
- Test across speakers and intensities.
- Check repeatability and scale.
- Decide whether this is a suitable visual target.

## E5 — Temporal C-MET
Only after E4 succeeds: build aligned pairs, train visual/audio tokenizers and temporal model, use speaker-disjoint splits, and compare with a generic temporal regressor.

## E6 — Fusion and ablation
Compare fixed EMC, manual dynamic EMC, lightweight temporal predictor, generic regressor, proposed C-MET, and C-MET+adapter if feasible.

Metrics: audio-visual emotion agreement, trajectory agreement where labels exist, AU behavior, deformation error where valid targets exist, lip-sync, identity consistency, temporal stability/flicker, and runtime.

Success requires measurable improvement over a generic temporal regressor without materially degrading lip-sync or identity.
