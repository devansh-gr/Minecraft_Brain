"""Pick layer and K by cross-validated mean r (float model and redstone integer model). Writes out/sweep.txt."""
import sys, io, contextlib
import numpy as np
import config, features, encode
from config import OUT

sents = list(np.load(OUT / "targets.npz")["sentences"])
model = sys.argv[1] if len(sys.argv) > 1 else config.MODEL
config.MODEL = features.MODEL = encode.MODEL = model
features._lm = None
n_layers = features.AutoModel.from_pretrained(model).config.num_hidden_layers
rows = []
for L in range(0, n_layers + 1, max(1, n_layers // 6)):
    f = OUT / f"feat_{model.replace('/', '_')}_L{L}.npy"
    if not f.exists(): np.save(f, features.embed(sents, L))
    encode.LAYER = L
    for k in (8, 16, 32):
        with contextlib.redirect_stdout(io.StringIO()): r, rq = encode.main(k)
        rows.append((model, L, k, r.mean(), rq.mean(), r.min(), rq.min()))
        print(f"{model} L{L:2d} K{k:2d}  mean r {r.mean():+.3f}  int {rq.mean():+.3f}  min r {r.min():+.3f}", flush=True)
with open(OUT / "sweep.txt", "a") as fh:
    for row in rows: fh.write("%s L%d K%d r=%.3f int=%.3f minr=%.3f minint=%.3f\n" % row)
