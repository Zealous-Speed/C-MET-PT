# Temporal C-MET + PC-Talk Research Workspace

Working research specification, version 1.0.

## Goal
Given one target identity image and one driving audio clip, generate a talking-face video with identity consistency, synchronized lip motion, and emotion that changes coherently over time.

## Preferred research direction
- PC-Talk: image-driven talking-face generation and motion/rendering backbone.
- PC-Talk LAC: retain for audio-aligned lip motion.
- emotion2vec: frozen pretrained audio representation initially.
- Temporal C-MET: proposed cross-modal module mapping audio emotion representations to a PC-Talk-compatible emotion-motion representation.
- PC-Talk EMC: baseline emotion controller and source for inspecting the target motion space.

## Status discipline
**Established in discussion:** C-MET and PC-Talk have been studied/reproduced to some extent; image + audio PC-Talk inference has worked in the user's setup.

**Proposed, not validated:** replacing C-MET's original visual target with PC-Talk emotion deformation; temporal prediction; injecting C-MET output into PC-Talk.

**Must verify from local source:** exact tensors, dimensions, coordinate systems, temporal rates, EMC/CPred interfaces, and renderer injection point.

Do not assume:
- emotion2vec embedding norm is emotion intensity;
- emotion-minus-neutral exactly isolates emotion;
- MEAD/CREMA-D provide dense frame-level emotion-intensity labels;
- motion tensors can be added before their semantics/scales are verified.

## First milestone
Perform a read-only code audit, then reproduce the PC-Talk image-driven baseline, inspect EMC outputs, and test whether candidate emotion deformation is stable and separable before training Temporal C-MET.
