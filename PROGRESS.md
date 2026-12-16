# PROGRESS

## ☀️ MORNING BRIEF FOR JASON
(nuit en cours — brief provisoire)
- Données et baselines prêtes. Référence à battre (test SICM) : biharmonique 40,1 dB de PSNR / SSIM 0,975.
- Le dépôt Zenodo officiel ne contient QUE du SICM (pas de STEM) ; STEM = pile graphène fournie dans le challenge 2.2 du même dépôt GitHub.

## Status
- [x] Phase 0 — setup, inventory, split (logs: `logs/check_setup.log`, `logs/inventory.log`, `logs/dups.log`, `logs/make_split.log`)
- [x] Phase 1 — classical baselines (`results/baselines.csv`, `logs/bench.log`, `logs/tune_pocs.log`)
- [~] Phase 2 — U-Net. Done: shared_v2, sicm_v2, stem_v2. Queue `src/night_chain.sh`: sicm_v2b, sicm_v2c (ensemble), temporal_v1.
- [ ] Phase 3..8

## Environment
Apple M4, 16 GB, MPS. `.venv` (Python 3.12, uv). Official scripts copied UNMODIFIED into `starter_kit/`.

## Data facts
- Zenodo 24306933 `Images.zip` (44 MB, md5 verified): 590 images, all SICM-type topography. 7 time-lapse scenes (2020, 16-bit, ~8 min 20 s/frame) + 46 neuron images of 2022 (8-bit RGB with identical channels, other campaign).
- No STEM in the record. STEM used here: 50-frame HAADF-STEM video of Si-doped graphene shipped in the same GitHub repo (challenge 2.2).
- Consecutive frames correlate at ~0.99, so the split is BY SCENE (`data/split.csv`).

## Decisions (and why)
1. Split: train = S1_0604, S3_0609, S6_dense, S7_NN; val = S2_0605; test = S4_0616 + S5_NNN; held-out dataset = E_2022. Cross-scene thumbnails correlate <= 0.84 (smooth blobs), no duplicated scene found (`logs/dups.log`).
2. Excluded 7 frames: >5 % exactly repeated rows (aborted scans), one hand-edited copy, one exact duplicate (listed in `logs/make_split.log`).
3. STEM has a single sample: disjoint fields of view (left = train/val, right = test). This is NOT a test on another material.
4. Evaluation uses evenly spaced frames (12 per test scene, all of E_2022, 6 per STEM quadrant); neighbours are near-duplicates, so std over images is not an independent-sample std.
5. No data downloaded beyond the challenge record and repo. Did not use the 1.27 scoring server (other challenge; would upload our predictions to an outside service).
6. Fourier baseline threshold tuned on validation only (floor=2 is best for STEM).
7. Network = residual on the biharmonic fill, since biharmonic is the best SICM baseline; normalisation uses measured pixels only.
8. Loss v1 (beta-NLL) was stopped early: +0.15 dB over biharmonic on val at 7.6 min, vs +0.49 dB for v2 (per-image log-MSE + SSIM + NLL on the detached mean) (`logs/train_shared_v1_stopped.log`, `logs/train_shared_v2.log`).
9. Per-modality models chosen over the shared one, on validation: SICM 37.35 (40 min) vs 37.18 dB (32 min shared); STEM-only also better. Training budgets are not equal, so this is a practical choice, not a clean ablation.
10. STEM is close to noise-limited: even the smoothed mean of the neighbouring true frames gives only 22.9 dB on test masks (`logs/stem_noise.log`).
11. Next-frame rule frozen on validation sequence S2 only: density = (row mean of predicted variance)^0.5 + floor, no motion term (w=1,0,0.5). Alternatives were within ~0.3 dB (`logs/next_frame_tune*.log`, `results/next_frame_choice.json`). Fair metric = whole frame at equal budget, since the missing pixels differ between strategies.
12. First full test evaluation ("run 1": `results/model_final_run1.csv`, `logs/uncertainty_run1.log`): SICM and held-out better than all baselines; STEM test WORSE than Telea because of the bright Si cluster quadrant (STEM_RT), never seen in training. The clean-lattice quadrant (STEM_RB) is better than all baselines.
13. POST-HOC fix for STEM: simulated bright clusters in training + validation (`contaminate` in `src/core.py`), model stem_v3. Designed after seeing run 1, so its STEM score is NOT a blind test result. Both runs are kept and reported.
14. Calibration changed from "scale" to "scale + floor", both fitted on validation; raw coverage is also reported. Also post-hoc (run 1 showed 82 % instead of 90 % on test).
15. Next-frame run 1 was misleading: row 0 has an instrumental offset and the gain at 30 % on S4 (+4.1 dB) came mostly from measuring that row. Protocol fixed: all strategies measure first and last row; interior metrics added. Old run kept as `results/next_frame_run1_border_artefact.csv`.
