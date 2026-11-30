"""Pick a short sentence that appears exactly in fineweb_corpus.txt (preferring a common opening such
as 'The', 'This', 'It', 'We'), use its first few words as the beginning, check every token of that
beginning is in the model's saved vocabulary, then generate 100 completions -> outputs/corpus_completions.txt"""
import os, re
from common import load_model, generate, ENC, DATA, OUT
model, g2l, l2g, _ = load_model()
corpus = open(os.path.join(DATA, "fineweb_corpus.txt"), encoding="utf-8").read()
sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", corpus)]
common = ("The ", "This ", "It ", "We ", "In ", "A ", "If ")
cands = sorted([s for s in sents if 4 <= len(s.split()) <= 15 and s in corpus],
               key=lambda s: (not s.startswith(common), len(s)))
for sent in cands:
    beginning = " ".join(sent.split()[:3])
    if all(t in g2l for t in ENC.encode(beginning)):
        break
else:
    raise SystemExit("no suitable sentence found")
path = os.path.join(OUT, "corpus_completions.txt")
with open(path, "w", encoding="utf-8") as f:
    f.write(f"chosen sentence: {sent}\nbeginning: {beginning}\n\n")
    for i in range(100):
        f.write(f"{i+1:3d}: {generate(model, g2l, l2g, beginning, n_new=20, seed=i, stream=False)!r}\n")
print("sentence:", sent, "| beginning:", beginning, "| saved", path)
