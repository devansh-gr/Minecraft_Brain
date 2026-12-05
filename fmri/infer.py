"""Prompt -> LLM layer -> PCA -> 4-bit redstone inputs, plus the expected integer region outputs and winner.
Usage: python infer.py "your question"."""
import sys
import numpy as np
import features, encode
from config import OUT, REGIONS


def load():
    d = dict(np.load(OUT / "model.npz"))
    m = {k: v for k, v in d.items() if not k.startswith("q_")}
    m["q"] = {k[2:]: (v.item() if v.ndim == 0 else v) for k, v in d.items() if k.startswith("q_")}
    return m


def run(text, m=None):
    m = m or load()
    q = encode.q_inputs(m, encode.project(m, features.embed([text])))[0]
    y = encode.q_forward(m, q[None])[0]
    win = [REGIONS[i] for i in np.flatnonzero(y == y.max())]
    return q, y, win


if __name__ == "__main__":
    q, y, win = run(" ".join(sys.argv[1:]) or "who would win in a fight jensen huang or elon musk?")
    print("inputs (4-bit):", q.tolist())
    print("region outputs:", dict(zip(REGIONS, y.tolist())))
    print("winner:", win)
