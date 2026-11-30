"""Step 1: extract the text fields of the 10 FineWeb rows into one continuous block."""
import json, re
d = json.load(open("01_training_data/fineweb_sample.json", encoding="utf-8"))
texts = [r["row"]["text"] for r in d["rows"]]
texts = [re.sub(r"\r\n|\r|\n", " ", t) for t in texts]
open("01_training_data/fineweb_corpus.txt", "w", encoding="utf-8").write(" ".join(texts))
