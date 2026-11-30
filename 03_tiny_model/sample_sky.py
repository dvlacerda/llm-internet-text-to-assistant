"""Load the trained model and complete 'The sky is' 100 times -> outputs/sky_completions.txt"""
import os
from common import load_model, generate, OUT
model, g2l, l2g, _ = load_model()
path = os.path.join(OUT, "sky_completions.txt")
with open(path, "w", encoding="utf-8") as f:
    try:
        for i in range(100):
            f.write(f"{i+1:3d}: {generate(model, g2l, l2g, 'The sky is', n_new=20, seed=i, stream=False)!r}\n")
        print("saved", path)
    except KeyError as e:
        f.write(f"FAILED: {e}\n"); print("FAILED:", e, "->", path)
