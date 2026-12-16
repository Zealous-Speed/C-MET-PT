# Research Background

## Task
Inference inputs:
1. One target identity image `I_id`.
2. One driving audio waveform `A`.

Output: video `V={I_1,...,I_T}` with identity consistency, synchronized speech motion, and facial emotion inferred from the driving audio.

No reference video or separate target-emotion audio is intended at inference.

## Research question
How can time-varying emotion information in speech be transferred into a controllable facial-motion representation while preserving lip synchronization and identity?

## Component roles
| Component | Intended role |
|---|---|
| emotion2vec | Extract emotion-relevant audio representations |
| C-MET | Learn cross-modal audio-to-visual emotion transfer |
| PC-Talk LAC | Produce audio-aligned lip motion |
| PC-Talk EMC | Provide an emotion-control baseline and expose the motion space |
| PC-Talk renderer | Convert compatible motion signals into video |

## Why C-MET?
A direct dynamic-EMC route is the lower-risk engineering baseline: infer or specify a time-varying emotion condition and feed it to EMC.

The research hypothesis is that C-MET-style cross-modal learning may map richer audio emotion semantics directly to visual emotion motion, rather than requiring only discrete labels and a scalar intensity.

This is a hypothesis, not an established advantage. It must be compared with a generic temporal regressor and dynamic EMC.

## Scope
Initial scope: single-image audio-driven inference, emotion dynamics from the same audio, frozen pretrained backbone where possible.

Out of scope initially: training a new diffusion/video generator, full 3D avatar reconstruction, complex region-specific controls before global motion transfer works.
