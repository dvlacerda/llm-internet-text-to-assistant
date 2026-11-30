"""Step 2: bits, bytes (same output format as CyberChef To Binary / To Decimal, space-delimited)
and GPT-4o (o200k_base) token IDs, as shown by Tiktokenizer."""
import re, tiktoken
corpus = open("01_training_data/fineweb_corpus.txt", encoding="utf-8").read()
first = re.split(r"(?<=[.!?])\s", corpus, maxsplit=1)[0]
open("02_text_representation/first_sentence.txt", "w", encoding="utf-8").write(first)
b = first.encode("utf-8")
open("02_text_representation/fineweb_bits.txt", "w").write(" ".join(f"{x:08b}" for x in b))
open("02_text_representation/fineweb_bytes.txt", "w").write(" ".join(str(x) for x in b))
ids = tiktoken.get_encoding("o200k_base").encode(corpus)
open("02_text_representation/fineweb_tokens.txt", "w").write(", ".join(map(str, ids)))
print("first sentence:", first); print("bytes:", len(b), "chars:", len(first), "tokens in corpus:", len(ids), "chars in corpus:", len(corpus))
