# fMRI alignment pipeline

Replaces keyword routing with an encoding model fitted to human fMRI. Data: Pereira et al. 2018, experiments 2 and 3 (627 sentences read by 5 subjects: M02, M04, M07, M15, P01), whole-brain, AAL atlas labels per voxel.

| Step | File | Output |
|---|---|---|
| 1. Download (about 3.4 GB per subject, keeps 2 files) | `fetch_pereira.sh` | `data/<subj>/examples_{384,243}sentences.mat` |
| 2. 8-region targets (left-hemisphere AAL groups, see `config.AAL`) | `rois.py` | `out/targets.npz` |
| 3. LLM features (mean-pooled hidden state) | `features.py` | `out/feat_<model>_L<layer>.npy` |
| 4. Encoding model, CV by passage, integer version | `encode.py` | `out/model.npz` |
| Layer and K search | `sweep.py` | `out/sweep.txt` |
| 5. Prompt to redstone inputs and expected outputs | `infer.py` | stdout |

Run: `sh fetch_pereira.sh && python rois.py && python features.py && python encode.py && python infer.py "question"` (project venv).

## Results (gpt2 layer 0, PCA 8, 5-fold CV grouped by passage)

- Region signal is weak in the data itself: split-half reliability across subjects 0.07 to 0.18.
- Mean Pearson r 0.126 (float), 0.153 (integer). Per region (integer): prefrontal 0.17, Broca 0.22, motor 0.13, somatosensory 0.07, parietal 0.18, temporal 0.14, occipital 0.22, cerebellum 0.10.
- Winner region (largest real fMRI response) predicted 25.4% of the time with the float model (PCA 16) against 13.9% by chance (permutation, p < 0.001). Integer model with 4-bit inputs and 6-bit weights: 20.5%.
- A sentence-length baseline gets mean r 0.03, so the signal is not just length. Layer 0 (no context) beat deeper layers.
- Routing is data-driven, not intuitive: the rainbow, math and music test questions all route to somatosensory, and the fight question to Broca.

## What this shows

- A ridge regression predicts coarse regional fMRI activity from LLM features above chance. That means both carry some shared information about the sentence.
- It does not show that transformers and brains are built alike. They are wired differently, and 8 regions averaged over thousands of voxels at fMRI resolution could not reveal that anyway.
- Layer 0 won, and it is the token embedding with no context. So the shared information here is mostly about which words appear, not about computation inside the transformer.

## Redstone boundary

The LLM and the PCA projection run in Python and are imported as 8 numbers of 4 bits each. Everything after that (8 weighted sums, the region competition, the axons) is meant to run in redstone.
