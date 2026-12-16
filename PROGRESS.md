# PROGRESS

## ☀️ MORNING BRIEF FOR JASON
(nuit en cours — brief provisoire)
- Données et baselines prêtes. Référence à battre (test SICM) : biharmonique 40,1 dB de PSNR / SSIM 0,975.
- Le dépôt Zenodo officiel ne contient QUE du SICM (pas de STEM) ; STEM = pile graphène fournie dans le challenge 2.2 du même dépôt GitHub.

## Status
- [x] Phase 0 — setup, inventory, split (logs: `logs/check_setup.log`, `logs/inventory.log`, `logs/dups.log`, `logs/make_split.log`)
- [x] Phase 1 — classical baselines (`results/baselines.csv`, `logs/bench.log`, `logs/tune_pocs.log`)
- [ ] Phase 2 — U-Net (bank: `logs/make_bank.log`; training logs `logs/train_*.log`)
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
