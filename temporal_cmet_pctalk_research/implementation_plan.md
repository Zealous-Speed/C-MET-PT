# Implementation Plan for Codex

## Rules
- Do not edit code before auditing the repositories.
- Do not invent tensor names, shapes, rates, or APIs.
- Preserve a reproducible baseline.
- Put changes behind flags/config where practical.
- Record commands, versions, and outputs.

## Phase 0 — Read-only repository audit (first task)
1. Identify C-MET and PC-Talk roots and git commit hashes.
2. Record local modifications and Python/CUDA/PyTorch versions.
3. Locate emotion2vec preprocessing, C-MET tokenizers/Transformer/window logic, PC-Talk LAC, EMC/CPred, motion representation, warping, and decoder injection point.
4. Trace tensors through one successful inference.
5. Write `docs/codebase_map.md` with file paths, functions, shapes, temporal rates, and checkpoints.

## Phase 1 — Baseline and dynamic control
1. Reproduce image-driven inference.
2. Run fixed emotion controls.
3. Test whether EMC accepts time-varying conditions without retraining.
4. Implement manual dynamic control in a separate branch.
5. Check temporal continuity and lip sync.

## Phase 2 — Deformation audit
1. Run same audio with neutral and target emotion.
2. Capture pre-render motion tensors.
3. Compute candidate differences.
4. Visualize dimensions/regions.
5. Test across speakers/emotions.
6. Quantify lip/pose leakage and scale sensitivity.
7. Decide whether the representation is a valid C-MET target.

## Phase 3 — Dataset builder
Parse MEAD/CREMA-D metadata; verify audiovisual availability and sync; extract emotion2vec features and compatible motion; store timestamps and preprocessing versions; create speaker-disjoint splits and quality reports.

## Phase 4 — Temporal C-MET prototype
Freeze emotion2vec. Train a visual tokenizer for the validated target. Add temporal context. Ensure audio-only inference. Compare against a generic temporal regressor. Add contrastive learning after a stable regression baseline exists.

## Phase 5 — Fusion
Add an explicit emotion-motion interface; validate representation compatibility; fuse without double-counting LAC/base motion; use scale/clamping only from measured distributions; render and evaluate.

## Required deliverables
- `docs/codebase_map.md`
- `docs/data_schema.md`
- `docs/deformation_audit.md`
- `docs/experiment_log.md`
- reproducible configs/scripts
- baseline and proposed outputs
- report stating whether the hypothesis is supported

## First Codex task
Perform Phase 0 only. Do not edit model code. Return repository map, exact module locations, tensor flow/shapes/rates, checkpoints, current inference command, unresolved questions, and a minimal Phase 1 experiment.
