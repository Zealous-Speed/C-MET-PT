# Open Questions and Risks

## Highest priority
1. What exact PC-Talk tensor represents the emotion deformation consumed by the renderer?
2. Is it exposed by EMC, or must it be reconstructed from CPred outputs?
3. Does emotion-minus-neutral under identical audio cancel lip motion sufficiently? Measure leakage; do not assume.
4. Does image-driven inference expose the same motion interface as video-driven inference?
5. Does base motion already include lip motion?
6. What are feature rates, receptive fields, temporal offsets, and alignment conventions across emotion2vec, C-MET, LAC, and renderer?
7. Can real MEAD/CREMA-D videos provide valid PC-Talk-compatible emotion-motion supervision?
8. How to disentangle identity and pose from emotion motion?
9. Can inference predict from audio alone without visual reference tokens?
10. Is the intended system offline or causal/streaming?

## Data risks
- MEAD/CREMA-D labels are primarily clip-level, not dense frame-level emotion trajectories.
- Facial movement is not identical to emotion.
- Different datasets have different emotion taxonomies and intensity definitions.
- Speaker leakage can inflate performance.

## Modeling risks
- emotion2vec features are not calibrated intensity values.
- Temporal models may over-smooth real transitions.
- Poor contrastive sampling may collapse distinct temporal phases.
- C-MET direction symmetry may not hold in the new motion space.
- EMC pseudo-labels can cause self-imitation.
- Direct motion addition is unsafe until representations are verified.
- Dynamic EMC may be a strong baseline; C-MET must show added value.

## Novelty risks
Not sufficient alone: frame-level emotion, continuous intensity, trajectory prediction, lip/emotion separation, audio-to-AU prediction.

Candidate contribution: cross-modal alignment into a generator-compatible, disentangled PC-Talk motion space, validated against simpler alternatives.
