"""Build the 8-region fMRI targets from Pereira 2018. Per subject and region: mean over the region's AAL voxels
for each sentence, z-scored across sentences. Targets are the mean over subjects. Writes out/targets.npz."""
import numpy as np
import scipy.io as sio
from config import DATA, OUT, SUBJECTS, EXPS, REGIONS, AAL, HEMI


def load(subj, exp):
    m = sio.loadmat(DATA / subj / f"examples_{exp}.mat", squeeze_me=True, struct_as_record=False)
    return m["examples"], m["meta"], [str(s) for s in m["keySentences"]]


def region_means(X, meta):
    names = [str(n) for n in meta.roisAAL]
    cols = meta.roiColumnsAAL                                # per AAL label: 1-based voxel columns
    out = np.zeros((X.shape[0], len(REGIONS)))
    for k, r in enumerate(REGIONS):
        idx = np.concatenate([np.atleast_1d(cols[names.index(s + HEMI)]) - 1 for s in AAL[r]]).astype(int)
        out[:, k] = X[:, idx].mean(1)
    return out


def main():
    sents, per_subj = [], []
    for exp in EXPS:
        ys, ref = [], None
        for s in SUBJECTS:
            X, meta, keys = load(s, exp)
            assert ref is None or keys == ref, f"{s} {exp}: sentence order differs"
            ref = keys
            y = region_means(X, meta)
            ys.append((y - y.mean(0)) / y.std(0))
        sents += ref; per_subj.append(np.stack(ys))           # subjects x sentences x regions
    Y = np.concatenate(per_subj, 1)                          # subjects x all sentences x regions
    groups = np.concatenate([np.full(len(p[0]), i) for i, p in enumerate(per_subj)])
    np.savez(OUT / "targets.npz", Y=Y.mean(0), Ysubj=Y, sentences=np.array(sents), exp=groups)
    # split-half reliability: how much of each region's signal is shared across subjects (ceiling for any model)
    a, b = Y[::2].mean(0), Y[1::2].mean(0)
    rel = [np.corrcoef(a[:, k], b[:, k])[0, 1] for k in range(len(REGIONS))]
    print(f"{Y.shape[1]} sentences, {Y.shape[0]} subjects")
    for r, v in zip(REGIONS, rel): print(f"  {r:11s} split-half r = {v:+.2f}")


if __name__ == "__main__":
    main()
