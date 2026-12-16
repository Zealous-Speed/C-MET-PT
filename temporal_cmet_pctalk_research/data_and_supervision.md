# Data and Supervision

## MEAD
Use as the primary controlled audiovisual emotion dataset. It offers multiple speakers, emotion categories, intensity conditions, and video/audio. Its intensity conditions are generally clip-/utterance-level, not dense frame-by-frame emotion-intensity ground truth.

## CREMA-D
Use as complementary audiovisual data and/or held-out generalization evaluation. Ensure the chosen copy includes video; audio-only mirrors are insufficient for visual supervision. Labels are primarily clip-level and utterance content is constrained.

## Recommended use
- Train primarily on MEAD at first.
- Add CREMA-D after checking label taxonomy, preprocessing, and domain compatibility.
- Report speaker-disjoint evaluation and, where feasible, cross-dataset generalization.
- Do not assume a fixed 70/30 ratio is optimal.

## Per-clip metadata
Store dataset/clip ID, speaker ID, audio path/sample rate, video path/FPS, emotion/intensity labels, timestamp offset, emotion2vec feature path, motion feature path, and preprocessing versions.

## Critical distinction
Frame-level facial movement is not equivalent to frame-level emotion. Motion also contains lip articulation, head pose, identity-specific habits, spontaneous movement, and noise. Do not repeat clip-level labels on every frame and call them dense ground truth.

## Visual target options
A. EMC emotion-vs-neutral counterfactuals: useful pseudo-labels, but risk self-imitation and residual lip/pose leakage.

B. Real-video motion supervision: more meaningful but requires a valid neutral/base counterfactual and disentanglement of identity, pose, lip, and emotion.

C. Hybrid: real-video cross-modal features plus EMC pseudo-labels as auxiliary supervision. Clearly label pseudo vs real targets.
