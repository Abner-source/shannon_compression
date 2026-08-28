"""
Step 6: Benchmark and package the results.
Self-contained: encodes, decodes (to verify losslessness), and compares
against the theoretical entropy, all in one run. Needs data/corpus.txt
and data/models.pkl (from clean_corpus.py and ngram_model.py).
"""
import pickle
from entropy import bits_per_char
from arithmetic_coder import encode, decode

with open("data/corpus.txt") as f:
    text = f.read()
with open("data/models.pkl", "rb") as f:
    models = pickle.load(f)["models"]

raw_bytes = len(text)  # 1 byte/char, since the corpus is plain ASCII

print(f"{'order':>5} | {'theory bpc':>10} | {'actual bpc':>10} | {'bytes':>9} | {'ratio':>7} | {'lossless':>8}")
print("-" * 70)
for order in range(5):
    theory_bpc = bits_per_char(text, models, order)
    data, nbits = encode(text, models, order)
    decoded = decode(data, nbits, len(text), models, order)
    ok = decoded == text
    actual_bpc = nbits / len(text)
    ratio = raw_bytes / len(data)
    print(f"{order:>5} | {theory_bpc:>10.3f} | {actual_bpc:>10.3f} | {len(data):>9,} | {ratio:>6.2f}x | {str(ok):>8}")

print(f"\nRaw corpus: {raw_bytes:,} bytes ({raw_bytes*8:,} bits, 8 bits/char)")
