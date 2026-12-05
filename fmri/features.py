"""LLM features: mean-pooled hidden state of one layer per sentence. embed() is shared with inference."""
import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer
from config import MODEL, LAYER, OUT

DEV = "mps" if torch.backends.mps.is_available() else "cpu"
_tok = _lm = None


def embed(texts, layer=LAYER):
    global _tok, _lm
    if _lm is None:
        _tok = AutoTokenizer.from_pretrained(MODEL)
        _lm = AutoModel.from_pretrained(MODEL).to(DEV).eval()
    out = []
    with torch.no_grad():
        for t in texts:
            ids = _tok(t, return_tensors="pt").to(DEV)
            h = _lm(**ids, output_hidden_states=True).hidden_states[layer][0]
            out.append(h.mean(0).float().cpu().numpy())
    return np.stack(out)


if __name__ == "__main__":
    sents = list(np.load(OUT / "targets.npz")["sentences"])
    X = embed(sents)
    np.save(OUT / f"feat_{MODEL.replace('/', '_')}_L{LAYER}.npy", X)
    print(X.shape)
