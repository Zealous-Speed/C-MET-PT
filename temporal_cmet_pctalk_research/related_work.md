# Related Work and Positioning

This is a working map, not an exhaustive or fully verified literature review. Verify titles, author lists, venue, dates, architecture, and code availability from primary sources before citing.

## Core models
- **C-MET:** cross-modal emotion transfer and audio-visual semantic alignment. Proposed adaptation changes the visual target to PC-Talk-compatible emotion motion and predicts it temporally.
- **PC-Talk:** controllable facial motion with separate lip/audio alignment and emotion control. Exact interfaces and tensors must be inspected locally.
- **emotion2vec:** pretrained speech representation useful for emotion-related information; not a calibrated intensity signal by itself.

## 2026 close neighbors discussed
- **CETalk:** continuous valence-arousal control and temporal/multi-scale modeling.
- **SEDTalker:** frame-level speech emotion analysis and facial animation.
- **DEFTalk:** dynamic emotion trajectory prediction.
- **EditEmoTalk:** continuous expression/emotion editing.
- **AUHead:** audio-conditioned fine-grained Action Unit control.

These works make it unsafe to claim novelty merely from frame-level emotion, continuous intensity, temporal trajectories, lip/emotion separation, or audio-to-facial-action prediction.

## Candidate differentiation
A hypothesis worth testing: cross-modal semantic alignment directly into a generator-compatible, disentangled PC-Talk motion space may be a useful alternative to explicit emotion labels/VA trajectories or a separate adapter.

Required comparisons:
1. Fixed-emotion PC-Talk.
2. Manually specified dynamic EMC.
3. emotion2vec + lightweight temporal predictor + EMC.
4. Generic temporal regressor to PC-Talk motion.
5. Proposed Temporal C-MET.
6. Original C-MET + adapter, if feasible.

Do not claim the proposed route is superior until these comparisons support it.
