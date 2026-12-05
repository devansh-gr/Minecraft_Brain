"""Encoding model: LLM features -> PCA (K dims) -> ridge -> 8 region responses. Cross-validated by passage
(sentences from one passage never split across train and test). Reports Pearson r and R^2 per region, for the
float model and for the same model quantized to the redstone number formats. Saves out/model.npz."""
import sys
import numpy as np
from scipy.io import loadmat
from sklearn.decomposition import PCA
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import GroupKFold
from config import OUT, DATA, MODEL, LAYER, K, FOLDS, REGIONS, IN_BITS, W_BITS, B_BITS

ALPHAS = np.logspace(-1, 5, 25)


def passages():
    """Passage id of every sentence, in targets order (384 set, then 243 set)."""
    g = []
    for i, exp in enumerate(["384sentences", "243sentences"]):
        m = loadmat(DATA / "M02" / f"examples_{exp}.mat", squeeze_me=True)
        g += [i * 1000 + int(p) for p in m["labelsPassageForEachSentence"]]
    return np.array(g)


def fit(X, Y, k=K):
    mu, sd = X.mean(0), X.std(0) + 1e-8
    pca = PCA(k).fit((X - mu) / sd)
    Z = pca.transform((X - mu) / sd)
    zlo, zhi = np.percentile(Z, 1, 0), np.percentile(Z, 99, 0)
    ridge = RidgeCV(alphas=ALPHAS).fit(Z, Y)
    return dict(mu=mu, sd=sd, P=pca.components_, zlo=zlo, zhi=zhi, W=ridge.coef_, b=ridge.intercept_, alpha=ridge.alpha_)


def project(m, X):
    return ((X - m["mu"]) / m["sd"]) @ m["P"].T


def quantize(m, X):
    """Integer version for redstone: inputs q in 0..15 (Z scaled between its 1st and 99th percentile), weights
    and bias as signed ints, output y = clamp((Wq q + bq) >> S, 0, 15), scaled so each region's training
    predictions fill 0..15."""
    s = (m["zhi"] - m["zlo"]) / (2 ** IN_BITS - 1)
    # float model in terms of q: Y = W (zlo + s q) + b = (W s) q + (W zlo + b)
    A, c = m["W"] * s, m["W"] @ m["zlo"] + m["b"]
    Pt = project(m, X) @ m["W"].T + m["b"]                   # training predictions: their 1..99% range fills 0..15
    ylo, yhi = np.percentile(Pt, 1, 0), np.percentile(Pt, 99, 0)
    g = 15 / (yhi - ylo)
    A2, c2 = A * g[:, None], (c - ylo) * g
    wmax, bmax = 2 ** (W_BITS - 1) - 1, 2 ** (B_BITS - 1) - 1
    best = None
    for S in range(0, 9):                                    # shift: floor division by 2^S, wiring in redstone
        Wq = np.clip(np.round(A2 * 2 ** S), -wmax - 1, wmax).astype(int)
        bq = np.clip(np.round(c2 * 2 ** S), -bmax - 1, bmax).astype(int)
        err = np.abs(Wq / 2 ** S - A2).sum() + np.abs(bq / 2 ** S - c2).sum()
        if best is None or err < best[0]: best = (err, S, Wq, bq)
    _, S, Wq, bq = best
    return dict(s=s, S=S, Wq=Wq, bq=bq)


def q_inputs(m, Z):
    return np.clip(np.round((Z - m["zlo"]) / m["q"]["s"]), 0, 2 ** IN_BITS - 1).astype(int)


def q_forward(m, q):
    return np.clip((q @ m["q"]["Wq"].T + m["q"]["bq"]) >> m["q"]["S"], 0, 15)


def score(Y, P):
    r = np.array([np.corrcoef(Y[:, k], P[:, k])[0, 1] for k in range(Y.shape[1])])
    r2 = 1 - ((Y - P) ** 2).sum(0) / ((Y - Y.mean(0)) ** 2).sum(0)
    return r, r2


def main(k=K):
    t = np.load(OUT / "targets.npz"); Y = t["Y"]
    X = np.load(OUT / f"feat_{MODEL.replace('/', '_')}_L{LAYER}.npy")
    g = passages()
    P, Pq = np.zeros_like(Y), np.zeros_like(Y)
    for tr, te in GroupKFold(FOLDS).split(X, Y, g):
        m = fit(X[tr], Y[tr], k); m["q"] = quantize(m, X[tr])
        Z = project(m, X[te])
        P[te] = Z @ m["W"].T + m["b"]
        Pq[te] = q_forward(m, q_inputs(m, Z))
    r, r2 = score(Y, P); rq, _ = score(Y, Pq)
    print(f"{MODEL} layer {LAYER}, PCA {k}, {FOLDS}-fold by passage, {len(Y)} sentences")
    print(f"  {'region':11s} {'r':>6s} {'R2':>6s} {'r (int)':>8s}")
    for i, reg in enumerate(REGIONS): print(f"  {reg:11s} {r[i]:+.3f} {r2[i]:+.3f} {rq[i]:+8.3f}")
    print(f"  mean        {r.mean():+.3f} {r2.mean():+.3f} {rq.mean():+8.3f}")
    m = fit(X, Y, k); m["q"] = quantize(m, X)
    np.savez(OUT / "model.npz", **{kk: v for kk, v in m.items() if kk != "q"}, **{"q_" + kk: v for kk, v in m["q"].items()})
    print(f"saved out/model.npz (alpha {m['alpha']:.3g}, shift {m['q']['S']})")
    return r, rq


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else K)
